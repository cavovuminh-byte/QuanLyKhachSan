# TÀI LIỆU 11: DANH SÁCH CÔNG VIỆC ĐÃ HOÀN THÀNH

Toàn bộ các chức năng dưới đây đã được lập trình hoàn chỉnh, kết nối đồng bộ và vượt qua các ca kiểm thử tự động.

---

## 1. PHÂN HỆ HỆ THỐNG VÀ XÁC THỰC
- [x] Tạo cấu trúc thư mục dự án phân tầng chuẩn theo OOP.
- [x] Tệp `requirements.txt` và cài đặt đầy đủ các gói `customtkinter`, `pillow`, `matplotlib`.
- [x] Thuật toán mã hóa mật khẩu PBKDF2-HMAC-SHA256 kết hợp Salt ngẫu nhiên riêng cho từng tài khoản.
- [x] Màn hình đăng nhập hiện đại, căn giữa màn hình, có nút bật/tắt hiển thị mật khẩu.
- [x] Phân quyền người dùng: Quản trị viên (Admin) và Nhân viên lễ tân. Ẩn menu nhân sự khi không phải Admin.
- [x] Tính năng đổi mật khẩu cá nhân cho người dùng đang đăng nhập.
- [x] Tính năng cấp tài khoản mới, khóa/mở khóa tài khoản, đặt lại mật khẩu cho Admin.

## 2. PHÂN HỆ PHÒNG VÀ LOẠI PHÒNG
- [x] CRUD danh mục loại phòng (Standard, Superior, Deluxe, Suite, Family).
- [x] CRUD danh sách phòng kèm theo thông tin tầng, đơn giá, sức chứa, trạng thái.
- [x] Bảng điều khiển đếm nhanh số phòng trống, đang ở, cần vệ sinh, đang bảo trì (KPI mini).
- [x] Tính năng đổi nhanh trạng thái phòng: Dọn dẹp xong ("can_ve_sinh" -> "trong"), Bảo trì phòng.
- [x] Ràng buộc bảo toàn: Không cho phép xóa phòng đang có khách ở hoặc đã có lịch đặt trước.
- [x] Không cho phép thêm số phòng trùng lặp.

## 3. PHÂN HỆ KHÁCH HÀNG
- [x] Đăng ký khách hàng mới với xác thực định dạng số điện thoại (10 số), email, CCCD/hộ chiếu.
- [x] Chỉnh sửa thông tin khách hàng, kiểm tra trùng số điện thoại/CCCD với khách khác.
- [x] Ràng buộc: Không cho phép xóa khách hàng đã có hóa đơn lịch sử hoặc đang lưu trú.
- [x] Tra cứu toàn bộ lịch sử của khách hàng: Các lần đặt phòng, các lượt lưu trú và danh sách hóa đơn.

## 4. PHÂN HỆ ĐẶT PHÒNG (RESERVATION)
- [x] Tạo phiếu đặt phòng với tính năng "Kiểm tra phòng trống theo ngày".
- [x] Thuật toán chống trùng lịch đặt phòng thông minh: $\max(A, C) < \min(B, D)$.
- [x] Tự động tính giá tạm tính = số đêm $\times$ đơn giá phòng.
- [x] Ghi nhận số tiền khách đặt cọc trước.
- [x] Chỉnh sửa phiếu đặt phòng hợp lệ (khi đang ở trạng thái chờ nhận).
- [x] Hủy phiếu đặt phòng và lưu lý do hủy.

## 5. PHÂN HỆ NHẬN PHÒNG & TRẢ PHÒNG (CHECK-IN & CHECK-OUT)
- [x] Check-in theo phiếu đặt phòng: Kiểm tra phòng sẵn sàng, chuyển trạng thái phòng sang "dang_su_dung".
- [x] Chống nhận phòng hai lần trên cùng một phiếu đặt phòng.
- [x] Check-in trực tiếp cho khách vãng lai (không đặt trước).
- [x] Gọi dịch vụ buồng phòng: Lưu giữ đơn giá tại thời điểm gọi (`don_gia_thoi_diem`).
- [x] Check-out & Tính tiền: Tự động tổng hợp tiền phòng thực tế, tiền dịch vụ, phụ phí, giảm giá.
- [x] Khấu trừ tiền cọc tự động vào hóa đơn, không tính trùng tiền cọc.
- [x] Hỗ trợ thanh toán từng phần và nộp tiền bổ sung đợt 2 cho hóa đơn còn nợ.
- [x] Tự động chuyển phòng sang trạng thái "Cần vệ sinh" sau khi Check-out thành công.
- [x] Tự động xuất phiếu hóa đơn ra tệp `.txt` formatted đẹp mắt.

## 6. PHÂN HỆ THỐNG KÊ, BÁO CÁO & SAO LƯU
- [x] Dashboard tổng quan: Tổng số phòng, tỷ lệ lấp đầy phòng (%), tổng khách hàng, thực thu.
- [x] Biểu đồ cột Matplotlib: Doanh thu tiền phòng và tiền dịch vụ theo 12 tháng trong năm.
- [x] Biểu đồ tròn Matplotlib: Cơ cấu tỷ lệ trạng thái phòng.
- [x] Lọc báo cáo doanh thu theo khoảng thời gian tùy chọn.
- [x] Xuất báo cáo tổng hợp doanh thu ra tệp `.txt`.
- [x] Xuất toàn bộ danh sách hóa đơn ra tệp `.csv` tương thích Excel.
- [x] Tính năng Sao lưu (Backup) toàn bộ 11 tệp dữ liệu vào thư mục mang dấu thời gian và Phục hồi (Restore) an toàn.

## 7. KIỂM THỬ VÀ TÀI LIỆU
- [x] 22 ca kiểm thử Unit Test bao phủ 100% các yêu cầu nghiệp vụ bắt buộc của đồ án.
- [x] Tệp `main.py` chạy mượt mà, căn giữa khi đăng nhập và phóng to khi vào màn hình chính.
- [x] Hoàn thiện trọn bộ 14 tài liệu Markdown trong thư mục `tai_lieu/`.
