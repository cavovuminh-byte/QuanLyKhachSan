# TÀI LIỆU 04: THIẾT KẾ CƠ SỞ DỮ LIỆU TỆP TEXT ĐỊNH DẠNG JSON

## 1. NGUYÊN TẮC THIẾT KẾ CƠ SỞ DỮ LIỆU FILE TEXT
- Tất cả dữ liệu của hệ thống được lưu trữ trong thư mục `du_lieu/`.
- Mỗi thực thể được lưu riêng trong một tệp `.txt` có định dạng JSON chuẩn quốc tế mã hóa UTF-8.
- Cấu trúc chuẩn bọc của mỗi tệp:
```json
{
  "version": 1,
  "data": [
    { ... }
  ]
}
```
- **Kỹ thuật Atomic Write:** Khi ghi dữ liệu, hệ thống không ghi đè trực tiếp lên tệp đang có mà ghi ra tệp tạm có đuôi `.tmp`, thực hiện `flush()` và `os.fsync()`, sau đó dùng lệnh nguyên tử `os.replace()` của hệ điều hành để tráo đổi tệp. Cách làm này triệt tiêu hoàn toàn nguy cơ mất dữ liệu khi máy tính bị mất điện hoặc tắt ứng dụng đột ngột.
- **Bảo toàn dữ liệu khi tệp bị hỏng:** Nếu tệp JSON bị lỗi cú pháp, lớp `SafeJSONFile` lập tức tạo bản sao lưu có đuôi `.bak` mang nhãn thời gian và báo lỗi rõ ràng, tuyệt đối không tự ý xóa hay ghi đè một mảng rỗng làm mất dữ liệu của người dùng.

---

## 2. DANH SÁCH VÀ CẤU TRÚC 11 TỆP CƠ SỞ DỮ LIỆU

### 1. `loai_phong.txt` (Danh mục loại phòng)
- **Khóa chính:** `ma_loai` (LP01, LP02, ...)
- **Thuộc tính:**
  - `ma_loai` (str): Mã loại phòng.
  - `ten_loai` (str): Tên loại phòng (Standard, Superior, Deluxe, Suite, Family).
  - `don_gia_co_ban` (int): Đơn giá cơ bản theo ngày (VNĐ).
  - `so_nguoi_toi_da` (int): Sức chứa tối đa của loại phòng.
  - `mo_ta` (str): Đặc điểm trang thiết bị.

### 2. `phong.txt` (Danh sách phòng)
- **Khóa chính:** `ma_phong` (P101, P102, ...)
- **Khóa ngoại:** `ma_loai` -> `loai_phong.txt`
- **Thuộc tính:**
  - `ma_phong` (str): Mã định danh phòng.
  - `so_phong` (str): Số phòng hiển thị trên cửa (101, 201...).
  - `ma_loai` (str): Mã loại phòng.
  - `tang` (int): Vị trí tầng.
  - `don_gia` (int): Đơn giá thuê theo đêm (VNĐ).
  - `suc_chua` (int): Sức chứa phòng.
  - `trang_thai` (str): Trạng thái ("trong", "dang_su_dung", "can_ve_sinh", "bao_tri").
  - `ghi_chu` (str): Ghi chú phòng.

### 3. `khach_hang.txt` (Hồ sơ khách hàng)
- **Khóa chính:** `ma_khach_hang` (KH001, KH002, ...)
- **Thuộc tính:**
  - `ma_khach_hang` (str): Mã khách hàng.
  - `ho_ten` (str): Họ và tên đầy đủ.
  - `so_dien_thoai` (str): Số điện thoại liên hệ (10 chữ số).
  - `email` (str): Hòm thư điện tử.
  - `cccd` (str): Số CCCD/Hộ chiếu.
  - `dia_chi` (str): Địa chỉ cư trú.
  - `ghi_chu` (str): Ghi chú.

