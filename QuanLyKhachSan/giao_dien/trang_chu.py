"""
Module trang_chu: Cửa sổ ứng dụng chính (Single Root Window), chứa thanh Sidebar điều hướng,
thanh Header thông tin phiên làm việc và vùng nội dung chuyển đổi linh hoạt giữa các phân hệ.
"""

from datetime import datetime
import customtkinter as ctk
from luu_tru.quan_ly_du_lieu import QuanLyDuLieu
from luu_tru.sao_luu import QuanLySaoLuu
from xu_ly.xu_ly_dang_nhap import XuLyDangNhap
from xu_ly.xu_ly_phong import XuLyPhong
from xu_ly.xu_ly_khach_hang import XuLyKhachHang
from xu_ly.xu_ly_dat_phong import XuLyDatPhong
from xu_ly.xu_ly_luu_tru import XuLyLuuTru
from xu_ly.xu_ly_dich_vu import XuLyDichVu
from xu_ly.xu_ly_hoa_don import XuLyHoaDon
from xu_ly.xu_ly_nhan_vien import XuLyNhanVien
from xu_ly.xu_ly_thong_ke import XuLyThongKe
from mo_hinh.tai_khoan import TaiKhoan
from tien_ich.cau_hinh import TEN_UNG_DUNG, VAI_TRO_ADMIN
from .thanh_phan.hop_thoai import HopThoaiThongBao, HopThoaiXacNhan, can_giua_cua_so

# Các màn hình con
from .quan_ly_phong import ManHinhQuanLyPhong
from .quan_ly_loai_phong import ManHinhQuanLyLoaiPhong
from .quan_ly_khach_hang import ManHinhQuanLyKhachHang
from .quan_ly_dat_phong import ManHinhQuanLyDatPhong
from .quan_ly_nhan_tra_phong import ManHinhNhanTraPhong
from .quan_ly_dich_vu import ManHinhQuanLyDichVu
from .quan_ly_hoa_don import ManHinhQuanLyHoaDon
from .quan_ly_nhan_vien import ManHinhQuanLyNhanVien
from .thong_ke import ManHinhThongKe


