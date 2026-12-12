"""
Module quan_ly_nhan_vien: Màn hình quản lý hồ sơ nhân sự và phân quyền tài khoản hệ thống (dành cho Admin).
"""

import customtkinter as ctk
from typing import Optional
from luu_tru.quan_ly_du_lieu import QuanLyDuLieu
from xu_ly.xu_ly_nhan_vien import XuLyNhanVien
from mo_hinh.nhan_vien import NhanVien
from mo_hinh.tai_khoan import TaiKhoan
from tien_ich.cau_hinh import (
    TRANG_THAI_NV_DANG_LAM,
    TRANG_THAI_NV_NGHI_VIEC,
    VAI_TRO_ADMIN,
    VAI_TRO_NHAN_VIEN,
)
from tien_ich.dinh_dang import dinh_dang_ngay_hien_thi
from .thanh_phan.bang_du_lieu import BangDuLieu
from .thanh_phan.thanh_tim_kiem import ThanhTimKiem
from .thanh_phan.hop_thoai import HopThoaiThongBao, HopThoaiXacNhan, can_giua_cua_so


class ManHinhQuanLyNhanVien(ctk.CTkFrame):
    """Giao diện quản lý nhân viên và tài khoản người dùng."""

    def __init__(self, cua_so_cha, quan_ly_du_lieu: QuanLyDuLieu, xu_ly_nhan_vien: XuLyNhanVien, la_admin: bool = False):
        super().__init__(cua_so_cha, fg_color="transparent")
        self.ql = quan_ly_du_lieu
        self.service = xu_ly_nhan_vien
        self.la_admin = la_admin

        self._xay_dung_giao_dien()
        self.tai_du_lieu_len_bang()

    def _xay_dung_giao_dien(self) -> None:
        """Thiết kế bố cục giao diện quản lý nhân sự."""
        frame_top = ctk.CTkFrame(self, fg_color="transparent")
        frame_top.pack(fill="x", padx=20, pady=(15, 10))

        lbl_tieu_de = ctk.CTkLabel(
            frame_top,
            text="👨‍💼 QUẢN LÝ NHÂN SỰ & TÀI KHOẢN",
            font=("Segoe UI", 20, "bold"),
            text_color="#1E293B"
        )
        lbl_tieu_de.pack(side="left")

        # Tabview chia hai mục: Nhân viên & Tài khoản
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        self.tab_nv = self.tabview.add("👥 DANH SÁCH NHÂN VIÊN")
        self.tab_tk = self.tabview.add("🔐 QUẢN TRỊ TÀI KHOẢN")

        self._xay_dung_tab_nhan_vien()
        self._xay_dung_tab_tai_khoan()

    def _xay_dung_tab_nhan_vien(self) -> None:
        """Tab quản lý thông tin nhân viên."""
        frame_nut_tren = ctk.CTkFrame(self.tab_nv, fg_color="transparent")
        frame_nut_tren.pack(fill="x", padx=10, pady=(5, 5))

        btn_them = ctk.CTkButton(
            frame_nut_tren,
            text="+ Thêm nhân viên mới",
            font=("Segoe UI", 12, "bold"),
            fg_color="#10B981",
            hover_color="#059669",
            height=34,
            command=self._mo_hop_thoai_them_nv
        )
        btn_them.pack(side="right")

        self.thanh_tim_kiem_nv = ThanhTimKiem(
            self.tab_nv,
            goi_y_tim_kiem="Tìm theo họ tên, SĐT, mã NV hoặc chức vụ...",
            su_kien_tim_kiem=self._tim_kiem_nv,
            su_kien_lam_moi=self.tai_du_lieu_nv
        )
        self.thanh_tim_kiem_nv.pack(fill="x", padx=10, pady=(0, 10))

        cot = [
            ("ma_nv", "Mã NV", 85),
            ("ho_ten", "Họ và tên", 180),
            ("gioi_tinh", "Giới tính", 80),
            ("ngay_sinh", "Ngày sinh", 100),
            ("sdt", "Số điện thoại", 120),
            ("chuc_vu", "Chức vụ", 130),
            ("ngay_vao_lam", "Ngày vào làm", 110),
            ("trang_thai", "Trạng thái", 120),
        ]
        self.bang_nv = BangDuLieu(self.tab_nv, danh_sach_cot=cot, su_kien_nhap_dup=lambda d: self._mo_hop_thoai_sua_nv())
        self.bang_nv.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        frame_action = ctk.CTkFrame(self.tab_nv, fg_color="transparent")
        frame_action.pack(fill="x", padx=10, pady=(0, 10))

        ctk.CTkButton(
            frame_action,
            text="✏️ Sửa nhân viên",
            fg_color="#3B82F6",
            hover_color="#2563EB",
            width=120,
            height=34,
            command=self._mo_hop_thoai_sua_nv
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            frame_action,
            text="🗑️ Xóa / Nghỉ việc",
            fg_color="#EF4444",
            hover_color="#DC2626",
            width=130,
            height=34,
            command=self._xoa_nhan_vien
        ).pack(side="left")

    def _xay_dung_tab_tai_khoan(self) -> None:
        """Tab quản trị tài khoản đăng nhập (Chỉ dành cho Admin)."""
        if not self.la_admin:
            lbl_cam = ctk.CTkLabel(
                self.tab_tk,
                text="⛔ CHỨC NĂNG DÀNH RIÊNG CHO QUẢN TRỊ VIÊN (ADMIN)\nBạn không có quyền quản lý tài khoản người dùng.",
                font=("Segoe UI", 14, "bold"),
                text_color="#EF4444"
            )
            lbl_cam.pack(expand=True)
            return

        frame_nut_tren = ctk.CTkFrame(self.tab_tk, fg_color="transparent")
        frame_nut_tren.pack(fill="x", padx=10, pady=(5, 10))

        ctk.CTkButton(
            frame_nut_tren,
            text="+ Cấp tài khoản mới",
            font=("Segoe UI", 12, "bold"),
            fg_color="#10B981",
            hover_color="#059669",
            height=34,
            command=self._mo_hop_thoai_them_tk
        ).pack(side="right")

        cot = [
            ("ma_tk", "Mã TK", 85),
            ("ten_dang_nhap", "Tên đăng nhập", 150),
            ("vai_tro", "Vai trò / Quyền", 130),
            ("ma_nv", "Mã nhân viên", 110),
            ("ten_nv", "Họ tên nhân viên", 180),
            ("trang_thai", "Trạng thái", 130),
        ]
        self.bang_tk = BangDuLieu(self.tab_tk, danh_sach_cot=cot)
        self.bang_tk.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        frame_action = ctk.CTkFrame(self.tab_tk, fg_color="transparent")
        frame_action.pack(fill="x", padx=10, pady=(0, 10))

        ctk.CTkButton(
            frame_action,
            text="🔒 Khóa / Mở khóa TK",
            fg_color="#F59E0B",
            hover_color="#D97706",
            width=150,
            height=34,
            command=self._khoa_mo_khoa_tk
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            frame_action,
            text="🔑 Đặt lại mật khẩu",
            fg_color="#3B82F6",
            hover_color="#2563EB",
            width=140,
            height=34,
            command=self._dat_lai_mat_khau_tk
        ).pack(side="left")

    def tai_du_lieu_len_bang(self) -> None:
        """Nạp dữ liệu cho cả hai bảng."""
        self.tai_du_lieu_nv()
        if self.la_admin:
            self.tai_du_lieu_tk()

    def tai_du_lieu_nv(self) -> None:
        danh_sach = self.service.lay_danh_sach_nhan_vien()
        hang_du_lieu = []
        for nv in danh_sach:
            hang_du_lieu.append([
                nv.ma_nhan_vien,
                nv.ho_ten,
                nv.gioi_tinh,
                dinh_dang_ngay_hien_thi(nv.ngay_sinh),
                nv.so_dien_thoai or "Chưa có",
                nv.chuc_vu,
                dinh_dang_ngay_hien_thi(nv.ngay_vao_lam),
                nv.ten_trang_thai
            ])
        self.bang_nv.nap_danh_sach(hang_du_lieu)

    def tai_du_lieu_tk(self) -> None:
        danh_sach = self.service.lay_danh_sach_tai_khoan()
        hang_du_lieu = []
        for tk in danh_sach:
            nv = self.ql.ds_nhan_vien.get(tk.ma_nhan_vien)
            ten_nv = nv.ho_ten if nv else "Chưa gán"
            tt_str = "Đang kích hoạt" if tk.trang_thai else "Đã bị khóa"
            hang_du_lieu.append([
                tk.ma_tai_khoan,
                tk.ten_dang_nhap,
                tk.vai_tro,
                tk.ma_nhan_vien or "N/A",
                ten_nv,
                tt_str
            ])
        self.bang_tk.nap_danh_sach(hang_du_lieu)

    def _tim_kiem_nv(self, tu_khoa: str, bo_loc: dict) -> None:
        danh_sach = self.service.tim_kiem_nhan_vien(tu_khoa)
        hang_du_lieu = []
        for nv in danh_sach:
            hang_du_lieu.append([
                nv.ma_nhan_vien,
                nv.ho_ten,
                nv.gioi_tinh,
                dinh_dang_ngay_hien_thi(nv.ngay_sinh),
                nv.so_dien_thoai or "Chưa có",
                nv.chuc_vu,
                dinh_dang_ngay_hien_thi(nv.ngay_vao_lam),
                nv.ten_trang_thai
            ])
        self.bang_nv.nap_danh_sach(hang_du_lieu)

    def _mo_hop_thoai_them_nv(self) -> None:
        HopThoaiBieuMauNhanVien(self, tieu_de="Thêm nhân viên mới", on_save=self.tai_du_lieu_nv)

    def _mo_hop_thoai_sua_nv(self) -> None:
        dong = self.bang_nv.lay_dong_dang_chon()
        if not dong:
            HopThoaiThongBao(self, "Chú ý", "Vui lòng chọn một nhân viên trên bảng để sửa.", "canh_bao")
            return
        nv = self.ql.ds_nhan_vien.get(dong["ma_nv"])
        if nv:
            HopThoaiBieuMauNhanVien(self, tieu_de=f"Sửa hồ sơ {nv.ho_ten}", nhan_vien=nv, on_save=self.tai_du_lieu_nv)

    def _xoa_nhan_vien(self) -> None:
        dong = self.bang_nv.lay_dong_dang_chon()
        if not dong:
            HopThoaiThongBao(self, "Chú ý", "Vui lòng chọn nhân viên cần xóa.", "canh_bao")
            return

        ma_nv = dong["ma_nv"]
        ho_ten = dong["ho_ten"]

        xac_nhan = HopThoaiXacNhan(
            self,
            "Xác nhận xóa/nghỉ việc",
            f"Bạn có chắc muốn xóa hoặc cập nhật nghỉ việc cho nhân viên '{ho_ten}' ({ma_nv})?"
        )
        if xac_nhan.ket_qua:
            tc, msg = self.service.xoa_nhan_vien(ma_nv)
            HopThoaiThongBao(self, "Thông báo", msg, "thanh_cong" if tc else "loi")
            self.tai_du_lieu_len_bang()

    def _mo_hop_thoai_them_tk(self) -> None:
        HopThoaiBieuMauTaiKhoan(self, on_save=self.tai_du_lieu_tk)

    def _khoa_mo_khoa_tk(self) -> None:
        dong = self.bang_tk.lay_dong_dang_chon()
        if not dong:
            HopThoaiThongBao(self, "Chú ý", "Vui lòng chọn tài khoản cần khóa/mở khóa.", "canh_bao")
            return

        ma_tk = dong["ma_tk"]
        tc, msg = self.service.doi_trang_thai_khoa_tai_khoan(ma_tk)
        HopThoaiThongBao(self, "Kết quả", msg, "thanh_cong" if tc else "loi")
        self.tai_du_lieu_tk()

    def _dat_lai_mat_khau_tk(self) -> None:
        dong = self.bang_tk.lay_dong_dang_chon()
        if not dong:
            HopThoaiThongBao(self, "Chú ý", "Vui lòng chọn tài khoản cần đặt lại mật khẩu.", "canh_bao")
            return

        ma_tk = dong["ma_tk"]
        user = dong["ten_dang_nhap"]
        HopThoaiDatLaiMatKhau(self, ma_tai_khoan=ma_tk, ten_dang_nhap=user)


