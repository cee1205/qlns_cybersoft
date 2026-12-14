"""
views/cap_nhat_nv.py - Thành viên 3: Chức năng CẬP NHẬT THÔNG TIN NHÂN VIÊN.

Công nghệ: Streamlit (giao diện) + SQLite (qua database.py của nhóm trưởng).

Luồng xử lý:
    1. Nhập Mã NV -> tìm trong CSDL (không thấy thì báo lỗi).
    2. Hiển thị hồ sơ hiện tại để đối chiếu.
    3. Chọn các trường cần sửa (multiselect; Mã NV là khóa chính nên không cho sửa).
    4. Nhập giá trị mới cho đúng những trường đã chọn (ô nhập điền sẵn giá trị cũ).
    5. Kiểm tra lại toàn bộ ràng buộc bằng validators.kiem_tra_ho_so().
    6. Hiển thị các trường thay đổi (cũ -> mới), người dùng bấm Xác nhận hoặc Hủy.
    7. Xác nhận thì gọi database.cap_nhat_nhan_vien() để ghi vào CSDL.

Theo quy ước nhóm: không viết SQL trong views/, chỉ gọi hàm có sẵn của database.py
và validators.py.
"""
from datetime import date, datetime

import pandas as pd
import streamlit as st

from database import lay_tat_ca_nhan_vien, tim_nhan_vien_theo_ma, cap_nhat_nhan_vien
from validators import LUONG_TOI_DA, TUOI_TOI_DA, ds_gioi_tinh, ds_phong_ban, ds_chuc_vu, kiem_tra_ho_so

# Các trường được phép sửa (MaNV là khóa chính nên không có trong danh sách)
NHAN_TRUONG = {
    "HoTen": "Họ và tên",
    "NgaySinh": "Ngày sinh",
    "GioiTinh": "Giới tính",
    "Email": "Email",
    "SoDienThoai": "Số điện thoại",
    "PhongBan": "Phòng ban",
    "ChucVu": "Chức vụ",
    "MucLuong": "Mức lương (VNĐ)",
}

# Trường nào nhập bằng ô chọn (selectbox) thì lấy từ danh sách chuẩn của validators
DS_CHUAN = {
    "GioiTinh": ds_gioi_tinh,
    "PhongBan": ds_phong_ban,
    "ChucVu": ds_chuc_vu,
}

PLACEHOLDER_NHAP = {
    "HoTen": "Ví dụ: Nguyễn Văn An",
    "Email": "an.nguyen@cybersoft.vn",
    "SoDienThoai": "0901234567",
}

# ----------------------------------------------------------------------------
# CÁC HÀM XỬ LÝ (không phụ thuộc giao diện)
# ----------------------------------------------------------------------------
def kiem_tra_nv_moi(nv_moi: dict):
    """
    Kiểm tra lại cả 9 trường của hồ sơ sau khi sửa.
    Input : nv_moi - dict 9 khóa (MaNV, HoTen, ..., MucLuong) lấy từ form.
    Output: (True, hồ sơ đã chuẩn hóa) hoặc (False, thông báo lỗi nêu rõ trường sai).
    Lưu ý : truyền bo_qua_ma để validators bỏ qua kiểm tra trùng mã/email với chính nhân viên đang sửa.
    """
    return kiem_tra_ho_so(nv_moi, lay_tat_ca_nhan_vien(), bo_qua_ma=nv_moi["MaNV"])

def tim_thay_doi(nv_cu: dict, nv_moi: dict) -> dict:
    """Trả về {tên_trường: (giá_trị_cũ, giá_trị_mới)} cho các trường bị thay đổi."""
    return {t: (nv_cu[t], nv_moi[t]) for t in NHAN_TRUONG if nv_cu[t] != nv_moi[t]}


# ----------------------------------------------------------------------------
# CÁC HÀM HỖ TRỢ GIAO DIỆN
# ----------------------------------------------------------------------------
def _dinh_dang(truong: str, gia_tri) -> str:
    """Định dạng giá trị để hiển thị (lương có dấu phẩy ngăn cách hàng nghìn)."""
    if truong == "MucLuong":
        return f"{int(gia_tri):,}"
    return str(gia_tri)


