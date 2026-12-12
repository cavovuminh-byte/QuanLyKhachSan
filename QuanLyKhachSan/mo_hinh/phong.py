"""
Module phong: Định nghĩa lớp Phong đại diện cho từng phòng cụ thể trong khách sạn.
"""

from typing import Any, Dict
from tien_ich.cau_hinh import TRANG_THAI_PHONG_TRONG, TEN_TRANG_THAI_PHONG


class Phong:
    """
    Lớp biểu diễn một phòng cụ thể trong khách sạn.

    Thuộc tính:
        ma_phong: Mã định danh duy nhất (ví dụ: P101).
        so_phong: Số phòng thực tế hiển thị trên cửa (ví dụ: 101, 201).
        ma_loai: Mã loại phòng tham chiếu tới bảng Loại phòng (LP01).
        tang: Tầng vị trí của phòng (1, 2, 3,...).
        don_gia: Đơn giá thuê theo đêm (VNĐ).
        suc_chua: Số khách tối đa của phòng.
        trang_thai: Trạng thái phòng (trong, dang_su_dung, can_ve_sinh, bao_tri).
        ghi_chu: Ghi chú thêm về phòng.
    """

    def __init__(
        self,
        ma_phong: str,
        so_phong: str,
        ma_loai: str,
        tang: int,
        don_gia: int,
        suc_chua: int = 2,
        trang_thai: str = TRANG_THAI_PHONG_TRONG,
        ghi_chu: str = ""
    ):
        self.ma_phong = str(ma_phong).strip()
        self.so_phong = str(so_phong).strip()
        self.ma_loai = str(ma_loai).strip()
        self.tang = int(tang)
        self.don_gia = int(don_gia)
        self.suc_chua = int(suc_chua)
        self.trang_thai = str(trang_thai).strip() or TRANG_THAI_PHONG_TRONG
        self.ghi_chu = str(ghi_chu).strip()

    @property
    def ten_trang_thai(self) -> str:
        """Trả về tên tiếng Việt thân thiện của trạng thái phòng."""
        return TEN_TRANG_THAI_PHONG.get(self.trang_thai, self.trang_thai)

    def to_dict(self) -> Dict[str, Any]:
        """Chuyển đổi thành Dictionary để lưu JSON."""
        return {
            "ma_phong": self.ma_phong,
            "so_phong": self.so_phong,
            "ma_loai": self.ma_loai,
            "tang": self.tang,
            "don_gia": self.don_gia,
            "suc_chua": self.suc_chua,
            "trang_thai": self.trang_thai,
            "ghi_chu": self.ghi_chu
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Phong":
        """Khởi tạo đối tượng Phong từ Dictionary."""
        return cls(
            ma_phong=data.get("ma_phong", ""),
            so_phong=data.get("so_phong", ""),
            ma_loai=data.get("ma_loai", ""),
            tang=int(data.get("tang", 1)),
            don_gia=int(data.get("don_gia", 0)),
            suc_chua=int(data.get("suc_chua", 2)),
            trang_thai=data.get("trang_thai", TRANG_THAI_PHONG_TRONG),
            ghi_chu=data.get("ghi_chu", "")
        )

    def __repr__(self) -> str:
        return f"<Phong ma_phong='{self.ma_phong}' so_phong='{self.so_phong}' trang_thai='{self.trang_thai}'>"
