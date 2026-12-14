# -*- coding: utf-8 -*-
"""
validators.py - Module kiểm tra ràng buộc dữ liệu nhân viên CyberSoft.

Quy ước chung cho các hàm kiem_tra_*:
    Output là một tuple (hop_le, ket_qua)
- hop_le = True  : ket_qua là giá trị ĐÃ CHUẨN HÓA, dùng để lưu vào file
- hop_le = False : ket_qua là THÔNG BÁO LỖI để hiển thị cho người dùng
Module này không đọc/ghi file. Danh sách nhân viên hiện có (ds_nv) được truyền
vào khi cần kiểm tra trùng mã, trùng email hoặc trùng số điện thoại.
"""
import math
import re
import unicodedata
from datetime import date, datetime


# ----------------------------------------------------------------------------
# DANH SÁCH VÀ GIỚI HẠN CHUẨN
# ----------------------------------------------------------------------------
ds_phong_ban = [
    "Ban Giám đốc",
    "Phát triển phần mềm",
    "Kiểm thử (QA)",
    "Thiết kế UI/UX",
    "Nhân sự",
    "Kế toán",
    "Kinh doanh",
]
ds_chuc_vu = [
    "Giám đốc",
    "Trưởng phòng",
    "Kỹ sư phần mềm",
    "Lập trình viên",
    "Kiểm thử viên",
    "Nhân viên",
    "Thực tập sinh",
]
ds_gioi_tinh = ["Nam", "Nữ", "Khác"]

# Quy tắc ánh xạ: Phòng ban -> Danh sách chức vụ hợp lệ
CHUC_VU_THEO_PHONG_BAN = {
    "Ban Giám đốc": ["Giám đốc"],
    "Phát triển phần mềm": ["Trưởng phòng", "Kỹ sư phần mềm", "Lập trình viên", "Thực tập sinh"],
    "Kiểm thử (QA)": ["Trưởng phòng", "Kiểm thử viên", "Nhân viên", "Thực tập sinh"],
    "Thiết kế UI/UX": ["Trưởng phòng", "Nhân viên", "Thực tập sinh"],
    "Nhân sự": ["Trưởng phòng", "Nhân viên", "Thực tập sinh"],
    "Kế toán": ["Trưởng phòng", "Nhân viên", "Thực tập sinh"],
    "Kinh doanh": ["Trưởng phòng", "Nhân viên", "Thực tập sinh"],
}

TUOI_TOI_THIEU = 18
TUOI_TOI_DA = 60
LUONG_TOI_THIEU = 4000000
LUONG_TOI_DA = 200000000


def _chuan_hoa_sdt(sdt):
    """Chuẩn hóa SĐT: loại bỏ khoảng trắng, dấu chấm, gạch ngang và đổi +84/84 -> 0 nếu cần."""
    s = str(sdt).strip()
    for ky_tu in (" ", ".", "-", "(", ")"):
        s = s.replace(ky_tu, "")
    if s.startswith("+84"):
        s = "0" + s[3:]
    elif len(s) == 11 and s.startswith("84"):
        s = "0" + s[2:]
    return s


# ----------------------------------------------------------------------------
# KIỂM TRA TỪNG TRƯỜNG
# ----------------------------------------------------------------------------
def kiem_tra_ma_nv(ma, ds_nv, bo_qua_ma=None):
    """Mã NV: dạng NV + 3 chữ số (NV001..NV999) và không trùng mã đã có."""
    if ma is None:
        return False, "Mã nhân viên không được để trống."
    ma = str(ma).strip().upper()
    if ma == "":
        return False, "Mã nhân viên không được để trống."
    if len(ma) != 5 or ma[:2] != "NV" or not ma[2:].isdigit():
        return False, "Mã nhân viên phải có dạng NV + 3 chữ số (ví dụ: NV016)."
    if int(ma[2:]) < 1:  # chặn NV000, chỉ cho phép NV001..NV999
        return False, "Mã nhân viên phải nằm trong khoảng NV001 đến NV999."

    ma_bo_qua = bo_qua_ma.strip().upper() if isinstance(bo_qua_ma, str) and bo_qua_ma.strip() else None
    if ma != ma_bo_qua and any(nv.get("MaNV", "").strip().upper() == ma for nv in ds_nv):
        return False, "Mã nhân viên " + ma + " đã tồn tại, vui lòng chọn mã khác."
    return True, ma


