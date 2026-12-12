"""
Module luu_tru: Định nghĩa lớp LuuTru quản lý quá trình khách lưu trú thực tế tại phòng từ lúc Check-in đến Check-out.
"""

from typing import Any, Dict
from tien_ich.cau_hinh import TRANG_THAI_LT_DANG_O, TEN_TRANG_THAI_LT
from tien_ich.xu_ly_ngay import lay_thoi_gian_hien_tai_iso


class LuuTru:
    """
    Lớp biểu diễn lượt lưu trú thực tế của khách hàng tại khách sạn.

    Thuộc tính:
        ma_luu_tru: Mã lưu trú duy nhất (ví dụ: LT001).
        ma_dat_phong: Mã đặt phòng gốc (nếu có đặt trước, nếu vãng lai thì để rỗng).
        ma_phong: Mã phòng khách đang lưu trú.
        ma_khach_hang: Mã khách hàng đại diện lưu trú.
        thoi_gian_nhan_thuc_te: Thời điểm khách thực hiện Check-in (YYYY-MM-DD HH:MM:SS).
        thoi_gian_tra_thuc_te: Thời điểm khách Check-out (để rỗng nếu đang ở).
        trang_thai: Trạng thái lưu trú (dang_o, da_tra).
        ghi_chu: Ghi chú trong quá trình lưu trú.
    """

    def __init__(
        self,
        ma_luu_tru: str,
        ma_phong: str,
        ma_khach_hang: str,
        ma_dat_phong: str = "",
        thoi_gian_nhan_thuc_te: str = "",
        thoi_gian_tra_thuc_te: str = "",
        trang_thai: str = TRANG_THAI_LT_DANG_O,
        ghi_chu: str = ""
    ):
        self.ma_luu_tru = str(ma_luu_tru).strip()
        self.ma_phong = str(ma_phong).strip()
        self.ma_khach_hang = str(ma_khach_hang).strip()
        self.ma_dat_phong = str(ma_dat_phong).strip()
        self.thoi_gian_nhan_thuc_te = str(thoi_gian_nhan_thuc_te).strip() or lay_thoi_gian_hien_tai_iso()
        self.thoi_gian_tra_thuc_te = str(thoi_gian_tra_thuc_te).strip()
        self.trang_thai = str(trang_thai).strip() or TRANG_THAI_LT_DANG_O
        self.ghi_chu = str(ghi_chu).strip()

    @property
    def ten_trang_thai(self) -> str:
        """Tên tiếng Việt của trạng thái lưu trú."""
        return TEN_TRANG_THAI_LT.get(self.trang_thai, self.trang_thai)

    def to_dict(self) -> Dict[str, Any]:
        """Chuyển đổi thành Dictionary để lưu JSON."""
        return {
            "ma_luu_tru": self.ma_luu_tru,
            "ma_phong": self.ma_phong,
            "ma_khach_hang": self.ma_khach_hang,
            "ma_dat_phong": self.ma_dat_phong,
            "thoi_gian_nhan_thuc_te": self.thoi_gian_nhan_thuc_te,
            "thoi_gian_tra_thuc_te": self.thoi_gian_tra_thuc_te,
            "trang_thai": self.trang_thai,
            "ghi_chu": self.ghi_chu
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LuuTru":
        """Khởi tạo đối tượng LuuTru từ Dictionary."""
        return cls(
            ma_luu_tru=data.get("ma_luu_tru", ""),
            ma_phong=data.get("ma_phong", ""),
            ma_khach_hang=data.get("ma_khach_hang", ""),
            ma_dat_phong=data.get("ma_dat_phong", ""),
            thoi_gian_nhan_thuc_te=data.get("thoi_gian_nhan_thuc_te", ""),
            thoi_gian_tra_thuc_te=data.get("thoi_gian_tra_thuc_te", ""),
            trang_thai=data.get("trang_thai", TRANG_THAI_LT_DANG_O),
            ghi_chu=data.get("ghi_chu", "")
        )

    def __repr__(self) -> str:
        return f"<LuuTru ma='{self.ma_luu_tru}' phong='{self.ma_phong}' trang_thai='{self.trang_thai}'>"
