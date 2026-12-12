# TÀI LIỆU 05: HƯỚNG DẪN CÀI ĐẶT VÀ CẤU HÌNH MÔI TRƯỜNG PYCHARM

## 1. YÊU CẦU HỆ THỐNG
- **Hệ điều hành:** Windows 10 hoặc Windows 11 (hỗ trợ cả 32-bit và 64-bit).
- **Python:** Phiên bản Python 3.10 trở lên (khuyên dùng Python 3.11, 3.12 hoặc 3.13).
- **IDE:** JetBrains PyCharm (Bản Community miễn phí hoặc Professional).

---

## 2. QUY TRÌNH CÀI ĐẶT TỪNG BƯỚC BẰNG PYCHARM

### Bước 1: Tải và cài đặt Python (Nếu máy chưa có)
1. Truy cập trang chủ: [https://www.python.org/downloads/](https://www.python.org/downloads/)
2. Tải bản cài đặt cho Windows (ví dụ Python 3.12 hoặc 3.13).
3. **Lưu ý quan trọng khi cài:** Tích chọn ô vuông **"Add python.exe to PATH"** trước khi bấm **Install Now**.

### Bước 2: Mở dự án trong PyCharm
1. Khởi động PyCharm.
2. Chọn **Open** (hoặc vào menu `File` -> `Open...`).
3. Điều hướng và chọn thư mục dự án `QuanLyKhachSan` (hoặc thư mục gốc `QLKS`).
4. Bấm **OK** để PyCharm tải toàn bộ cấu trúc dự án.

### Bước 3: Cấu hình Python Interpreter trong PyCharm
1. Vào menu `File` -> `Settings` (hoặc bấm tổ hợp phím `Ctrl + Alt + S`).
2. Tìm đến mục: **Project: QuanLyKhachSan** -> **Python Interpreter**.
3. Bấm vào nút **Add Interpreter** -> **Add Local Interpreter...**
4. Chọn **Virtualenv Environment** -> **New** (hoặc chọn đường dẫn Python cài sẵn trên máy tại **System Interpreter**).
5. Bấm **OK** và đợi PyCharm index môi trường.

### Bước 4: Cài đặt các thư viện bắt buộc
1. Mở cửa sổ dòng lệnh **Terminal** tích hợp sẵn ở cạnh dưới của PyCharm.
2. Chạy lệnh cài đặt tự động từ tệp `requirements.txt`:
```bash
python -m pip install -r requirements.txt
```
3. Quá trình tải các gói `customtkinter`, `pillow`, `matplotlib` sẽ hoàn tất trong vài giây.

### Bước 5: Khởi động chương trình
1. Trong khung cây thư mục bên trái của PyCharm, tìm đến tệp `main.py`.
2. Nhấp chuột phải vào `main.py` và chọn **Run 'main'** (hoặc phím tắt `Ctrl + Shift + F10`).
3. Cửa sổ đăng nhập xuất hiện ngay giữa màn hình.

---

## 3. XỬ LÝ CÁC LỖI THƯỜNG GẶP KHI CÀI ĐẶT

### Lỗi 1: `ModuleNotFoundError: No module named 'customtkinter'`
- **Nguyên nhân:** Chưa cài đặt thư viện vào đúng môi trường Python Interpreter mà PyCharm đang dùng.
- **Cách khắc phục:** Kiểm tra lại góc dưới bên phải PyCharm xem đang chọn Interpreter nào, sau đó mở Terminal trong PyCharm và gõ lại:
  `python -m pip install customtkinter pillow matplotlib`

### Lỗi 2: Giao diện chữ bị mờ trên màn hình độ phân giải cao (High DPI)
- **Nguyên nhân:** Tính năng DPI Scaling của Windows.
- **Cách khắc phục:** CustomTkinter đã tự động xử lý DPI Scaling. Bạn có thể điều chỉnh độ phân giải màn hình về 100% hoặc 125% trong Windows Settings để giao diện hiển thị sắc nét nhất.

### Lỗi 3: Không tìm thấy tệp `phong.txt` hoặc đường dẫn dữ liệu
- **Nguyên nhân:** Chạy chương trình từ một thư mục làm việc lạ.
- **Cách khắc phục:** Hệ thống sử dụng `pathlib.Path(__file__).resolve().parent` để tính toán đường dẫn động tuyệt đối, hoàn toàn độc lập với vị trí chạy lệnh. Đảm bảo bạn không xóa thư mục `du_lieu/`.
