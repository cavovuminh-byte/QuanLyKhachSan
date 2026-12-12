# TÀI LIỆU 09: BỘ CÂU HỎI VẤN ĐÁP VÀ ĐÁP ÁN MẪU BẢO VỆ ĐỒ ÁN

Tài liệu này tổng hợp các câu hỏi lý thuyết và kỹ thuật thực hành mà giảng viên thường hỏi sinh viên khi vấn đáp đồ án Python & OOP.

---

### Câu 1: Tại sao em không dùng cơ sở dữ liệu như SQLite hay MySQL mà lại dùng file text JSON?
**Trả lời:**
- Thứ nhất, về tính cơ động (portability): Đồ án môn học cần sự gọn nhẹ, người dùng chỉ cần tải về là chạy được ngay trên bất kỳ máy tính nào mà không phải cài đặt và cấu hình máy chủ MySQL hay SQL Server.
- Thứ hai, JSON là định dạng tiêu chuẩn quốc tế, có cấu trúc khóa - giá trị rất phù hợp để ánh xạ trực tiếp sang các thuộc tính của đối tượng trong lập trình hướng đối tượng (OOP).
- Thứ ba, tụi em đã áp dụng kỹ thuật **Atomic Write** (ghi file tạm và tráo đổi bằng `os.replace`), đồng thời có cơ chế phát hiện file hỏng để tự động tạo file `.bak`, do đó việc lưu trữ file text trong hệ thống vẫn đảm bảo tính an toàn dữ liệu và toàn vẹn giao dịch ở quy mô đồ án.

---

### Câu 2: Em áp dụng 4 tính chất của OOP trong mã nguồn như thế nào?
**Trả lời:**
- **Tính đóng gói (Encapsulation):** Các lớp trong `mo_hinh/` như `Phong`, `HoaDon`, `TaiKhoan` đóng gói dữ liệu và phương thức riêng. Ví dụ lớp `TaiKhoan` đóng gói hàm băm và so sánh mật khẩu, không để lộ chuỗi băm ra ngoài.
- **Tính kế thừa (Inheritance):** Các thành phần giao diện như `BangDuLieu`, `ThanhTimKiem` kế thừa từ `ctk.CTkFrame`; các hộp thoại như `HopThoaiThongBao`, `HopThoaiBieuMauPhong` kế thừa từ `ctk.CTkToplevel`.
- **Tính đa hình (Polymorphism):** Tất cả các lớp Entity đều cài đặt cặp phương thức `to_dict()` và `from_dict()`. Khi tầng lưu trữ `QuanLyDuLieu` làm việc với các đối tượng khác nhau, nó đều có thể gọi `obj.to_dict()` một cách đồng nhất.
- **Tính trừu tượng (Abstraction):** Tách biệt rõ ràng tầng Giao diện (View) và tầng Nghiệp vụ (Service). Giao diện không cần biết dữ liệu được tính toán ra sao hay được lưu vào file như thế nào, nó chỉ gửi yêu cầu sang Service và hiển thị kết quả trả về.

---

### Câu 3: Thuật toán kiểm tra trùng lịch đặt phòng của em hoạt động ra sao?
**Trả lời:**
- Thuật toán dựa trên nguyên lý kiểm tra giao nhau của hai khoảng thời gian $[A, B)$ và $[C, D)$.
- Hai khoảng thời gian giao nhau khi và chỉ khi: $\max(A, C) < \min(B, D)$.
- Do hệ thống quy định khách trả phòng buổi trưa và khách mới nhận phòng buổi chiều cùng ngày, nên nếu $B = C$ thì $\max(A, C) = C = \min(B, D) = B$, điều kiện $\max < \min$ không thỏa mãn, tức là hai khách được phép tiếp nối nhau trong cùng một ngày mà không bị báo trùng lịch.

---

### Câu 4: Làm sao em đảm bảo tiền đặt cọc không bị tính trùng khi khách Check-out?
**Trả lời:**
- Khi Check-in từ phiếu đặt phòng, tiền cọc được lưu trong thuộc tính `tien_dat_coc` của phiếu đặt phòng.
- Khi Check-out:
  - Hệ thống tính `tong_cong = tien_phong + tien_dich_vu + phu_phi - giam_gia`.
  - Tiền cọc được đưa vào tổng số tiền đã nộp: `da_thanh_toan = tien_coc + tien_tra_them`.
  - Số tiền còn phải thu hiển thị trên màn hình là: `con_lai = tong_cong - da_thanh_toan`.
  - Đồng thời hệ thống tạo riêng một phiếu thu `ThanhToan` có hình thức ghi chú là `"Tiền cọc trước"`. Nhờ vậy tiền cọc chỉ được hạch toán đúng một lần vào hóa đơn.

---

### Câu 5: Em bảo mật mật khẩu người dùng bằng cách nào?
**Trả lời:**
- Em sử dụng thuật toán **PBKDF2** với hàm băm **HMAC-SHA256** qua thư viện chuẩn `hashlib` của Python với 100.000 vòng lặp (iterations).
- Mỗi tài khoản khi tạo mới đều được sinh một chuỗi muối ngẫu nhiên (`salt`) 16 bytes (32 ký tự hex) bằng module `secrets`.
- Chuỗi mật khẩu băm lưu xuống file `tai_khoan.txt` là kết quả của `PBKDF2(mat_khau, salt)`. Khi đăng nhập, hệ thống băm mật khẩu nhập vào với cùng `salt` đó và so sánh bằng `hmac.compare_digest` để chống tấn công Timing Attack.

---

### Câu 6: Quy tắc quản lý cửa sổ giao diện của em có gì đặc biệt để tránh lỗi đơ hoặc mở lặp cửa sổ?
**Trả lời:**
- Ứng dụng chỉ duy trì **duy nhất một đối tượng `ctk.CTk()`** trong toàn bộ vòng đời (Single Root Window).
- Tất cả các hộp thoại thêm/sửa hay thông báo đều sử dụng `ctk.CTkToplevel` làm cửa sổ con.
- Sử dụng `transient(cua_so_cha)` để neo cửa sổ con vào cửa sổ cha, dùng `grab_set()` để tạo chế độ modal (người dùng phải tương tác xong với pop-up mới quay lại cửa sổ chính), và khi đóng luôn gọi `grab_release()` trước khi `destroy()`.
- Cửa sổ con luôn được tính toán tọa độ để căn giữa màn hình hoặc căn giữa cửa sổ cha qua hàm `can_giua_cua_so()`.
