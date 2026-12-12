"""
Module xu_ly_dang_nhap: Xử lý xác thực người dùng, đăng nhập, đổi mật khẩu và phân quyền hệ thống.
"""

from typing import Optional, Tuple
from luu_tru.quan_ly_du_lieu import QuanLyDuLieu
from mo_hinh.tai_khoan import TaiKhoan
from mo_hinh.nhan_vien import NhanVien
from tien_ich.cau_hinh import VAI_TRO_ADMIN


class XuLyDangNhap:
    """
    Lớp xử lý nghiệp vụ xác thực đăng nhập, kiểm tra phiên làm việc và phân quyền.
    """

    def __init__(self, quan_ly_du_lieu: QuanLyDuLieu):
        """
        Khởi tạo với đối tượng quản lý dữ liệu.

        Tham số:
            quan_ly_du_lieu: Repository dữ liệu của hệ thống.
        """
        self.ql = quan_ly_du_lieu
        self.tai_khoan_hien_tai: Optional[TaiKhoan] = None

    def dang_nhap(self, ten_dang_nhap: str, mat_khau: str) -> Tuple[bool, str, Optional[TaiKhoan]]:
        """
        Xác thực đăng nhập người dùng bằng tên tài khoản và mật khẩu.

        Tham số:
            ten_dang_nhap: Tên tài khoản.
            mat_khau: Mật khẩu chưa mã hóa người dùng nhập.

        Trả về:
            Tuple (ThanhCong: bool, ThongBao: str, TaiKhoan: Optional[TaiKhoan]).
        """
        ten_sach = str(ten_dang_nhap).strip().lower()
        if not ten_sach or not mat_khau:
            return False, "Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu.", None

        # Tìm kiếm tài khoản trong danh sách
        tai_khoan_tim_thay: Optional[TaiKhoan] = None
        for tk in self.ql.ds_tai_khoan.values():
            if tk.ten_dang_nhap == ten_sach:
                tai_khoan_tim_thay = tk
                break

        if not tai_khoan_tim_thay:
            return False, "Tên đăng nhập hoặc mật khẩu không chính xác.", None

        if not tai_khoan_tim_thay.trang_thai:
            return False, "Tài khoản này hiện đang bị khóa hoặc ngưng hoạt động.", None

        if not tai_khoan_tim_thay.kiem_tra_mat_khau(mat_khau):
            return False, "Tên đăng nhập hoặc mật khẩu không chính xác.", None

        self.tai_khoan_hien_tai = tai_khoan_tim_thay
        return True, "Đăng nhập thành công!", tai_khoan_tim_thay

    def dang_xuat(self) -> None:
        """Hủy phiên làm việc hiện tại của người dùng."""
        self.tai_khoan_hien_tai = None

    def doi_mat_khau(self, ma_tai_khoan: str, mat_khau_cu: str, mat_khau_moi: str) -> Tuple[bool, str]:
        """
        Đổi mật khẩu tài khoản người dùng.

        Tham số:
            ma_tai_khoan: Mã tài khoản cần đổi mật khẩu.
            mat_khau_cu: Mật khẩu hiện tại.
            mat_khau_moi: Mật khẩu mới cần thiết lập.

        Trả về:
            Tuple (ThanhCong: bool, ThongBao: str).
        """
        if ma_tai_khoan not in self.ql.ds_tai_khoan:
            return False, "Không tìm thấy thông tin tài khoản."

        tk = self.ql.ds_tai_khoan[ma_tai_khoan]
        if not tk.kiem_tra_mat_khau(mat_khau_cu):
            return False, "Mật khẩu hiện tại không chính xác."

        if len(mat_khau_moi.strip()) < 4:
            return False, "Mật khẩu mới phải có tối thiểu 4 ký tự."

        tk.dat_mat_khau(mat_khau_moi.strip())
        self.ql.luu_tai_khoan()
        return True, "Đổi mật khẩu thành công!"

    def la_admin(self) -> bool:
        """Kiểm tra người dùng hiện tại có phải quyền Quản trị viên (Admin) hay không."""
        return bool(self.tai_khoan_hien_tai and self.tai_khoan_hien_tai.vai_tro == VAI_TRO_ADMIN)

    def lay_thong_tin_nhan_vien(self) -> Optional[NhanVien]:
        """Lấy thông tin đối tượng nhân viên tương ứng với tài khoản đang đăng nhập."""
        if not self.tai_khoan_hien_tai or not self.tai_khoan_hien_tai.ma_nhan_vien:
            return None
        return self.ql.ds_nhan_vien.get(self.tai_khoan_hien_tai.ma_nhan_vien)
