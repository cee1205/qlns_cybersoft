# -*- coding: utf-8 -*-
"""
seed_data.py - Khởi tạo dữ liệu mẫu với 15 nhân viên của CyberSoft vào SQLite.


Chạy:  python seed_data.py
Mỗi hồ sơ đều được kiểm tra bằng validators.kiem_tra_ho_so trước khi thêm vào DB.
Nếu mã nhân viên đã tồn tại trong DB thì bỏ qua nhẹ nhàng, không dừng giữa chừng.
"""
import database
import validators


FIELDNAMES = getattr(
    database,
    "FIELDNAMES",
    [
        "MaNV",
        "HoTen",
        "NgaySinh",
        "GioiTinh",
        "Email",
        "SoDienThoai",
        "PhongBan",
        "ChucVu",
        "MucLuong",
    ],
)


# MaNV, HoTen, NgaySinh, GioiTinh, Email, SoDienThoai, PhongBan, ChucVu, MucLuong
DU_LIEU_MAU = [
    ["NV001", "Nguyễn Minh Quân", "12/03/1980", "Nam", "quan.nguyen@cybersoft.vn", "0903123456", "Ban Giám đốc", "Giám đốc", 80000000],
    ["NV002", "Trần Thị Hồng Nhung", "25/07/1985", "Nữ", "nhung.tran@cybersoft.vn", "0912345678", "Nhân sự", "Trưởng phòng", 35000000],
    ["NV003", "Lê Văn Hải", "05/11/1987", "Nam", "hai.le@cybersoft.vn", "0987654321", "Phát triển phần mềm", "Trưởng phòng", 45000000],
    ["NV004", "Phạm Thị Thu Hà", "18/02/1992", "Nữ", "ha.pham@cybersoft.vn", "0935112233", "Phát triển phần mềm", "Kỹ sư phần mềm", 32000000],
    ["NV005", "Hoàng Đức Anh", "30/09/1995", "Nam", "anh.hoang@cybersoft.vn", "0978889900", "Phát triển phần mềm", "Lập trình viên", 22000000],
    ["NV006", "Vũ Thị Mai Lan", "14/06/1996", "Nữ", "lan.vu@cybersoft.vn", "0868123987", "Phát triển phần mềm", "Lập trình viên", 20000000],
    ["NV007", "Đặng Quốc Bảo", "21/01/1998", "Nam", "bao.dang@cybersoft.vn", "0399456123", "Kiểm thử (QA)", "Trưởng phòng", 30000000],
    ["NV008", "Bùi Thị Ngọc Ánh", "09/12/1997", "Nữ", "anh.bui@cybersoft.vn", "0944556677", "Kiểm thử (QA)", "Kiểm thử viên", 18000000],
    ["NV009", "Ngô Thanh Tùng", "03/05/1999", "Nam", "tung.ngo@cybersoft.vn", "0377112299", "Kiểm thử (QA)", "Kiểm thử viên", 16000000],
    ["NV010", "Đỗ Khánh Linh", "27/08/1994", "Nữ", "linh.do@cybersoft.vn", "0925667788", "Thiết kế UI/UX", "Nhân viên", 19000000],
    ["NV011", "Dương Văn Khoa", "16/04/1990", "Nam", "khoa.duong@cybersoft.vn", "0966001122", "Kinh doanh", "Trưởng phòng", 38000000],
    ["NV012", "Lý Thị Bích Ngọc", "11/10/1993", "Nữ", "ngoc.ly@cybersoft.vn", "0833445566", "Kinh doanh", "Nhân viên", 17000000],
    ["NV013", "Phan Hoàng Nam", "02/03/1991", "Nam", "nam.phan@cybersoft.vn", "0911778899", "Kế toán", "Nhân viên", 15000000],
    ["NV014", "Trịnh Thị Thanh Thủy", "19/09/1988", "Nữ", "thuy.trinh@cybersoft.vn", "0902334455", "Kế toán", "Trưởng phòng", 33000000],
    ["NV015", "Võ Minh Triết", "08/01/2003", "Nam", "triet.vo@cybersoft.vn", "0388990011", "Phát triển phần mềm", "Thực tập sinh", 6000000],
]




def _lay_ds_hien_tai():
    """Lấy toàn bộ danh sách nhân viên hiện có từ SQLite."""
    return database.lay_tat_ca_nhan_vien()


def _da_ton_tai_ma(ma_nv, ds_hien_tai):
    ma_chuan = str(ma_nv).strip().upper()
    return any(str(nv.get("MaNV", "")).strip().upper() == ma_chuan for nv in ds_hien_tai)




def tao_du_lieu_mau():
    """Khởi tạo DB và thêm 15 nhân viên mẫu vào SQLite. Trả về số nhân viên đã thêm."""
    database.khoi_tao_db()
    ds_hien_tai = _lay_ds_hien_tai()
    ds_kiem_tra = list(ds_hien_tai)
    da_them = 0


    for dong in DU_LIEU_MAU:
        nv = {FIELDNAMES[i]: dong[i] for i in range(len(FIELDNAMES))}


        # Nếu mã đã có trong DB thì bỏ qua nhẹ nhàng để chạy lại lần 2 không dừng giữa chừng
        if _da_ton_tai_ma(nv.get("MaNV"), ds_hien_tai):
            continue


        hop_le, ket_qua = validators.kiem_tra_ho_so(nv, ds_kiem_tra)
        if not hop_le:
            print("Dữ liệu mẫu sai ở", dong[0], "->", ket_qua)
            continue


        try:
            kq_them = database.them_nhan_vien(ket_qua)
        except Exception as loi:
            thong_diep = str(loi).lower()
            if "unique" in thong_diep or "tồn tại" in thong_diep or "trùng" in thong_diep:
                continue
            print("Lỗi khi thêm", ket_qua.get("MaNV", dong[0]), "->", loi)
            continue


        # Hỗ trợ cả trường hợp them_nhan_vien trả về bool/tuple hoặc không trả về gì
        if isinstance(kq_them, tuple):
            thanh_cong = bool(kq_them[0])
        elif isinstance(kq_them, bool):
            thanh_cong = kq_them
        else:
            thanh_cong = True


        if thanh_cong:
            da_them += 1
            ds_kiem_tra.append(ket_qua)
            ds_hien_tai.append(ket_qua)


    return da_them




if __name__ == "__main__":
    so_luong = tao_du_lieu_mau()
    ten_db = getattr(database, "DB_NAME", getattr(database, "FILE_NAME", "SQLite DB"))
    print("Đã xử lý xong", ten_db, "- thêm mới", so_luong, "nhân viên mẫu.")

