# TÀI LIỆU 01: TỔNG QUAN DỰ ÁN HỆ THỐNG QUẢN LÝ KHÁCH SẠN

## 1. TÊN ĐỀ TÀI
**HỆ THỐNG QUẢN LÝ KHÁCH SẠN (HOTEL MANAGEMENT SYSTEM)**

## 2. MỤC TIÊU DỰ ÁN
- Xây dựng một ứng dụng máy tính (Desktop Application) hoàn chỉnh phục vụ công tác quản lý vận hành khách sạn quy mô vừa và nhỏ.
- Ứng dụng các nguyên lý lập trình hướng đối tượng (OOP) nâng cao trong Python: Đóng gói (Encapsulation), Kế thừa (Inheritance), Đa hình (Polymorphism) và trừu tượng hóa các thực thể nghiệp vụ.
- Thiết kế giao diện người dùng hiện đại, thân thiện, dễ sử dụng dựa trên thư viện **CustomTkinter** kết hợp **Tkinter**.
- Xây dựng cơ chế lưu trữ cơ sở dữ liệu trên các tệp text có cấu trúc **JSON** theo nguyên lý Atomic Write an toàn, không phụ thuộc vào hệ quản trị cơ sở dữ liệu nặng như SQL Server hay MySQL, giúp đồ án dễ dàng đóng gói, di chuyển và chạy thử trên mọi máy tính.
- Cung cấp tài liệu đầy đủ, mạch lạc, hỗ trợ sinh viên tự tin trình bày và bảo vệ đồ án trước hội đồng phản biện.

## 3. CÔNG NGHỆ ÁP DỤNG
- **Ngôn ngữ:** Python (phiên bản 3.10 trở lên, kiểm thử trên Python 3.13).
- **Giao diện:** CustomTkinter 6.0+, Tkinter chuẩn, ttk.Treeview.
- **Biểu đồ & Xử lý ảnh:** Matplotlib (nhúng trực tiếp trên Tkinter qua FigureCanvasTkAgg), Pillow.
- **Bảo mật:** Băm mật khẩu một chiều sử dụng PBKDF2-HMAC-SHA256 kết hợp Salt ngẫu nhiên riêng cho từng tài khoản.
- **Cơ chế lưu trữ:** File `.txt` chuẩn JSON mã hóa UTF-8, Atomic Write qua tệp tạm `.tmp` và `os.replace()`.
- **Môi trường phát triển:** JetBrains PyCharm trên hệ điều hành Windows 10/11.

## 4. PHẠM VI ỨNG DỤNG
Hệ thống được thiết kế tối ưu cho quy trình nghiệp vụ khách sạn bao gồm:
1. Quản lý danh mục loại phòng và tình trạng phòng theo thời gian thực (Trống, Đang ở, Cần dọn dẹp, Bảo trì).
2. Quản lý hồ sơ khách hàng và lưu vết lịch sử giao dịch.
3. Tiếp nhận đặt phòng trước với thuật toán chống trùng lịch thông minh.
4. Quy trình Check-in (Nhận phòng) và Check-out (Trả phòng) nhanh chóng.
5. Gọi và phục vụ dịch vụ phòng (minibar, ăn uống, giặt ủi, thuê xe).
6. Lập hóa đơn thanh toán, khấu trừ tiền đặt cọc tự động, xuất phiếu thanh toán ra file text formatted.
7. Phân quyền người dùng (Quản trị viên Admin và Nhân viên lễ tân).
8. Thống kê kinh doanh, phân tích tỷ lệ lấp đầy phòng, doanh thu theo tháng với biểu đồ trực quan.

## 5. KẾT QUẢ ĐẠT ĐƯỢC
- Ứng dụng hoạt động mượt mà, ổn định 100%, không xảy ra hiện tượng treo đơ hay lỗi màn hình.
- 22 ca kiểm thử tự động (Unit Test) chạy thành công, bao phủ toàn bộ các quy tắc nghiệp vụ khắt khe.
- Mã nguồn có cấu trúc tầng rõ ràng (Model - Service - Repository - View), docstring tiếng Việt chi tiết cho 100% các hàm và lớp.