def kiem_tra_ho_ten(ten):
    """Họ tên: tối đa 50 ký tự, chỉ gồm chữ cái và khoảng trắng, có ít nhất 2 từ."""
    if ten is None:
        return False, "Họ tên không được để trống."
    ten = unicodedata.normalize("NFC", str(ten))
    ten = " ".join(ten.split())  # bỏ khoảng trắng thừa giữa các từ
    if ten == "":
        return False, "Họ tên không được để trống."
    if len(ten) > 50:
        return False, "Họ tên không được dài quá 50 ký tự."
    for ky_tu in ten:
        if not (ky_tu.isalpha() or ky_tu == " "):
            return False, "Họ tên chỉ gồm chữ cái, không chứa số hoặc ký tự đặc biệt."
    if len(ten.split()) < 2:
        return False, "Họ tên phải có ít nhất 2 từ (họ và tên)."
    return True, unicodedata.normalize("NFC", ten.title())  # viết hoa chữ cái đầu mỗi từ


def tinh_tuoi(ngay_sinh, hom_nay):
    """Tính tuổi tròn của người sinh ngày ngay_sinh tại ngày hom_nay."""
    tuoi = hom_nay.year - ngay_sinh.year
    if (hom_nay.month, hom_nay.day) < (ngay_sinh.month, ngay_sinh.day):
        tuoi = tuoi - 1  # năm nay chưa đến sinh nhật
    return tuoi


def kiem_tra_ngay_sinh(ngay, hom_nay=None):
    """Ngày sinh: nhận datetime.date hoặc chuỗi dd/mm/yyyy, ngày có thật, tuổi 18..60."""
    if ngay is None:
        return False, "Ngày sinh không được để trống."

    if isinstance(ngay, datetime):
        ngay_sinh = ngay.date()
    elif isinstance(ngay, date):
        ngay_sinh = ngay
    elif isinstance(ngay, str):
        ngay_str = ngay.strip()
        if ngay_str == "":
            return False, "Ngày sinh không được để trống."
        try:
            ngay_sinh = datetime.strptime(ngay_str, "%d/%m/%Y").date()
        except ValueError:
            return False, "Ngày sinh không hợp lệ. Nhập đúng định dạng dd/mm/yyyy (ví dụ: 25/08/1998)."
    else:
        return False, "Ngày sinh không hợp lệ. Nhập đúng định dạng dd/mm/yyyy (ví dụ: 25/08/1998)."

    if hom_nay is None:
        hom_nay = date.today()
    elif isinstance(hom_nay, datetime):
        hom_nay = hom_nay.date()

    if ngay_sinh > hom_nay:
        return False, "Ngày sinh không được lớn hơn ngày hiện tại."
    tuoi = tinh_tuoi(ngay_sinh, hom_nay)
    if tuoi < TUOI_TOI_THIEU or tuoi > TUOI_TOI_DA:
        return False, "Tuổi nhân viên phải từ 18 đến 60 (hiện tính ra: " + str(tuoi) + " tuổi)."
    return True, ngay_sinh.strftime("%d/%m/%Y")


def kiem_tra_gioi_tinh(gt):
    """Giới tính: Nam, Nữ hoặc Khác (không phân biệt hoa thường)."""
    if gt is None:
        return False, "Giới tính chỉ được là Nam, Nữ hoặc Khác."
    gt = unicodedata.normalize("NFC", str(gt).strip()).title()
    if gt == "Nu":
        gt = "Nữ"
    elif gt == "Khac":
        gt = "Khác"
    if gt in ds_gioi_tinh:
        return True, gt
    return False, "Giới tính chỉ được là Nam, Nữ hoặc Khác."


def kiem_tra_email(email, ds_nv, bo_qua_ma=None):
    """Email: đúng định dạng chữ thường, bắt buộc đuôi @cybersoft.vn và không trùng."""
    if email is None:
        return False, "Email không được để trống."
    email = str(email).strip().lower()
    if email == "":
        return False, "Email không được để trống."
    if len(email) > 100 or re.match(r"^[a-z0-9]+([._+-][a-z0-9]+)*@cybersoft\.vn$", email) is None:
        return False, "Email phải đúng định dạng và có đuôi @cybersoft.vn (ví dụ: an.nguyen@cybersoft.vn)."

    ma_bo_qua = bo_qua_ma.strip().upper() if isinstance(bo_qua_ma, str) and bo_qua_ma.strip() else None
    for nv in ds_nv:
        if ma_bo_qua is not None and nv.get("MaNV", "").strip().upper() == ma_bo_qua:
            continue
        if nv.get("Email", "").strip().lower() == email:
            return False, "Email " + email + " đã được dùng cho nhân viên khác."
    return True, email