class CuaSoChinh(ctk.CTkFrame):
    """
    Khung giao diện chính chứa Sidebar và các màn hình nghiệp vụ.
    """

    def __init__(
        self,
        cua_so_goc: ctk.CTk,
        quan_ly_du_lieu: QuanLyDuLieu,
        xu_ly_dang_nhap: XuLyDangNhap,
        tai_khoan: TaiKhoan,
        khi_dang_xuat
    ):
        super().__init__(cua_so_goc, fg_color="#F8FAFC")
        self.root = cua_so_goc
        self.ql = quan_ly_du_lieu
        self.xu_ly_dn = xu_ly_dang_nhap
        self.tai_khoan = tai_khoan
        self.khi_dang_xuat = khi_dang_xuat

        # Khởi tạo các Service nghiệp vụ
        self.service_phong = XuLyPhong(self.ql)
        self.service_kh = XuLyKhachHang(self.ql)
        self.service_dp = XuLyDatPhong(self.ql)
        self.service_lt = XuLyLuuTru(self.ql)
        self.service_dv = XuLyDichVu(self.ql)
        self.service_hd = XuLyHoaDon(self.ql)
        self.service_nv = XuLyNhanVien(self.ql)
        self.service_tk = XuLyThongKe(self.ql)

        self.man_hinh_hien_tai = None
        self.cac_nut_sidebar = {}

        self._xay_dung_bo_cuc()
        self._chuyen_man_hinh("thong_ke")
        self._chay_dong_ho()

    def _xay_dung_bo_cuc(self) -> None:
        """Tạo layout: Sidebar bên trái, Header bên trên và Nội dung bên phải."""
        # 1. Sidebar bên trái
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0, fg_color="#1E293B")
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Tiêu đề khách sạn trên Sidebar
        lbl_logo = ctk.CTkLabel(
            self.sidebar,
            text="🏨 HOTEL PRO",
            font=("Segoe UI", 18, "bold"),
            text_color="#FFFFFF"
        )
        lbl_logo.pack(pady=(20, 5))

        lbl_slogan = ctk.CTkLabel(
            self.sidebar,
            text="Quản Lý Khách Sạn",
            font=("Segoe UI", 11),
            text_color="#94A3B8"
        )
        lbl_slogan.pack(pady=(0, 15))

        # Khung thông tin người dùng đang đăng nhập
        frame_user = ctk.CTkFrame(self.sidebar, fg_color="#334155", corner_radius=8)
        frame_user.pack(fill="x", padx=12, pady=(0, 15))

        nv = self.xu_ly_dn.lay_thong_tin_nhan_vien()
        ten_nv = nv.ho_ten if nv else self.tai_khoan.ten_dang_nhap

        lbl_name = ctk.CTkLabel(
            frame_user,
            text=f"👤 {ten_nv}",
            font=("Segoe UI", 12, "bold"),
            text_color="#FFFFFF"
        )
        lbl_name.pack(pady=(6, 1), padx=10, anchor="w")

        mau_vai_tro = "#10B981" if self.tai_khoan.vai_tro == VAI_TRO_ADMIN else "#38BDF8"
        lbl_role = ctk.CTkLabel(
            frame_user,
            text=f"Quyền: {self.tai_khoan.vai_tro}",
            font=("Segoe UI", 10),
            text_color=mau_vai_tro
        )
        lbl_role.pack(pady=(0, 6), padx=10, anchor="w")

        # Danh sách các nút menu chức năng
        menu_items = [
            ("thong_ke", "📊 Dashboard & Thống kê"),
            ("phong", "🚪 Quản lý Phòng"),
            ("loai_phong", "🏷️ Danh mục Loại phòng"),
            ("khach_hang", "👥 Quản lý Khách hàng"),
            ("dat_phong", "📅 Quản lý Đặt phòng"),
            ("nhan_tra_phong", "🔑 Nhận / Trả phòng"),
            ("dich_vu", "☕ Quản lý Dịch vụ"),
            ("hoa_don", "🧾 Hóa đơn & Thanh toán"),
        ]

        # Chỉ Admin mới thấy menu Nhân viên & Tài khoản
        if self.tai_khoan.vai_tro == VAI_TRO_ADMIN:
            menu_items.append(("nhan_vien", "👨‍💼 Nhân sự & Tài khoản"))

        menu_items.append(("sao_luu", "💾 Sao lưu Dữ liệu"))

        # Scrollable container cho menu nếu màn hình nhỏ
        menu_frame = ctk.CTkScrollableFrame(self.sidebar, fg_color="transparent")
        menu_frame.pack(fill="both", expand=True, padx=5, pady=0)

        for ma_mh, ten_menu in menu_items:
            btn = ctk.CTkButton(
                menu_frame,
                text=ten_menu,
                font=("Segoe UI", 12),
                anchor="w",
                height=38,
                corner_radius=6,
                fg_color="transparent",
                hover_color="#334155",
                text_color="#E2E8F0",
                command=lambda m=ma_mh: self._chuyen_man_hinh(m)
            )
            btn.pack(fill="x", padx=5, pady=2)
            self.cac_nut_sidebar[ma_mh] = btn

        # Footer sidebar: Đổi mật khẩu & Đăng xuất
        footer_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        footer_frame.pack(fill="x", side="bottom", padx=10, pady=15)

        ctk.CTkButton(
            footer_frame,
            text="🔑 Đổi mật khẩu",
            height=32,
            font=("Segoe UI", 11),
            fg_color="#334155",
            hover_color="#475569",
            command=self._mo_hop_thoai_doi_mat_khau
        ).pack(fill="x", pady=2)

        ctk.CTkButton(
            footer_frame,
            text="🚪 Đăng xuất",
            height=32,
            font=("Segoe UI", 11, "bold"),
            fg_color="#EF4444",
            hover_color="#DC2626",
            command=self._dang_xuat
        ).pack(fill="x", pady=4)

        # 2. Vùng làm việc bên phải
        self.right_container = ctk.CTkFrame(self, fg_color="#F8FAFC", corner_radius=0)
        self.right_container.pack(side="right", fill="both", expand=True)

        # Header trên cùng bên phải
        self.header = ctk.CTkFrame(self.right_container, height=50, corner_radius=0, fg_color="#FFFFFF", border_width=1, border_color="#E2E8F0")
        self.header.pack(fill="x", side="top")
        self.header.pack_propagate(False)

        self.lbl_tieu_de_trang = ctk.CTkLabel(
            self.header,
            text="HỆ THỐNG QUẢN LÝ KHÁCH SẠN",
            font=("Segoe UI", 15, "bold"),
            text_color="#1E293B"
        )
        self.lbl_tieu_de_trang.pack(side="left", padx=20)

        self.lbl_dong_ho = ctk.CTkLabel(
            self.header,
            text="",
            font=("Segoe UI", 13),
            text_color="#64748B"
        )
        self.lbl_dong_ho.pack(side="right", padx=20)

        # Khung nội dung động chứa màn hình nghiệp vụ
        self.noi_dung_frame = ctk.CTkFrame(self.right_container, fg_color="transparent")
        self.noi_dung_frame.pack(fill="both", expand=True)

    def _chuyen_man_hinh(self, ma_man_hinh: str) -> None:
        """Chuyển đổi giao diện làm việc theo màn hình được bấm chọn."""
        # 1. Đổi màu nút active trên sidebar
        for m, btn in self.cac_nut_sidebar.items():
            if m == ma_man_hinh:
                btn.configure(fg_color="#2563EB", text_color="#FFFFFF")
            else:
                btn.configure(fg_color="transparent", text_color="#E2E8F0")

        # 2. Xóa màn hình cũ
        if self.man_hinh_hien_tai:
            self.man_hinh_hien_tai.destroy()
            self.man_hinh_hien_tai = None

        # 3. Tạo màn hình mới
        if ma_man_hinh == "thong_ke":
            self.lbl_tieu_de_trang.configure(text="TỔNG QUAN DASHBOARD & BÁO CÁO DOANH THU")
            self.man_hinh_hien_tai = ManHinhThongKe(self.noi_dung_frame, self.ql, self.service_tk)
        elif ma_man_hinh == "phong":
            self.lbl_tieu_de_trang.configure(text="QUẢN LÝ DANH SÁCH PHÒNG")
            self.man_hinh_hien_tai = ManHinhQuanLyPhong(self.noi_dung_frame, self.ql, self.service_phong)
        elif ma_man_hinh == "loai_phong":
            self.lbl_tieu_de_trang.configure(text="QUẢN LÝ DANH MỤC LOẠI PHÒNG")
            self.man_hinh_hien_tai = ManHinhQuanLyLoaiPhong(self.noi_dung_frame, self.ql, self.service_phong)
        elif ma_man_hinh == "khach_hang":
            self.lbl_tieu_de_trang.configure(text="QUẢN LÝ HỒ SƠ KHÁCH HÀNG")
            self.man_hinh_hien_tai = ManHinhQuanLyKhachHang(self.noi_dung_frame, self.ql, self.service_kh)
        elif ma_man_hinh == "dat_phong":
            self.lbl_tieu_de_trang.configure(text="QUẢN LÝ ĐẶT PHÒNG TRƯỚC")
            self.man_hinh_hien_tai = ManHinhQuanLyDatPhong(self.noi_dung_frame, self.ql, self.service_dp)
        elif ma_man_hinh == "nhan_tra_phong":
            self.lbl_tieu_de_trang.configure(text="QUY TRÌNH NHẬN PHÒNG & TRẢ PHÒNG")
            self.man_hinh_hien_tai = ManHinhNhanTraPhong(
                self.noi_dung_frame, self.ql, self.service_lt, self.service_dp, self.service_dv, self.service_hd
            )
        elif ma_man_hinh == "dich_vu":
            self.lbl_tieu_de_trang.configure(text="QUẢN LÝ DANH MỤC DỊCH VỤ")
            self.man_hinh_hien_tai = ManHinhQuanLyDichVu(self.noi_dung_frame, self.ql, self.service_dv)
        elif ma_man_hinh == "hoa_don":
            self.lbl_tieu_de_trang.configure(text="QUẢN LÝ HÓA ĐƠN & THANH TOÁN")
            self.man_hinh_hien_tai = ManHinhQuanLyHoaDon(self.noi_dung_frame, self.ql, self.service_hd)
        elif ma_man_hinh == "nhan_vien":
            self.lbl_tieu_de_trang.configure(text="QUẢN LÝ NHÂN SỰ & TÀI KHOẢN")
            la_admin = (self.tai_khoan.vai_tro == VAI_TRO_ADMIN)
            self.man_hinh_hien_tai = ManHinhQuanLyNhanVien(self.noi_dung_frame, self.ql, self.service_nv, la_admin)
        elif ma_man_hinh == "sao_luu":
            self._mo_hop_thoai_sao_luu()
            # Trả lại tab thống kê
            self._chuyen_man_hinh("thong_ke")
            return

        if self.man_hinh_hien_tai:
            self.man_hinh_hien_tai.pack(fill="both", expand=True)

    def _chay_dong_ho(self) -> None:
        """Cập nhật đồng hồ thời gian thực mỗi giây."""
        bay_gio = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        self.lbl_dong_ho.configure(text=f"🕒 {bay_gio}")
        self.after(1000, self._chay_dong_ho)

    def _dang_xuat(self) -> None:
        """Xác nhận và đăng xuất người dùng."""
        xac_nhan = HopThoaiXacNhan(self.root, "Xác nhận đăng xuất", "Bạn có chắc chắn muốn đăng xuất khỏi hệ thống?")
        if xac_nhan.ket_qua:
            self.xu_ly_dn.dang_xuat()
            self.khi_dang_xuat()

    def _mo_hop_thoai_doi_mat_khau(self) -> None:
        HopThoaiDoiMatKhau(self.root, self.xu_ly_dn, self.tai_khoan)

    def _mo_hop_thoai_sao_luu(self) -> None:
        HopThoaiSaoLuuDuLieu(self.root, self.ql)


