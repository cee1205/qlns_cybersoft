# -*- coding: utf-8 -*-
"""
views/xoa_va_thong_ke.py - Chức năng Xóa nhân viên & Thống kê / Xuất báo cáo CSV.

- hien_thi_xoa()      : gồm 2 tab: Xóa một/nhiều nhân viên (1 transaction trên cybersoft.db)
                        và xem/tải lịch sử nhân viên đã xóa từ bảng nhan_vien_da_xoa.
- hien_thi_thong_ke() : thống kê tổng quan, bảng 7 phòng ban, biểu đồ cột và xuất CSV.

Quy ước nhóm: file này KHÔNG viết SQL, chỉ gọi hàm trong database.py / validators.py.
"""

import csv
import inspect
import io
from datetime import date

import pandas as pd
import streamlit as st

import database
import validators

DS_GIOI_TINH = validators.ds_gioi_tinh
DS_PHONG_BAN = validators.ds_phong_ban

NHAN_COT = {
    "MaNV": "Mã NV",
    "HoTen": "Họ và tên",
    "NgaySinh": "Ngày sinh",
    "GioiTinh": "Giới tính",
    "Email": "Email",
    "SoDienThoai": "Số điện thoại",
    "PhongBan": "Phòng ban",
    "ChucVu": "Chức vụ",
    "MucLuong": "Mức lương (VNĐ)",
    "NgayXoa": "Thời điểm xóa",
}


def lay_danh_sach_nv():
    """Lấy toàn bộ danh sách nhân viên từ SQLite qua module database."""
    return database.lay_tat_ca_nhan_vien()


def xoa_nv_trong_db(ma_nv):
    """Xóa bản ghi nhân viên theo mã NV qua module database."""
    thanh_cong, _ = database.xoa_nhan_vien(ma_nv)
    return thanh_cong


def _rong() -> dict:
    """Tham số làm bảng giãn hết chiều ngang, tương thích cả Streamlit cũ và mới."""
    try:
        if "use_container_width" in inspect.signature(st.dataframe).parameters:
            return {"use_container_width": True}
        return {"width": "stretch"}
    except (TypeError, ValueError):
        return {}


def _cau_hinh_cot(cot_chon: bool = False) -> dict:
    """Cấu hình tiêu đề cột tiếng Việt và định dạng số cho bảng xóa / lịch sử."""
    cau_hinh = {k: st.column_config.TextColumn(v) for k, v in NHAN_COT.items()}
    cau_hinh["MucLuong"] = st.column_config.NumberColumn(
        NHAN_COT["MucLuong"], format="localized"
    )
    if cot_chon:
        cau_hinh["Chọn"] = st.column_config.CheckboxColumn("Chọn", default=False)
    return cau_hinh


def _sang_csv(df: pd.DataFrame) -> bytes:
    """Chuyển DataFrame thành CSV UTF-8 có BOM để Excel mở không lỗi font tiếng Việt."""
    return df.to_csv(index=False).encode("utf-8-sig")


def tinh_thong_ke_tong_quan(ds):
    """Tính toán các chỉ số nhân sự và quỹ lương toàn công ty."""
    tong_nv = len(ds)
    gioi_tinh = {gt: 0 for gt in DS_GIOI_TINH}
    tong_luong = 0.0

    for nv in ds:
        gt = nv.get("GioiTinh", "Khác")
        if gt in gioi_tinh:
            gioi_tinh[gt] += 1
        else:
            gioi_tinh["Khác"] = gioi_tinh.get("Khác", 0) + 1
        tong_luong += float(nv["MucLuong"])

    luong_tb = tong_luong / tong_nv if tong_nv > 0 else 0.0
    nv_max = max(ds, key=lambda x: float(x["MucLuong"]))
    nv_min = min(ds, key=lambda x: float(x["MucLuong"]))

    return {
        "tong_nv": tong_nv,
        "gioi_tinh": gioi_tinh,
        "tong_luong": tong_luong,
        "luong_tb": luong_tb,
        "nv_max": nv_max,
        "nv_min": nv_min,
    }


def tinh_thong_ke_phong_ban(ds):
    """Thống kê số lượng, tỷ trọng, tổng lương và lương trung bình theo 7 phòng ban."""
    tong_nv = len(ds)
    ket_qua = {
        pb: {"so_luong": 0, "ty_trong": 0.0, "tong_luong": 0.0, "luong_tb": 0.0}
        for pb in DS_PHONG_BAN
    }

    for nv in ds:
        pb = nv["PhongBan"]
        luong = float(nv["MucLuong"])
        if pb not in ket_qua:
            ket_qua[pb] = {"so_luong": 0, "ty_trong": 0.0, "tong_luong": 0.0, "luong_tb": 0.0}
        ket_qua[pb]["so_luong"] += 1
        ket_qua[pb]["tong_luong"] += luong

    for pb, info in ket_qua.items():
        sl = info["so_luong"]
        info["ty_trong"] = (sl / tong_nv * 100) if tong_nv > 0 else 0.0
        info["luong_tb"] = (info["tong_luong"] / sl) if sl > 0 else 0.0

    return ket_qua


