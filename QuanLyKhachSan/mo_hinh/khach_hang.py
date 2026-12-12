"""
Module khach_hang: Định nghĩa lớp KhachHang quản lý thông tin khách lưu trú.
"""

from typing import Any, Dict


class KhachHang:
    """
    Lớp biểu diễn khách hàng của khách sạn.

    Thuộc tính:
        ma_khach_hang: Mã định danh duy nhất (ví dụ: KH001).
        ho_ten: Họ và tên đầy đủ của khách.
        so_dien_thoai: Số điện thoại liên hệ.
        email: Địa chỉ hòm thư điện tử.
        cccd: Số Căn cước công dân/CMND hoặc số Hộ chiếu.
        dia_chi: Địa chỉ thường trú hoặc nơi cư ngụ.
        ghi_chu: Ghi chú đặc biệt về khách (khách VIP, dị ứng, sở thích...).
    """

    def __init__(
        self,
        ma_khach_hang: str,
        ho_ten: str,
        so_dien_thoai: str,
        email: str = "",
        cccd: str = "",
        dia_chi: str = "",
        ghi_chu: str = ""
    ):
        self.ma_khach_hang = str(ma_khach_hang).strip()
        self.ho_ten = str(ho_ten).strip()
        self.so_dien_thoai = str(so_dien_thoai).strip()
        self.email = str(email).strip()
        self.cccd = str(cccd).strip()
        self.dia_chi = str(dia_chi).strip()
        self.ghi_chu = str(ghi_chu).strip()

    def to_dict(self) -> Dict[str, Any]:
        """Chuyển đổi thành Dictionary để lưu JSON."""
        return {
            "ma_khach_hang": self.ma_khach_hang,
            "ho_ten": self.ho_ten,
            "so_dien_thoai": self.so_dien_thoai,
            "email": self.email,
            "cccd": self.cccd,
            "dia_chi": self.dia_chi,
            "ghi_chu": self.ghi_chu
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "KhachHang":
        """Khởi tạo đối tượng KhachHang từ Dictionary."""
        return cls(
            ma_khach_hang=data.get("ma_khach_hang", ""),
            ho_ten=data.get("ho_ten", ""),
            so_dien_thoai=data.get("so_dien_thoai", ""),
            email=data.get("email", ""),
            cccd=data.get("cccd", ""),
            dia_chi=data.get("dia_chi", ""),
            ghi_chu=data.get("ghi_chu", "")
        )

    def __repr__(self) -> str:
        return f"<KhachHang ma='{self.ma_khach_hang}' ho_ten='{self.ho_ten}'>"
