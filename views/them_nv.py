# -*- coding: utf-8 -*-
"""
views/them_nv.py - Giao diện Streamlit cho chức năng THÊM NHÂN VIÊN.
"""
from datetime import date

import streamlit as st

import database
import validators


def _lay_ds_nhan_vien():
    """Lấy toàn bộ danh sách nhân viên hiện có từ SQLite."""
    return database.lay_tat_ca_nhan_vien()


def _goi_y_ma():
    """Lấy mã nhân viên gợi ý kế tiếp từ SQLite."""
    return database.goi_y_ma_nv()


def hien_thi():
    """Hiển thị toàn bộ giao diện thêm nhân viên mới trên Streamlit."""
    st.title("Thêm nhân viên mới")
    st.caption("Hãy nhập đầy đủ thông tin hồ sơ nhân sự của Công ty phần mềm CyberSoft.")
    st.divider()

    if "thong_bao_them" in st.session_state:
        st.success(st.session_state.pop("thong_bao_them"))

    ma_goi_y = _goi_y_ma()

    # Tính ngày mặc định hợp lệ trong khoảng tuổi chuẩn (mặc định năm 1998 nếu nằm trong khoảng)
    hom_nay = date.today()
    nam_mac_dinh = min(
        max(1998, hom_nay.year - validators.TUOI_TOI_DA),
        hom_nay.year - validators.TUOI_TOI_THIEU,
    )
    ngay_mac_dinh = date(nam_mac_dinh, min(hom_nay.month, 12), min(hom_nay.day, 28))

    luong_mac_dinh = min(
        max(15000000, validators.LUONG_TOI_THIEU),
        validators.LUONG_TOI_DA,
    )

    lan_them = st.session_state.get("them_lan", 0)

    with st.container(border=True):
        col1, col2 = st.columns(2)

        with col1:
            ma_nv = st.text_input(
                "Mã nhân viên",
                value=ma_goi_y,
                help="Dạng NV001–NV999",
                key=f"ma_nv_{lan_them}",
            )
            ho_ten = st.text_input(
                "Họ và tên",
                placeholder="Ví dụ: Nguyễn Văn An",
                key=f"ho_ten_{lan_them}",
            )
            ngay_sinh = st.date_input(
                "Ngày sinh",
                value=ngay_mac_dinh,
                min_value=date(hom_nay.year - validators.TUOI_TOI_DA - 1, 1, 1),
                max_value=hom_nay,
                format="DD/MM/YYYY",
                key=f"ngay_sinh_{lan_them}",
            )
            gioi_tinh = st.selectbox(
                "Giới tính",
                options=validators.ds_gioi_tinh,
                key=f"gioi_tinh_{lan_them}",
            )
            email = st.text_input(
                "Email",
                placeholder="an.nguyen@cybersoft.vn",
                key=f"email_{lan_them}",
            )

        with col2:
            sdt = st.text_input(
                "Số điện thoại",
                placeholder="0901234567",
                key=f"sdt_{lan_them}",
            )
            phong_ban = st.selectbox(
                "Phòng ban",
                options=validators.ds_phong_ban,
                key=f"phong_ban_{lan_them}",
            )
            ds_chuc_vu_hop_le = validators.lay_ds_chuc_vu_hop_le(phong_ban)
            chuc_vu = st.selectbox(
                "Chức vụ",
                options=ds_chuc_vu_hop_le,
                key=f"chuc_vu_{lan_them}_{phong_ban}",
            )
            muc_luong = st.number_input(
                "Mức lương (VNĐ/tháng)",
                min_value=0,
                max_value=validators.LUONG_TOI_DA * 10,
                value=luong_mac_dinh,
                step=500000,
                key=f"muc_luong_{lan_them}",
            )

        da_bam_luu = st.button("Lưu nhân viên", type="primary", key=f"btn_luu_{lan_them}")

    if da_bam_luu:
        ds_moi_nhat = _lay_ds_nhan_vien()
        ho_so_nhap = {
            "MaNV": ma_nv,
            "HoTen": ho_ten,
            "NgaySinh": ngay_sinh,
            "GioiTinh": gioi_tinh,
            "Email": email,
            "SoDienThoai": sdt,
            "PhongBan": phong_ban,
            "ChucVu": chuc_vu,
            "MucLuong": muc_luong,
        }

        hop_le, ket_qua = validators.kiem_tra_ho_so(ho_so_nhap, ds_moi_nhat)
        if not hop_le:
            st.error(ket_qua)
            return

        try:
            kq_luu = database.them_nhan_vien(ket_qua)
        except Exception as loi:
            st.error(f"Không thể lưu nhân viên: {loi}")
            return

        if isinstance(kq_luu, tuple) and not kq_luu[0]:
            st.error(kq_luu[1])
            return
        if kq_luu is False:
            st.error("Không thể thêm nhân viên vào cơ sở dữ liệu.")
            return

        st.session_state["thong_bao_them"] = (
            f"Đã thêm nhân viên {ket_qua['MaNV']} - {ket_qua['HoTen']} thành công!"
        )
        st.session_state["them_lan"] = lan_them + 1
        st.rerun()