### 4. `nhan_vien.txt` (Hồ sơ nhân viên)
- **Khóa chính:** `ma_nhan_vien` (NV001, NV002, ...)
- **Thuộc tính:**
  - `ma_nhan_vien` (str): Mã nhân viên.
  - `ho_ten` (str): Họ tên nhân viên.
  - `ngay_sinh` (str): Ngày sinh (YYYY-MM-DD).
  - `gioi_tinh` (str): Giới tính (Nam/Nữ/Khác).
  - `so_dien_thoai` (str): Số điện thoại.
  - `chuc_vu` (str): Vị trí công tác.
  - `ngay_vao_lam` (str): Ngày tuyển dụng.
  - `trang_thai` (str): "dang_lam" hoặc "nghi_viec".

### 5. `tai_khoan.txt` (Tài khoản người dùng)
- **Khóa chính:** `ma_tai_khoan` (TK001, TK002, ...)
- **Khóa ngoại:** `ma_nhan_vien` -> `nhan_vien.txt`
- **Thuộc tính:**
  - `ma_tai_khoan` (str): Mã tài khoản.
  - `ten_dang_nhap` (str): Tên đăng nhập (chữ thường).
  - `mat_khau_hash` (str): Chuỗi băm mật khẩu PBKDF2-HMAC-SHA256.
  - `salt` (str): Chuỗi muối ngẫu nhiên 32 ký tự hex.
  - `vai_tro` (str): "Admin" hoặc "Nhân viên".
  - `ma_nhan_vien` (str): Mã nhân viên sở hữu tài khoản.
  - `trang_thai` (bool): True (kích hoạt) / False (bị khóa).

### 6. `dat_phong.txt` (Phiếu đặt phòng trước)
- **Khóa chính:** `ma_dat_phong` (DP001, DP002, ...)
- **Khóa ngoại:** `ma_khach_hang` -> `khach_hang.txt`, `ma_phong` -> `phong.txt`
- **Thuộc tính:**
  - `ma_dat_phong` (str): Mã đặt phòng.
  - `ma_khach_hang` (str): Mã khách hàng đặt.
  - `ma_phong` (str): Mã phòng được đặt.
  - `ngay_nhan_du_kien` (str): Ngày nhận (YYYY-MM-DD).
  - `ngay_tra_du_kien` (str): Ngày trả (YYYY-MM-DD).
  - `so_luong_khach` (int): Số lượng người ở.
  - `gia_du_kien` (int): Tổng tiền phòng ước tính (VNĐ).
  - `tien_dat_coc` (int): Tiền cọc trước (VNĐ).
  - `trang_thai` (str): "da_dat", "da_nhan", "da_tra", "da_huy".
  - `ghi_chu` (str): Ghi chú yêu cầu của khách.
  - `ngay_tao` (str): Thời điểm tạo phiếu.

### 7. `luu_tru.txt` (Lượt lưu trú thực tế)
- **Khóa chính:** `ma_luu_tru` (LT001, LT002, ...)
- **Khóa ngoại:** `ma_phong` -> `phong.txt`, `ma_khach_hang` -> `khach_hang.txt`, `ma_dat_phong` -> `dat_phong.txt`
- **Thuộc tính:**
  - `ma_luu_tru` (str): Mã lượt lưu trú.
  - `ma_phong` (str): Mã phòng khách đang ở.
  - `ma_khach_hang` (str): Mã khách hàng đại diện.
  - `ma_dat_phong` (str): Mã phiếu đặt phòng gốc (nếu có).
  - `thoi_gian_nhan_thuc_te` (str): Thời điểm Check-in (YYYY-MM-DD HH:MM:SS).
  - `thoi_gian_tra_thuc_te` (str): Thời điểm Check-out (YYYY-MM-DD HH:MM:SS).
  - `trang_thai` (str): "dang_o" hoặc "da_tra".
  - `ghi_chu` (str): Ghi chú lưu trú.

