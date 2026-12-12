# TÀI LIỆU 07: GIẢI THÍCH CHI TIẾT MÃ NGUỒN VÀ THUẬT TOÁN

Tài liệu này được biên soạn dành riêng cho sinh viên để hiểu sâu cấu trúc code, cách tổ chức lớp theo OOP và sẵn sàng trả lời các câu hỏi kỹ thuật của giảng viên.

---

## 1. NGUYÊN LÝ LẬP TRÌNH HƯỚNG ĐỐI TƯỢNG (OOP) TRONG DỰ ÁN

### A. Tính đóng gói (Encapsulation)
- Mỗi thực thể trong `mo_hinh/` (như `Phong`, `KhachHang`, `TaiKhoan`, `HoaDon`) đóng gói toàn bộ các thuộc tính dữ liệu và phương thức xử lý nội tại của chính nó.
- Ví dụ trong lớp `TaiKhoan`:
  - Thuộc tính `_bam_mat_khau()` được định nghĩa như một static method nội bộ.
  - Thuật toán băm mật khẩu `PBKDF2-HMAC-SHA256` kèm `salt` được che giấu bên trong lớp. Bên ngoài chỉ gọi `tk.dat_mat_khau(mat_khau_moi)` và `tk.kiem_tra_mat_khau(mat_khau_nhap)`. Mật khẩu dạng thuần (plaintext) không bao giờ bị lộ ra ngoài hay lưu xuống đĩa.

### B. Chuyển đổi trạng thái đối tượng (Object Serialization)
- Mỗi lớp Entity đều có hai phương thức đối xứng:
  - `to_dict() -> dict`: Chuyển đổi trạng thái của đối tượng thành Dictionary để thư viện `json` tuần tự hóa ghi xuống file text.
  - `from_dict(data: dict) -> Entity`: Phương thức Factory Class Method khởi tạo lại đối tượng từ dữ liệu JSON đọc lên từ file.

---

## 2. THUẬT TOÁN QUAN TRỌNG VÀ GIẢI THÍCH MÃ NGUỒN

### Thuật toán 1: Kiểm tra chống chồng lấn thời gian đặt phòng (Date Overlap Detection)
- **Vị trí file:** `QuanLyKhachSan/tien_ich/xu_ly_ngay.py` -> hàm `kiem_tra_chong_lan()`
- **Đoạn mã:**
```python
def kiem_tra_chong_lan(nhan1_iso: str, tra1_iso: str, nhan2_iso: str, tra2_iso: str) -> bool:
    d_nhan1 = chuyen_chuoi_sang_date(nhan1_iso)
    d_tra1 = chuyen_chuoi_sang_date(tra1_iso)
    d_nhan2 = chuyen_chuoi_sang_date(nhan2_iso)
    d_tra2 = chuyen_chuoi_sang_date(tra2_iso)

    return max(d_nhan1, d_nhan2) < min(d_tra1, d_tra2)
```
- **Giải thích thuật toán:**
  - Giả sử có hai khoảng thời gian lưu trú là $[A, B)$ và $[C, D)$.
  - Trong nghiệp vụ khách sạn, khách trả phòng lúc 12:00 ngày $B$ và khách sau có thể nhận phòng lúc 14:00 cùng ngày $B$. Do đó hai khoảng thời gian được mô hình hóa dưới dạng nửa khoảng $[A, B)$ và $[C, D)$.
  - Hai khoảng này giao nhau (chồng lấn) khi và chỉ khi: $\max(A, C) < \min(B, D)$.
  - Nếu điều kiện trên đúng $\rightarrow$ Trùng lịch $\rightarrow$ Từ chối đặt phòng.

### Thuật toán 2: Sinh mã tự động tăng dần (Auto-Increment ID Generator)
- **Vị trí file:** `QuanLyKhachSan/tien_ich/tao_ma.py` -> hàm `sinh_ma_tu_dong()`
- **Đoạn mã:**
```python
def sinh_ma_tu_dong(tien_to: str, danh_sach_ma_hien_tai: Iterable[str], do_dai_so: int = 3) -> str:
    mau_so = re.compile(rf"^{re.escape(tien_to)}(\d+)$")
    so_lon_nhat = 0
    for ma in danh_sach_ma_hien_tai:
        khop = mau_so.match(str(ma).strip())
        if khop:
            so = int(khop.group(1))
            if so > so_lon_nhat:
                so_lon_nhat = so
    return f"{tien_to}{so_lon_nhat + 1:0{do_dai_so}d}"
```
- **Giải thích:** Sử dụng Regular Expression để quét toàn bộ các mã đang tồn tại (ví dụ: `KH001`, `KH005`), bóc tách phần số nguyên, tìm giá trị lớn nhất hiện tại ($5$), sau đó cộng thêm $1$ ($6$) và định dạng với tiền tố kèm số $0$ ở đầu (`KH006`). Không bao giờ bị trùng lặp ngay cả khi có bản ghi bị xóa ở giữa.

### Thuật toán 3: Ghi file an toàn (Atomic File Write Pattern)
- **Vị trí file:** `QuanLyKhachSan/luu_tru/doc_ghi_file.py` -> lớp `SafeJSONFile`
- **Đoạn mã:**
```python
with self._khoa_ghi:
    file_tam = self.duong_dan.with_suffix(".tmp")
    with open(file_tam, "w", encoding="utf-8") as f:
        json.dump(cau_truc_luu, f, ensure_ascii=False, indent=2)
        f.flush()
        os.fsync(f.fileno())
    os.replace(file_tam, self.duong_dan)
```
- **Giải thích:**
  1. Sử dụng `threading.Lock()` để ngăn chặn hai luồng cùng ghi đồng thời.
  2. Ghi dữ liệu ra tệp tạm có đuôi `.tmp`.
  3. Gọi lệnh `f.flush()` và `os.fsync()` để ép hệ điều hành ghi toàn bộ dữ liệu từ bộ đệm RAM xuống trực tiếp phiến đĩa vật lý.
  4. Dùng lệnh `os.replace()` để thay thế tệp cũ bằng tệp tạm. Trong các hệ điều hành Windows và POSIX, thao tác `replace` này là một lời gọi hệ thống nguyên tử (Atomic Operation): tệp hoặc chuyển đổi hoàn tất 100%, hoặc giữ nguyên trạng thái cũ, không bao giờ rơi vào trạng thái tệp bị cắt cụt hay hỏng giữa chừng.

### Thuật toán 4: Chống nhận phòng hai lần và khấu trừ cọc
- **Vị trí file:** `QuanLyKhachSan/xu_ly/xu_ly_luu_tru.py`
- Khi nhận phòng, kiểm tra `dp.trang_thai == TRANG_THAI_DP_DA_DAT`. Nếu trạng thái là `da_nhan`, hàm trả về `False` ngay lập tức.
- Khi thanh toán trả phòng:
```python
tong_cong = max(0, tien_phong + tien_dich_vu + phu_phi - giam_gia)
tong_da_tra = tien_coc + int(so_tien_thanh_toan_them)
con_lai = max(0, tong_cong - tong_da_tra)
```
- Số tiền đặt cọc `tien_coc` được cộng vào `da_thanh_toan` và trừ trực tiếp khỏi `tong_cong`, đồng thời lưu thành 1 phiếu thu mang hình thức `"Tiền cọc trước"`, đảm bảo minh bạch dòng tiền và không bị cộng trùng.
