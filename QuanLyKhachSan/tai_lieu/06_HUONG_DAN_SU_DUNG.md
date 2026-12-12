# TÀI LIỆU 06: HƯỚNG DẪN SỬ DỤNG HỆ THỐNG QUẢN LÝ KHÁCH SẠN

## 1. ĐĂNG NHẬP VÀO HỆ THỐNG
1. Khi khởi động chương trình, màn hình đăng nhập xuất hiện ở chính giữa màn hình.
2. Nhập thông tin tài khoản:
   - **Tài khoản Quản trị:** `admin` / Mật khẩu: `admin123`
   - **Tài khoản Lễ tân:** `letan` / Mật khẩu: `123456`
3. Bấm nút hình con mắt (👁) nếu muốn xem mật khẩu đã nhập.
4. Bấm nút **ĐĂNG NHẬP** hoặc gõ phím **Enter**.
5. Cửa sổ chính tự động mở toàn màn hình (Maximized).

---

## 2. QUẢN LÝ PHÒNG & LOẠI PHÒNG
- **Xem danh sách phòng:** Bấm vào mục **🚪 Quản lý Phòng** trên thanh Sidebar bên trái. Các thẻ KPI mini ở trên cùng hiển thị số phòng trống, đang ở, cần dọn dẹp, bảo trì.
- **Thêm phòng:** Bấm nút `+ Thêm phòng mới` ở góc phải trên. Nhập số phòng, tầng, chọn loại phòng (giá và sức chứa tự động điền), sau đó bấm **Lưu phòng**.
- **Sửa thông tin phòng:** Chọn một phòng trên bảng và bấm nút `✏️ Sửa phòng` (hoặc nhấp đúp vào dòng phòng đó).
- **Xóa phòng:** Chọn phòng và bấm `🗑️ Xóa phòng`. Hệ thống sẽ cảnh báo và từ chối nếu phòng đang có khách ở hoặc đã có lịch đặt trước.
- **Dọn dẹp phòng sau Check-out:** Khi phòng đang ở trạng thái "Cần vệ sinh", sau khi nhân viên buồng dọn xong, lễ tân chọn phòng và bấm nút `🧹 Đã dọn dẹp (Trống)` để đưa phòng về sẵn sàng đón khách.

---

## 3. QUẢN LÝ KHÁCH HÀNG
- **Đăng ký khách mới:** Vào menu **👥 Quản lý Khách hàng** -> Bấm `+ Đăng ký khách hàng mới`. Điền họ tên, số điện thoại (10 chữ số bắt đầu bằng 0), số CCCD/Hộ chiếu, Email.
- **Tìm kiếm khách:** Gõ tên, số điện thoại hoặc số CCCD vào thanh tìm kiếm phía trên rồi bấm Enter hoặc bấm nút Tìm kiếm.
- **Tra cứu lịch sử:** Chọn một khách hàng và bấm `📜 Xem lịch sử ở / đặt phòng`. Một cửa sổ pop-up hiện lên gồm 3 tab: Phiếu đặt phòng đã tạo, các lượt lưu trú trước đây và danh sách hóa đơn đã thanh toán.

---

## 4. QUY TRÌNH ĐẶT PHÒNG TRƯỚC (RESERVATION)
1. Vào menu **📅 Quản lý Đặt phòng** -> Bấm `+ Đặt phòng mới`.
2. Chọn khách hàng từ danh sách thả xuống.
3. Nhập ngày nhận và ngày trả dự kiến (YYYY-MM-DD).
4. Bấm nút **🔍 Kiểm tra phòng trống theo ngày**. Hệ thống sẽ lọc và chỉ hiển thị các phòng thực sự khả dụng (không bị trùng lịch và không bảo trì).
5. Chọn phòng mong muốn và nhập số tiền khách đặt cọc (nếu có).
6. Bấm **Xác nhận đặt phòng**. Phiếu đặt phòng mới sẽ được tạo ở trạng thái `Đã đặt (chờ nhận)`.

