import base64
import os
import streamlit as st
from database import khoi_tao_db, lay_tat_ca_nhan_vien
from views import them_nv, cap_nhat_nv, tim_kiem_nv, xoa_va_thong_ke

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

st.set_page_config(
    page_title="CyberSoft HR - Quản lý Nhân sự",
    page_icon="💻",
    layout="wide",
    initial_sidebar_state="expanded",
)


def tai_logo_data_uri() -> str | None:
    """Tìm file logo CyberSoft và chuyển sang chuỗi data URI (Base64) để nhúng vào HTML."""
    cac_duong_dan = [
        os.path.join(BASE_DIR, "assets", "cybersoft_logo.png"),
        os.path.join(BASE_DIR, "cybersoft_logo.png"),
    ]
    for path in cac_duong_dan:
        if os.path.exists(path):
            mime = "image/png" if path.lower().endswith(".png") else "image/jpeg"
            with open(path, "rb") as f:
                encoded = base64.b64encode(f.read()).decode("utf-8")
            return f"data:{mime};base64,{encoded}"
    return None


def ap_dung_css():
    """Nhúng CSS tùy chỉnh đồng bộ 2 màu thương hiệu CyberSoft (#00A181 & #EE7623)."""
    st.markdown(
        """
        <style>
            /* Thu gọn khoảng trắng thừa trên cùng của Streamlit */
            /* Đồng bộ lề trên của nội dung chính và Sidebar về cùng 3.75rem */
            [data-testid="stMainBlockContainer"],
            .block-container {
                padding-top: 3.75rem !important;
                padding-bottom: 2rem;
            }

            /* Cố định chiều cao vùng nút đóng/mở trên cùng của Sidebar */
            [data-testid="stSidebarHeader"] {
                height: 3.75rem !important;
                min-height: 3.75rem !important;
                padding: 0 1rem !important;
                margin: 0 !important;
                box-sizing: border-box !important;
            }
            [data-testid="stSidebar"]:has([data-testid="stSidebarHeader"]) [data-testid="stSidebarUserContent"] {
                padding-top: 0 !important;
            }
            [data-testid="stSidebar"]:not(:has([data-testid="stSidebarHeader"])) [data-testid="stSidebarUserContent"] {
                padding-top: 3.75rem !important;
            }

            /* Loại bỏ khoảng trống ẩn (1rem) do khối st.markdown chứa CSS tạo ra phía trên banner */
            [data-testid="stElementContainer"]:has(style),
            .element-container:has(style) {
                display: none !important;
            }

            .cybersoft-banner,
            .sidebar-brand {
                margin-top: 0 !important;
            }

            /* Tiêu đề trang chính mang sắc xanh đậm đồng bộ */
            h1 {
                color: #007A62 !important;
            }

            /* Banner thương hiệu CyberSoft ở đầu trang chính */
            .cybersoft-banner {
                display: flex;
                align-items: center;
                gap: 1.25rem;
                flex-wrap: wrap;
                background: linear-gradient(120deg, #007A62 0%, #00A181 100%);
                border-bottom: 4px solid #EE7623;
                color: #FFFFFF;
                padding: 1.05rem 1.5rem;
                border-radius: 12px;
                margin-bottom: 1.5rem;
                box-shadow: 0 6px 16px rgba(0, 161, 129, 0.18);
            }
            .cybersoft-banner-text h2 {
                margin: 0;
                font-size: 1.4rem;
                font-weight: 700;
                color: #FFFFFF;
                letter-spacing: 0.2px;
            }
            .cybersoft-banner-text p {
                margin: 0.25rem 0 0 0;
                font-size: 0.92rem;
                color: #E6F7F4;
            }

            /* Thẻ logo thương hiệu ở thanh Sidebar */
            .sidebar-brand {
                background-color: #FFFFFF;
                border: 1px solid #CBE7E1;
                border-top: 4px solid #00A181;
                border-bottom: 3px solid #EE7623;
                border-radius: 12px;
                padding: 0.9rem 0.8rem 0.75rem 0.8rem;
                text-align: center;
                margin-bottom: 1rem;
                box-shadow: 0 2px 8px rgba(0, 161, 129, 0.08);
            }
            .sidebar-brand img {
                width: 100%;
                max-width: 195px;
                height: auto;
                object-fit: contain;
                mix-blend-mode: multiply;
                margin-bottom: 0.35rem;
            }
            .sidebar-brand h3 {
                margin: 0;
                color: #00A181;
                font-size: 1.2rem;
                font-weight: 800;
            }
            .sidebar-brand span {
                display: block;
                font-size: 0.8rem;
                font-weight: 600;
                color: #007A62;
            }

            /* Thẻ chỉ số (st.metric) với đường nhấn xanh CyberSoft */
            [data-testid="stMetric"] {
                background-color: #FFFFFF;
                border: 1px solid #D8ECE8;
                border-left: 4px solid #00A181;
                padding: 0.75rem 1rem;
                border-radius: 10px;
                box-shadow: 0 1px 4px rgba(15, 23, 42, 0.05);
            }
            [data-testid="stMetricValue"] {
                color: #007A62;
                font-weight: 700;
            }

            /* Khung form */
            [data-testid="stForm"] {
                background-color: #FFFFFF;
                border: 1px solid #D8ECE8;
                border-radius: 12px;
                padding: 1.25rem;
            }

            /* Nút bấm đồng bộ màu cam #EE7623 & viền xanh #00A181 */
            .stButton > button,
            .stFormSubmitButton > button,
            .stDownloadButton > button {
                border-radius: 8px;
                font-weight: 600;
                transition: all 0.2s ease;
            }
            button[kind="primary"]:hover,
            [data-testid="stBaseButton-primary"]:hover {
                background-color: #D66214 !important;
                border-color: #D66214 !important;
            }
            button[kind="secondary"],
            [data-testid="stBaseButton-secondary"] {
                border-color: #00A181;
                color: #007A62;
            }
            button[kind="secondary"]:hover,
            [data-testid="stBaseButton-secondary"]:hover {
                border-color: #EE7623;
                color: #EE7623;
                background-color: #FFF7F2;
            }
            /* Đổi màu khung st.info() sang tông xanh ngọc CyberSoft */
            [data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) {
                background-color: #E6F7F4 !important;
                border-left: 4px solid #00A181 !important;
            }
            [data-testid="stAlertContentInfo"],
            [data-testid="stAlertContentInfo"] * {
                color: #006652 !important;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def ve_banner():
    """Hiển thị dải tiêu đề CyberSoft ở đầu trang chính."""
    st.markdown(
        """
        <div class="cybersoft-banner">
            <div class="cybersoft-banner-text">
                <h2>HỆ THỐNG QUẢN LÝ NHÂN SỰ - CYBERSOFT</h2>
                <p>Nền tảng lưu trữ, tra cứu, cập nhật và thống kê hồ sơ nhân sự nội bộ</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def ve_sidebar(ds_nv: list[dict], logo_uri: str | None) -> str:
    """Vẽ thanh điều hướng bên trái kèm logo thương hiệu và thống kê nhanh."""
    with st.sidebar:
        if logo_uri:
            noi_dung_logo = f'<img src="{logo_uri}" alt="CyberSoft Logo" />'
        else:
            noi_dung_logo = '<h3>CYBER<span style="color:#EE7623;">SOFT</span></h3>'

        st.markdown(
            f"""
            <div class="sidebar-brand">
                {noi_dung_logo}
                <span>HR Management System</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        menu = st.radio(
            "DANH MỤC CHỨC NĂNG",
            [
                "🔍 Tìm kiếm nhân viên",
                "➕ Thêm nhân viên",
                "✏️ Cập nhật thông tin",
                "🗑️ Xóa nhân viên",
                "📊 Thống kê & Báo cáo",
            ],
        )

        st.divider()
        st.caption("TỔNG QUAN NHANH")

        tong_nv = len(ds_nv)
        so_pb = len({nv["PhongBan"] for nv in ds_nv})
        quy_luong = sum(float(nv["MucLuong"]) for nv in ds_nv)

        col1, col2 = st.columns(2)
        col1.metric("Nhân sự", f"{tong_nv}")
        col2.metric("Phòng ban", f"{so_pb}")
        st.metric("Quỹ lương/tháng", f"{quy_luong / 1_000_000:,.1f} triệu")

        st.divider()
        st.caption("BTL Lập trình với Python • Đề tài 07")

    return menu


def main():
    khoi_tao_db()
    ap_dung_css()

    logo_uri = tai_logo_data_uri()
    ds_nv = lay_tat_ca_nhan_vien()
    lua_chon = ve_sidebar(ds_nv, logo_uri)
    ve_banner()

    if lua_chon == "🔍 Tìm kiếm nhân viên":
        tim_kiem_nv.hien_thi()
    elif lua_chon == "➕ Thêm nhân viên":
        them_nv.hien_thi()
    elif lua_chon == "✏️ Cập nhật thông tin":
        cap_nhat_nv.hien_thi()
    elif lua_chon == "🗑️ Xóa nhân viên":
        xoa_va_thong_ke.hien_thi_xoa()
    elif lua_chon == "📊 Thống kê & Báo cáo":
        xoa_va_thong_ke.hien_thi_thong_ke()


if __name__ == "__main__":
    main()