def tao_du_lieu_csv(ds, tk_chung, tk_pb):
    """Tạo nội dung file báo cáo CSV chuẩn UTF-8-SIG (mở trên Excel không lỗi font tiếng Việt)."""
    output = io.StringIO()
    writer = csv.writer(output)

    # Phần 1: Danh sách chi tiết nhân sự
    writer.writerow(["BÁO CÁO DANH SÁCH NHÂN SỰ CÔNG TY CYBERSOFT"])
    writer.writerow([
        "Mã NV", "Họ và tên", "Ngày sinh", "Giới tính",
        "Email", "Số điện thoại", "Phòng ban", "Chức vụ", "Mức lương (VNĐ)"
    ])
    for nv in ds:
        writer.writerow([
            nv["MaNV"], nv["HoTen"], nv["NgaySinh"], nv["GioiTinh"],
            nv["Email"], nv["SoDienThoai"], nv["PhongBan"], nv["ChucVu"],
            f"{float(nv['MucLuong']):.0f}",
        ])

    writer.writerow([])

    # Phần 2: Bảng thống kê theo phòng ban
    writer.writerow(["THỐNG KÊ NHÂN SỰ VÀ QUỸ LƯƠNG THEO PHÒNG BAN"])
    writer.writerow([
        "Phòng ban", "Số lượng NV", "Tỷ trọng (%)",
        "Tổng quỹ lương (VNĐ)", "Lương trung bình (VNĐ)"
    ])
    for pb, info in tk_pb.items():
        writer.writerow([
            pb, info["so_luong"], f"{info['ty_trong']:.1f}%",
            f"{info['tong_luong']:.0f}", f"{info['luong_tb']:.0f}",
        ])

    writer.writerow([])
    writer.writerow(["Tổng số nhân viên toàn công ty", tk_chung["tong_nv"]])
    writer.writerow(["Tổng quỹ lương tháng (VNĐ)", f"{tk_chung['tong_luong']:.0f}"])
    writer.writerow(["Mức lương trung bình (VNĐ)", f"{tk_chung['luong_tb']:.0f}"])

    return output.getvalue().encode("utf-8-sig")


# ============================================================================
# HÀM 1: GIAO DIỆN XÓA NHÂN VIÊN & LỊCH SỬ ĐÃ XÓA
# ============================================================================
def hien_thi_xoa():
    """Trang Xóa nhân viên gồm 2 tab: Xóa nhân viên và Lịch sử đã xóa."""
    st.title("Xóa nhân viên")
    st.caption(
        "Chọn một hoặc nhiều nhân viên để xóa khỏi danh sách hiện hành; "
        "hồ sơ bị xóa sẽ được lưu lại trong lịch sử để đối chiếu khi cần."
    )
    st.divider()

    tab_xoa, tab_lich_su = st.tabs(["🗑️ Xóa nhân viên", "🗄️ Lịch sử nhân viên đã xóa"])
    with tab_xoa:
        _tab_xoa()
    with tab_lich_su:
        _tab_lich_su_xoa()