### 8. `dich_vu.txt` (Danh mục dịch vụ)
- **Khóa chính:** `ma_dich_vu` (DV001, DV002, ...)
- **Thuộc tính:**
  - `ma_dich_vu` (str): Mã dịch vụ.
  - `ten_dich_vu` (str): Tên dịch vụ.
  - `don_gia` (int): Đơn giá hiện tại (VNĐ).
  - `don_vi_tinh` (str): Đơn vị tính (chai, lon, kg, phần, chuyến...).
  - `mo_ta` (str): Mô tả chi tiết.
  - `trang_thai_kinh_doanh` (bool): True (đang bán) / False (ngừng bán).

### 9. `su_dung_dich_vu.txt` (Nhật ký gọi dịch vụ theo lượt ở)
- **Khóa chính:** `ma_su_dung` (SD001, SD002, ...)
- **Khóa ngoại:** `ma_luu_tru` -> `luu_tru.txt`, `ma_dich_vu` -> `dich_vu.txt`
- **Thuộc tính:**
  - `ma_su_dung` (str): Mã phiếu gọi dịch vụ.
  - `ma_luu_tru` (str): Lượt lưu trú sử dụng.
  - `ma_dich_vu` (str): Dịch vụ được chọn.
  - `so_luong` (int): Số lượng dùng.
  - `don_gia_thoi_diem` (int): Giá dịch vụ tại thời điểm gọi.
  - `thoi_gian` (str): Thời điểm gọi dịch vụ.
  - `thanh_tien` (int): Tổng tiền = so_luong * don_gia_thoi_diem.
  - `ghi_chu` (str): Diễn giải thêm.

### 10. `hoa_don.txt` (Hóa đơn thanh toán)
- **Khóa chính:** `ma_hoa_don` (HD001, HD002, ...)
- **Khóa ngoại:** `ma_luu_tru` -> `luu_tru.txt`, `ma_khach_hang` -> `khach_hang.txt`
- **Thuộc tính:**
  - `ma_hoa_don` (str): Mã hóa đơn.
  - `ma_luu_tru` (str): Lượt lưu trú thanh toán.
  - `ma_khach_hang` (str): Khách hàng thanh toán.
  - `ngay_lap` (str): Thời điểm lập hóa đơn.
  - `tien_phong` (int): Tiền phòng thực tế.
  - `tien_dich_vu` (int): Tiền dịch vụ phát sinh.
  - `phu_phi` (int): Phụ phí thêm.
  - `giam_gia` (int): Tiền chiết khấu/giảm giá.
  - `tong_cong` (int): Tổng tiền = tien_phong + tien_dich_vu + phu_phi - giam_gia.
  - `da_thanh_toan` (int): Tổng tiền khách đã thanh toán (bao gồm cọc).
  - `con_lai` (int): Số tiền còn nợ = tong_cong - da_thanh_toan.
  - `trang_thai` (str): "da_thanh_toan", "da_thanh_toan_mot_phan", "chua_thanh_toan".
  - `ghi_chu` (str): Ghi chú.

### 11. `thanh_toan.txt` (Lịch sử các đợt thu tiền)
- **Khóa chính:** `ma_thanh_toan` (TT001, TT002, ...)
- **Khóa ngoại:** `ma_hoa_don` -> `hoa_don.txt`
- **Thuộc tính:**
  - `ma_thanh_toan` (str): Mã giao dịch thu tiền.
  - `ma_hoa_don` (str): Mã hóa đơn liên kết.
  - `so_tien` (int): Số tiền thu (VNĐ).
  - `hinh_thuc` (str): Tiền mặt, Chuyển khoản, Tiền cọc trước.
  - `thoi_gian` (str): Thời điểm thu tiền.
  - `nguoi_thu` (str): Nhân viên tiếp nhận.
  - `ghi_chu` (str): Diễn giải giao dịch.
