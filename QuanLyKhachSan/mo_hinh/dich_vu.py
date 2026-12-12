"""
Module dich_vu: Định nghĩa lớp DichVu và SuDungDichVu quản lý danh mục dịch vụ
và lịch sử gọi dịch vụ của khách theo từng lượt lưu trú.
"""

from typing import Any, Dict
from tien_ich.xu_ly_ngay import lay_thoi_gian_hien_tai_iso


class DichVu:
    """
    Lớp biểu diễn danh mục dịch vụ khách sạn cung cấp (Giặt ủi, Nước ngọt, Ăn sáng...).

    Thuộc tính:
        ma_dich_vu: Mã định danh dịch vụ (ví dụ: DV001).
        ten_dich_vu: Tên dịch vụ (ví dụ: Giặt ủi).
        don_gia: Giá niêm yết hiện tại của dịch vụ (VNĐ).
        don_vi_tinh: Đơn vị tính (chai, lượt, kg, phần...).
        mo_ta: Mô tả chi tiết dịch vụ.
        trang_thai_kinh_doanh: Trạng thái kinh doanh (True: đang bán, False: ngừng bán).
    """

    def __init__(
        self,
        ma_dich_vu: str,
        ten_dich_vu: str,
        don_gia: int,
        don_vi_tinh: str = "lượt",
        mo_ta: str = "",
        trang_thai_kinh_doanh: bool = True
    ):
        self.ma_dich_vu = str(ma_dich_vu).strip()
        self.ten_dich_vu = str(ten_dich_vu).strip()
        self.don_gia = int(don_gia)
        self.don_vi_tinh = str(don_vi_tinh).strip() or "lượt"
        self.mo_ta = str(mo_ta).strip()
        self.trang_thai_kinh_doanh = bool(trang_thai_kinh_doanh)

    def to_dict(self) -> Dict[str, Any]:
        """Chuyển đổi thành Dictionary để lưu JSON."""
        return {
            "ma_dich_vu": self.ma_dich_vu,
            "ten_dich_vu": self.ten_dich_vu,
            "don_gia": self.don_gia,
            "don_vi_tinh": self.don_vi_tinh,
            "mo_ta": self.mo_ta,
            "trang_thai_kinh_doanh": self.trang_thai_kinh_doanh
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DichVu":
        """Khởi tạo đối tượng DichVu từ Dictionary."""
        return cls(
            ma_dich_vu=data.get("ma_dich_vu", ""),
            ten_dich_vu=data.get("ten_dich_vu", ""),
            don_gia=int(data.get("don_gia", 0)),
            don_vi_tinh=data.get("don_vi_tinh", "lượt"),
            mo_ta=data.get("mo_ta", ""),
            trang_thai_kinh_doanh=bool(data.get("trang_thai_kinh_doanh", True))
        )

    def __repr__(self) -> str:
        return f"<DichVu ma='{self.ma_dich_vu}' ten='{self.ten_dich_vu}' gia={self.don_gia}>"


class SuDungDichVu:
    """
    Lớp biểu diễn một lượt sử dụng dịch vụ gắn với một lượt lưu trú của khách.

    Thuộc tính:
        ma_su_dung: Mã phiếu sử dụng dịch vụ duy nhất (ví dụ: SD001).
        ma_luu_tru: Mã lượt lưu trú sử dụng dịch vụ (liên kết LuuTru).
        ma_dich_vu: Mã dịch vụ được gọi (liên kết DichVu).
        so_luong: Số lượng sử dụng.
        don_gia_thoi_diem: Đơn giá tại thời điểm gọi món (tránh bị ảnh hưởng khi giá dịch vụ thay đổi sau này).
        thoi_gian: Thời điểm gọi dịch vụ (YYYY-MM-DD HH:MM:SS).
        thanh_tien: Tổng tiền của phiếu (so_luong * don_gia_thoi_diem).
        ghi_chu: Ghi chú thêm.
    """

    def __init__(
        self,
        ma_su_dung: str,
        ma_luu_tru: str,
        ma_dich_vu: str,
        so_luong: int,
        don_gia_thoi_diem: int,
        thoi_gian: str = "",
        ghi_chu: str = ""
    ):
        self.ma_su_dung = str(ma_su_dung).strip()
        self.ma_luu_tru = str(ma_luu_tru).strip()
        self.ma_dich_vu = str(ma_dich_vu).strip()
        self.so_luong = max(1, int(so_luong))
        self.don_gia_thoi_diem = int(don_gia_thoi_diem)
        self.thoi_gian = str(thoi_gian).strip() or lay_thoi_gian_hien_tai_iso()
        self.thanh_tien = self.so_luong * self.don_gia_thoi_diem
        self.ghi_chu = str(ghi_chu).strip()

    def to_dict(self) -> Dict[str, Any]:
        """Chuyển đổi thành Dictionary để lưu JSON."""
        return {
            "ma_su_dung": self.ma_su_dung,
            "ma_luu_tru": self.ma_luu_tru,
            "ma_dich_vu": self.ma_dich_vu,
            "so_luong": self.so_luong,
            "don_gia_thoi_diem": self.don_gia_thoi_diem,
            "thoi_gian": self.thoi_gian,
            "thanh_tien": self.thanh_tien,
            "ghi_chu": self.ghi_chu
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SuDungDichVu":
        """Khởi tạo đối tượng SuDungDichVu từ Dictionary."""
        obj = cls(
            ma_su_dung=data.get("ma_su_dung", ""),
            ma_luu_tru=data.get("ma_luu_tru", ""),
            ma_dich_vu=data.get("ma_dich_vu", ""),
            so_luong=int(data.get("so_luong", 1)),
            don_gia_thoi_diem=int(data.get("don_gia_thoi_diem", 0)),
            thoi_gian=data.get("thoi_gian", ""),
            ghi_chu=data.get("ghi_chu", "")
        )
        if "thanh_tien" in data:
            obj.thanh_tien = int(data["thanh_tien"])
        return obj

    def __repr__(self) -> str:
        return f"<SuDungDichVu ma='{self.ma_su_dung}' luu_tru='{self.ma_luu_tru}' thanh_tien={self.thanh_tien}>"