def _tab_xoa():
    phien = st.session_state.setdefault("xoa_phien", 0)

    # Thông báo kết quả của lần xóa trước (hiện sau khi trang được tải lại)
    thong_bao = st.session_state.pop("xoa_thong_bao", None)
    if thong_bao:
        if thong_bao[0]:
            st.success(thong_bao[1])
        else:
            st.error(thong_bao[1])

    ds_tat_ca = database.lay_tat_ca_nhan_vien()
    if not ds_tat_ca:
        st.info("Hiện chưa có nhân viên nào trong hệ thống.")
        return

    # --- Chỉ tìm theo Mã nhân viên ---
    ma_tim = st.text_input(
        "Nhập Mã nhân viên cần xóa",
        placeholder="Ví dụ: NV002 hoặc nhiều mã cách nhau bằng dấu phẩy (NV002, NV005) - để trống để xem toàn bộ",
        key="xoa_ma_nv",
    )
    ma_nhap = ma_tim.strip().upper()
    if ma_nhap:
        ds_ma_tim = [m.strip() for m in ma_nhap.split(",") if m.strip()]
        ds = [
            nv
            for nv in ds_tat_ca
            if any(ma in nv["MaNV"].upper() for ma in ds_ma_tim)
        ]
    else:
        ds = ds_tat_ca

    st.divider()

    if not ds:
        st.warning(f"Không tìm thấy nhân viên có mã '{ma_nhap}'.")
        return

    chon_tat_ca = st.checkbox(
        f"Chọn tất cả {len(ds)} nhân viên đang hiển thị",
        key=f"xoa_chon_tat_ca_{phien}",
    )

    df = pd.DataFrame(ds)
    df.insert(0, "Chọn", chon_tat_ca)

    # Đổi key khi mã lọc / trạng thái "chọn tất cả" thay đổi để dựng lại bảng sạch
    khoa_bang = f"xoa_bang_{phien}_{chon_tat_ca}_{ma_nhap}"
    ket_qua = st.data_editor(
        df,
        column_config=_cau_hinh_cot(cot_chon=True),
        disabled=[c for c in df.columns if c != "Chọn"],
        hide_index=True,
        key=khoa_bang,
        **_rong(),
    )

    ds_ma_chon = ket_qua.loc[ket_qua["Chọn"], "MaNV"].tolist()
    st.caption(f"Đã chọn **{len(ds_ma_chon)}** / {len(ds)} nhân viên.")

    # Nếu người dùng đổi lựa chọn hoặc bộ lọc thì hủy khung xác nhận cũ
    if st.session_state.get("xoa_cho_xac_nhan") and (
        st.session_state["xoa_cho_xac_nhan"] != ds_ma_chon
    ):
        st.session_state.pop("xoa_cho_xac_nhan", None)

    if st.button(
        f"🗑️ Xóa {len(ds_ma_chon)} nhân viên đã chọn",
        type="primary",
        disabled=not ds_ma_chon,
        key="xoa_nut_xoa",
    ):
        st.session_state["xoa_cho_xac_nhan"] = ds_ma_chon

    # --- Bước xác nhận trước khi xóa ---
    cho_xac_nhan = st.session_state.get("xoa_cho_xac_nhan")
    if cho_xac_nhan:
        st.divider()
        ho_so = [database.tim_nhan_vien_theo_ma(ma) for ma in cho_xac_nhan]
        ho_so = [h for h in ho_so if h]
        if not ho_so:
            st.session_state.pop("xoa_cho_xac_nhan", None)
            st.rerun()

        st.warning(
            f"⚠️ Bạn sắp xóa **{len(ho_so)}** nhân viên dưới đây khỏi danh sách hiện hành "
            "(hồ sơ sẽ được lưu sang tab **Lịch sử nhân viên đã xóa**). "
            "Bạn có chắc chắn muốn tiếp tục?"
        )
        st.dataframe(
            pd.DataFrame(ho_so)[["MaNV", "HoTen", "PhongBan", "ChucVu", "MucLuong"]],
            column_config=_cau_hinh_cot(),
            hide_index=True,
            **_rong(),
        )

        nut1, nut2, _ = st.columns([1, 1, 3])
        if nut1.button("✅ Xác nhận xóa", type="primary", key="xoa_nut_xac_nhan"):
            thanh_cong, thong_diep = database.xoa_nhieu_nhan_vien(cho_xac_nhan)
            st.session_state.pop("xoa_cho_xac_nhan", None)
            st.session_state["xoa_thong_bao"] = (thanh_cong, thong_diep)
            if thanh_cong:
                st.session_state["xoa_phien"] = phien + 1
            st.rerun()
        if nut2.button("❌ Hủy", key="xoa_nut_huy"):
            st.session_state.pop("xoa_cho_xac_nhan", None)
            st.rerun()


def _tab_lich_su_xoa():
    ds_da_xoa = database.lay_nhan_vien_da_xoa()
    if not ds_da_xoa:
        st.info("Chưa có nhân viên nào bị xóa trong lịch sử.")
        return

    df = pd.DataFrame(ds_da_xoa).drop(columns=["ID"], errors="ignore")
    thu_tu_cot = ["NgayXoa"] + [c for c in database.FIELDNAMES if c in df.columns]
    df = df[thu_tu_cot]

    st.caption(f"Tổng số hồ sơ đã lưu trong lịch sử: **{len(df)}** nhân viên.")
    st.dataframe(df, column_config=_cau_hinh_cot(), hide_index=True, **_rong())

    st.download_button(
        "⬇️ Tải lịch sử nhân viên đã xóa (CSV)",
        data=_sang_csv(df.rename(columns=NHAN_COT)),
        file_name=f"lich_su_nhan_vien_da_xoa_{date.today():%Y%m%d}.csv",
        mime="text/csv",
        key="tai_csv_da_xoa",
    )


