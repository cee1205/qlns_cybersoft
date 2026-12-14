import os
import sqlite3
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "cybersoft.db")

FIELDNAMES = [
    "MaNV",
    "HoTen",
    "NgaySinh",
    "GioiTinh",
    "Email",
    "SoDienThoai",
    "PhongBan",
    "ChucVu",
    "MucLuong",
]


def get_connection() -> sqlite3.Connection:
    """
    Tạo kết nối tới file SQLite và cấu hình trả về dạng giống từ điển.
    Đăng ký hàm LOWER_VN để hỗ trợ tìm kiếm tiếng Việt không phân biệt hoa/thường.
    """
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.create_function("LOWER_VN", 1, lambda s: s.lower() if s else "")
    return conn


def _tao_bang_da_xoa(cursor: sqlite3.Cursor) -> None:
    """Khởi tạo bảng nhan_vien_da_xoa ngay trong cybersoft.db nếu chưa tồn tại."""
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS nhan_vien_da_xoa (
            ID INTEGER PRIMARY KEY AUTOINCREMENT,
            MaNV TEXT NOT NULL,
            HoTen TEXT NOT NULL,
            NgaySinh TEXT NOT NULL,
            GioiTinh TEXT NOT NULL,
            Email TEXT NOT NULL,
            SoDienThoai TEXT NOT NULL,
            PhongBan TEXT NOT NULL,
            ChucVu TEXT NOT NULL,
            MucLuong INTEGER NOT NULL,
            NgayXoa TEXT NOT NULL
        )
        """
    )


def khoi_tao_db() -> None:
    """Khởi tạo bảng nhan_vien (9 cột) và bảng lịch sử nhan_vien_da_xoa trong cybersoft.db."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS nhan_vien (
                MaNV TEXT PRIMARY KEY,
                HoTen TEXT NOT NULL,
                NgaySinh TEXT NOT NULL,
                GioiTinh TEXT NOT NULL,
                Email TEXT NOT NULL UNIQUE,
                SoDienThoai TEXT NOT NULL,
                PhongBan TEXT NOT NULL,
                ChucVu TEXT NOT NULL,
                MucLuong INTEGER NOT NULL
            )
            """
        )
        _tao_bang_da_xoa(cursor)
        conn.commit()
    finally:
        conn.close()


def goi_y_ma_nv() -> str:
    """
    Tự động gợi ý mã nhân viên kế tiếp dựa trên mã lớn nhất hiện có.
    VD: đang có đến NV015 -> trả về 'NV016'; bảng rỗng -> 'NV001'.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT MaNV FROM nhan_vien")
        so_lon_nhat = 0
        for row in cursor.fetchall():
            ma = row["MaNV"].strip().upper()
            if len(ma) == 5 and ma.startswith("NV") and ma[2:].isdigit():
                so = int(ma[2:])
                if so > so_lon_nhat:
                    so_lon_nhat = so
        if so_lon_nhat >= 999:
            return "NV999"
        return f"NV{so_lon_nhat + 1:03d}"
    finally:
        conn.close()


def them_nhan_vien(nv: dict) -> tuple[bool, str]:
    """
    Thêm 1 nhân viên mới vào cơ sở dữ liệu.
    Input: nv (dict chứa đủ 9 trường thông tin nhân viên).
    Output: (True/False, thông báo kết quả).
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO nhan_vien (
                MaNV, HoTen, NgaySinh, GioiTinh, Email,
                SoDienThoai, PhongBan, ChucVu, MucLuong
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                nv["MaNV"],
                nv["HoTen"],
                nv["NgaySinh"],
                nv["GioiTinh"],
                nv["Email"],
                nv["SoDienThoai"],
                nv["PhongBan"],
                nv["ChucVu"],
                int(nv["MucLuong"]),
            ),
        )
        conn.commit()
        return True, f"Đã thêm nhân viên {nv['MaNV']} ({nv['HoTen']}) thành công."
    except sqlite3.IntegrityError as e:
        if "Email" in str(e):
            return False, f"Email '{nv['Email']}' đã được sử dụng cho nhân viên khác."
        return False, f"Mã nhân viên '{nv['MaNV']}' đã tồn tại trong hệ thống."
    except Exception as e:
        return False, f"Lỗi khi thêm dữ liệu: {e}"
    finally:
        conn.close()
    

def lay_tat_ca_nhan_vien() -> list[dict]:
    """Lấy toàn bộ danh sách nhân viên, sắp xếp theo MaNV tăng dần."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM nhan_vien ORDER BY MaNV ASC")
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()


def tim_nhan_vien_theo_ma(ma_nv: str) -> dict | None:
    """Tìm chính xác 1 nhân viên theo MaNV. Trả về dict hoặc None nếu không thấy."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM nhan_vien WHERE UPPER(MaNV) = ?",
            (ma_nv.strip().upper(),),
        )
        row = cursor.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def tim_kiem_nhan_vien(
    tu_khoa: str = "",
    phong_ban: str = "Tất cả",
    chuc_vu: str = "Tất cả",
) -> list[dict]:
    """
    Tìm kiếm gần đúng (hỗ trợ tiếng Việt không phân biệt hoa/thường)
    theo Mã NV, Họ tên, Email, SĐT hoặc Chức vụ;
    hỗ trợ lọc kết hợp theo Phòng ban và Chức vụ.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        query = """
            SELECT * FROM nhan_vien
            WHERE (
                LOWER_VN(MaNV) LIKE ?
                OR LOWER_VN(HoTen) LIKE ?
                OR LOWER_VN(Email) LIKE ?
                OR SoDienThoai LIKE ?
                OR LOWER_VN(ChucVu) LIKE ?
            )
        """
        pattern = f"%{tu_khoa.strip().lower()}%"
        params = [pattern, pattern, pattern, pattern, pattern]

        if phong_ban != "Tất cả":
            query += " AND PhongBan = ?"
            params.append(phong_ban)

        if chuc_vu != "Tất cả":
            query += " AND ChucVu = ?"
            params.append(chuc_vu)

        query += " ORDER BY MaNV ASC"
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()


