"""
Chương trình: HỆ THỐNG QUẢN LÝ KHÁCH SẠN
Mô tả: Tệp khởi động chính (Application Entry Point) của toàn bộ hệ thống.
Tác giả: Nhóm phát triển đồ án Quản Lý Khách Sạn
"""

import sys
from pathlib import Path

# Thêm thư mục gốc dự án vào sys.path để các module import an toàn tuyệt đối
THU_MUC_HIEN_TAI = Path(__file__).resolve().parent
if str(THU_MUC_HIEN_TAI) not in sys.path:
    sys.path.insert(0, str(THU_MUC_HIEN_TAI))

import customtkinter as ctk
from tien_ich.cau_hinh import TEN_UNG_DUNG, PHIEN_BAN, THEME_GIAO_DIEN, CHE_DO_GIAO_DIEN
from luu_tru.quan_ly_du_lieu import QuanLyDuLieu
from xu_ly.xu_ly_dang_nhap import XuLyDangNhap
from giao_dien.dang_nhap import CuaSoDangNhap
from giao_dien.trang_chu import CuaSoChinh
from mo_hinh.tai_khoan import TaiKhoan


class UngDungKhachSan:
    """
    Lớp quản lý vòng đời ứng dụng, duy trì duy nhất một cửa sổ gốc CTk()
    và chuyển đổi giữa màn hình đăng nhập và màn hình chính.
    """

    def __init__(self):
        """Khởi tạo ứng dụng và nạp cấu hình ban đầu."""
        # Cấu hình CustomTkinter
        ctk.set_appearance_mode(CHE_DO_GIAO_DIEN)
        ctk.set_default_color_theme(THEME_GIAO_DIEN)

        # Cửa sổ gốc duy nhất của chương trình
        self.root = ctk.CTk()
        self.root.title(f"{TEN_UNG_DUNG} - v{PHIEN_BAN}")

        # Khởi tạo tầng dữ liệu và xác thực
        self.ql_du_lieu = QuanLyDuLieu()
        self.xu_ly_dang_nhap = XuLyDangNhap(self.ql_du_lieu)

        self.khung_hien_tai = None

        # Bắt đầu với màn hình đăng nhập
        self.hien_thi_man_hinh_dang_nhap()

        # Xử lý đóng ứng dụng an toàn
        self.root.protocol("WM_DELETE_WINDOW", self._thoat_ung_dung)

    def hien_thi_man_hinh_dang_nhap(self) -> None:
        """Hiển thị màn hình đăng nhập căn giữa màn hình với kích thước cố định."""
        if self.khung_hien_tai:
            self.khung_hien_tai.destroy()

        # Đặt kích thước cửa sổ đăng nhập vừa vặn và căn giữa
        chieu_rong = 850
        chieu_cao = 600
        try:
            self.root.state("normal")
        except Exception:
            pass

        man_hinh_w = self.root.winfo_screenwidth()
        man_hinh_h = self.root.winfo_screenheight()
        x = (man_hinh_w - chieu_rong) // 2
        y = (man_hinh_h - chieu_cao) // 2
        self.root.geometry(f"{chieu_rong}x{chieu_cao}+{x}+{y}")
        self.root.minsize(700, 500)

        self.khung_hien_tai = CuaSoDangNhap(
            cua_so_cha=self.root,
            quan_ly_du_lieu=self.ql_du_lieu,
            xu_ly_dang_nhap=self.xu_ly_dang_nhap,
            khi_dang_nhap_thanh_cong=self.hien_thi_man_hinh_chinh
        )
        self.khung_hien_tai.pack(fill="both", expand=True)

    def hien_thi_man_hinh_chinh(self, tai_khoan: TaiKhoan) -> None:
        """
        Chuyển tiếp sang màn hình chính sau khi đăng nhập thành công.
        Tự động phóng to toàn màn hình (zoomed) mà vẫn giữ thanh tiêu đề hệ điều hành.
        """
        if self.khung_hien_tai:
            self.khung_hien_tai.destroy()

        # Phóng to cửa sổ chính theo chuẩn Windows
        try:
            self.root.state("zoomed")
        except Exception:
            self.root.geometry("1280x720")

        self.root.minsize(1024, 650)

        self.khung_hien_tai = CuaSoChinh(
            cua_so_goc=self.root,
            quan_ly_du_lieu=self.ql_du_lieu,
            xu_ly_dang_nhap=self.xu_ly_dang_nhap,
            tai_khoan=tai_khoan,
            khi_dang_xuat=self.hien_thi_man_hinh_dang_nhap
        )
        self.khung_hien_tai.pack(fill="both", expand=True)

    def _thoat_ung_dung(self) -> None:
        """Xử lý dọn dẹp tài nguyên và thoát ứng dụng an toàn."""
        try:
            self.root.destroy()
        except Exception:
            pass

    def chay(self) -> None:
        """Khởi động vòng lặp sự kiện chính của Tkinter."""
        self.root.mainloop()


if __name__ == "__main__":
    app = UngDungKhachSan()
    app.chay()