---

## 5. QUY TRÌNH NHẬN PHÒNG (CHECK-IN)
Vào menu **🔑 Nhận / Trả phòng**:

### Trường hợp 1: Khách đã đặt phòng trước
1. Chọn tab **📋 PHIẾU ĐẶT PHÒNG CHỜ CHECK-IN**.
2. Chọn dòng phiếu đặt phòng của khách.
3. Bấm nút **🔑 Xác nhận Nhận phòng (Check-in)**.
4. Hệ thống kiểm tra phòng đã dọn sạch chưa. Nếu phòng sẵn sàng, hệ thống lưu thời gian nhận thực tế, cập nhật phòng sang "Đang sử dụng" và chuyển phiếu đặt sang "Đã nhận".

### Trường hợp 2: Khách vãng lai đến trực tiếp
1. Bấm nút `+ Check-in vãng lai (Trực tiếp)` ở góc trên bên phải.
2. Chọn khách hàng và chọn phòng trống trong danh sách.
3. Nhập ngày trả dự kiến và tiền cọc (nếu có) rồi bấm **Nhận phòng ngay**.

---

## 6. GỌI DỊCH VỤ BUỒNG PHÒNG
1. Trong menu **🔑 Nhận / Trả phòng**, tại tab **🛏️ PHÒNG ĐANG CÓ KHÁCH Ở**:
2. Chọn phòng khách đang ở cần gọi thêm dịch vụ.
3. Bấm nút `☕ Gọi thêm dịch vụ buồng phòng`.
4. Chọn loại dịch vụ (Nước ngọt, nước suối, giặt ủi, ăn sáng...), nhập số lượng và bấm **Ghi nhận dịch vụ**. Đơn giá tại thời điểm gọi sẽ được lưu giữ cố định.

---

## 7. QUY TRÌNH TRẢ PHÒNG & THANH TOÁN (CHECK-OUT)
1. Trong menu **🔑 Nhận / Trả phòng**, chọn phòng khách yêu cầu trả.
2. Bấm nút `💳 Trả phòng & Tính tiền`.
3. Cửa sổ thanh toán hiển thị đầy đủ:
   - Số ngày đêm khách đã ở thực tế và tiền phòng tương ứng.
   - Bảng chi tiết toàn bộ các dịch vụ khách đã gọi trong suốt kỳ lưu trú.
   - Các ô nhập Phụ phí (nếu có đồ vỡ, check-out muộn) và Giảm giá (nếu có voucher).
   - Dòng tiền cọc đã trả trước được trừ tự động: `CÒN PHẢI THU = TỔNG CỘNG - TIỀN CỌC`.
4. Nhập số tiền khách thanh toán tại quầy và chọn hình thức (Tiền mặt, Chuyển khoản, Thẻ).
5. Bấm nút **Xác nhận Trả phòng & Xuất HĐ**.
6. Hệ thống tự động:
   - Tạo hóa đơn chính thức.
   - Chuyển trạng thái phòng sang "Cần vệ sinh".
   - Tự động xuất phiếu hóa đơn ra file text `.txt` trong thư mục `bao_cao/`.

---

## 8. BÁO CÁO DOANH THU & SAO LƯU DỮ LIỆU
- **Xem biểu đồ doanh thu:** Vào menu **📊 Dashboard & Thống kê** để xem thẻ tổng quan tài chính, biểu đồ cột 12 tháng doanh thu và cơ cấu phòng.
- **Xuất báo cáo:** Bấm nút `📄 Xuất báo cáo TXT` hoặc `📊 Xuất hóa đơn CSV` để lưu file gửi cho quản lý.
- **Sao lưu dữ liệu:** Bấm vào **💾 Sao lưu Dữ liệu** trên Sidebar -> Bấm `📦 Tạo bản sao lưu ngay bây giờ`. Khi muốn khôi phục dữ liệu cũ, chỉ cần bấm nút `Phục hồi` cạnh bản sao lưu mong muốn.
