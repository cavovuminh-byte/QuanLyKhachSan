# TÀI LIỆU 14: NHẬT KÝ LỖI VÀ BIỆN PHÁP KHẮC PHỤC (BUG LOG)

Tài liệu ghi lại toàn bộ các vấn đề kỹ thuật phát sinh trong quá trình xây dựng mã nguồn, phân tích nguyên nhân gốc rễ và cách khắc phục triệt để.

---

## 1. LỖI THIẾU IMPORT TRONG DỊCH VỤ LƯU TRÚ
- **Mã lỗi:** `BUG-01`
- **Mô tả lỗi:** Khi chạy kiểm thử `test_hoa_don.py`, hàm `nhan_phong_vang_lai()` gây ra lỗi:
  `NameError: name 'DatPhong' is not defined. Did you mean: 'ma_phong'?`
- **Nguyên nhân:** Trong tệp `QuanLyKhachSan/xu_ly/xu_ly_luu_tru.py`, hàm tiếp nhận khách vãng lai cần khởi tạo đối tượng `DatPhong` đồng thời để lưu vết lịch sử, nhưng ở đầu tệp mới chỉ import `LuuTru`, `HoaDon`, `ThanhToan` mà quên import `DatPhong`.
- **Cách khắc phục:** Bổ sung dòng lệnh import vào tệp `QuanLyKhachSan/xu_ly/xu_ly_luu_tru.py`:
  ```python
  from mo_hinh.dat_phong import DatPhong
  ```
- **Kết quả kiểm thử sau sửa:** Kiểm thử `test_thanh_toan_tung_dot` chạy hoàn toàn thành công.

---

## 2. LỖI KHỞI TẠO TRẠNG THÁI HÓA ĐƠN
- **Mã lỗi:** `BUG-02`
- **Mô tả lỗi:** Khi chạy kiểm thử thanh toán đủ tiền hóa đơn, assert kiểm tra trạng thái thất bại:
  `AssertionError: 'chua_thanh_toan' != 'da_thanh_toan'`
- **Nguyên nhân:** Trong hàm khởi tạo `HoaDon.__init__`, tham số `trang_thai` có giá trị mặc định là `TRANG_THAI_HD_CHUA_TT` ("chua_thanh_toan"). Điều kiện kiểm tra `if trang_thai:` đánh giá giá trị chuỗi này là `True`, dẫn tới việc giữ nguyên chuỗi mặc định mà không kích hoạt phương thức `self.cap_nhat_trang_thai()` để chuyển sang `"da_thanh_toan"` khi số tiền đã nộp bằng tổng tiền.
- **Cách khắc phục:** Điều chỉnh giá trị mặc định của `trang_thai` thành chuỗi rỗng `""`. Khi không truyền trạng thái cụ thể, hàm tự động gọi `self.cap_nhat_trang_thai()` để đối chiếu giữa `da_thanh_toan` và `tong_cong`, cập nhật chính xác trạng thái `"da_thanh_toan"`.
- **Kết quả kiểm thử sau sửa:** Ca kiểm thử `test_tinh_hoa_don_chinh_xac_va_khong_cong_trung_coc` vượt qua ngay lập tức.

---

## 3. LỖI KÍCH THƯỚC VÀ CĂN GIỮA POP-UP TRÊN TKINTER
- **Mã lỗi:** `BUG-03`
- **Mô tả lỗi:** Khi mở cửa sổ pop-up modal ngay khi cửa sổ cha vừa khởi động, tọa độ `winfo_width()` và `winfo_height()` của cửa sổ cha trả về giá trị 1x1, khiến pop-up bị lệch về góc trên cùng bên trái màn hình.
- **Nguyên nhân:** Tkinter cần một chu kỳ vẽ giao diện (`update_idletasks()`) để tính toán chính xác kích thước thực tế của cửa sổ trên màn hình.
- **Cách khắc phục:** Trong hàm tiện ích `can_giua_cua_so()` tại `giao_dien/thanh_phan/hop_thoai.py`:
  1. Thêm lệnh `cua_so_con.update_idletasks()`.
  2. Bổ sung nhánh kiểm tra: Nếu kích thước cha $< 50$ px, tự động lấy kích thước màn hình hệ thống (`winfo_screenwidth()` / `winfo_screenheight()`) để căn giữa màn hình Desktop làm phương án dự phòng an toàn.
- **Kết quả:** Tất cả các hộp thoại thông báo và biểu mẫu luôn xuất hiện ngay ngắn ở chính giữa màn hình.
