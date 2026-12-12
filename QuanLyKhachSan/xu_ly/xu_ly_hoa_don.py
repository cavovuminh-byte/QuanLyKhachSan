"""
Module xu_ly_hoa_don: Quản lý nghiệp vụ lập hóa đơn, theo dõi thanh toán từng đợt,
chống cộng trùng tiền đặt cọc và xuất hóa đơn văn bản.
"""

from typing import Any, Dict, List, Optional, Tuple
from luu_tru.quan_ly_du_lieu import QuanLyDuLieu
from mo_hinh.hoa_don import HoaDon, ThanhToan
from tien_ich.cau_hinh import TRANG_THAI_HD_DA_TT
from tien_ich.tao_ma import sinh_ma_tu_dong
from tien_ich.xu_ly_ngay import lay_thoi_gian_hien_tai_iso


class XuLyHoaDon:
    """
    Lớp xử lý nghiệp vụ thanh toán hóa đơn và quản lý các giao dịch tài chính.
    """

    def __init__(self, quan_ly_du_lieu: QuanLyDuLieu):
        self.ql = quan_ly_du_lieu

    def lay_danh_sach_hoa_don(self) -> List[HoaDon]:
        """Lấy danh sách tất cả các hóa đơn trong hệ thống."""
        return sorted(list(self.ql.ds_hoa_don.values()), key=lambda x: x.ngay_lap, reverse=True)

    def lay_hoa_don_theo_ma(self, ma_hoa_don: str) -> Optional[HoaDon]:
        """Tìm hóa đơn theo mã."""
        return self.ql.ds_hoa_don.get(ma_hoa_don)

    def lay_chi_tiet_hoa_don(self, ma_hoa_don: str) -> Optional[Dict[str, Any]]:
        """
        Lấy thông tin đầy đủ của một hóa đơn bao gồm thông tin phòng, khách hàng,
        chi tiết dịch vụ và lịch sử các đợt thanh toán.
        """
        hd = self.ql.ds_hoa_don.get(ma_hoa_don)
        if not hd:
            return None

        khach_hang = self.ql.ds_khach_hang.get(hd.ma_khach_hang)
        luu_tru = self.ql.ds_luu_tru.get(hd.ma_luu_tru)
        phong = self.ql.ds_phong.get(luu_tru.ma_phong) if luu_tru else None

        # Dịch vụ đã dùng
        ds_su_dung = [sd for sd in self.ql.ds_su_dung_dv.values() if sd.ma_luu_tru == hd.ma_luu_tru]
        chi_tiet_dv = []
        for sd in ds_su_dung:
            dv = self.ql.ds_dich_vu.get(sd.ma_dich_vu)
            chi_tiet_dv.append({
                "ten_dich_vu": dv.ten_dich_vu if dv else sd.ma_dich_vu,
                "so_luong": sd.so_luong,
                "don_vi_tinh": dv.don_vi_tinh if dv else "lượt",
                "don_gia": sd.don_gia_thoi_diem,
                "thanh_tien": sd.thanh_tien,
                "thoi_gian": sd.thoi_gian
            })

        # Lịch sử thanh toán
        ds_thanh_toan = [tt for tt in self.ql.ds_thanh_toan.values() if tt.ma_hoa_don == ma_hoa_don]

        return {
            "hoa_don": hd,
            "khach_hang": khach_hang,
            "luu_tru": luu_tru,
            "phong": phong,
            "dich_vu": chi_tiet_dv,
            "thanh_toan": sorted(ds_thanh_toan, key=lambda x: x.thoi_gian)
        }

    def ghi_nhan_thanh_toan_bo_sung(
        self,
        ma_hoa_don: str,
        so_tien: int,
        hinh_thuc: str = "Tiền mặt",
        nguoi_thu: str = "Lễ tân",
        ghi_chu: str = ""
    ) -> Tuple[bool, str, Optional[ThanhToan]]:
        """
        Ghi nhận một đợt thanh toán bổ sung cho hóa đơn chưa thanh toán đủ.

        Tham số:
            ma_hoa_don: Mã hóa đơn cần nộp tiền.
            so_tien: Số tiền khách nộp thêm (VNĐ).
            hinh_thuc: Phương thức thu (Tiền mặt, Chuyển khoản...).
            nguoi_thu: Người thực hiện thu.
            ghi_chu: Diễn giải.
        """
        if ma_hoa_don not in self.ql.ds_hoa_don:
            return False, "Không tìm thấy hóa đơn.", None

        hd = self.ql.ds_hoa_don[ma_hoa_don]
        if hd.trang_thai == TRANG_THAI_HD_DA_TT:
            return False, "Hóa đơn này đã được thanh toán hoàn tất.", None

        if so_tien <= 0:
            return False, "Số tiền thanh toán phải lớn hơn 0.", None

        if so_tien > hd.con_lai:
            return False, f"Số tiền nộp ({so_tien:,} VNĐ) vượt quá số tiền còn nợ ({hd.con_lai:,} VNĐ).", None

        ma_tt = sinh_ma_tu_dong("TT", self.ql.ds_thanh_toan.keys(), 3)
        tt = ThanhToan(
            ma_thanh_toan=ma_tt,
            ma_hoa_don=ma_hoa_don,
            so_tien=int(so_tien),
            hinh_thuc=hinh_thuc,
            thoi_gian=lay_thoi_gian_hien_tai_iso(),
            nguoi_thu=nguoi_thu,
            ghi_chu=ghi_chu
        )

        hd.da_thanh_toan += int(so_tien)
        hd.tinh_toan_lai()

        self.ql.ds_thanh_toan[ma_tt] = tt
        self.ql.luu_hoa_don()
        self.ql.luu_thanh_toan()

        return True, f"Thanh toán thành công {so_tien:,} VNĐ cho hóa đơn {ma_hoa_don}!", tt

    def tim_kiem_hoa_don(self, tu_khoa: str = "", trang_thai: str = "", tu_ngay: str = "", den_ngay: str = "") -> List[HoaDon]:
        """
        Tìm kiếm và lọc hóa đơn theo mã, tên khách hàng, số điện thoại, trạng thái và khoảng ngày lập.
        """
        ket_qua = []
        tk = tu_khoa.strip().lower()

        for hd in self.ql.ds_hoa_don.values():
            if trang_thai and hd.trang_thai != trang_thai:
                continue

            # Lọc theo khoảng ngày (YYYY-MM-DD)
            ngay_lap = hd.ngay_lap[:10]
            if tu_ngay and ngay_lap < tu_ngay:
                continue
            if den_ngay and ngay_lap > den_ngay:
                continue

            if tk:
                khach = self.ql.ds_khach_hang.get(hd.ma_khach_hang)
                ten_khach = khach.ho_ten.lower() if khach else ""
                sdt = khach.so_dien_thoai if khach else ""

                if tk not in hd.ma_hoa_don.lower() and tk not in ten_khach and tk not in sdt:
                    continue

            ket_qua.append(hd)

        return sorted(ket_qua, key=lambda x: x.ngay_lap, reverse=True)
