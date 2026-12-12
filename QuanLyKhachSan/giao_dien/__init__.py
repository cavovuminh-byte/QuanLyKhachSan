"""
Package giao_dien: Chứa toàn bộ giao diện người dùng của ứng dụng Quản lý Khách sạn,
được phát triển bằng CustomTkinter và Tkinter.
"""

from .dang_nhap import CuaSoDangNhap
from .trang_chu import CuaSoChinh

__all__ = [
    "CuaSoDangNhap",
    "CuaSoChinh",
]
