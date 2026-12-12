# TÀI LIỆU 03: CẤU TRÚC DỰ ÁN VÀ THIẾT KẾ KIẾN TRÚC MÃ NGUỒN

## 1. MÔ HÌNH KIẾN TRÚC TỔNG THỂ
Dự án được xây dựng theo kiến trúc phân tầng chuẩn trong phát triển phần mềm OOP:

```
[ GIAO DIỆN (View - CustomTkinter & Tkinter) ]
                     │  (Gọi các thao tác người dùng)
                     ▼
[ TẦNG XỬ LÝ NGHIỆP VỤ (Service Layer - xu_ly/) ]
                     │  (Thao tác trên các đối tượng)
                     ▼
[ TẦNG MÔ HÌNH ĐỐI TƯỢNG (Entity Models - mo_hinh/) ]
                     │  (Được nạp và quản lý bởi)
                     ▼
[ TẦNG LƯU TRỮ (Repository & Storage - luu_tru/) ]
                     │  (Atomic Write với khóa đồng bộ)
                     ▼
[ CƠ SỞ DỮ LIỆU FILE TEXT (JSON UTF-8 - du_lieu/) ]
```

---

## 2. BẢNG MÔ TẢ CHI TIẾT CÁC THƯ MỤC VÀ FILE