class HopThoaiDoiMatKhau(ctk.CTkToplevel):
    """Modal đổi mật khẩu cá nhân."""

    def __init__(self, cua_so_cha, xu_ly_dang_nhap: XuLyDangNhap, tai_khoan: TaiKhoan):
        super().__init__(cua_so_cha)
        self.xu_ly_dn = xu_ly_dang_nhap
        self.tai_khoan = tai_khoan
        self.title("Đổi mật khẩu")
        self.resizable(False, False)

        chieu_rong = 420
        chieu_cao = 340

        frame = ctk.CTkFrame(self, corner_radius=10)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text="ĐỔI MẬT KHẨU TÀI KHOẢN", font=("Segoe UI", 15, "bold")).pack(pady=(5, 12))

        ctk.CTkLabel(frame, text="Mật khẩu hiện tại (*):", font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=15)
        self.entry_cu = ctk.CTkEntry(frame, height=34, show="*")
        self.entry_cu.pack(fill="x", padx=15, pady=(2, 8))

        ctk.CTkLabel(frame, text="Mật khẩu mới (*):", font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=15)
        self.entry_moi = ctk.CTkEntry(frame, height=34, show="*")
        self.entry_moi.pack(fill="x", padx=15, pady=(2, 8))

        ctk.CTkLabel(frame, text="Nhập lại mật khẩu mới (*):", font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=15)
        self.entry_nhap_lai = ctk.CTkEntry(frame, height=34, show="*")
        self.entry_nhap_lai.pack(fill="x", padx=15, pady=(2, 15))

        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.pack(pady=5)

        ctk.CTkButton(btn_frame, text="Lưu thay đổi", fg_color="#10B981", hover_color="#059669", width=120, height=34, command=self._luu).pack(side="left", padx=8)
        ctk.CTkButton(btn_frame, text="Hủy", fg_color="#94A3B8", hover_color="#64748B", width=80, height=34, command=self._dong).pack(side="left", padx=8)

        self.transient(cua_so_cha)
        self.protocol("WM_DELETE_WINDOW", self._dong)
        can_giua_cua_so(self, cua_so_cha, chieu_rong, chieu_cao)
        self.grab_set()
        self.wait_window(self)

    def _dong(self) -> None:
        try:
            self.grab_release()
        except Exception:
            pass
        self.destroy()

    def _luu(self) -> None:
        cu = self.entry_cu.get()
        moi = self.entry_moi.get()
        nhap_lai = self.entry_nhap_lai.get()

        if moi != nhap_lai:
            HopThoaiThongBao(self, "Lỗi", "Mật khẩu mới nhập lại không khớp.", "loi")
            return

        tc, msg = self.xu_ly_dn.doi_mat_khau(self.tai_khoan.ma_tai_khoan, cu, moi)
        if tc:
            HopThoaiThongBao(self, "Thành công", msg, "thanh_cong")
            self._dong()
        else:
            HopThoaiThongBao(self, "Lỗi", msg, "loi")


