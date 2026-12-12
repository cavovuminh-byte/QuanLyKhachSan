"""
Module hoa_don: Định nghĩa lớp HoaDon và ThanhToan quản lý thanh toán,
tính toán tiền phòng, tiền dịch vụ, giảm giá, phụ phí và số tiền còn lại.
"""

from typing import Any, Dict
from tien_ich.cau_hinh import TRANG_THAI_HD_CHUA_TT, TEN_TRANG_THAI_HD, TRANG_THAI_HD_DA_TT, TRANG_THAI_HD_MOT_PHAN
from tien_ich.xu_ly_ngay import lay_thoi_gian_hien_tai_iso


class HoaDon:
    """
    Lớp biểu diễn hóa đơn thanh toán tiền phòng và dịch vụ.

    Công thức tính toán:
        TongTien = TienPhong + TienDichVu + PhuPhi - GiamGia
        ConLai = TongTien - DaThanhToan

    Thuộc tính:
        ma_hoa_don: Mã hóa đơn duy nhất (ví dụ: HD001).
        ma_luu_tru: Mã lượt lưu trú tương ứng (liên kết LuuTru).
        ma_khach_hang: Mã khách hàng thanh toán (liên kết KhachHang).
        ngay_lap: Thời điểm lập hóa đơn (YYYY-MM-DD HH:MM:SS).
        tien_phong: Tổng tiền thuê phòng (VNĐ).
        tien_dich_vu: Tổng tiền sử dụng dịch vụ (VNĐ).
        phu_phi: Khoản phụ phí phát sinh (nhận phòng sớm, quá giờ, bồi thường đồ vỡ...).
        giam_gia: Khoản tiền giảm giá hoặc chiết khấu (VNĐ).
        tong_cong: Tổng số tiền phải trả.
        da_thanh_toan: Tổng số tiền khách đã thanh toán (bao gồm cả tiền đặt cọc nếu có).
        con_lai: Số tiền còn lại khách cần nộp.
        trang_thai: Trạng thái hóa đơn (chua_thanh_toan, da_thanh_toan_mot_phan, da_thanh_toan).
        ghi_chu: Ghi chú trên hóa đơn.
    """

    def __init__(
        self,
        ma_hoa_don: str,
        ma_luu_tru: str,
        ma_khach_hang: str,
        ngay_lap: str = "",
        tien_phong: int = 0,
        tien_dich_vu: int = 0,
        phu_phi: int = 0,
        giam_gia: int = 0,
        tong_cong: int = 0,
        da_thanh_toan: int = 0,
        con_lai: int = 0,
        trang_thai: str = "",
        ghi_chu: str = ""
    ):
        self.ma_hoa_don = str(ma_hoa_don).strip()
        self.ma_luu_tru = str(ma_luu_tru).strip()
        self.ma_khach_hang = str(ma_khach_hang).strip()
        self.ngay_lap = str(ngay_lap).strip() or lay_thoi_gian_hien_tai_iso()
        self.tien_phong = int(tien_phong)
        self.tien_dich_vu = int(tien_dich_vu)
        self.phu_phi = int(phu_phi)
        self.giam_gia = int(giam_gia)
        self.da_thanh_toan = int(da_thanh_toan)
        self.ghi_chu = str(ghi_chu).strip()

        # Tính toán lại tổng cộng và số tiền còn lại theo chuẩn nghiệp vụ
        self.tinh_toan_lai()

        if trang_thai:
            self.trang_thai = trang_thai
        else:
            self.cap_nhat_trang_thai()

    def tinh_toan_lai(self) -> None:
        """Tính lại tổng tiền và số tiền còn lại."""
        self.tong_cong = max(0, self.tien_phong + self.tien_dich_vu + self.phu_phi - self.giam_gia)
        self.con_lai = max(0, self.tong_cong - self.da_thanh_toan)
        self.cap_nhat_trang_thai()

    def cap_nhat_trang_thai(self) -> None:
        """Cập nhật trạng thái hóa đơn dựa trên số tiền đã thanh toán."""
        if self.da_thanh_toan >= self.tong_cong and self.tong_cong > 0:
            self.trang_thai = TRANG_THAI_HD_DA_TT
        elif self.da_thanh_toan > 0:
            self.trang_thai = TRANG_THAI_HD_MOT_PHAN
        else:
            self.trang_thai = TRANG_THAI_HD_CHUA_TT

    @property
    def ten_trang_thai(self) -> str:
        """Tên tiếng Việt hiển thị của trạng thái hóa đơn."""
        return TEN_TRANG_THAI_HD.get(self.trang_thai, self.trang_thai)

    def to_dict(self) -> Dict[str, Any]:
        """Chuyển đổi thành Dictionary để lưu JSON."""
        return {
            "ma_hoa_don": self.ma_hoa_don,
            "ma_luu_tru": self.ma_luu_tru,
            "ma_khach_hang": self.ma_khach_hang,
            "ngay_lap": self.ngay_lap,
            "tien_phong": self.tien_phong,
            "tien_dich_vu": self.tien_dich_vu,
            "phu_phi": self.phu_phi,
            "giam_gia": self.giam_gia,
            "tong_cong": self.tong_cong,
            "da_thanh_toan": self.da_thanh_toan,
            "con_lai": self.con_lai,
            "trang_thai": self.trang_thai,
            "ghi_chu": self.ghi_chu
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "HoaDon":
        """Khởi tạo đối tượng HoaDon từ Dictionary."""
        return cls(
            ma_hoa_don=data.get("ma_hoa_don", ""),
            ma_luu_tru=data.get("ma_luu_tru", ""),
            ma_khach_hang=data.get("ma_khach_hang", ""),
            ngay_lap=data.get("ngay_lap", ""),
            tien_phong=int(data.get("tien_phong", 0)),
            tien_dich_vu=int(data.get("tien_dich_vu", 0)),
            phu_phi=int(data.get("phu_phi", 0)),
            giam_gia=int(data.get("giam_gia", 0)),
            tong_cong=int(data.get("tong_cong", 0)),
            da_thanh_toan=int(data.get("da_thanh_toan", 0)),
            con_lai=int(data.get("con_lai", 0)),
            trang_thai=data.get("trang_thai", TRANG_THAI_HD_CHUA_TT),
            ghi_chu=data.get("ghi_chu", "")
        )

    def __repr__(self) -> str:
        return f"<HoaDon ma='{self.ma_hoa_don}' tong={self.tong_cong} con_lai={self.con_lai}>"


class ThanhToan:
    """
    Lớp biểu diễn chi tiết từng lần thanh toán cho hóa đơn (ví dụ: cọc trước, trả khi check-out).

    Thuộc tính:
        ma_thanh_toan: Mã định danh giao dịch thu tiền (ví dụ: TT001).
        ma_hoa_don: Mã hóa đơn liên kết (HD001).
        so_tien: Số tiền thanh toán (VNĐ).
        hinh_thuc: Hình thức (Tiền mặt, Chuyển khoản, Thẻ...).
        thoi_gian: Thời điểm thanh toán (YYYY-MM-DD HH:MM:SS).
        nguoi_thu: Tên hoặc mã nhân viên tiếp nhận tiền.
        ghi_chu: Diễn giải giao dịch.
    """

    def __init__(
        self,
        ma_thanh_toan: str,
        ma_hoa_don: str,
        so_tien: int,
        hinh_thuc: str = "Tiền mặt",
        thoi_gian: str = "",
        nguoi_thu: str = "",
        ghi_chu: str = ""
    ):
        self.ma_thanh_toan = str(ma_thanh_toan).strip()
        self.ma_hoa_don = str(ma_hoa_don).strip()
        self.so_tien = int(so_tien)
        self.hinh_thuc = str(hinh_thuc).strip() or "Tiền mặt"
        self.thoi_gian = str(thoi_gian).strip() or lay_thoi_gian_hien_tai_iso()
        self.nguoi_thu = str(nguoi_thu).strip()
        self.ghi_chu = str(ghi_chu).strip()

    def to_dict(self) -> Dict[str, Any]:
        """Chuyển đổi thành Dictionary để lưu JSON."""
        return {
            "ma_thanh_toan": self.ma_thanh_toan,
            "ma_hoa_don": self.ma_hoa_don,
            "so_tien": self.so_tien,
            "hinh_thuc": self.hinh_thuc,
            "thoi_gian": self.thoi_gian,
            "nguoi_thu": self.nguoi_thu,
            "ghi_chu": self.ghi_chu
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ThanhToan":
        """Khởi tạo đối tượng ThanhToan từ Dictionary."""
        return cls(
            ma_thanh_toan=data.get("ma_thanh_toan", ""),
            ma_hoa_don=data.get("ma_hoa_don", ""),
            so_tien=int(data.get("so_tien", 0)),
            hinh_thuc=data.get("hinh_thuc", "Tiền mặt"),
            thoi_gian=data.get("thoi_gian", ""),
            nguoi_thu=data.get("nguoi_thu", ""),
            ghi_chu=data.get("ghi_chu", "")
        )

    def __repr__(self) -> str:
        return f"<ThanhToan ma='{self.ma_thanh_toan}' hoa_don='{self.ma_hoa_don}' so_tien={self.so_tien}>"
