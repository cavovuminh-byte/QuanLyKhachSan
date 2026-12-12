"""
Module xu_ly_nhan_vien: Quản lý hồ sơ nhân sự và phân quyền tài khoản người dùng (chỉ dành cho Admin).
"""

from typing import Any, Dict, List, Optional, Tuple
from luu_tru.quan_ly_du_lieu import QuanLyDuLieu
from mo_hinh.nhan_vien import NhanVien
from mo_hinh.tai_khoan import TaiKhoan
from tien_ich.cau_hinh import (
    TRANG_THAI_NV_DANG_LAM,
    TRANG_THAI_NV_NGHI_VIEC,
    VAI_TRO_ADMIN,
    VAI_TRO_NHAN_VIEN,
)
from tien_ich.tao_ma import sinh_ma_tu_dong
from tien_ich.kiem_tra_du_lieu import kiem_tra_khong_rong, kiem_tra_so_dien_thoai
from tien_ich.dinh_dang import chuan_hoa_ho_ten


class XuLyNhanVien:
    """
    Lớp xử lý nghiệp vụ quản lý nhân viên và tài khoản đăng nhập hệ thống.
    """

    def __init__(self, quan_ly_du_lieu: QuanLyDuLieu):
        self.ql = quan_ly_du_lieu

    # ==================== QUẢN LÝ NHÂN VIÊN ====================

    def lay_danh_sach_nhan_vien(self) -> List[NhanVien]:
        """Lấy danh sách tất cả nhân viên."""
        return list(self.ql.ds_nhan_vien.values())

    def lay_nhan_vien_theo_ma(self, ma_nhan_vien: str) -> Optional[NhanVien]:
        """Tìm nhân viên theo mã định danh."""
        return self.ql.ds_nhan_vien.get(ma_nhan_vien)

    def them_nhan_vien(
        self,
        ho_ten: str,
        ngay_sinh: str = "",
        gioi_tinh: str = "Nam",
        so_dien_thoai: str = "",
        chuc_vu: str = "Lễ tân",
        ngay_vao_lam: str = "",
        trang_thai: str = TRANG_THAI_NV_DANG_LAM
    ) -> Tuple[bool, str, Optional[NhanVien]]:
        """Thêm nhân viên mới."""
        hop_le, loi = kiem_tra_khong_rong(ho_ten, "Họ và tên nhân viên")
        if not hop_le:
            return False, loi, None

        if so_dien_thoai and not kiem_tra_so_dien_thoai(so_dien_thoai):
            return False, "Số điện thoại không hợp lệ (yêu cầu 10 số bắt đầu bằng 0).", None

        # Kiểm tra trùng SĐT nếu có nhập
        if so_dien_thoai:
            for nv in self.ql.ds_nhan_vien.values():
                if nv.so_dien_thoai == so_dien_thoai.strip():
                    return False, f"Số điện thoại '{so_dien_thoai}' đã thuộc về nhân viên '{nv.ho_ten}'.", None

        ma_nv = sinh_ma_tu_dong("NV", self.ql.ds_nhan_vien.keys(), 3)
        nv_moi = NhanVien(
            ma_nhan_vien=ma_nv,
            ho_ten=chuan_hoa_ho_ten(ho_ten),
            ngay_sinh=ngay_sinh.strip(),
            gioi_tinh=gioi_tinh,
            so_dien_thoai=so_dien_thoai.strip(),
            chuc_vu=chuc_vu.strip() or "Lễ tân",
            ngay_vao_lam=ngay_vao_lam.strip(),
            trang_thai=trang_thai or TRANG_THAI_NV_DANG_LAM
        )
        self.ql.ds_nhan_vien[ma_nv] = nv_moi
        self.ql.luu_nhan_vien()
        return True, "Thêm nhân viên thành công!", nv_moi

    def sua_nhan_vien(
        self,
        ma_nhan_vien: str,
        ho_ten: str,
        ngay_sinh: str,
        gioi_tinh: str,
        so_dien_thoai: str,
        chuc_vu: str,
        ngay_vao_lam: str,
        trang_thai: str
    ) -> Tuple[bool, str]:
        """Sửa thông tin hồ sơ nhân viên."""
        if ma_nhan_vien not in self.ql.ds_nhan_vien:
            return False, "Không tìm thấy nhân viên."

        hop_le, loi = kiem_tra_khong_rong(ho_ten, "Họ và tên nhân viên")
        if not hop_le:
            return False, loi

        if so_dien_thoai and not kiem_tra_so_dien_thoai(so_dien_thoai):
            return False, "Số điện thoại không hợp lệ."

        for mn, nv in self.ql.ds_nhan_vien.items():
            if mn != ma_nhan_vien and so_dien_thoai and nv.so_dien_thoai == so_dien_thoai.strip():
                return False, f"Số điện thoại '{so_dien_thoai}' đã được nhân viên khác sử dụng."

        nv = self.ql.ds_nhan_vien[ma_nhan_vien]
        nv.ho_ten = chuan_hoa_ho_ten(ho_ten)
        nv.ngay_sinh = ngay_sinh.strip()
        nv.gioi_tinh = gioi_tinh
        nv.so_dien_thoai = so_dien_thoai.strip()
        nv.chuc_vu = chuc_vu.strip()
        nv.ngay_vao_lam = ngay_vao_lam.strip()
        nv.trang_thai = trang_thai

        self.ql.luu_nhan_vien()
        return True, "Cập nhật hồ sơ nhân viên thành công!"

    def xoa_nhan_vien(self, ma_nhan_vien: str) -> Tuple[bool, str]:
        """
        Xóa nhân viên hoặc chuyển sang trạng thái đã nghỉ việc nếu có tài khoản liên kết.
        """
        if ma_nhan_vien not in self.ql.ds_nhan_vien:
            return False, "Không tìm thấy nhân viên."

        # Kiểm tra tài khoản liên kết
        tai_khoan_lien_ket = [tk for tk in self.ql.ds_tai_khoan.values() if tk.ma_nhan_vien == ma_nhan_vien]
        if tai_khoan_lien_ket:
            # Chuyển trạng thái nghỉ việc thay vì xóa cứng
            self.ql.ds_nhan_vien[ma_nhan_vien].trang_thai = TRANG_THAI_NV_NGHI_VIEC
            # Khóa tài khoản luôn
            for tk in tai_khoan_lien_ket:
                tk.trang_thai = False
            self.ql.luu_nhan_vien()
            self.ql.luu_tai_khoan()
            return True, "Nhân viên có tài khoản liên kết nên đã được chuyển sang trạng thái 'Đã nghỉ việc' và khóa tài khoản đăng nhập."

        del self.ql.ds_nhan_vien[ma_nhan_vien]
        self.ql.luu_nhan_vien()
        return True, "Xóa nhân viên thành công!"

    def tim_kiem_nhan_vien(self, tu_khoa: str) -> List[NhanVien]:
        """Tìm kiếm nhân viên theo mã, họ tên, SĐT hoặc chức vụ."""
        if not tu_khoa:
            return list(self.ql.ds_nhan_vien.values())
        tk = tu_khoa.strip().lower()
        return [
            nv for nv in self.ql.ds_nhan_vien.values()
            if tk in nv.ma_nhan_vien.lower() or tk in nv.ho_ten.lower() or tk in nv.so_dien_thoai.lower() or tk in nv.chuc_vu.lower()
        ]

    # ==================== QUẢN LÝ TÀI KHOẢN (ADMIN ONLY) ====================

    def lay_danh_sach_tai_khoan(self) -> List[TaiKhoan]:
        """Lấy danh sách tất cả các tài khoản."""
        return list(self.ql.ds_tai_khoan.values())

    def tao_tai_khoan(
        self,
        ten_dang_nhap: str,
        mat_khau: str,
        vai_tro: str = VAI_TRO_NHAN_VIEN,
        ma_nhan_vien: str = ""
    ) -> Tuple[bool, str, Optional[TaiKhoan]]:
        """Tạo tài khoản đăng nhập mới."""
        hop_le, loi = kiem_tra_khong_rong(ten_dang_nhap, "Tên đăng nhập")
        if not hop_le:
            return False, loi, None

        if len(mat_khau.strip()) < 4:
            return False, "Mật khẩu phải có độ dài từ 4 ký tự trở lên.", None

        ten_sach = ten_dang_nhap.strip().lower()
        for tk in self.ql.ds_tai_khoan.values():
            if tk.ten_dang_nhap == ten_sach:
                return False, f"Tên đăng nhập '{ten_sach}' đã tồn tại.", None

        ma_tk = sinh_ma_tu_dong("TK", self.ql.ds_tai_khoan.keys(), 3)
        tk_moi = TaiKhoan(
            ma_tai_khoan=ma_tk,
            ten_dang_nhap=ten_sach,
            vai_tro=vai_tro or VAI_TRO_NHAN_VIEN,
            ma_nhan_vien=ma_nhan_vien.strip(),
            trang_thai=True
        )
        tk_moi.dat_mat_khau(mat_khau.strip())

        self.ql.ds_tai_khoan[ma_tk] = tk_moi
        self.ql.luu_tai_khoan()
        return True, "Tạo tài khoản thành công!", tk_moi

    def doi_trang_thai_khoa_tai_khoan(self, ma_tai_khoan: str) -> Tuple[bool, str]:
        """Khóa hoặc mở khóa tài khoản."""
        if ma_tai_khoan not in self.ql.ds_tai_khoan:
            return False, "Không tìm thấy tài khoản."

        tk = self.ql.ds_tai_khoan[ma_tai_khoan]
        # Không cho phép khóa tài khoản admin gốc
        if tk.ten_dang_nhap == "admin":
            return False, "Không thể khóa tài khoản quản trị viên mặc định (admin)."

        tk.trang_thai = not tk.trang_thai
        trang_thai_str = "Kích hoạt" if tk.trang_thai else "Khóa"
        self.ql.luu_tai_khoan()
        return True, f"Đã {trang_thai_str} tài khoản '{tk.ten_dang_nhap}'."

    def dat_lai_mat_khau(self, ma_tai_khoan: str, mat_khau_moi: str) -> Tuple[bool, str]:
        """Admin đặt lại mật khẩu cho tài khoản bất kỳ."""
        if ma_tai_khoan not in self.ql.ds_tai_khoan:
            return False, "Không tìm thấy tài khoản."

        if len(mat_khau_moi.strip()) < 4:
            return False, "Mật khẩu mới phải có tối thiểu 4 ký tự."

        tk = self.ql.ds_tai_khoan[ma_tai_khoan]
        tk.dat_mat_khau(mat_khau_moi.strip())
        self.ql.luu_tai_khoan()
        return True, f"Đã đặt lại mật khẩu thành công cho tài khoản '{tk.ten_dang_nhap}'!"
