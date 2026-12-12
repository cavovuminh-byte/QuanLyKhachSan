"""
Module xu_ly_thong_ke: Tính toán các chỉ số thống kê, báo cáo doanh thu,
công suất phòng, tỷ lệ lấp đầy và phân tích hoạt động kinh doanh của khách sạn.
"""

from collections import defaultdict
from datetime import datetime, date
from typing import Any, Dict, List, Optional, Tuple
from luu_tru.quan_ly_du_lieu import QuanLyDuLieu
from tien_ich.cau_hinh import (
    TRANG_THAI_PHONG_TRONG,
    TRANG_THAI_PHONG_DANG_SU_DUNG,
    TRANG_THAI_PHONG_CAN_VE_SINH,
    TRANG_THAI_PHONG_BAO_TRI,
    TRANG_THAI_DP_DA_DAT,
    TRANG_THAI_DP_DA_NHAN,
    TRANG_THAI_DP_DA_TRA,
    TRANG_THAI_DP_DA_HUY,
)


class XuLyThongKe:
    """
    Lớp xử lý báo cáo thống kê phòng, khách hàng và doanh thu khách sạn.
    """

    def __init__(self, quan_ly_du_lieu: QuanLyDuLieu):
        self.ql = quan_ly_du_lieu

    def thong_ke_tong_quan_dashboard(self) -> Dict[str, Any]:
        """
        Lấy các chỉ số tóm tắt nhanh phục vụ trang Dashboard chính.
        """
        tong_phong = len(self.ql.ds_phong)
        phong_trong = sum(1 for p in self.ql.ds_phong.values() if p.trang_thai == TRANG_THAI_PHONG_TRONG)
        phong_dang_o = sum(1 for p in self.ql.ds_phong.values() if p.trang_thai == TRANG_THAI_PHONG_DANG_SU_DUNG)
        phong_ve_sinh = sum(1 for p in self.ql.ds_phong.values() if p.trang_thai == TRANG_THAI_PHONG_CAN_VE_SINH)
        phong_bao_tri = sum(1 for p in self.ql.ds_phong.values() if p.trang_thai == TRANG_THAI_PHONG_BAO_TRI)

        ty_le_lap_day = (phong_dang_o / tong_phong * 100) if tong_phong > 0 else 0.0

        # Tổng thực thu từ lịch sử thanh toán thực tế (không cộng trùng)
        tong_thuc_thu = sum(tt.so_tien for tt in self.ql.ds_thanh_toan.values())

        # Tổng hóa đơn đã lập
        tong_doanh_thu_ghi_nhan = sum(hd.tong_cong for hd in self.ql.ds_hoa_don.values())
        tong_con_no = sum(hd.con_lai for hd in self.ql.ds_hoa_don.values())

        return {
            "tong_phong": tong_phong,
            "phong_trong": phong_trong,
            "phong_dang_o": phong_dang_o,
            "phong_ve_sinh": phong_ve_sinh,
            "phong_bao_tri": phong_bao_tri,
            "ty_le_lap_day": round(ty_le_lap_day, 1),
            "tong_khach_hang": len(self.ql.ds_khach_hang),
            "tong_thuc_thu": tong_thuc_thu,
            "tong_doanh_thu_ghi_nhan": tong_doanh_thu_ghi_nhan,
            "tong_con_no": tong_con_no,
            "tong_dat_phong": len(self.ql.ds_dat_phong)
        }

    def thong_ke_khach_hang(self) -> Dict[str, int]:
        """
        Thống kê các chỉ số về khách hàng và tình hình đặt phòng:
        - Tổng khách hàng
        - Lượt đặt phòng
        - Lượt nhận phòng
        - Lượt hủy phòng
        """
        tong_khach = len(self.ql.ds_khach_hang)
        luot_dat = len(self.ql.ds_dat_phong)
        luot_nhan = sum(1 for dp in self.ql.ds_dat_phong.values() if dp.trang_thai in (TRANG_THAI_DP_DA_NHAN, TRANG_THAI_DP_DA_TRA))
        luot_huy = sum(1 for dp in self.ql.ds_dat_phong.values() if dp.trang_thai == TRANG_THAI_DP_DA_HUY)

        return {
            "tong_khach_hang": tong_khach,
            "luot_dat_phong": luot_dat,
            "luot_nhan_phong": luot_nhan,
            "luot_huy_phong": luot_huy
        }

    def thong_ke_doanh_thu_theo_khoang_thoi_gian(
        self, tu_ngay: str = "", den_ngay: str = ""
    ) -> Dict[str, Any]:
        """
        Thống kê doanh thu theo khoảng thời gian chỉ định:
        - Tiền phòng
        - Tiền dịch vụ
        - Phụ phí
        - Giảm giá
        - Tổng doanh thu ghi nhận
        - Thực thu (dựa trên ThanhToan thực tế)
        """
        doanh_thu_phong = 0
        doanh_thu_dv = 0
        phu_phi = 0
        giam_gia = 0
        tong_ghi_nhan = 0

        # Lọc theo hóa đơn
        for hd in self.ql.ds_hoa_don.values():
            ngay = hd.ngay_lap[:10]
            if tu_ngay and ngay < tu_ngay:
                continue
            if den_ngay and ngay > den_ngay:
                continue

            doanh_thu_phong += hd.tien_phong
            doanh_thu_dv += hd.tien_dich_vu
            phu_phi += hd.phu_phi
            giam_gia += hd.giam_gia
            tong_ghi_nhan += hd.tong_cong

        # Tính thực thu từ các giao dịch thanh toán trong khoảng thời gian này
        thuc_thu = 0
        for tt in self.ql.ds_thanh_toan.values():
            ngay = tt.thoi_gian[:10]
            if tu_ngay and ngay < tu_ngay:
                continue
            if den_ngay and ngay > den_ngay:
                continue
            thuc_thu += tt.so_tien

        return {
            "tien_phong": doanh_thu_phong,
            "tien_dich_vu": doanh_thu_dv,
            "phu_phi": phu_phi,
            "giam_gia": giam_gia,
            "tong_ghi_nhan": tong_ghi_nhan,
            "thuc_thu": thuc_thu,
        }

    def lay_doanh_thu_theo_12_thang(self, nam: int) -> Tuple[List[str], List[int], List[int]]:
        """
        Tổng hợp doanh thu phòng và doanh thu dịch vụ theo 12 tháng trong năm.

        Trả về:
            Tuple (CacThang: list[str], DoanhThuPhong: list[int], DoanhThuDichVu: list[int]).
        """
        nhan_thang = [f"T{m:02d}" for m in range(1, 13)]
        tien_phong_thang = [0] * 12
        tien_dv_thang = [0] * 12

        for hd in self.ql.ds_hoa_don.values():
            try:
                dt = datetime.strptime(hd.ngay_lap[:10], "%Y-%m-%d")
                if dt.year == nam:
                    thang_idx = dt.month - 1
                    tien_phong_thang[thang_idx] += hd.tien_phong
                    tien_dv_thang[thang_idx] += hd.tien_dich_vu
            except ValueError:
                continue

        return nhan_thang, tien_phong_thang, tien_dv_thang

    def lay_ty_le_doanh_thu_dich_vu(self) -> Dict[str, int]:
        """
        Tổng hợp doanh thu theo từng loại dịch vụ để vẽ biểu đồ tròn cơ cấu dịch vụ.
        """
        doanh_thu_theo_dv = defaultdict(int)
        for sd in self.ql.ds_su_dung_dv.values():
            dv = self.ql.ds_dich_vu.get(sd.ma_dich_vu)
            ten = dv.ten_dich_vu if dv else "Khác"
            doanh_thu_theo_dv[ten] += sd.thanh_tien

        return dict(doanh_thu_theo_dv)
