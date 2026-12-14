import streamlit as st

import database
import validators


def hien_thi():
    st.title("Tìm kiếm nhân viên")
    st.caption("Tra cứu nhanh theo Mã NV, Họ tên, Email, SĐT, hoặc lọc theo Phòng ban, Chức vụ.")
    st.divider()

    # Thanh công cụ tìm kiếm và lọc (3 cột: Từ khóa - Phòng ban - Chức vụ)
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        tu_khoa = st.text_input(
            "Tìm kiếm nhân viên:",
            placeholder="Nhập Mã NV, Họ tên, Email hoặc SĐT..."
        )
    with col2:
        ds_phong_ban = ["Tất cả"] + validators.ds_phong_ban
        phong_ban_chon = st.selectbox("Phòng ban:", options=ds_phong_ban)
    with col3:
        ds_chuc_vu = ["Tất cả"] + validators.ds_chuc_vu
        chuc_vu_chon = st.selectbox("Chức vụ:", options=ds_chuc_vu)

    # Gọi trực tiếp hàm tìm kiếm từ database.py
    ket_qua = database.tim_kiem_nhan_vien(
        tu_khoa=tu_khoa,
        phong_ban=phong_ban_chon,
        chuc_vu=chuc_vu_chon
    )
    tong_so_nv = len(database.lay_tat_ca_nhan_vien())

    # Hiển thị kết quả hoặc thông báo yêu cầu nhập lại
    if tong_so_nv == 0:
        st.info("Hiện chưa có nhân viên nào trong hệ thống. Vui lòng thêm nhân viên mới trước khi tra cứu.")
    elif len(ket_qua) == 0:
        st.warning("Không tìm thấy nhân viên nào phù hợp. Vui lòng nhập lại từ khóa hoặc chọn lại điều kiện lọc!")
    else:
        st.write(f"Hiển thị **{len(ket_qua)}** / {tong_so_nv} nhân viên:")

        bang_hien_thi = []
        for nv in ket_qua:
            bang_hien_thi.append({
                "Mã NV": nv["MaNV"],
                "Họ và tên": nv["HoTen"],
                "Ngày sinh": nv["NgaySinh"],
                "Giới tính": nv["GioiTinh"],
                "Email": nv["Email"],
                "Số điện thoại": nv["SoDienThoai"],
                "Phòng ban": nv["PhongBan"],
                "Chức vụ": nv["ChucVu"],
                "Mức lương (VNĐ)": nv["MucLuong"]
            })

        st.dataframe(
            bang_hien_thi,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Mức lương (VNĐ)": st.column_config.NumberColumn(
                    "Mức lương (VNĐ)",
                    format="localized",
                )
            },
        )