class HopThoaiBieuMauNhanVien(ctk.CTkToplevel):
    """Cửa sổ Modal thêm hoặc sửa hồ sơ nhân viên."""

    def __init__(self, cua_so_cha, tieu_de: str, nhan_vien: Optional[NhanVien] = None, on_save=None):
        super().__init__(cua_so_cha)
        self.cua_so_cha = cua_so_cha
        self.nhan_vien = nhan_vien
        self.on_save = on_save
        self.title(tieu_de)
        self.resizable(False, False)

        chieu_rong = 480
        chieu_cao = 540

        frame = ctk.CTkFrame(self, corner_radius=10)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text=tieu_de, font=("Segoe UI", 16, "bold")).pack(pady=(5, 12))

        # Họ tên
        ctk.CTkLabel(frame, text="Họ và tên (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.entry_ten = ctk.CTkEntry(frame, height=34)
        self.entry_ten.pack(fill="x", padx=15, pady=(2, 8))

        # Giới tính & Ngày sinh
        f_row1 = ctk.CTkFrame(frame, fg_color="transparent")
        f_row1.pack(fill="x", padx=15, pady=4)

        f_gt = ctk.CTkFrame(f_row1, fg_color="transparent")
        f_gt.pack(side="left", fill="x", expand=True, padx=(0, 5))
        ctk.CTkLabel(f_gt, text="Giới tính:", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        self.var_gt = ctk.StringVar(value="Nam")
        self.combo_gt = ctk.CTkOptionMenu(f_gt, values=["Nam", "Nữ", "Khác"], variable=self.var_gt, height=34)
        self.combo_gt.pack(fill="x")

        f_ns = ctk.CTkFrame(f_row1, fg_color="transparent")
        f_ns.pack(side="left", fill="x", expand=True, padx=(5, 0))
        ctk.CTkLabel(f_ns, text="Ngày sinh (YYYY-MM-DD):", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        self.entry_ns = ctk.CTkEntry(f_ns, height=34)
        self.entry_ns.pack(fill="x")

        # Số điện thoại & Chức vụ
        f_row2 = ctk.CTkFrame(frame, fg_color="transparent")
        f_row2.pack(fill="x", padx=15, pady=4)

        f_sdt = ctk.CTkFrame(f_row2, fg_color="transparent")
        f_sdt.pack(side="left", fill="x", expand=True, padx=(0, 5))
        ctk.CTkLabel(f_sdt, text="Số điện thoại:", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        self.entry_sdt = ctk.CTkEntry(f_sdt, height=34)
        self.entry_sdt.pack(fill="x")

        f_cv = ctk.CTkFrame(f_row2, fg_color="transparent")
        f_cv.pack(side="left", fill="x", expand=True, padx=(5, 0))
        ctk.CTkLabel(f_cv, text="Chức vụ:", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        self.entry_cv = ctk.CTkEntry(f_cv, height=34)
        self.entry_cv.pack(fill="x")
        self.entry_cv.insert(0, "Lễ tân")

        # Ngày vào làm
        ctk.CTkLabel(frame, text="Ngày vào làm (YYYY-MM-DD):", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15, pady=(4, 0))
        self.entry_nvl = ctk.CTkEntry(frame, height=34)
        self.entry_nvl.pack(fill="x", padx=15, pady=(2, 8))

        # Trạng thái
        ctk.CTkLabel(frame, text="Trạng thái:", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.var_tt = ctk.StringVar(value="Đang làm việc")
        self.combo_tt = ctk.CTkOptionMenu(frame, values=["Đang làm việc", "Đã nghỉ việc"], variable=self.var_tt, height=34)
        self.combo_tt.pack(fill="x", padx=15, pady=(2, 15))

        if self.nhan_vien:
            self.entry_ten.insert(0, self.nhan_vien.ho_ten)
            self.var_gt.set(self.nhan_vien.gioi_tinh)
            self.entry_ns.insert(0, self.nhan_vien.ngay_sinh)
            self.entry_sdt.insert(0, self.nhan_vien.so_dien_thoai)
            self.entry_cv.delete(0, "end")
            self.entry_cv.insert(0, self.nhan_vien.chuc_vu)
            self.entry_nvl.insert(0, self.nhan_vien.ngay_vao_lam)
            self.var_tt.set("Đang làm việc" if self.nhan_vien.trang_thai == TRANG_THAI_NV_DANG_LAM else "Đã nghỉ việc")

        # Nút Lưu
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.pack(pady=10)

        ctk.CTkButton(btn_frame, text="Lưu thông tin", fg_color="#10B981", hover_color="#059669", width=120, height=36, command=self._luu).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Hủy bỏ", fg_color="#94A3B8", hover_color="#64748B", width=100, height=36, command=self._dong).pack(side="left", padx=10)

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
        ho_ten = self.entry_ten.get().strip()
        gt = self.var_gt.get()
        ns = self.entry_ns.get().strip()
        sdt = self.entry_sdt.get().strip()
        cv = self.entry_cv.get().strip()
        nvl = self.entry_nvl.get().strip()
        tt = TRANG_THAI_NV_DANG_LAM if self.var_tt.get() == "Đang làm việc" else TRANG_THAI_NV_NGHI_VIEC

        service = self.cua_so_cha.service
        if self.nhan_vien:
            tc, msg = service.sua_nhan_vien(self.nhan_vien.ma_nhan_vien, ho_ten, ns, gt, sdt, cv, nvl, tt)
        else:
            tc, msg, _ = service.them_nhan_vien(ho_ten, ns, gt, sdt, cv, nvl, tt)

        if tc:
            HopThoaiThongBao(self.cua_so_cha, "Thành công", msg, "thanh_cong")
            if self.on_save:
                self.on_save()
            self._dong()
        else:
            HopThoaiThongBao(self, "Lỗi", msg, "loi")


class HopThoaiBieuMauTaiKhoan(ctk.CTkToplevel):
    """Modal tạo tài khoản đăng nhập cho nhân viên."""

    def __init__(self, cua_so_cha, on_save=None):
        super().__init__(cua_so_cha)
        self.cua_so_cha = cua_so_cha
        self.on_save = on_save
        self.title("Cấp tài khoản đăng nhập")
        self.resizable(False, False)

        chieu_rong = 450
        chieu_cao = 440

        frame = ctk.CTkFrame(self, corner_radius=10)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text="CẤP TÀI KHOẢN ĐĂNG NHẬP", font=("Segoe UI", 16, "bold")).pack(pady=(5, 15))

        # Chọn nhân viên
        ctk.CTkLabel(frame, text="Nhân viên sở hữu tài khoản (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        ds_nv = list(self.cua_so_cha.ql.ds_nhan_vien.values())
        ds_nv_str = [f"{nv.ho_ten} ({nv.ma_nhan_vien}) - {nv.chuc_vu}" for nv in ds_nv] or ["Chưa có nhân viên"]
        self.var_nv = ctk.StringVar(value=ds_nv_str[0])
        self.combo_nv = ctk.CTkOptionMenu(frame, values=ds_nv_str, variable=self.var_nv, height=34)
        self.combo_nv.pack(fill="x", padx=15, pady=(2, 10))

        # Tên đăng nhập
        ctk.CTkLabel(frame, text="Tên đăng nhập (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.entry_user = ctk.CTkEntry(frame, height=34)
        self.entry_user.pack(fill="x", padx=15, pady=(2, 10))

        # Mật khẩu khởi tạo
        ctk.CTkLabel(frame, text="Mật khẩu khởi tạo (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.entry_pass = ctk.CTkEntry(frame, height=34)
        self.entry_pass.pack(fill="x", padx=15, pady=(2, 10))
        self.entry_pass.insert(0, "123456")

        # Phân quyền vai trò
        ctk.CTkLabel(frame, text="Quyền hạn / Vai trò:", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.var_vt = ctk.StringVar(value=VAI_TRO_NHAN_VIEN)
        self.combo_vt = ctk.CTkOptionMenu(frame, values=[VAI_TRO_NHAN_VIEN, VAI_TRO_ADMIN], variable=self.var_vt, height=34)
        self.combo_vt.pack(fill="x", padx=15, pady=(2, 15))

        # Nút Tạo
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.pack(pady=10)

        ctk.CTkButton(btn_frame, text="Tạo tài khoản", fg_color="#10B981", hover_color="#059669", width=130, height=36, command=self._luu).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Hủy bỏ", fg_color="#94A3B8", hover_color="#64748B", width=100, height=36, command=self._dong).pack(side="left", padx=10)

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
        import re
        nv_str = self.var_nv.get()
        user = self.entry_user.get().strip()
        mk = self.entry_pass.get()
        vt = self.var_vt.get()

        m = re.search(r"\((NV\d+)\)", nv_str)
        ma_nv = m.group(1) if m else ""

        tc, msg, _ = self.cua_so_cha.service.tao_tai_khoan(user, mk, vt, ma_nv)
        if tc:
            HopThoaiThongBao(self.cua_so_cha, "Thành công", msg, "thanh_cong")
            if self.on_save:
                self.on_save()
            self._dong()
        else:
            HopThoaiThongBao(self, "Lỗi tạo tài khoản", msg, "loi")


class HopThoaiDatLaiMatKhau(ctk.CTkToplevel):
    """Modal đặt lại mật khẩu cho tài khoản."""

    def __init__(self, cua_so_cha, ma_tai_khoan: str, ten_dang_nhap: str):
        super().__init__(cua_so_cha)
        self.cua_so_cha = cua_so_cha
        self.ma_tai_khoan = ma_tai_khoan
        self.title("Đặt lại mật khẩu")
        self.resizable(False, False)

        chieu_rong = 400
        chieu_cao = 260

        frame = ctk.CTkFrame(self, corner_radius=10)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text=f"ĐẶT LẠI MẬT KHẨU: {ten_dang_nhap}", font=("Segoe UI", 14, "bold")).pack(pady=(5, 12))

        ctk.CTkLabel(frame, text="Mật khẩu mới (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.entry_pass = ctk.CTkEntry(frame, height=34, show="*")
        self.entry_pass.pack(fill="x", padx=15, pady=(2, 15))

        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.pack(pady=5)

        ctk.CTkButton(btn_frame, text="Cập nhật mật khẩu", fg_color="#10B981", hover_color="#059669", width=140, height=34, command=self._luu).pack(side="left", padx=8)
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
        mk = self.entry_pass.get()
        tc, msg = self.cua_so_cha.service.dat_lai_mat_khau(self.ma_tai_khoan, mk)
        if tc:
            HopThoaiThongBao(self.cua_so_cha, "Thành công", msg, "thanh_cong")
            self._dong()
        else:
            HopThoaiThongBao(self, "Lỗi", msg, "loi")
