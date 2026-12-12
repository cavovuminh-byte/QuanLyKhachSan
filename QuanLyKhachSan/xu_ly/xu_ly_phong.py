"""
Module xu_ly_phong: Quản lý nghiệp vụ phòng và loại phòng, bao gồm CRUD, tìm kiếm, lọc,
kiểm tra tính hợp lệ và chuyển đổi trạng thái phòng.
"""

from typing import Dict, List, Optional, Tuple
from luu_tru.quan_ly_du_lieu import QuanLyDuLieu
from mo_hinh.phong import Phong
from mo_hinh.loai_phong import LoaiPhong
from tien_ich.cau_hinh import (
    TRANG_THAI_PHONG_TRONG,
    TRANG_THAI_PHONG_DANG_SU_DUNG,
    TRANG_THAI_PHONG_CAN_VE_SINH,
    TRANG_THAI_PHONG_BAO_TRI,
    TRANG_THAI_LT_DANG_O,
    TRANG_THAI_DP_DA_DAT,
)
from tien_ich.tao_ma import sinh_ma_tu_dong
from tien_ich.kiem_tra_du_lieu import kiem_tra_khong_rong, kiem_tra_so_nguyen_duong


class XuLyPhong:
    """
    Lớp xử lý nghiệp vụ quản lý phòng và danh mục loại phòng.
    """

    def __init__(self, quan_ly_du_lieu: QuanLyDuLieu):
        """Khởi tạo với Repository dữ liệu."""
        self.ql = quan_ly_du_lieu

    # ==================== NGHIỆP VỤ LOẠI PHÒNG ====================

    def lay_danh_sach_loai_phong(self) -> List[LoaiPhong]:
        """Lấy danh sách tất cả loại phòng."""
        return list(self.ql.ds_loai_phong.values())

    def them_loai_phong(
        self, ten_loai: str, don_gia_co_ban: int, so_nguoi_toi_da: int = 2, mo_ta: str = ""
    ) -> Tuple[bool, str, Optional[LoaiPhong]]:
        """
        Thêm một loại phòng mới.

        Tham số:
            ten_loai: Tên loại phòng (ví dụ: Deluxe).
            don_gia_co_ban: Đơn giá phòng (VNĐ).
            so_nguoi_toi_da: Sức chứa tối đa.
            mo_ta: Mô tả chi tiết.

        Trả về:
            Tuple (ThanhCong: bool, ThongBao: str, LoaiPhongMoi: Optional[LoaiPhong]).
        """
        hop_le, loi = kiem_tra_khong_rong(ten_loai, "Tên loại phòng")
        if not hop_le:
            return False, loi, None

        # Kiểm tra trùng tên loại phòng
        for lp in self.ql.ds_loai_phong.values():
            if lp.ten_loai.strip().lower() == ten_loai.strip().lower():
                return False, f"Tên loại phòng '{ten_loai}' đã tồn tại trong hệ thống.", None

        if don_gia_co_ban <= 0:
            return False, "Đơn giá cơ bản phải lớn hơn 0.", None

        ma_loai = sinh_ma_tu_dong("LP", self.ql.ds_loai_phong.keys(), 2)
        loai_moi = LoaiPhong(ma_loai, ten_loai, don_gia_co_ban, so_nguoi_toi_da, mo_ta)
        self.ql.ds_loai_phong[ma_loai] = loai_moi
        self.ql.luu_loai_phong()
        return True, "Thêm loại phòng thành công!", loai_moi

    def sua_loai_phong(
        self, ma_loai: str, ten_loai: str, don_gia_co_ban: int, so_nguoi_toi_da: int, mo_ta: str
    ) -> Tuple[bool, str]:
        """Sửa thông tin loại phòng."""
        if ma_loai not in self.ql.ds_loai_phong:
            return False, "Không tìm thấy loại phòng cần sửa."

        hop_le, loi = kiem_tra_khong_rong(ten_loai, "Tên loại phòng")
        if not hop_le:
            return False, loi

        # Kiểm tra trùng tên với loại phòng khác
        for ml, lp in self.ql.ds_loai_phong.items():
            if ml != ma_loai and lp.ten_loai.strip().lower() == ten_loai.strip().lower():
                return False, f"Tên loại phòng '{ten_loai}' đã được sử dụng.", None

        if don_gia_co_ban <= 0:
            return False, "Đơn giá cơ bản phải lớn hơn 0."

        lp = self.ql.ds_loai_phong[ma_loai]
        lp.ten_loai = ten_loai.strip()
        lp.don_gia_co_ban = int(don_gia_co_ban)
        lp.so_nguoi_toi_da = int(so_nguoi_toi_da)
        lp.mo_ta = mo_ta.strip()
        self.ql.luu_loai_phong()
        return True, "Cập nhật loại phòng thành công!"

    def xoa_loai_phong(self, ma_loai: str) -> Tuple[bool, str]:
        """
        Xóa một loại phòng khi không có phòng nào đang sử dụng loại này.
        """
        if ma_loai not in self.ql.ds_loai_phong:
            return False, "Không tìm thấy loại phòng."

        # Ràng buộc toàn vẹn: Không xóa loại phòng nếu có phòng đang liên kết
        for p in self.ql.ds_phong.values():
            if p.ma_loai == ma_loai:
                return False, f"Không thể xóa loại phòng này vì phòng số '{p.so_phong}' đang sử dụng nó."

        del self.ql.ds_loai_phong[ma_loai]
        self.ql.luu_loai_phong()
        return True, "Xóa loại phòng thành công!"

    # ==================== NGHIỆP VỤ PHÒNG ====================

    def lay_danh_sach_phong(self) -> List[Phong]:
        """Lấy danh sách tất cả các phòng."""
        return list(self.ql.ds_phong.values())

    def lay_phong_theo_ma(self, ma_phong: str) -> Optional[Phong]:
        """Tìm phòng theo mã định danh."""
        return self.ql.ds_phong.get(ma_phong)

    def them_phong(
        self,
        so_phong: str,
        ma_loai: str,
        tang: int,
        don_gia: int,
        suc_chua: int = 2,
        trang_thai: str = TRANG_THAI_PHONG_TRONG,
        ghi_chu: str = ""
    ) -> Tuple[bool, str, Optional[Phong]]:
        """
        Thêm một phòng mới vào hệ thống.
        """
        hop_le, loi = kiem_tra_khong_rong(so_phong, "Số phòng")
        if not hop_le:
            return False, loi, None

        if ma_loai not in self.ql.ds_loai_phong:
            return False, "Loại phòng được chọn không tồn tại.", None

        # Kiểm tra trùng số phòng
        for p in self.ql.ds_phong.values():
            if p.so_phong.strip().lower() == so_phong.strip().lower():
                return False, f"Số phòng '{so_phong}' đã tồn tại trong khách sạn.", None

        if don_gia <= 0:
            return False, "Đơn giá phòng phải lớn hơn 0.", None

        # Tự động sinh mã phòng P + so_phong hoặc mã tăng dần
        ma_phong = f"P{so_phong.strip()}"
        if ma_phong in self.ql.ds_phong:
            ma_phong = sinh_ma_tu_dong("P", self.ql.ds_phong.keys(), 3)

        phong_moi = Phong(
            ma_phong=ma_phong,
            so_phong=so_phong.strip(),
            ma_loai=ma_loai,
            tang=int(tang),
            don_gia=int(don_gia),
            suc_chua=int(suc_chua),
            trang_thai=trang_thai or TRANG_THAI_PHONG_TRONG,
            ghi_chu=ghi_chu.strip()
        )
        self.ql.ds_phong[ma_phong] = phong_moi
        self.ql.luu_phong()
        return True, "Thêm phòng thành công!", phong_moi

    def sua_phong(
        self,
        ma_phong: str,
        so_phong: str,
        ma_loai: str,
        tang: int,
        don_gia: int,
        suc_chua: int,
        trang_thai: str,
        ghi_chu: str
    ) -> Tuple[bool, str]:
        """Sửa thông tin phòng."""
        if ma_phong not in self.ql.ds_phong:
            return False, "Không tìm thấy phòng cần sửa."

        hop_le, loi = kiem_tra_khong_rong(so_phong, "Số phòng")
        if not hop_le:
            return False, loi

        if ma_loai not in self.ql.ds_loai_phong:
            return False, "Loại phòng không hợp lệ."

        for mp, p in self.ql.ds_phong.items():
            if mp != ma_phong and p.so_phong.strip().lower() == so_phong.strip().lower():
                return False, f"Số phòng '{so_phong}' đã trùng với phòng khác."

        if don_gia <= 0:
            return False, "Đơn giá phòng phải lớn hơn 0."

        phong = self.ql.ds_phong[ma_phong]
        phong.so_phong = so_phong.strip()
        phong.ma_loai = ma_loai
        phong.tang = int(tang)
        phong.don_gia = int(don_gia)
        phong.suc_chua = int(suc_chua)
        phong.trang_thai = trang_thai
        phong.ghi_chu = ghi_chu.strip()

        self.ql.luu_phong()
        return True, "Cập nhật thông tin phòng thành công!"

    def xoa_phong(self, ma_phong: str) -> Tuple[bool, str]:
        """
        Xóa phòng khi chưa phát sinh giao dịch hoặc không có khách đang ở/đặt trước.
        """
        if ma_phong not in self.ql.ds_phong:
            return False, "Không tìm thấy phòng cần xóa."

        # Kiểm tra khách đang ở
        for lt in self.ql.ds_luu_tru.values():
            if lt.ma_phong == ma_phong and lt.trang_thai == TRANG_THAI_LT_DANG_O:
                return False, "Không thể xóa phòng đang có khách lưu trú."

        # Kiểm tra lịch đặt phòng sắp tới
        for dp in self.ql.ds_dat_phong.values():
            if dp.ma_phong == ma_phong and dp.trang_thai == TRANG_THAI_DP_DA_DAT:
                return False, "Không thể xóa phòng đang có lịch khách đặt trước."

        del self.ql.ds_phong[ma_phong]
        self.ql.luu_phong()
        return True, "Xóa phòng thành công!"

    def doi_trang_thai_phong(self, ma_phong: str, trang_thai_moi: str) -> Tuple[bool, str]:
        """
        Đổi trạng thái phòng (ví dụ: Cần vệ sinh -> Trống, Bảo trì -> Trống).
        """
        if ma_phong not in self.ql.ds_phong:
            return False, "Không tìm thấy mã phòng."

        phong = self.ql.ds_phong[ma_phong]
        if phong.trang_thai == TRANG_THAI_PHONG_DANG_SU_DUNG and trang_thai_moi == TRANG_THAI_PHONG_TRONG:
            return False, "Phòng đang có khách ở, vui lòng thực hiện Trả phòng trước khi chuyển sang Trống."

        phong.trang_thai = trang_thai_moi
        self.ql.luu_phong()
        return True, "Cập nhật trạng thái phòng thành công!"

    def tim_kiem_va_loc_phong(
        self,
        tu_khoa: str = "",
        ma_loai: str = "",
        tang: Optional[int] = None,
        trang_thai: str = ""
    ) -> List[Phong]:
        """
        Tìm kiếm và lọc phòng theo từ khóa số phòng/mã phòng, loại phòng, tầng và trạng thái.
        """
        ket_qua = []
        tu_khoa_sach = str(tu_khoa).strip().lower()

        for p in self.ql.ds_phong.values():
            # Khớp từ khóa
            if tu_khoa_sach and (tu_khoa_sach not in p.ma_phong.lower() and tu_khoa_sach not in p.so_phong.lower()):
                continue

            # Lọc theo loại phòng
            if ma_loai and p.ma_loai != ma_loai:
                continue

            # Lọc theo tầng
            if tang is not None and tang != "" and p.tang != int(tang):
                continue

            # Lọc theo trạng thái
            if trang_thai and p.trang_thai != trang_thai:
                continue

            ket_qua.append(p)

        return ket_qua

    def thong_ke_trang_thai_phong(self) -> Dict[str, int]:
        """
        Đếm tổng số phòng và số lượng phòng theo từng trạng thái.
        """
        thong_ke = {
            "tong_so": len(self.ql.ds_phong),
            "trong": 0,
            "dang_su_dung": 0,
            "can_ve_sinh": 0,
            "bao_tri": 0
        }
        for p in self.ql.ds_phong.values():
            if p.trang_thai in thong_ke:
                thong_ke[p.trang_thai] += 1
        return thong_ke