# ============================================================================
# HÀM 2: GIAO DIỆN THỐNG KÊ & BÁO CÁO (giữ nguyên phần thống kê 7 phòng ban)
# ============================================================================
def _dinh_dang_tien_ngan(so_tien: float) -> str:
    """Rút gọn số tiền hiển thị trên thẻ metric để tránh bị cắt dấu '...'."""
    if so_tien >= 1_000_000_000:
        return f"{so_tien / 1_000_000_000:,.2f} tỷ"
    if so_tien >= 1_000_000:
        return f"{so_tien / 1_000_000:,.1f} triệu"
    return f"{so_tien:,.0f} đ"

def hien_thi_thong_ke():
    st.title("Thống kê nhân sự & Xuất báo cáo CSV")
    st.caption("Tổng hợp cơ cấu nhân sự, quỹ lương theo 7 phòng ban chuẩn và xuất file báo cáo Excel (.csv).")
    st.divider()

    ds = lay_danh_sach_nv()
    if not ds:
        st.warning("Chưa có dữ liệu nhân viên trong hệ thống để thống kê.")
        return

    tk_chung = tinh_thong_ke_tong_quan(ds)
    tk_pb = tinh_thong_ke_phong_ban(ds)
    gt = tk_chung["gioi_tinh"]
    nv_max = tk_chung["nv_max"]
    nv_min = tk_chung["nv_min"]

    # 1. Thẻ chỉ số tổng quan toàn công ty
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Tổng số nhân viên", f"{tk_chung['tong_nv']} người")
    c2.metric(
        "Tổng quỹ lương/tháng",
        _dinh_dang_tien_ngan(tk_chung["tong_luong"]),
        help=f"Chính xác: {tk_chung['tong_luong']:,.0f} VNĐ",
    )
    c3.metric(
        "Lương trung bình",
        _dinh_dang_tien_ngan(tk_chung["luong_tb"]),
        help=f"Chính xác: {tk_chung['luong_tb']:,.0f} VNĐ",
    )
    c4.metric(
        "Cơ cấu giới tính (Nam / Nữ / Khác)",
        f"{gt.get('Nam', 0)} / {gt.get('Nữ', 0)} / {gt.get('Khác', 0)}",
    )
    st.info(
        f"**Mức lương cao nhất:** {float(nv_max['MucLuong']):,.0f} VNĐ ({nv_max['MaNV']} - {nv_max['HoTen']})   |   "
        f"**Mức lương thấp nhất:** {float(nv_min['MucLuong']):,.0f} VNĐ ({nv_min['MaNV']} - {nv_min['HoTen']})"
    )

    # 2. Bảng thống kê chi tiết theo 7 phòng ban
    st.markdown("#### Bảng thống kê nhân sự & quỹ lương theo phòng ban")
    bang_pb = []
    du_lieu_bieu_do = []
    for pb, info in tk_pb.items():
        bang_pb.append({
            "Phòng ban": pb,
            "Số lượng NV": info["so_luong"],
            "Tỷ trọng (%)": round(info["ty_trong"], 1),
            "Tổng quỹ lương (VNĐ)": round(info["tong_luong"]),
            "Lương trung bình (VNĐ)": round(info["luong_tb"]),
        })
        du_lieu_bieu_do.append({
            "Phòng ban": pb,
            "Số lượng NV": info["so_luong"],
        })

    st.dataframe(
        bang_pb,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Tỷ trọng (%)": st.column_config.NumberColumn(
                "Tỷ trọng (%)",
                format="%.1f%%",
            ),
            "Tổng quỹ lương (VNĐ)": st.column_config.NumberColumn(
                "Tổng quỹ lương (VNĐ)",
                format="localized",
            ),
            "Lương trung bình (VNĐ)": st.column_config.NumberColumn(
                "Lương trung bình (VNĐ)",
                format="localized",
            ),
        },
    )

    # 3. Biểu đồ cột phân bổ nhân sự
    st.markdown("#### Biểu đồ phân bổ nhân sự theo phòng ban")
    st.bar_chart(du_lieu_bieu_do, x="Phòng ban", y="Số lượng NV", color="#00A181")

    # 4. Nút tải báo cáo CSV
    csv_bytes = tao_du_lieu_csv(ds, tk_chung, tk_pb)
    st.download_button(
        label="📥 Xuất báo cáo thống kê ra file CSV",
        data=csv_bytes,
        file_name="bao_cao_nhan_su.csv",
        mime="text/csv",
        type="primary",
    )