| Thư mục / Tệp tin | Nhiệm vụ chính |
| :--- | :--- |
| `main.py` | Điểm khởi đầu ứng dụng (Application Entry Point). Khởi tạo cửa sổ gốc `CTk()`, quản lý chuyển đổi giữa đăng nhập và màn hình chính. |
| `requirements.txt` | Khai báo các thư viện phụ thuộc (`customtkinter`, `pillow`, `matplotlib`). |
| `README.md` | Hướng dẫn tổng quan và hướng dẫn chạy nhanh phần mềm. |
| **`giao_dien/`** | Toàn bộ giao diện người dùng |
| ├── `dang_nhap.py` | Màn hình đăng nhập hiện đại, căn giữa, ẩn/hiện mật khẩu, bắt lỗi đăng nhập. |
| ├── `trang_chu.py` | Cửa sổ chính với Sidebar điều hướng, Header đồng hồ và vùng làm việc động. |
| ├── `quan_ly_phong.py` | Giao diện quản lý phòng, thẻ đếm trạng thái, đổi trạng thái phòng nhanh. |
| ├── `quan_ly_loai_phong.py` | Giao diện quản lý danh mục loại phòng và popup thêm/sửa. |
| ├── `quan_ly_khach_hang.py` | Giao diện quản lý khách hàng và modal tra cứu lịch sử lưu trú/hóa đơn. |
| ├── `quan_ly_dat_phong.py` | Giao diện đặt phòng trước, kiểm tra phòng trống theo khoảng ngày. |
| ├── `quan_ly_nhan_tra_phong.py` | Giao diện Check-in và Check-out với bảng tính tiền chi tiết, khấu trừ cọc. |
| ├── `quan_ly_dich_vu.py` | Giao diện quản lý dịch vụ và popup gọi dịch vụ buồng phòng. |
| ├── `quan_ly_hoa_don.py` | Giao diện quản lý hóa đơn, nộp tiền bổ sung, xem chi tiết và xuất file. |
| ├── `quan_ly_nhan_vien.py` | Giao diện quản lý nhân sự và tài khoản phân quyền Admin. |
| ├── `thong_ke.py` | Giao diện Dashboard KPI, biểu đồ cột 12 tháng và biểu đồ tròn Matplotlib. |
| └── **`thanh_phan/`** | Các component tái sử dụng |
| ──── ├── `bang_du_lieu.py` | Bảng Treeview tùy biến với cuộn 2 chiều, sắp xếp theo cột và sự kiện nhấp đúp. |
| ──── ├── `hop_thoai.py` | Các hộp thoại Modal chuẩn (Thông báo, Xác nhận), hàm căn giữa `can_giua_cua_so`. |
| ──── └── `thanh_tim_kiem.py` | Thanh tìm kiếm gồm ô nhập, combo bộ lọc, nút Tìm kiếm và Làm mới. |
| **`mo_hinh/`** | Các lớp thực thể đối tượng (OOP Entities) |
| ├── `loai_phong.py` | Lớp `LoaiPhong` (ma_loai, ten_loai, don_gia_co_ban, so_nguoi_toi_da, mo_ta). |
| ├── `phong.py` | Lớp `Phong` (ma_phong, so_phong, ma_loai, tang, don_gia, suc_chua, trang_thai, ghi_chu). |
| ├── `khach_hang.py` | Lớp `KhachHang` (ma_khach_hang, ho_ten, so_dien_thoai, email, cccd, dia_chi, ghi_chu). |
| ├── `nhan_vien.py` | Lớp `NhanVien` (ma_nhan_vien, ho_ten, ngay_sinh, gioi_tinh, sdt, chuc_vu, ngay_vao_lam, trang_thai). |
| ├── `tai_khoan.py` | Lớp `TaiKhoan` với mã hóa PBKDF2-HMAC-SHA256 kết hợp Salt riêng, phân quyền Admin/Nhân viên. |
| ├── `dat_phong.py` | Lớp `DatPhong` lưu trữ thông tin phiếu đặt trước. |
| ├── `luu_tru.py` | Lớp `LuuTru` quản lý lượt ở thực tế từ lúc Check-in đến lúc Check-out. |
| ├── `dich_vu.py` | Lớp `DichVu` và `SuDungDichVu` quản lý danh mục và lịch sử gọi dịch vụ. |
| └── `hoa_don.py` | Lớp `HoaDon` và `ThanhToan` quản lý tính tiền và các giao dịch thanh toán. |
| **`xu_ly/`** | Lớp dịch vụ nghiệp vụ (Service Layer) |
| ├── `xu_ly_dang_nhap.py` | Xác thực tài khoản, kiểm tra mật khẩu, phân quyền người dùng. |
| ├── `xu_ly_phong.py` | CRUD phòng và loại phòng, ràng buộc không xóa phòng đang ở/đặt trước. |
| ├── `xu_ly_khach_hang.py` | CRUD khách hàng, kiểm tra trùng SĐT/CCCD, tra cứu lịch sử giao dịch. |
| ├── `xu_ly_dat_phong.py` | Thuật toán kiểm tra phòng khả dụng, chống trùng lịch, tính giá dự kiến. |
| ├── `xu_ly_luu_tru.py` | Nghiệp vụ Check-in (chống nhận 2 lần) và Check-out (tính tiền, khấu trừ cọc). |
| ├── `xu_ly_dich_vu.py` | Quản lý dịch vụ, gọi dịch vụ lưu cứng đơn giá thời điểm. |
| ├── `xu_ly_hoa_don.py` | Quản lý hóa đơn, nộp tiền bổ sung đợt sau, lấy chi tiết hóa đơn. |
| ├── `xu_ly_nhan_vien.py` | Quản lý nhân viên, tạo tài khoản, khóa/mở khóa tài khoản (Admin). |
| └── `xu_ly_thong_ke.py` | Tính toán chỉ số KPI, tỷ lệ lấp đầy, doanh thu theo tháng, cơ cấu dịch vụ. |
| **`luu_tru/`** | Tầng lưu trữ an toàn |
| ├── `doc_ghi_file.py` | Lớp `SafeJSONFile` với cơ chế Atomic Write qua tệp tạm `.tmp` và `os.replace()`. |
| ├── `quan_ly_du_lieu.py` | Lớp `QuanLyDuLieu` làm trung gian bộ đệm In-memory Cache và tự động sinh dữ liệu mẫu lần đầu. |
| └── `sao_luu.py` | Lớp `QuanLySaoLuu` sao lưu toàn bộ file text sang thư mục có dấu thời gian và phục hồi. |
| **`du_lieu/`** | Thư mục chứa 11 tệp `.txt` chuẩn JSON UTF-8 lưu trữ dữ liệu thật. |
| **`tien_ich/`** | Các hàm hỗ trợ định dạng tiền tệ, ngày giờ, sinh mã tự động và kiểm tra dữ liệu đầu vào. |
| **`bao_cao/`** | `xuat_bao_cao.py`: Xuất phiếu in hóa đơn dạng `.txt` và xuất báo cáo bảng tính dạng `.csv`. |
| **`kiem_thu/`** | Bộ kiểm thử tự động 22 ca test với thư viện chuẩn `unittest`. |
| **`tai_lieu/`** | Trọn bộ 14 file Markdown tài liệu hướng dẫn và báo cáo. |