def _bang_ho_so(nv: dict) -> None:
    """Hiển thị hồ sơ 1 nhân viên bằng st.dataframe (theo quy ước UI của nhóm)."""
    dong = {"Mã NV": nv["MaNV"]}
    for truong, nhan in NHAN_TRUONG.items():
        dong[nhan] = _dinh_dang(truong, nv[truong])
    st.dataframe(pd.DataFrame([dong]), use_container_width=True, hide_index=True)


def _vi_tri(danh_sach: list, gia_tri: str) -> int:
    """Vị trí của gia_tri trong danh sách chuẩn (để selectbox chọn sẵn giá trị cũ)."""
    return danh_sach.index(gia_tri) if gia_tri in danh_sach else 0


def _huy_cho_xac_nhan() -> None:
    """Đổi danh sách trường đã chọn thì bỏ kết quả kiểm tra cũ đang chờ xác nhận."""
    st.session_state.pop("cn_cho", None)


def _o_nhap(truong: str, nv_cu: dict, khung, khoa: str):
    """Vẽ 1 ô nhập cho 1 trường (đồng bộ kiểu nhập với them_nv.py), điền sẵn giá trị cũ."""
    nhan = NHAN_TRUONG[truong]
    cu = nv_cu[truong]
    if truong in DS_CHUAN:
        ds = DS_CHUAN[truong]
        return khung.selectbox(nhan, ds, index=_vi_tri(ds, cu), key=khoa)
    if truong == "NgaySinh":
        hom_nay = date.today()
        ngay_cu = datetime.strptime(str(cu), "%d/%m/%Y").date()
        return khung.date_input(
            nhan,
            value=ngay_cu,
            min_value=min(date(hom_nay.year - TUOI_TOI_DA - 1, 1, 1), ngay_cu),
            max_value=max(hom_nay, ngay_cu),
            format="DD/MM/YYYY",
            key=khoa,
        )
    if truong == "MucLuong":
        luong_cu = int(cu)
        return khung.number_input(
            nhan,
            min_value=0,
            max_value=max(LUONG_TOI_DA * 10, luong_cu),
            value=luong_cu,
            step=500000,
            key=khoa,
        )
    return khung.text_input(
        nhan,
        value=str(cu),
        placeholder=PLACEHOLDER_NHAP.get(truong, ""),
        key=khoa,
    )


def _lam_moi() -> None:
    """Xóa trạng thái đang sửa; tăng bộ đếm để form lần sau không giữ chữ cũ."""
    st.session_state["cn_lan"] = st.session_state.get("cn_lan", 0) + 1
    st.session_state.pop("cn_ma", None)
    st.session_state.pop("cn_cho", None)


