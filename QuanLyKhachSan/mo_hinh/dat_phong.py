"""
Module dat_phong: Định nghĩa lớp DatPhong lưu thông tin phiếu đặt phòng của khách hàng.
"""

from typing import Any, Dict
from tien_ich.cau_hinh import TRANG_THAI_DP_DA_DAT, TEN_TRANG_THAI_DP
from tien_ich.xu_ly_ngay import lay_thoi_gian_hien_tai_iso


class DatPhong:
    """
    Lớp biểu diễn phiếu đặt phòng trước.

    Thuộc tính:
        ma_dat_phong: Mã đặt phòng duy nhất (ví dụ: DP001).
        ma_khach_hang: Mã khách hàng đặt phòng (liên kết KhachHang).
        ma_phong: Mã phòng được đặt (liên kết Phong).
        ngay_nhan_du_kien: Ngày dự kiến nhận phòng (YYYY-MM-DD).
        ngay_tra_du_kien: Ngày dự kiến trả phòng (YYYY-MM-DD).
        so_luong_khach: Số lượng người ở dự kiến.
        gia_du_kien: Tổng tiền phòng ước tính (VNĐ).
        tien_dat_coc: Số tiền khách đã thanh toán đặt cọc (VNĐ).
        trang_thai: Trạng thái đặt phòng (da_dat, da_nhan, da_tra, da_huy).
        ghi_chu: Yêu cầu đặc biệt của khách.
        ngay_tao: Thời điểm tạo phiếu đặt phòng.
    """

    def __init__(
        self,
        ma_dat_phong: str,
        ma_khach_hang: str,
        ma_phong: str,
        ngay_nhan_du_kien: str,
        ngay_tra_du_kien: str,
        so_luong_khach: int = 1,
        gia_du_kien: int = 0,
        tien_dat_coc: int = 0,
        trang_thai: str = TRANG_THAI_DP_DA_DAT,
        ghi_chu: str = "",
        ngay_tao: str = ""
    ):
        self.ma_dat_phong = str(ma_dat_phong).strip()
        self.ma_khach_hang = str(ma_khach_hang).strip()
        self.ma_phong = str(ma_phong).strip()
        self.ngay_nhan_du_kien = str(ngay_nhan_du_kien).strip()
        self.ngay_tra_du_kien = str(ngay_tra_du_kien).strip()
        self.so_luong_khach = int(so_luong_khach)
        self.gia_du_kien = int(gia_du_kien)
        self.tien_dat_coc = int(tien_dat_coc)
        self.trang_thai = str(trang_thai).strip() or TRANG_THAI_DP_DA_DAT
        self.ghi_chu = str(ghi_chu).strip()
        self.ngay_tao = str(ngay_tao).strip() or lay_thoi_gian_hien_tai_iso()

    @property
    def ten_trang_thai(self) -> str:
        """Tên tiếng Việt hiển thị của trạng thái đặt phòng."""
        return TEN_TRANG_THAI_DP.get(self.trang_thai, self.trang_thai)

    def to_dict(self) -> Dict[str, Any]:
        """Chuyển đổi thành Dictionary để lưu JSON."""
        return {
            "ma_dat_phong": self.ma_dat_phong,
            "ma_khach_hang": self.ma_khach_hang,
            "ma_phong": self.ma_phong,
            "ngay_nhan_du_kien": self.ngay_nhan_du_kien,
            "ngay_tra_du_kien": self.ngay_tra_du_kien,
            "so_luong_khach": self.so_luong_khach,
            "gia_du_kien": self.gia_du_kien,
            "tien_dat_coc": self.tien_dat_coc,
            "trang_thai": self.trang_thai,
            "ghi_chu": self.ghi_chu,
            "ngay_tao": self.ngay_tao
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DatPhong":
        """Khởi tạo đối tượng DatPhong từ Dictionary."""
        return cls(
            ma_dat_phong=data.get("ma_dat_phong", ""),
            ma_khach_hang=data.get("ma_khach_hang", ""),
            ma_phong=data.get("ma_phong", ""),
            ngay_nhan_du_kien=data.get("ngay_nhan_du_kien", ""),
            ngay_tra_du_kien=data.get("ngay_tra_du_kien", ""),
            so_luong_khach=int(data.get("so_luong_khach", 1)),
            gia_du_kien=int(data.get("gia_du_kien", 0)),
            tien_dat_coc=int(data.get("tien_dat_coc", 0)),
            trang_thai=data.get("trang_thai", TRANG_THAI_DP_DA_DAT),
            ghi_chu=data.get("ghi_chu", ""),
            ngay_tao=data.get("ngay_tao", "")
        )

    def __repr__(self) -> str:
        return f"<DatPhong ma='{self.ma_dat_phong}' phong='{self.ma_phong}' trang_thai='{self.trang_thai}'>"
