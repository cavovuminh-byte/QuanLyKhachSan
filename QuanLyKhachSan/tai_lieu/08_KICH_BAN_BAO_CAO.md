# TÀI LIỆU 08: KỊCH BẢN BÁO CÁO ĐỒ ÁN VÀ DEMO CHƯƠNG TRÌNH

Kịch bản được thiết kế từ 7 đến 10 phút, chia làm các phần rõ ràng giúp sinh viên làm chủ buổi thuyết trình trước giảng viên.

---

## PHẦN 1: GIỚI THIỆU ĐỀ TÀI (Khoảng 1.5 phút)
- **Lời chào:** "Kính thưa quý Thầy/Cô trong hội đồng, em xin đại diện nhóm trình bày đồ án: **Hệ Thống Quản Lý Khách Sạn xây dựng bằng Python và lập trình hướng đối tượng OOP**."
- **Lý do chọn đề tài:** Xuất phát từ nhu cầu thực tế của các khách sạn quy mô vừa và nhỏ cần một phần mềm gọn nhẹ, giao diện hiện đại, dễ triển khai mà không đòi hỏi cài đặt các hệ quản trị CSDL phức tạp.
- **Mục tiêu kỹ thuật:**
  1. Ứng dụng trọn vẹn 4 trụ cột OOP trong Python.
  2. Xây dựng giao diện CustomTkinter kết hợp Matplotlib hiện đại.
  3. Quản lý cơ sở dữ liệu trên file text định dạng JSON với cơ chế ghi nguyên tử an toàn (Atomic Write).

---

## PHẦN 2: KIẾN TRÚC HỆ THỐNG & ĐIỂM NỔI BẬT (Khoảng 2 phút)
- **Mô hình kiến trúc:** "Hệ thống của tụi em được chia thành 4 tầng rõ rệt: Tầng View (Giao diện CustomTkinter), Tầng Service (Xử lý nghiệp vụ khách sạn), Tầng Model (Định nghĩa các lớp thực thể OOP) và Tầng Repository (Xử lý đọc ghi file JSON)."
- **Điểm sáng kỹ thuật cần nhấn mạnh:**
  - Bảo mật mật khẩu với `PBKDF2-HMAC-SHA256` kèm `salt` riêng từng tài khoản.
  - Thuật toán kiểm tra chống trùng lịch đặt phòng với độ chính xác tuyệt đối.
  - Cơ chế ghi file an toàn `os.replace` giúp dữ liệu không bao giờ bị mất mát khi tắt đột ngột.
  - Tích hợp 22 ca kiểm thử tự động (Unit Test) bao phủ toàn bộ các quy tắc nghiệp vụ.

---

## PHẦN 3: DEMO TRỰC TIẾP CHỨC NĂNG (Khoảng 4 phút)

### Bước 1: Đăng nhập & Phân quyền
- Chạy `main.py`, cửa sổ đăng nhập xuất hiện ở giữa màn hình.
- Đăng nhập bằng tài khoản `letan` / `123456`: Chỉ thấy các chức năng nghiệp vụ, mục Quản lý nhân sự và tài khoản bị ẩn đi.
- Đăng xuất, đăng nhập lại bằng tài khoản `admin` / `admin123`: Hiển thị đầy đủ menu và huy hiệu Quản trị viên màu xanh.

### Bước 2: Quản lý Phòng & Kiểm tra trạng thái
- Vào menu **🚪 Quản lý Phòng**: Chỉ cho thầy cô thấy các ô đếm trạng thái: Số phòng trống, đang ở, cần vệ sinh, bảo trì.
- Thử bấm lọc theo tầng hoặc theo trạng thái phòng.

### Bước 3: Đặt phòng & Tránh trùng lịch (Chức năng trọng tâm)
- Vào menu **📅 Quản lý Đặt phòng** -> Bấm `+ Đặt phòng mới`.
- Chọn ngày nhận từ 10/11 đến 15/11 -> Bấm `Kiểm tra phòng trống`.
- Chọn phòng P101, nhập cọc 200.000 VNĐ -> Bấm `Xác nhận đặt phòng`.
- Thử đặt tiếp phòng P101 trong khoảng 12/11 đến 17/11: Hệ thống cảnh báo đỏ từ chối ngay lập tức do bị trùng lịch!

### Bước 4: Check-in & Gọi dịch vụ buồng phòng
- Vào menu **🔑 Nhận / Trả phòng**, tại tab Phiếu đặt phòng chờ: Thấy phiếu vừa tạo.
- Bấm **Xác nhận Check-in**: Phòng P101 lập tức chuyển sang màu đỏ "Đang sử dụng".
- Bấm gọi dịch vụ: Chọn phòng P101, thêm 2 lon Coca-Cola và 1 lần giặt ủi.

### Bước 5: Check-out & Tự động xuất hóa đơn
- Bấm **Trả phòng & Tính tiền**:
  - Chỉ ra cho thầy cô thấy: Tiền phòng được tính đúng theo số ngày thực tế, tiền dịch vụ được tổng hợp chi tiết, tiền cọc 200.000 VNĐ đã được trừ thẳng vào tổng tiền còn lại.
- Bấm **Xác nhận Trả phòng**: Phòng P101 tự động chuyển sang màu cam "Cần vệ sinh".
- Mở thư mục `bao_cao/` cho thầy cô thấy tệp hóa đơn `.txt` vừa được tạo tự động với đầy đủ tiêu đề và định dạng đẹp mắt.

### Bước 6: Dashboard & Biểu đồ doanh thu
- Vào menu **📊 Dashboard & Thống kê**: Trình chiếu các thẻ doanh thu tổng quan, biểu đồ cột 12 tháng doanh thu và biểu đồ tròn cơ cấu phòng bằng Matplotlib.
- Bấm xuất báo cáo Excel (`.csv`).

---

## PHẦN 4: KẾT LUẬN & HƯỚNG PHÁT TRIỂN (Khoảng 1 phút)
- **Đánh giá kết quả:** Dự án đã hoàn thành 100% mục tiêu đề ra, chạy ổn định, mã nguồn sạch và tuân thủ các quy tắc OOP.
- **Hướng phát triển:** Tích hợp thanh toán trực tuyến qua mã QR động (VietQR/VNPay) và hỗ trợ thông báo tự động qua Email cho khách hàng.
- **Lời cảm ơn:** "Em xin chân thành cảm ơn quý Thầy/Cô đã lắng nghe. Em rất mong nhận được những góp ý quý báu của Thầy/Cô ạ!"