# ----------------------------------------------------------------------------
# HÀM CHÍNH (main.py gọi: cap_nhat_nv.hien_thi())
# ----------------------------------------------------------------------------
def hien_thi():
    st.title("Cập nhật thông tin nhân viên")
    st.caption("Chỉnh sửa hồ sơ nhân sự hiện có theo Mã nhân viên.")
    st.divider()

    # Thông báo kết quả của lượt cập nhật trước (sau khi lưu/hủy thì trang được vẽ lại)
    thong_bao = st.session_state.pop("cn_thong_bao", None)
    if thong_bao:
        kieu, noi_dung = thong_bao
        getattr(st, kieu)(noi_dung)

    # ---------- Bước 1: tìm nhân viên theo mã ----------
    with st.form("cn_form_tim"):
        ma_nhap = st.text_input("Nhập Mã nhân viên cần cập nhật", placeholder="Ví dụ: NV002")
        bam_tim = st.form_submit_button("🔍 Tìm nhân viên")

    if bam_tim:
        _lam_moi()
        if ma_nhap.strip() == "":
            st.error("Vui lòng nhập Mã nhân viên.")
        else:
            nv = tim_nhan_vien_theo_ma(ma_nhap)
            if nv is None:
                st.error(f"Không tìm thấy nhân viên có mã '{ma_nhap.strip().upper()}'.")
            else:
                st.session_state["cn_ma"] = nv["MaNV"]

    ma_nv = st.session_state.get("cn_ma")
    if ma_nv is None:
        return
    nv_cu = tim_nhan_vien_theo_ma(ma_nv)
    if nv_cu is None:  # hồ sơ vừa bị xóa ở nơi khác
        _lam_moi()
        st.error(f"Nhân viên {ma_nv} không còn tồn tại.")
        return

    # ---------- Bước 2: hiển thị hồ sơ hiện tại ----------
    st.divider()
    st.subheader(f"Hồ sơ hiện tại: {nv_cu['MaNV']} - {nv_cu['HoTen']}")
    _bang_ho_so(nv_cu)

    # ---------- Bước 3: chọn các trường cần sửa ----------
    # Đặt multiselect NGOÀI st.form, vì widget trong form không làm trang vẽ lại ngay,
    # nên ô nhập bên dưới sẽ không hiện/ẩn theo lựa chọn được.
    st.subheader("Chỉnh sửa thông tin")
    lan = st.session_state.get("cn_lan", 0)
    k = lambda ten: f"cn_{ten}_{ma_nv}_{lan}"  # khóa widget riêng cho từng lượt sửa
    truong_chon = st.multiselect(
        "Chọn trường cần sửa", list(NHAN_TRUONG),
        format_func=lambda t: NHAN_TRUONG[t],
        key=k("chon"), on_change=_huy_cho_xac_nhan)
    if not truong_chon:
        st.session_state.pop("cn_cho", None)
        st.info("Hãy chọn ít nhất một trường cần sửa.")
        return

    # ---------- Bước 4: nhập giá trị mới (chỉ các trường đã chọn) ----------
    with st.form("cn_form_sua"):
        st.text_input("Mã nhân viên (không được sửa)", value=nv_cu["MaNV"], disabled=True)
        cot = st.columns(2)
        gia_tri_moi = {}
        # duyệt theo thứ tự chuẩn của NHAN_TRUONG, không theo thứ tự bấm chọn
        for i, truong in enumerate([t for t in NHAN_TRUONG if t in truong_chon]):
            gia_tri_moi[truong] = _o_nhap(truong, nv_cu, cot[i % 2], k(truong))
        bam_luu = st.form_submit_button("💾 Lưu thay đổi", type="primary")

    # ---------- Bước 5: kiểm tra ràng buộc ----------
    if bam_luu:
        # trường không chọn giữ nguyên giá trị cũ; trường đã chọn lấy giá trị vừa nhập
        nv_moi = {t: nv_cu[t] for t in ["MaNV", *NHAN_TRUONG]}
        nv_moi.update(gia_tri_moi)
        hop_le, ket_qua = kiem_tra_nv_moi(nv_moi)
        if not hop_le:
            st.session_state.pop("cn_cho", None)
            st.error(ket_qua)
        elif not tim_thay_doi(nv_cu, ket_qua):
            st.session_state.pop("cn_cho", None)
            st.info("Không có thay đổi nào so với hồ sơ hiện tại.")
        else:
            st.session_state["cn_cho"] = ket_qua  # chờ người dùng xác nhận

    # ---------- Bước 6: xác nhận trước khi lưu ----------
    cho = st.session_state.get("cn_cho")
    if cho:
        st.warning("Bạn có chắc chắn muốn lưu các thay đổi sau?")
        thay_doi = tim_thay_doi(nv_cu, cho)
        st.dataframe(
            pd.DataFrame([{"Trường": NHAN_TRUONG[t],
                           "Giá trị cũ": _dinh_dang(t, cu),
                           "Giá trị mới": _dinh_dang(t, moi)}
                          for t, (cu, moi) in thay_doi.items()]),
            use_container_width=True, hide_index=True)
        c1, c2, _ = st.columns([1, 1, 3])

        # ---------- Bước 7: ghi vào CSDL ----------
        if c1.button("✅ Xác nhận lưu", type="primary"):
            thanh_cong, thong_diep = cap_nhat_nhan_vien(nv_cu["MaNV"], cho)
            if thanh_cong:
                _lam_moi()
                st.session_state["cn_thong_bao"] = ("success", thong_diep)
                st.rerun()
            else:
                st.error(thong_diep)
        if c2.button("❌ Hủy"):
            _lam_moi()
            st.session_state["cn_thong_bao"] = ("info", "Đã hủy, dữ liệu chưa được thay đổi.")
            st.rerun()
