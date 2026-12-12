"""
Module loai_phong: Định nghĩa lớp LoaiPhong biểu diễn danh mục loại phòng (Standard, Deluxe, Suite,...).
"""

from typing import Any, Dict


class LoaiPhong:
    """
    Lớp biểu diễn loại phòng trong khách sạn.

    Thuộc tính:
        ma_loai: Mã loại phòng duy nhất (ví dụ: LP01).
        ten_loai: Tên hiển thị của loại phòng (ví dụ: Standard, Deluxe).
        don_gia_co_ban: Đơn giá phòng theo ngày/đêm (VNĐ).
        so_nguoi_toi_da: Sức chứa tối đa của loại phòng này.
        mo_ta: Mô tả chi tiết trang thiết bị hoặc đặc điểm loại phòng.
    """

    def __init__(
        self,
        ma_loai: str,
        ten_loai: str,
        don_gia_co_ban: int,
        so_nguoi_toi_da: int = 2,
        mo_ta: str = ""
    ):
        self.ma_loai = str(ma_loai).strip()
        self.ten_loai = str(ten_loai).strip()
        self.don_gia_co_ban = int(don_gia_co_ban)
        self.so_nguoi_toi_da = int(so_nguoi_toi_da)
        self.mo_ta = str(mo_ta).strip()

    def to_dict(self) -> Dict[str, Any]:
        """
        Chuyển đổi đối tượng LoaiPhong thành Dictionary để lưu file JSON.

        Trả về:
            Dictionary chứa các thuộc tính của đối tượng.
        """
        return {
            "ma_loai": self.ma_loai,
            "ten_loai": self.ten_loai,
            "don_gia_co_ban": self.don_gia_co_ban,
            "so_nguoi_toi_da": self.so_nguoi_toi_da,
            "mo_ta": self.mo_ta
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LoaiPhong":
        """
        Khởi tạo đối tượng LoaiPhong từ Dictionary đọc từ file JSON.

        Tham số:
            data: Dictionary chứa dữ liệu loại phòng.

        Trả về:
            Đối tượng LoaiPhong.
        """
        return cls(
            ma_loai=data.get("ma_loai", ""),
            ten_loai=data.get("ten_loai", ""),
            don_gia_co_ban=int(data.get("don_gia_co_ban", 0)),
            so_nguoi_toi_da=int(data.get("so_nguoi_toi_da", 2)),
            mo_ta=data.get("mo_ta", "")
        )

    def __repr__(self) -> str:
        return f"<LoaiPhong ma_loai='{self.ma_loai}' ten_loai='{self.ten_loai}'>"