def cap_nhat_nhan_vien(ma_nv: str, nv_moi: dict) -> tuple[bool, str]:
    """
    Cập nhật thông tin nhân viên dựa vào MaNV.
    Input: ma_nv (str), nv_moi (dict chứa các trường cần cập nhật).
    Output: (True/False, thông báo kết quả).
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE nhan_vien
            SET HoTen = ?, NgaySinh = ?, GioiTinh = ?, Email = ?,
                SoDienThoai = ?, PhongBan = ?, ChucVu = ?, MucLuong = ?
            WHERE UPPER(MaNV) = ?
            """,
            (
                nv_moi["HoTen"],
                nv_moi["NgaySinh"],
                nv_moi["GioiTinh"],
                nv_moi["Email"],
                nv_moi["SoDienThoai"],
                nv_moi["PhongBan"],
                nv_moi["ChucVu"],
                int(nv_moi["MucLuong"]),
                ma_nv.strip().upper(),
            ),
        )
        conn.commit()
        if cursor.rowcount > 0:
            return True, f"Đã cập nhật thông tin nhân viên {ma_nv.strip().upper()}."
        return False, f"Không tìm thấy nhân viên có mã '{ma_nv}'."
    except sqlite3.IntegrityError:
        return False, f"Email '{nv_moi['Email']}' đã được sử dụng cho nhân viên khác."
    except Exception as e:
        return False, f"Lỗi khi cập nhật: {e}"
    finally:
        conn.close()


def xoa_nhieu_nhan_vien(ds_ma: list[str]) -> tuple[bool, str]:
    """
    Chuyển hồ sơ nhân viên sang bảng nhan_vien_da_xoa và xóa khỏi bảng nhan_vien
    trong cùng 1 transaction trên file cybersoft.db duy nhất.
    Input : ds_ma - danh sách mã nhân viên cần xóa.
    Output: (True/False, thông báo kết quả).
    """
    ma_chuan = list(
        dict.fromkeys(str(m).strip().upper() for m in ds_ma if str(m).strip())
    )
    if not ma_chuan:
        return False, "Chưa chọn nhân viên nào để xóa."

    cot = ", ".join(FIELDNAMES)
    thoi_diem = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

    conn = get_connection()
    try:
        cursor = conn.cursor()
        _tao_bang_da_xoa(cursor)
        conn.commit()  # hoàn tất DDL trước khi bắt đầu giao dịch lưu trữ + xóa

        so_xoa = 0
        # Chia lô tối đa 400 mã để tránh vượt giới hạn biến tham số SQLite (999)
        for i in range(0, len(ma_chuan), 400):
            lo = ma_chuan[i : i + 400]
            dau_hoi = ", ".join("?" * len(lo))

            # Bước 1: Sao lưu vào bảng lịch sử ngay trong cybersoft.db
            cursor.execute(
                f"""
                INSERT INTO nhan_vien_da_xoa ({cot}, NgayXoa)
                SELECT {cot}, ? FROM nhan_vien
                WHERE UPPER(MaNV) IN ({dau_hoi})
                """,
                [thoi_diem, *lo],
            )
            # Bước 2: Xóa khỏi bảng nhân viên hiện hành
            cursor.execute(
                f"DELETE FROM nhan_vien WHERE UPPER(MaNV) IN ({dau_hoi})",
                lo,
            )
            so_xoa += cursor.rowcount

        if so_xoa == 0:
            conn.rollback()
            return False, "Không tìm thấy nhân viên nào trong danh sách mã đã chọn."

        conn.commit()
        if so_xoa == 1 and len(ma_chuan) == 1:
            return (
                True,
                f"Đã xóa nhân viên {ma_chuan[0]} và lưu lịch sử trong hệ thống.",
            )

        thong_bao = f"Đã xóa {so_xoa} nhân viên"
        if so_xoa <= 10 and so_xoa == len(ma_chuan):
            thong_bao += f" ({', '.join(ma_chuan)})"
        thong_bao += " và lưu vào lịch sử hệ thống."
        if so_xoa < len(ma_chuan):
            thong_bao += f" Có {len(ma_chuan) - so_xoa} mã không tồn tại nên bị bỏ qua."
        return True, thong_bao
    except Exception as e:
        conn.rollback()
        return False, f"Lỗi khi xóa: {e}"
    finally:
        conn.close()


def xoa_nhan_vien(ma_nv: str) -> tuple[bool, str]:
    """Xóa 1 nhân viên theo MaNV (tự động lưu lịch sử sang bảng nhan_vien_da_xoa)."""
    return xoa_nhieu_nhan_vien([ma_nv])


def lay_nhan_vien_da_xoa() -> list[dict]:
    """Lấy toàn bộ lịch sử nhân viên đã xóa từ bảng nhan_vien_da_xoa (mới xóa lên đầu)."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        _tao_bang_da_xoa(cursor)
        cursor.execute("SELECT * FROM nhan_vien_da_xoa ORDER BY ID DESC")
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()