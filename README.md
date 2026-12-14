# Hệ thống Quản lý Nhân sự — Công ty phần mềm CyberSoft

Bài tập lớn học phần **Lập trình với Python** (Đề tài 07).  
Ứng dụng được xây dựng bằng **Python + Streamlit + SQLite**, tổ chức theo mô hình module hóa.

---

## 1. Cấu trúc thư mục

```text
qlns_cybersoft/
├── .streamlit/config.toml    # Cấu hình bảng màu thương hiệu CyberSoft
├── cybersoft_logo.png
├── .gitignore                # Loại trừ file tạm và file .db khi push Git
├── requirements.txt          # Danh sách thư viện cần cài đặt
├── database.py               # [Nhóm trưởng] Khởi tạo CSDL & các hàm SQL (CRUD)
├── main.py                   # [Nhóm trưởng] Giao diện tổng thể, CSS, Sidebar & điều hướng
├── validators.py             # [TV 2] Quy tắc kiểm tra dữ liệu & danh mục chuẩn
├── seed_data.py              # [TV 2] Script nạp sẵn 15 nhân viên mẫu CyberSoft
└── views/
    ├── __init__.py
    ├── them_nv.py            # [TV 2] Chức năng Thêm nhân viên
    ├── cap_nhat_nv.py        # [TV 3] Chức năng Cập nhật thông tin nhân viên
    ├── tim_kiem_nv.py        # [TV 4] Chức năng Danh sách & Tìm kiếm nhân viên
    └── xoa_va_thong_ke.py    # [TV 5] Chức năng Xóa nhân viên & Thống kê/Xuất CSV
```

---

## 2. Hướng dẫn cài đặt và chạy chương trình

Mở Terminal tại thư mục `qlns_cybersoft/` và chạy lần lượt các lệnh sau:

```bash
# Bước 1: Cài đặt thư viện
pip install -r requirements.txt

# Bước 2: Khởi tạo CSDL SQLite và nạp 15 nhân viên mẫu CyberSoft
python seed_data.py

# Bước 3: Khởi chạy ứng dụng web Streamlit
python -m streamlit run main.py
```

> **Mẹo xem dữ liệu SQLite để chụp ảnh báo cáo:** Cài extension **SQLite Viewer** trên VS Code, sau đó bấm trực tiếp vào file `cybersoft.db`.

---

## 3. Quy ước giao diện (UI) dùng chung cho cả nhóm

Để toàn bộ các trang đồng bộ khi ghép bài, các thành viên tuân thủ 4 quy ước sau:
1. Dùng `st.title(...)` cho tiêu đề chức năng và `st.divider()` để ngăn cách khu vực nhập liệu với bảng kết quả.
2. Hiển thị bảng nhân sự bằng `st.dataframe(df, use_container_width=True, hide_index=True)` để ẩn cột chỉ mục thừa.
3. Định dạng phản hồi thống nhất: thành công dùng `st.success()`, lỗi dùng `st.error()`, cảnh báo/xác nhận dùng `st.warning()`.
4. Không viết câu lệnh SQL trực tiếp trong thư mục `views/` — chỉ `import` và gọi các hàm đã có sẵn trong `database.py` và `validators.py`.