class HopThoaiSaoLuuDuLieu(ctk.CTkToplevel):
    """Modal quản lý Sao lưu và Phục hồi dữ liệu."""

    def __init__(self, cua_so_cha, quan_ly_du_lieu: QuanLyDuLieu):
        super().__init__(cua_so_cha)
        self.ql = quan_ly_du_lieu
        self.title("Quản lý sao lưu dữ liệu")
        self.resizable(False, False)

        chieu_rong = 520
        chieu_cao = 420

        frame = ctk.CTkFrame(self, corner_radius=10)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text="SAO LƯU & PHỤC HỒI DỮ LIỆU", font=("Segoe UI", 16, "bold")).pack(pady=(5, 12))

        # Nút tạo sao lưu
        ctk.CTkButton(
            frame,
            text="📦 Tạo bản sao lưu ngay bây giờ",
            fg_color="#10B981",
            hover_color="#059669",
            height=36,
            command=self._tao_sao_luu
        ).pack(fill="x", padx=15, pady=(0, 10))

        # Danh sách các bản sao lưu
        ctk.CTkLabel(frame, text="Danh sách các bản sao lưu hiện có:", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)

        self.box_sao_luu = ctk.CTkScrollableFrame(frame, height=180)
        self.box_sao_luu.pack(fill="both", expand=True, padx=15, pady=5)

        self._tai_danh_sach_backup()

        ctk.CTkButton(frame, text="Đóng", fg_color="#94A3B8", hover_color="#64748B", width=100, height=34, command=self._dong).pack(pady=10)

        self.transient(cua_so_cha)
        self.protocol("WM_DELETE_WINDOW", self._dong)
        can_giua_cua_so(self, cua_so_cha, chieu_rong, chieu_cao)
        self.grab_set()
        self.wait_window(self)

    def _dong(self) -> None:
        try:
            self.grab_release()
        except Exception:
            pass
        self.destroy()

    def _tai_danh_sach_backup(self) -> None:
        for w in self.box_sao_luu.winfo_children():
            w.destroy()

        ds = QuanLySaoLuu.lay_danh_sach_ban_sao_luu()
        if not ds:
            ctk.CTkLabel(self.box_sao_luu, text="Chưa có bản sao lưu nào.", text_color="#94A3B8").pack(pady=10)
            return

        for item in ds:
            row = ctk.CTkFrame(self.box_sao_luu, fg_color="#F1F5F9", corner_radius=6)
            row.pack(fill="x", pady=2, padx=2)

            ctk.CTkLabel(row, text=f"📁 {item['ten']} ({item['so_tep']} tệp)", font=("Segoe UI", 11)).pack(side="left", padx=10, pady=6)
            ctk.CTkButton(
                row,
                text="Phục hồi",
                width=75,
                height=26,
                fg_color="#F59E0B",
                hover_color="#D97706",
                font=("Segoe UI", 10, "bold"),
                command=lambda d=item["duong_dan"]: self._phuc_hoi(d)
            ).pack(side="right", padx=6)

    def _tao_sao_luu(self) -> None:
        path = QuanLySaoLuu.tao_ban_sao_luu("thu_cong")
        HopThoaiThongBao(self, "Thành công", f"Đã tạo bản sao lưu dữ liệu tại:\n{path.name}", "thanh_cong")
        self._tai_danh_sach_backup()

    def _phuc_hoi(self, duong_dan) -> None:
        xac_nhan = HopThoaiXacNhan(
            self,
            "Xác nhận phục hồi",
            f"Hệ thống sẽ thay thế dữ liệu hiện tại bằng bản sao lưu '{duong_dan.name}'. Tiếp tục?"
        )
        if xac_nhan.ket_qua:
            tc = QuanLySaoLuu.khoi_phuc_tu_ban_sao(duong_dan)
            if tc:
                self.ql.tai_toan_bo_du_lieu()
                HopThoaiThongBao(self, "Thành công", "Đã phục hồi dữ liệu thành công! Hệ thống đã nạp lại dữ liệu.", "thanh_cong")
                self._dong()
            else:
                HopThoaiThongBao(self, "Lỗi", "Không thể phục hồi dữ liệu.", "loi")
