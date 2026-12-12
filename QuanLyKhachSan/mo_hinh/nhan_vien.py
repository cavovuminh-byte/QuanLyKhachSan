"""
Module nhan_vien: Định nghĩa lớp NhanVien lưu trữ thông tin nhân sự của khách sạn.
"""

from typing import Any, Dict
from tien_ich.cau_hinh import TRANG_THAI_NV_DANG_LAM, TEN_TRANG_THAI_NV


class NhanVien:
    """
    Lớp biểu diễn nhân viên của khách sạn.

    Thuộc tính:
        ma_nhan_vien: Mã nhân viên duy nhất (ví dụ: NV001).
        ho_ten: Họ và tên đầy đủ.
        ngay_sinh: Ngày sinh (YYYY-MM-DD).
        gioi_tinh: Giới tính (Nam, Nữ, Khác).
        so_dien_thoai: Số điện thoại liên lạc.
        chuc_vu: Vị trí công tác (Lễ tân, Quản lý, Kế toán, Buồng phòng...).
        ngay_vao_lam: Ngày bắt đầu làm việc (YYYY-MM-DD).
        trang_thai: Trạng thái lao động (dang_lam, nghi_viec).
    """

    def __init__(
        self,
        ma_nhan_vien: str,
        ho_ten: str,
        ngay_sinh: str = "",
        gioi_tinh: str = "Nam",
        so_dien_thoai: str = "",
        chuc_vu: str = "Lễ tân",
        ngay_vao_lam: str = "",
        trang_thai: str = TRANG_THAI_NV_DANG_LAM
    ):
        self.ma_nhan_vien = str(ma_nhan_vien).strip()
        self.ho_ten = str(ho_ten).strip()
        self.ngay_sinh = str(ngay_sinh).strip()
        self.gioi_tinh = str(gioi_tinh).strip() or "Nam"
        self.so_dien_thoai = str(so_dien_thoai).strip()
        self.chuc_vu = str(chuc_vu).strip() or "Lễ tân"
        self.ngay_vao_lam = str(ngay_vao_lam).strip()
        self.trang_thai = str(trang_thai).strip() or TRANG_THAI_NV_DANG_LAM

    @property
    def ten_trang_thai(self) -> str:
        """Tên tiếng Việt thân thiện của trạng thái nhân viên."""
        return TEN_TRANG_THAI_NV.get(self.trang_thai, self.trang_thai)

    def to_dict(self) -> Dict[str, Any]:
        """Chuyển đổi thành Dictionary để lưu JSON."""
        return {
            "ma_nhan_vien": self.ma_nhan_vien,
            "ho_ten": self.ho_ten,
            "ngay_sinh": self.ngay_sinh,
            "gioi_tinh": self.gioi_tinh,
            "so_dien_thoai": self.so_dien_thoai,
            "chuc_vu": self.chuc_vu,
            "ngay_vao_lam": self.ngay_vao_lam,
            "trang_thai": self.trang_thai
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "NhanVien":
        """Khởi tạo đối tượng NhanVien từ Dictionary."""
        return cls(
            ma_nhan_vien=data.get("ma_nhan_vien", ""),
            ho_ten=data.get("ho_ten", ""),
            ngay_sinh=data.get("ngay_sinh", ""),
            gioi_tinh=data.get("gioi_tinh", "Nam"),
            so_dien_thoai=data.get("so_dien_thoai", ""),
            chuc_vu=data.get("chuc_vu", "Lễ tân"),
            ngay_vao_lam=data.get("ngay_vao_lam", ""),
            trang_thai=data.get("trang_thai", TRANG_THAI_NV_DANG_LAM)
        )

    def __repr__(self) -> str:
        return f"<NhanVien ma='{self.ma_nhan_vien}' ho_ten='{self.ho_ten}' chuc_vu='{self.chuc_vu}'>"
