# TÀI LIỆU 10: NHẬT KÝ PHÁT TRIỂN HỆ THỐNG (DEVELOPMENT LOG)

Nhật ký ghi lại tiến trình thực hiện từng giai đoạn phát triển dự án theo yêu cầu quản lý tiến độ.

---

## GIAI ĐOẠN 1: KHỞI TẠO CẤU TRÚC VÀ TẦNG LƯU TRỮ (REPOSITORY & MODEL)
- **Ngày thực hiện:** 23/10/2026
- **Công việc thực hiện:**
  - Thiết lập cấu trúc thư mục dự án theo chuẩn thiết kế.
  - Cài đặt và cấu hình các thư viện `customtkinter`, `pillow`, `matplotlib`.
  - Xây dựng module tiện ích: `cau_hinh.py`, `dinh_dang.py`, `xu_ly_ngay.py`, `tao_ma.py`, `kiem_tra_du_lieu.py`.
  - Xây dựng 9 lớp thực thể OOP trong `mo_hinh/`: `Phong`, `LoaiPhong`, `KhachHang`, `NhanVien`, `TaiKhoan`, `DatPhong`, `LuuTru`, `DichVu`, `SuDungDichVu`, `HoaDon`, `ThanhToan`.
  - Xây dựng lớp đọc ghi an toàn `SafeJSONFile` với cơ chế Atomic Write qua `os.replace`.
  - Xây dựng lớp `QuanLyDuLieu` quản lý bộ nhớ đệm và tự động nạp dữ liệu mẫu ban đầu (5 loại phòng, 15 phòng, 5 khách hàng, 5 nhân viên, 8 dịch vụ).
  - Xây dựng bộ kiểm thử `test_du_lieu.py`.
- **Kết quả kiểm thử:** 10/10 ca test thành công (0.283s).

---

## GIAI ĐOẠN 2 & 3: XÂY DỰNG TẦNG NGHIỆP VỤ (SERVICE LAYER) VÀ KIỂM THỬ RÀNG BUỘC
- **Ngày thực hiện:** 23/10/2026
- **Công việc thực hiện:**
  - Viết các lớp Service trong `xu_ly/`:
    - `XuLyDangNhap`: Đăng nhập, đổi mật khẩu, phân quyền.
    - `XuLyPhong`: CRUD phòng và loại phòng, ràng buộc toàn vẹn.
    - `XuLyKhachHang`: CRUD khách hàng, tra cứu lịch sử lưu trú.
    - `XuLyDatPhong`: Thuật toán kiểm tra phòng khả dụng, chống trùng lịch.
    - `XuLyLuuTru`: Check-in (chống nhận 2 lần) và Check-out (tính tiền, trừ cọc).
    - `XuLyDichVu`: Quản lý danh mục và gọi dịch vụ buồng phòng.
    - `XuLyHoaDon`: Quản lý hóa đơn, nộp tiền bổ sung từng đợt.
    - `XuLyNhanVien`: Quản lý nhân sự và tài khoản Admin.
    - `XuLyThongKe`: Dashboard KPI, tính công suất phòng, doanh thu 12 tháng.
  - Xây dựng module xuất báo cáo `xuat_bao_cao.py` (hóa đơn `.txt` và danh sách `.csv`).
  - Viết bộ kiểm thử `test_dat_phong.py` và `test_hoa_don.py`.
- **Phát hiện lỗi & Khắc phục:**
  - Lỗi 1: `NameError: name 'DatPhong' is not defined` trong `xu_ly_luu_tru.py` -> Bổ sung import `DatPhong`.
  - Lỗi 2: Trạng thái hóa đơn trong `test_hoa_don.py` ban đầu mặc định là `"chua_thanh_toan"` thay vì gọi `cap_nhat_trang_thai()` -> Điều chỉnh tham số mặc định của `HoaDon.__init__` để tự động cập nhật `"da_thanh_toan"` khi tiền thu đủ.
- **Kết quả kiểm thử sau sửa lỗi:** 19/19 ca test thành công.

---

## GIAI ĐOẠN 4 & 5: THIẾT KẾ GIAO DIỆN NGƯỜI DÙNG HIỆN ĐẠI (VIEW LAYER)
- **Ngày thực hiện:** 23/10/2026
- **Công việc thực hiện:**
  - Thiết kế các thành phần dùng chung trong `giao_dien/thanh_phan/`:
    - `BangDuLieu`: Bọc `ttk.Treeview` hỗ trợ cuộn 2 chiều, sắp xếp theo cột và sự kiện nhấp đúp.
    - `HopThoaiThongBao`, `HopThoaiXacNhan`: Hộp thoại modal chuẩn, căn giữa màn hình cha.
    - `ThanhTimKiem`: Thanh công cụ tìm kiếm và lọc dữ liệu.
  - Xây dựng các màn hình nghiệp vụ:
    - `dang_nhap.py`: Màn hình đăng nhập hiện đại căn giữa, toggle xem mật khẩu.
    - `trang_chu.py`: Cửa sổ chính với Sidebar điều hướng, Header đồng hồ và vùng làm việc động.
    - `quan_ly_phong.py`: Danh sách phòng, thẻ đếm trạng thái, đổi nhanh trạng thái dọn dẹp/bảo trì.
    - `quan_ly_loai_phong.py`: Quản lý danh mục loại phòng.
    - `quan_ly_khach_hang.py`: Quản lý hồ sơ khách và popup xem lịch sử đặt phòng/hóa đơn.
    - `quan_ly_dat_phong.py`: Quản lý đặt phòng với nút kiểm tra phòng trống theo khoảng ngày.
    - `quan_ly_nhan_tra_phong.py`: Quản lý Check-in và Check-out với bảng tính chi phí và in hóa đơn.
    - `quan_ly_dich_vu.py`: Danh mục dịch vụ và popup gọi dịch vụ buồng phòng.
    - `quan_ly_hoa_don.py`: Danh sách hóa đơn, nộp tiền bổ sung đợt 2, xuất file text và file CSV.
    - `quan_ly_nhan_vien.py`: Quản lý nhân sự và phân quyền tài khoản (Admin).
    - `thong_ke.py`: Dashboard KPI, biểu đồ cột 12 tháng và biểu đồ tròn Matplotlib.
  - Xây dựng tệp khởi động `main.py` tuân thủ quy tắc một cửa sổ gốc `CTk()`.

---

## GIAI ĐOẠN 6: KIỂM THỬ TOÀN DIỆN VÀ HOÀN THIỆN TÀI LIỆU
- **Ngày thực hiện:** 23/10/2026
- **Công việc thực hiện:**
  - Bổ sung các ca kiểm thử còn thiếu theo quy định mục X (thêm phòng trùng bị từ chối, thêm khách hàng thiếu tên bị từ chối, tìm kiếm không có kết quả, không ghi đè dữ liệu khi khởi động lại).
  - Chạy toàn bộ 22 ca kiểm thử unit test: 22/22 ca thành công (1.989s).
  - Kiểm thử render toàn bộ các màn hình giao diện (Headless Update Test): Toàn bộ màn hình hiển thị hoàn hảo.
  - Soạn thảo và hoàn thiện đầy đủ 14 tệp tài liệu Markdown trong thư mục `tai_lieu/`.
