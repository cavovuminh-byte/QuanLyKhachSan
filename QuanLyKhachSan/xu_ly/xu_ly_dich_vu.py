"""
Module xu_ly_dich_vu: Quản lý danh mục dịch vụ khách sạn và ghi nhận
việc sử dụng dịch vụ trong quá trình khách lưu trú.
"""

from typing import Any, Dict, List, Optional, Tuple
from luu_tru.quan_ly_du_lieu import QuanLyDuLieu
from mo_hinh.dich_vu import DichVu, SuDungDichVu
from tien_ich.cau_hinh import TRANG_THAI_LT_DANG_O
from tien_ich.tao_ma import sinh_ma_tu_dong
from tien_ich.kiem_tra_du_lieu import kiem_tra_khong_rong


class XuLyDichVu:
    """
    Lớp xử lý nghiệp vụ quản lý danh mục dịch vụ và gọi dịch vụ buồng phòng.
    """

    def __init__(self, quan_ly_du_lieu: QuanLyDuLieu):
        self.ql = quan_ly_du_lieu

    def lay_danh_sach_dich_vu(self, chi_lay_dang_kinh_doanh: bool = False) -> List[DichVu]:
        """
        Lấy danh sách các dịch vụ.
        """
        if chi_lay_dang_kinh_doanh:
            return [dv for dv in self.ql.ds_dich_vu.values() if dv.trang_thai_kinh_doanh]
        return list(self.ql.ds_dich_vu.values())

    def lay_dich_vu_theo_ma(self, ma_dich_vu: str) -> Optional[DichVu]:
        """Lấy chi tiết dịch vụ theo mã."""
        return self.ql.ds_dich_vu.get(ma_dich_vu)

    def them_dich_vu(
        self,
        ten_dich_vu: str,
        don_gia: int,
        don_vi_tinh: str = "lượt",
        mo_ta: str = "",
        trang_thai_kinh_doanh: bool = True
    ) -> Tuple[bool, str, Optional[DichVu]]:
        """Thêm dịch vụ mới vào danh mục."""
        hop_le, loi = kiem_tra_khong_rong(ten_dich_vu, "Tên dịch vụ")
        if not hop_le:
            return False, loi, None

        if don_gia <= 0:
            return False, "Đơn giá dịch vụ phải lớn hơn 0.", None

        for dv in self.ql.ds_dich_vu.values():
            if dv.ten_dich_vu.strip().lower() == ten_dich_vu.strip().lower():
                return False, f"Tên dịch vụ '{ten_dich_vu}' đã tồn tại trong danh mục.", None

        ma_dv = sinh_ma_tu_dong("DV", self.ql.ds_dich_vu.keys(), 3)
        dv_moi = DichVu(
            ma_dich_vu=ma_dv,
            ten_dich_vu=ten_dich_vu.strip(),
            don_gia=int(don_gia),
            don_vi_tinh=don_vi_tinh.strip() or "lượt",
            mo_ta=mo_ta.strip(),
            trang_thai_kinh_doanh=trang_thai_kinh_doanh
        )
        self.ql.ds_dich_vu[ma_dv] = dv_moi
        self.ql.luu_dich_vu()
        return True, "Thêm dịch vụ thành công!", dv_moi

    def sua_dich_vu(
        self,
        ma_dich_vu: str,
        ten_dich_vu: str,
        don_gia: int,
        don_vi_tinh: str,
        mo_ta: str,
        trang_thai_kinh_doanh: bool
    ) -> Tuple[bool, str]:
        """Cập nhật thông tin dịch vụ."""
        if ma_dich_vu not in self.ql.ds_dich_vu:
            return False, "Không tìm thấy dịch vụ cần sửa."

        hop_le, loi = kiem_tra_khong_rong(ten_dich_vu, "Tên dịch vụ")
        if not hop_le:
            return False, loi

        if don_gia <= 0:
            return False, "Đơn giá dịch vụ phải lớn hơn 0."

        for md, dv in self.ql.ds_dich_vu.items():
            if md != ma_dich_vu and dv.ten_dich_vu.strip().lower() == ten_dich_vu.strip().lower():
                return False, f"Tên dịch vụ '{ten_dich_vu}' đã trùng với dịch vụ khác."

        dv = self.ql.ds_dich_vu[ma_dich_vu]
        dv.ten_dich_vu = ten_dich_vu.strip()
        dv.don_gia = int(don_gia)
        dv.don_vi_tinh = don_vi_tinh.strip()
        dv.mo_ta = mo_ta.strip()
        dv.trang_thai_kinh_doanh = trang_thai_kinh_doanh

        self.ql.luu_dich_vu()
        return True, "Cập nhật dịch vụ thành công!"

    def xoa_hoac_ngung_kinh_doanh(self, ma_dich_vu: str) -> Tuple[bool, str]:
        """
        Xóa dịch vụ nếu chưa từng được sử dụng. Nếu đã từng sử dụng trong quá khứ, chuyển sang ngừng kinh doanh để bảo toàn lịch sử hóa đơn.
        """
        if ma_dich_vu not in self.ql.ds_dich_vu:
            return False, "Không tìm thấy dịch vụ."

        da_su_dung = any(sd.ma_dich_vu == ma_dich_vu for sd in self.ql.ds_su_dung_dv.values())
        if da_su_dung:
            self.ql.ds_dich_vu[ma_dich_vu].trang_thai_kinh_doanh = False
            self.ql.luu_dich_vu()
            return True, "Dịch vụ đã từng phát sinh hóa đơn nên hệ thống đã chuyển sang trạng thái 'Ngừng kinh doanh' để bảo toàn dữ liệu."
        else:
            del self.ql.ds_dich_vu[ma_dich_vu]
            self.ql.luu_dich_vu()
            return True, "Đã xóa hoàn toàn dịch vụ khỏi danh mục."

    def tim_kiem_dich_vu(self, tu_khoa: str) -> List[DichVu]:
        """Tìm kiếm dịch vụ theo mã, tên hoặc đơn vị tính."""
        if not tu_khoa:
            return list(self.ql.ds_dich_vu.values())
        tk = tu_khoa.strip().lower()
        return [
            dv for dv in self.ql.ds_dich_vu.values()
            if tk in dv.ma_dich_vu.lower() or tk in dv.ten_dich_vu.lower() or tk in dv.don_vi_tinh.lower()
        ]

    # ==================== SỬ DỤNG DỊCH VỤ ====================

    def goi_dich_vu(
        self,
        ma_luu_tru: str,
        ma_dich_vu: str,
        so_luong: int = 1,
        ghi_chu: str = ""
    ) -> Tuple[bool, str, Optional[SuDungDichVu]]:
        """
        Ghi nhận một lượt gọi dịch vụ gắn với lượt lưu trú của khách.
        Lưu giữ đơn giá tại thời điểm gọi dịch vụ (don_gia_thoi_diem).
        """
        if ma_luu_tru not in self.ql.ds_luu_tru:
            return False, "Lượt lưu trú không tồn tại.", None

        lt = self.ql.ds_luu_tru[ma_luu_tru]
        if lt.trang_thai != TRANG_THAI_LT_DANG_O:
            return False, "Không thể gọi thêm dịch vụ vì lượt lưu trú này đã trả phòng.", None

        if ma_dich_vu not in self.ql.ds_dich_vu:
            return False, "Dịch vụ không tồn tại trong danh mục.", None

        dv = self.ql.ds_dich_vu[ma_dich_vu]
        if not dv.trang_thai_kinh_doanh:
            return False, f"Dịch vụ '{dv.ten_dich_vu}' hiện đang tạm ngừng cung cấp.", None

        if so_luong <= 0:
            return False, "Số lượng sử dụng phải lớn hơn 0.", None

        ma_sd = sinh_ma_tu_dong("SD", self.ql.ds_su_dung_dv.keys(), 3)
        su_dung_moi = SuDungDichVu(
            ma_su_dung=ma_sd,
            ma_luu_tru=ma_luu_tru,
            ma_dich_vu=ma_dich_vu,
            so_luong=int(so_luong),
            don_gia_thoi_diem=dv.don_gia,
            ghi_chu=ghi_chu.strip()
        )

        self.ql.ds_su_dung_dv[ma_sd] = su_dung_moi
        self.ql.luu_su_dung_dv()
        return True, f"Đã ghi nhận sử dụng dịch vụ '{dv.ten_dich_vu}' (x{so_luong}).", su_dung_moi

    def lay_danh_sach_dich_vu_cua_luu_tru(self, ma_luu_tru: str) -> List[SuDungDichVu]:
        """Lấy tất cả các lần gọi dịch vụ của một lượt lưu trú."""
        return [sd for sd in self.ql.ds_su_dung_dv.values() if sd.ma_luu_tru == ma_luu_tru]

    def xoa_su_dung_dich_vu(self, ma_su_dung: str) -> Tuple[bool, str]:
        """Hủy một lượt gọi dịch vụ khi chưa thanh toán trả phòng."""
        if ma_su_dung not in self.ql.ds_su_dung_dv:
            return False, "Không tìm thấy phiếu sử dụng dịch vụ."

        sd = self.ql.ds_su_dung_dv[ma_su_dung]
        lt = self.ql.ds_luu_tru.get(sd.ma_luu_tru)
        if lt and lt.trang_thai != TRANG_THAI_LT_DANG_O:
            return False, "Không thể hủy dịch vụ của lượt lưu trú đã kết thúc Check-out."

        del self.ql.ds_su_dung_dv[ma_su_dung]
        self.ql.luu_su_dung_dv()
        return True, "Hủy dịch vụ thành công!"
