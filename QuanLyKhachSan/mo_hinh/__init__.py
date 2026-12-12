"""
Package mo_hinh: Chứa các lớp thực thể (Entity) đại diện cho dữ liệu của khách sạn theo mô hình OOP.
"""

from .loai_phong import LoaiPhong
from .phong import Phong
from .khach_hang import KhachHang
from .nhan_vien import NhanVien
from .tai_khoan import TaiKhoan
from .dat_phong import DatPhong
from .luu_tru import LuuTru
from .dich_vu import DichVu, SuDungDichVu
from .hoa_don import HoaDon, ThanhToan

__all__ = [
    "LoaiPhong",
    "Phong",
    "KhachHang",
    "NhanVien",
    "TaiKhoan",
    "DatPhong",
    "LuuTru",
    "DichVu",
    "SuDungDichVu",
    "HoaDon",
    "ThanhToan",
]
