# HỆ THỐNG QUẢN LÝ KHÁCH SẠN (HOTEL MANAGEMENT SYSTEM)

Dự án đồ án môn học lập trình **Python & Lập trình hướng đối tượng (OOP)**.  
Xây dựng ứng dụng Desktop hoàn chỉnh với giao diện hiện đại bằng **CustomTkinter & Tkinter**, lưu trữ cơ sở dữ liệu trên các tệp text có cấu trúc **JSON**, hỗ trợ đầy đủ các nghiệp vụ quản lý phòng, đặt phòng, nhận/trả phòng, dịch vụ, hóa đơn, thanh toán và báo cáo thống kê trực quan với **Matplotlib**.

---

## 📌 THÔNG TIN DỰ ÁN

- **Tên dự án:** Hệ Thống Quản Lý Khách Sạn
- **Công nghệ chính:** Python 3.10+, CustomTkinter, Tkinter, Pillow, Matplotlib.
- **Kiến trúc:** Lập trình hướng đối tượng (OOP) phân tầng (Model - Service - Repository - View).
- **Cơ sở dữ liệu:** File `.txt` chuẩn JSON UTF-8 an toàn (Atomic Write).
- **IDE khuyên dùng:** PyCharm (Community hoặc Professional).
- **Hệ điều hành:** Windows 10/11.

---

## 🚀 HƯỚNG DẪN CÀI ĐẶT VÀ CHẠY ỨNG DỤNG

### Bước 1: Mở dự án trong PyCharm
1. Mở PyCharm, chọn **File** -> **Open...**
2. Trỏ đến thư mục `QuanLyKhachSan` (hoặc thư mục gốc `QLKS`).
3. Chọn Python 3.10 trở lên làm Python Interpreter.

### Bước 2: Cài đặt các thư viện cần thiết
Mở Terminal trong PyCharm và chạy lệnh:
```bash
python -m pip install -r requirements.txt
```

### Bước 3: Khởi động chương trình
Chạy file `main.py`:
```bash
python main.py
```

---

## 🔐 TÀI KHOẢN MẪU ĐĂNG NHẬP

Hệ thống đã tạo sẵn tài khoản mẫu để kiểm thử:

| Tên đăng nhập | Mật khẩu | Quyền hạn | Mục đích sử dụng |
| :--- | :--- | :--- | :--- |
| **admin** | `admin123` | **Admin** | Toàn quyền hệ thống, quản lý nhân viên, tài khoản, cấu hình |
| **letan** | `123456` | **Nhân viên** | Nghiệp vụ lễ tân: Đặt phòng, nhận/trả phòng, dịch vụ, hóa đơn |

---

## 📂 CẤU TRÚC THƯ MỤC CHÍNH

- `giao_dien/`: Chứa các màn hình giao diện (CustomTkinter) và thành phần dùng chung (Treeview, Dialogs).
- `mo_hinh/`: Định nghĩa các đối tượng thực thể OOP (Phong, LoaiPhong, KhachHang, DatPhong, LuuTru, DichVu, HoaDon...).
- `xu_ly/`: Lớp dịch vụ (Service Layer) xử lý logic nghiệp vụ, tính toán tiền và kiểm tra ràng buộc.
- `luu_tru/`: Tầng lưu trữ an toàn (SafeJSONFile, QuanLyDuLieu, QuanLySaoLuu).
- `du_lieu/`: Thư mục lưu các file `.txt` chứa JSON dữ liệu thực tế.
- `bao_cao/`: Xuất hóa đơn và báo cáo doanh thu dạng `.txt` / `.csv`.
- `kiem_thu/`: Bộ kiểm thử tự động với `unittest`.
- `tai_lieu/`: Toàn bộ 14 tài liệu phân tích, giải thích mã nguồn và kịch bản báo cáo.

---

## 🧪 CHẠY KIỂM THỬ TỰ ĐỘNG

Chạy toàn bộ 22 ca kiểm thử unit test:
```bash
python -m unittest discover -s kiem_thu
```
