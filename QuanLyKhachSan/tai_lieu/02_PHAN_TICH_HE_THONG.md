# TÀI LIỆU 02: PHÂN TÍCH HỆ THỐNG QUẢN LÝ KHÁCH SẠN

## 1. BÀI TOÁN THỰC TẾ
Tại các khách sạn truyền thống quy mô vừa và nhỏ, việc ghi chép sổ sách hoặc sử dụng bảng tính Excel rời rạc thường dẫn đến các vấn đề nghiêm trọng:
- Đặt phòng trùng lịch giữa các khách hàng khác nhau.
- Thất thoát doanh thu dịch vụ do không liên kết được việc gọi minibar, giặt ủi với lượt lưu trú cụ thể.
- Tính sai tiền phòng khi khách check-in sớm hoặc check-out muộn.
- Cộng trùng hoặc quên trừ tiền đặt cọc của khách hàng khi thanh toán.
- Khó khăn trong việc báo cáo doanh thu theo tháng và đánh giá hiệu quả kinh doanh.

Hệ thống Quản lý Khách sạn được xây dựng nhằm tin học hóa và giải quyết triệt để các vấn đề trên.

---

## 2. CÁC TÁC NHÂN TRONG HỆ THỐNG (ACTORS)

| Tác nhân | Mô tả vai trò |
| :--- | :--- |
| **Quản trị viên (Admin)** | Chủ khách sạn hoặc Trưởng bộ phận quản lý. Có toàn quyền quản trị: Quản lý nhân sự, cấp tài khoản đăng nhập, đổi quyền, sao lưu & phục hồi dữ liệu, xem báo cáo doanh thu và phân tích hiệu suất phòng. |
| **Nhân viên (Lễ tân)** | Nhân viên trực ca tại quầy lễ tân. Thực hiện các nghiệp vụ thường nhật: Tiếp nhận đặt phòng, Check-in khách đến, gọi dịch vụ phòng, tính tiền Check-out, xuất hóa đơn và tra cứu thông tin khách hàng. |

---

## 3. DANH SÁCH USE CASE CHÍNH

### Phân hệ 1: Xác thực & Phân quyền
- **UC01 - Đăng nhập:** Người dùng nhập tên tài khoản và mật khẩu để truy cập hệ thống.
- **UC02 - Đăng xuất:** Hủy phiên làm việc an toàn, quay trở lại màn hình đăng nhập.
- **UC03 - Đổi mật khẩu:** Người dùng thay đổi mật khẩu cá nhân.
- **UC04 - Quản lý tài khoản (Admin):** Tạo mới tài khoản, phân quyền Admin/Nhân viên, khóa/mở khóa tài khoản, đặt lại mật khẩu.

### Phân hệ 2: Quản lý Phòng & Loại phòng
- **UC05 - Quản lý Loại phòng:** CRUD danh mục loại phòng (Standard, Superior, Deluxe, Suite, Family).
- **UC06 - Quản lý Phòng:** CRUD phòng, phân loại theo tầng, đơn giá, sức chứa.
- **UC07 - Đổi trạng thái phòng:** Chuyển phòng từ "Cần vệ sinh" sang "Trống, sẵn sàng", hoặc đưa phòng vào chế độ "Đang bảo trì".

### Phân hệ 3: Quản lý Khách hàng
- **UC08 - Quản lý hồ sơ khách hàng:** Đăng ký thông tin khách (Họ tên, SĐT, CCCD/Hộ chiếu, Email, Địa chỉ).
- **UC09 - Tra cứu lịch sử khách hàng:** Xem danh sách các lần đặt phòng, lưu trú và các hóa đơn đã thanh toán của một khách hàng cụ thể.

### Phân hệ 4: Nghiệp vụ Đặt phòng (Reservation)
- **UC10 - Đặt phòng trước:** Chọn khách hàng, ngày nhận, ngày trả, tự động lọc các phòng còn trống và tính giá tạm tính.
- **UC11 - Hủy đặt phòng:** Hủy phiếu đặt phòng và ghi rõ lý do.

### Phân hệ 5: Nhận phòng & Trả phòng (Check-in & Check-out)
- **UC12 - Check-in theo đặt phòng:** Tiếp nhận khách đã đặt trước, kiểm tra phòng sẵn sàng và chuyển trạng thái phòng sang "Đang sử dụng".
- **UC13 - Check-in vãng lai:** Khách đến trực tiếp quầy không qua đặt trước.
- **UC14 - Gọi dịch vụ buồng phòng:** Ghi nhận đồ uống minibar, giặt ủi, thuê xe gắn với lượt lưu trú.
- **UC15 - Check-out & Tính tiền:** Tự động tổng hợp tiền phòng thực tế, tiền dịch vụ, phụ phí, giảm giá, trừ tiền cọc và in hóa đơn. Chuyển phòng sang trạng thái "Cần vệ sinh".

### Phân hệ 6: Hóa đơn & Báo cáo Doanh thu
- **UC16 - Quản lý Hóa đơn:** Tra cứu hóa đơn, thu tiền bổ sung đợt 2 cho hóa đơn trả góp/còn nợ.
- **UC17 - Xuất báo cáo:** Xuất hóa đơn ra tệp `.txt` formatted và xuất danh sách hóa đơn ra tệp `.csv`.
- **UC18 - Dashboard & Thống kê:** Xem tỷ lệ lấp đầy phòng, doanh thu 12 tháng qua biểu đồ Matplotlib.

---

## 4. QUY TẮC NGHIỆP VỤ BẮT BUỘC (BUSINESS RULES)

1. **BR01 (Chống trùng lịch đặt phòng):** Một phòng không thể được đặt cho hai khách khác nhau trong khoảng thời gian có giao thoa. Nếu khách A trả phòng ngày D lúc 12:00 và khách B nhận phòng ngày D lúc 14:00 thì không bị coi là chồng lấn.
2. **BR02 (Phòng bảo trì):** Tuyệt đối không cho phép tạo phiếu đặt phòng hoặc check-in vào phòng đang có trạng thái "Đang bảo trì".
3. **BR03 (Ngày hợp lệ):** Ngày trả phòng dự kiến hoặc thực tế phải sau ngày nhận phòng ít nhất 1 ngày.
4. **BR04 (Chống nhận phòng 2 lần):** Một phiếu đặt phòng chỉ được phép Check-in duy nhất một lần. Nếu đã nhận phòng thì hệ thống khóa tính năng nhận phòng cho phiếu đó.
5. **BR05 (Bảo toàn toàn vẹn dữ liệu):** Không được xóa khách hàng nếu khách hàng đó đã phát sinh hóa đơn trong quá khứ hoặc đang lưu trú/đặt phòng. Không được xóa phòng nếu đang có khách ở.
6. **BR06 (Công thức tài chính):**
   - `TongTien = TienPhong + TienDichVu + PhuPhi - GiamGia`
   - `ConLai = TongTien - DaThanhToan`
7. **BR07 (Khấu trừ tiền cọc):** Tiền đặt cọc chỉ được tính vào tổng số tiền đã nộp (`DaThanhToan`) một lần duy nhất, tuyệt đối không cộng trùng hai lần.
8. **BR08 (Giá dịch vụ theo thời điểm):** Khi khách gọi dịch vụ buồng phòng, đơn giá phải được lưu cứng (`don_gia_thoi_diem`) để việc điều chỉnh giá dịch vụ sau này không làm sai lệch số tiền của các hóa đơn cũ.