def kiem_tra_sdt(sdt, ds_nv=None, bo_qua_ma=None):
    """Số điện thoại: 10 chữ số, đầu số 03/05/07/08/09 và không trùng với nhân viên khác."""
    if sdt is None:
        return False, "Số điện thoại không được để trống."
    sdt_chuan = _chuan_hoa_sdt(sdt)
    if sdt_chuan == "":
        return False, "Số điện thoại không được để trống."
    if len(sdt_chuan) != 10 or not sdt_chuan.isdigit() or sdt_chuan[:2] not in ["03", "05", "07", "08", "09"]:
        return False, "Số điện thoại phải gồm 10 chữ số và bắt đầu bằng 03/05/07/08/09."

    if ds_nv:
        ma_bo_qua = bo_qua_ma.strip().upper() if isinstance(bo_qua_ma, str) and bo_qua_ma.strip() else None
        for nv in ds_nv:
            if ma_bo_qua is not None and nv.get("MaNV", "").strip().upper() == ma_bo_qua:
                continue
            sdt_nv = _chuan_hoa_sdt(nv.get("SoDienThoai", ""))
            if sdt_nv == sdt_chuan:
                ten_nv = nv.get("HoTen", "").strip()
                ma_nv = nv.get("MaNV", "").strip()
                thong_tin_nv = f" ({ma_nv} - {ten_nv})" if (ma_nv or ten_nv) else ""
                return False, f"Số điện thoại {sdt_chuan} đã được dùng cho nhân viên khác{thong_tin_nv}."

    return True, sdt_chuan


def chon_tu_danh_sach(gia_tri, danh_sach, ten_truong):
    """Chọn 1 mục trong danh sách chuẩn: nhập số thứ tự (1..n) hoặc gõ đúng tên."""
    if gia_tri is None:
        return False, ten_truong + " không được để trống."
    gia_tri = str(gia_tri).strip()
    if gia_tri == "":
        return False, ten_truong + " không được để trống."
    if gia_tri.isdigit():
        chi_so = int(gia_tri)
        if 1 <= chi_so <= len(danh_sach):
            return True, danh_sach[chi_so - 1]
        return False, "Số thứ tự không hợp lệ, hãy chọn từ 1 đến " + str(len(danh_sach)) + "."
    for muc in danh_sach:
        if gia_tri.lower() == muc.lower():
            return True, muc
    return False, ten_truong + " không thuộc danh sách chuẩn của công ty."


def lay_ds_chuc_vu_hop_le(phong_ban):
    """
    Trả về danh sách chức vụ hợp lệ cho một phòng ban.
    Nếu phòng ban hợp lệ thì lọc theo CHUC_VU_THEO_PHONG_BAN, ngược lại trả về ds_chuc_vu.
    """
    hop_le_pb, pb_chuan = kiem_tra_phong_ban(phong_ban)
    if not hop_le_pb:
        return ds_chuc_vu
    ds_hop_le = CHUC_VU_THEO_PHONG_BAN.get(pb_chuan)
    return ds_hop_le if ds_hop_le else ds_chuc_vu


def kiem_tra_phong_ban(pb):
    """Phòng ban phải thuộc ds_phong_ban."""
    return chon_tu_danh_sach(pb, ds_phong_ban, "Phòng ban")


def kiem_tra_chuc_vu(cv, phong_ban=None):
    """
    Chức vụ phải thuộc ds_chuc_vu.
    Nếu có truyền phong_ban hợp lệ, kiểm tra thêm chức vụ có thuộc phòng ban đó không.
    """
    hop_le_cv, cv_chuan = chon_tu_danh_sach(cv, ds_chuc_vu, "Chức vụ")
    if not hop_le_cv:
        return False, cv_chuan

    if phong_ban is not None:
        hop_le_pb, pb_chuan = kiem_tra_phong_ban(phong_ban)
        if hop_le_pb:
            ds_hop_le = CHUC_VU_THEO_PHONG_BAN.get(pb_chuan, ds_chuc_vu)
            if cv_chuan not in ds_hop_le:
                return (
                    False,
                    f"Chức vụ '{cv_chuan}' không phù hợp với phòng ban '{pb_chuan}'."
                )

    return True, cv_chuan


