"""
Trình khởi chạy nhanh từ thư mục gốc QLKS.
Tự động chuyển tiếp vào QuanLyKhachSan/main.py.
"""

import sys
from pathlib import Path

thu_muc_du_an = Path(__file__).resolve().parent / "QuanLyKhachSan"
if str(thu_muc_du_an) not in sys.path:
    sys.path.insert(0, str(thu_muc_du_an))

from main import UngDungKhachSan

if __name__ == "__main__":
    app = UngDungKhachSan()
    app.chay()
