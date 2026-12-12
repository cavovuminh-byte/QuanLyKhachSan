"""
Module xu_ly_khach_hang: Quản lý hồ sơ khách hàng, tra cứu lịch sử lưu trú,
đặt phòng và các ràng buộc bảo toàn toàn vẹn dữ liệu.
"""

from typing import Any, Dict, List, Optional, Tuple
from luu_tru.quan_ly_du_lieu import QuanLyDuLieu
from mo_hinh.khach_hang import KhachHang
from tien_ich.cau_hinh import TRANG_THAI_LT_DANG_O, TRANG_THAI_DP_DA_DAT
from tien_ich.tao_ma import sinh_ma_tu_dong
from tien_ich.kiem_tra_du_lieu import (
    kiem_tra_khong_rong,
    kiem_tra_so_dien_thoai,
    kiem_tra_email,
    kiem_tra_cccd,
)
from tien_ich.dinh_dang import chuan_hoa_ho_ten


class XuLyKhachHang:
    """
    Lớp xử lý nghiệp vụ quản lý khách hàng và tra cứu lịch sử giao dịch.
    """

    def __init__(self, quan_ly_du_lieu: QuanLyDuLieu):
        self.ql = quan_ly_du_lieu

    def lay_danh_sach_khach_hang(self) -> List[KhachHang]:
        """Lấy danh sách tất cả khách hàng."""
        return list(self.ql.ds_khach_hang.values())

    def lay_khach_hang_theo_ma(self, ma_khach_hang: str) -> Optional[KhachHang]:
        """Tìm khách hàng theo mã định danh."""
        return self.ql.ds_khach_hang.get(ma_khach_hang)

    def them_khach_hang(
        self,
        ho_ten: str,
        so_dien_thoai: str,
        email: str = "",
        cccd: str = "",
        dia_chi: str = "",
        ghi_chu: str = ""
    ) -> Tuple[bool, str, Optional[KhachHang]]:
        """
        Thêm một khách hàng mới vào hệ thống.
        """
        hop_le, loi = kiem_tra_khong_rong(ho_ten, "Họ và tên")
        if not hop_le:
            return False, loi, None

        if not kiem_tra_so_dien_thoai(so_dien_thoai):
            return False, "Số điện thoại không hợp lệ (yêu cầu 10 chữ số, bắt đầu bằng số 0).", None

        # Kiểm tra trùng số điện thoại
        for kh in self.ql.ds_khach_hang.values():
            if kh.so_dien_thoai == so_dien_thoai.strip():
                return False, f"Số điện thoại '{so_dien_thoai}' đã được đăng ký bởi khách '{kh.ho_ten}'.", None

        # Kiểm tra email nếu có nhập
        if email and not kiem_tra_email(email):
            return False, "Địa chỉ email không đúng định dạng.", None

        # Kiểm tra CCCD nếu có nhập
        if cccd:
            if not kiem_tra_cccd(cccd):
                return False, "Số CCCD/Hộ chiếu không hợp lệ (yêu cầu 9 hoặc 12 số, hoặc mã hộ chiếu).", None
            for kh in self.ql.ds_khach_hang.values():
                if kh.cccd and kh.cccd == cccd.strip():
                    return False, f"Số CCCD '{cccd}' đã thuộc về khách '{kh.ho_ten}'.", None

        ma_kh = sinh_ma_tu_dong("KH", self.ql.ds_khach_hang.keys(), 3)
        khach_moi = KhachHang(
            ma_khach_hang=ma_kh,
            ho_ten=chuan_hoa_ho_ten(ho_ten),
            so_dien_thoai=so_dien_thoai.strip(),
            email=email.strip(),
            cccd=cccd.strip(),
            dia_chi=dia_chi.strip(),
            ghi_chu=ghi_chu.strip()
        )
        self.ql.ds_khach_hang[ma_kh] = khach_moi
        self.ql.luu_khach_hang()
        return True, "Thêm khách hàng thành công!", khach_moi

    def sua_khach_hang(
        self,
        ma_khach_hang: str,
        ho_ten: str,
        so_dien_thoai: str,
        email: str,
        cccd: str,
        dia_chi: str,
        ghi_chu: str
    ) -> Tuple[bool, str]:
        """Sửa thông tin khách hàng."""
        if ma_khach_hang not in self.ql.ds_khach_hang:
            return False, "Không tìm thấy khách hàng cần sửa."

        hop_le, loi = kiem_tra_khong_rong(ho_ten, "Họ và tên")
        if not hop_le:
            return False, loi

        if not kiem_tra_so_dien_thoai(so_dien_thoai):
            return False, "Số điện thoại không hợp lệ (yêu cầu 10 chữ số, bắt đầu bằng số 0)."

        # Kiểm tra trùng số điện thoại với người khác
        for mk, kh in self.ql.ds_khach_hang.items():
            if mk != ma_khach_hang and kh.so_dien_thoai == so_dien_thoai.strip():
                return False, f"Số điện thoại '{so_dien_thoai}' đã được khách hàng khác sử dụng."

        if email and not kiem_tra_email(email):
            return False, "Địa chỉ email không đúng định dạng."

        if cccd:
            if not kiem_tra_cccd(cccd):
                return False, "Số CCCD/Hộ chiếu không hợp lệ."
            for mk, kh in self.ql.ds_khach_hang.items():
                if mk != ma_khach_hang and kh.cccd and kh.cccd == cccd.strip():
                    return False, f"Số CCCD '{cccd}' đã thuộc về khách hàng khác."

        kh = self.ql.ds_khach_hang[ma_khach_hang]
        kh.ho_ten = chuan_hoa_ho_ten(ho_ten)
        kh.so_dien_thoai = so_dien_thoai.strip()
        kh.email = email.strip()
        kh.cccd = cccd.strip()
        kh.dia_chi = dia_chi.strip()
        kh.ghi_chu = ghi_chu.strip()

        self.ql.luu_khach_hang()
        return True, "Cập nhật thông tin khách hàng thành công!"

    def xoa_khach_hang(self, ma_khach_hang: str) -> Tuple[bool, str]:
        """
        Xóa khách hàng khi không có giao dịch hoặc lịch sử liên kết (hóa đơn, đặt phòng, lưu trú).
        """
        if ma_khach_hang not in self.ql.ds_khach_hang:
            return False, "Không tìm thấy khách hàng."

        # Ràng buộc toàn vẹn: Không xóa khách hàng nếu đã phát sinh hóa đơn
        for hd in self.ql.ds_hoa_don.values():
            if hd.ma_khach_hang == ma_khach_hang:
                return False, "Không thể xóa khách hàng này vì đã có hóa đơn thanh toán trong hệ thống."

        # Kiểm tra lưu trú đang diễn ra
        for lt in self.ql.ds_luu_tru.values():
            if lt.ma_khach_hang == ma_khach_hang and lt.trang_thai == TRANG_THAI_LT_DANG_O:
                return False, "Không thể xóa khách hàng đang lưu trú tại khách sạn."

        # Kiểm tra lịch đặt phòng
        for dp in self.ql.ds_dat_phong.values():
            if dp.ma_khach_hang == ma_khach_hang and dp.trang_thai == TRANG_THAI_DP_DA_DAT:
                return False, "Không thể xóa khách hàng đang có phiếu đặt phòng chờ nhận."

        del self.ql.ds_khach_hang[ma_khach_hang]
        self.ql.luu_khach_hang()
        return True, "Xóa khách hàng thành công!"

    def tim_kiem_khach_hang(self, tu_khoa: str) -> List[KhachHang]:
        """
        Tìm kiếm khách hàng theo mã, tên, số điện thoại hoặc CCCD.
        """
        if not tu_khoa or not tu_khoa.strip():
            return list(self.ql.ds_khach_hang.values())

        tu_khoa_sach = tu_khoa.strip().lower()
        ket_qua = []
        for kh in self.ql.ds_khach_hang.values():
            if (
                tu_khoa_sach in kh.ma_khach_hang.lower()
                or tu_khoa_sach in kh.ho_ten.lower()
                or tu_khoa_sach in kh.so_dien_thoai.lower()
                or tu_khoa_sach in kh.cccd.lower()
            ):
                ket_qua.append(kh)
        return ket_qua

    def lay_lich_su_giao_dich(self, ma_khach_hang: str) -> Dict[str, Any]:
        """
        Tra cứu toàn bộ lịch sử đặt phòng, các lượt lưu trú và hóa đơn của khách hàng.
        """
        dat_phong = [dp for dp in self.ql.ds_dat_phong.values() if dp.ma_khach_hang == ma_khach_hang]
        luu_tru = [lt for lt in self.ql.ds_luu_tru.values() if lt.ma_khach_hang == ma_khach_hang]
        hoa_don = [hd for hd in self.ql.ds_hoa_don.values() if hd.ma_khach_hang == ma_khach_hang]

        return {
            "khach_hang": self.ql.ds_khach_hang.get(ma_khach_hang),
            "dat_phong": sorted(dat_phong, key=lambda x: x.ngay_nhan_du_kien, reverse=True),
            "luu_tru": sorted(luu_tru, key=lambda x: x.thoi_gian_nhan_thuc_te, reverse=True),
            "hoa_don": sorted(hoa_don, key=lambda x: x.ngay_lap, reverse=True),
        }