def kiem_tra_luong(luong):
    """Mức lương (VNĐ/tháng): số nguyên từ 4.000.000 đến 200.000.000."""
    if luong is None or isinstance(luong, bool):
        return False, "Mức lương không được để trống."

    if isinstance(luong, int):
        so_luong = luong
    elif isinstance(luong, float):
        if math.isnan(luong) or math.isinf(luong) or not luong.is_integer():
            return False, "Mức lương phải là số nguyên (ví dụ: 15000000 hoặc 15.000.000)."
        so_luong = int(luong)
    elif isinstance(luong, str):
        luong_str = luong.replace(".", "").replace(",", "").replace(" ", "").strip()
        if luong_str == "":
            return False, "Mức lương không được để trống."
        if not luong_str.isdigit():
            return False, "Mức lương phải là số nguyên (ví dụ: 15000000 hoặc 15.000.000)."
        so_luong = int(luong_str)
    else:
        return False, "Mức lương phải là số nguyên (ví dụ: 15000000 hoặc 15.000.000)."

    if so_luong < LUONG_TOI_THIEU or so_luong > LUONG_TOI_DA:
        return False, "Mức lương phải từ 4.000.000 đến 200.000.000 VNĐ."
    return True, so_luong


# ----------------------------------------------------------------------------
# KIỂM TRA TOÀN BỘ HỒ SƠ (dùng cho lần kiểm tra cuối trước khi lưu)
# ----------------------------------------------------------------------------

def kiem_tra_ho_so(nv, ds_nv, bo_qua_ma=None):
    """
    Kiểm tra cả 9 trường của một hồ sơ và gom toàn bộ lỗi (nếu có).
    Input : nv - dict có 9 khóa MaNV, HoTen, ..., MucLuong; ds_nv - danh sách nhân viên hiện có;
            bo_qua_ma - mã nhân viên đang cập nhật (nếu có) để bỏ qua kiểm tra trùng mã/email/sdt của chính hồ sơ đó
    Output: (True, hồ sơ đã chuẩn hóa) hoặc (False, chuỗi liệt kê toàn bộ lỗi)
    """
    sach = {}
    ds_loi = []

    hop_le_pb, kq_pb = kiem_tra_phong_ban(nv.get("PhongBan"))
    if hop_le_pb:
        sach["PhongBan"] = kq_pb
    else:
        ds_loi.append(f"**Phòng ban:** {kq_pb}")

    hop_le_cv, kq_cv = kiem_tra_chuc_vu(
        nv.get("ChucVu"),
        phong_ban=kq_pb if hop_le_pb else None,
    )
    if hop_le_cv:
        sach["ChucVu"] = kq_cv
    else:
        ds_loi.append(f"**Chức vụ:** {kq_cv}")

    cac_buoc = [
        ("MaNV", "Mã nhân viên", lambda gia_tri: kiem_tra_ma_nv(gia_tri, ds_nv, bo_qua_ma=bo_qua_ma)),
        ("HoTen", "Họ và tên", kiem_tra_ho_ten),
        ("NgaySinh", "Ngày sinh", kiem_tra_ngay_sinh),
        ("GioiTinh", "Giới tính", kiem_tra_gioi_tinh),
        ("Email", "Email", lambda gia_tri: kiem_tra_email(gia_tri, ds_nv, bo_qua_ma=bo_qua_ma)),
        ("SoDienThoai", "Số điện thoại", lambda gia_tri: kiem_tra_sdt(gia_tri, ds_nv=ds_nv, bo_qua_ma=bo_qua_ma)),
        ("MucLuong", "Mức lương", kiem_tra_luong),
    ]

    for khoa, nhan, ham_kiem_tra in cac_buoc:
        hop_le, kq = ham_kiem_tra(nv.get(khoa))
        if hop_le:
            sach[khoa] = kq
        else:
            ds_loi.append(f"**{nhan}:** {kq}")

    if ds_loi:
        thong_bao = "Vui lòng kiểm tra lại các thông tin sau:\n" + "\n".join(
            f"- {loi}" for loi in ds_loi
        )
        return False, thong_bao

    return True, sach