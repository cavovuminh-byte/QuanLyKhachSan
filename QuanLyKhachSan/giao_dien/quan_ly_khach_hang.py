"""
Module quan_ly_khach_hang: Màn hình quản lý thông tin khách hàng và tra cứu lịch sử giao dịch.
"""

import customtkinter as ctk
from typing import Optional
from luu_tru.quan_ly_du_lieu import QuanLyDuLieu
from xu_ly.xu_ly_khach_hang import XuLyKhachHang
from mo_hinh.khach_hang import KhachHang
from tien_ich.dinh_dang import dinh_dang_tien, dinh_dang_gio_hien_thi
from .thanh_phan.bang_du_lieu import BangDuLieu
from .thanh_phan.thanh_tim_kiem import ThanhTimKiem
from .thanh_phan.hop_thoai import HopThoaiThongBao, HopThoaiXacNhan, can_giua_cua_so


class ManHinhQuanLyKhachHang(ctk.CTkFrame):
    """Giao diện danh sách hồ sơ khách hàng."""

    def __init__(self, cua_so_cha, quan_ly_du_lieu: QuanLyDuLieu, xu_ly_khach_hang: XuLyKhachHang):
        super().__init__(cua_so_cha, fg_color="transparent")
        self.ql = quan_ly_du_lieu
        self.service = xu_ly_khach_hang

        self._xay_dung_giao_dien()
        self.tai_du_lieu_len_bang()

    def _xay_dung_giao_dien(self) -> None:
        """Thiết kế bố cục màn hình khách hàng."""
        # 1. Thanh tiêu đề & nút thêm mới
        frame_top = ctk.CTkFrame(self, fg_color="transparent")
        frame_top.pack(fill="x", padx=20, pady=(15, 10))

        lbl_tieu_de = ctk.CTkLabel(
            frame_top,
            text="👥 QUẢN LÝ KHÁCH HÀNG",
            font=("Segoe UI", 20, "bold"),
            text_color="#1E293B"
        )
        lbl_tieu_de.pack(side="left")

        btn_them = ctk.CTkButton(
            frame_top,
            text="+ Đăng ký khách hàng mới",
            font=("Segoe UI", 12, "bold"),
            fg_color="#10B981",
            hover_color="#059669",
            height=36,
            command=self._mo_hop_thoai_them
        )
        btn_them.pack(side="right")

        # 2. Thanh tìm kiếm
        self.thanh_tim_kiem = ThanhTimKiem(
            self,
            goi_y_tim_kiem="Tìm theo họ tên, số điện thoại, CCCD hoặc mã KH...",
            su_kien_tim_kiem=self._tim_kiem,
            su_kien_lam_moi=self.tai_du_lieu_len_bang
        )
        self.thanh_tim_kiem.pack(fill="x", padx=20, pady=(0, 10))

        # 3. Bảng danh sách khách hàng
        cot = [
            ("ma_kh", "Mã KH", 90),
            ("ho_ten", "Họ và tên", 180),
            ("sdt", "Số điện thoại", 130),
            ("cccd", "CCCD / Hộ chiếu", 140),
            ("email", "Email", 180),
            ("dia_chi", "Địa chỉ cư trú", 200),
            ("ghi_chu", "Ghi chú", 180),
        ]
        self.bang = BangDuLieu(self, danh_sach_cot=cot, su_kien_nhap_dup=lambda d: self._xem_lich_su())
        self.bang.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        # 4. Thanh nút thao tác
        frame_action = ctk.CTkFrame(self, fg_color="transparent")
        frame_action.pack(fill="x", padx=20, pady=(0, 15))

        ctk.CTkButton(
            frame_action,
            text="📜 Xem lịch sử ở / đặt phòng",
            fg_color="#8B5CF6",
            hover_color="#7C3AED",
            height=34,
            command=self._xem_lich_su
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            frame_action,
            text="✏️ Sửa thông tin",
            fg_color="#3B82F6",
            hover_color="#2563EB",
            width=120,
            height=34,
            command=self._mo_hop_thoai_sua
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            frame_action,
            text="🗑️ Xóa khách hàng",
            fg_color="#EF4444",
            hover_color="#DC2626",
            width=130,
            height=34,
            command=self._xoa_khach_hang
        ).pack(side="left")

    def tai_du_lieu_len_bang(self) -> None:
        """Nạp danh sách khách hàng lên bảng."""
        danh_sach = self.service.lay_danh_sach_khach_hang()
        hang_du_lieu = []
        for kh in danh_sach:
            hang_du_lieu.append([
                kh.ma_khach_hang,
                kh.ho_ten,
                kh.so_dien_thoai,
                kh.cccd or "Chưa có",
                kh.email or "Chưa có",
                kh.dia_chi or "Chưa rõ",
                kh.ghi_chu
            ])
        self.bang.nap_danh_sach(hang_du_lieu)

    def _tim_kiem(self, tu_khoa: str, bo_loc: dict) -> None:
        """Tìm kiếm khách hàng theo từ khóa."""
        danh_sach = self.service.tim_kiem_khach_hang(tu_khoa)
        hang_du_lieu = []
        for kh in danh_sach:
            hang_du_lieu.append([
                kh.ma_khach_hang,
                kh.ho_ten,
                kh.so_dien_thoai,
                kh.cccd or "Chưa có",
                kh.email or "Chưa có",
                kh.dia_chi or "Chưa rõ",
                kh.ghi_chu
            ])
        self.bang.nap_danh_sach(hang_du_lieu)

    def _mo_hop_thoai_them(self) -> None:
        HopThoaiBieuMauKhachHang(self, tieu_de="Đăng ký khách hàng mới", on_save=self.tai_du_lieu_len_bang)

    def _mo_hop_thoai_sua(self) -> None:
        dong = self.bang.lay_dong_dang_chon()
        if not dong:
            HopThoaiThongBao(self, "Chú ý", "Vui lòng chọn khách hàng trên bảng để sửa.", "canh_bao")
            return
        kh = self.ql.ds_khach_hang.get(dong["ma_kh"])
        if kh:
            HopThoaiBieuMauKhachHang(self, tieu_de=f"Sửa thông tin {kh.ho_ten}", khach_hang=kh, on_save=self.tai_du_lieu_len_bang)

    def _xoa_khach_hang(self) -> None:
        dong = self.bang.lay_dong_dang_chon()
        if not dong:
            HopThoaiThongBao(self, "Chú ý", "Vui lòng chọn khách hàng cần xóa.", "canh_bao")
            return

        ma_kh = dong["ma_kh"]
        ho_ten = dong["ho_ten"]

        xac_nhan = HopThoaiXacNhan(
            self,
            "Xác nhận xóa",
            f"Bạn có chắc muốn xóa khách hàng '{ho_ten}' ({ma_kh}) không?"
        )
        if xac_nhan.ket_qua:
            tc, msg = self.service.xoa_khach_hang(ma_kh)
            if tc:
                HopThoaiThongBao(self, "Thành công", msg, "thanh_cong")
                self.tai_du_lieu_len_bang()
            else:
                HopThoaiThongBao(self, "Không thể xóa", msg, "loi")

    def _xem_lich_su(self) -> None:
        """Mở cửa sổ xem lịch sử đặt phòng & hóa đơn của khách."""
        dong = self.bang.lay_dong_dang_chon()
        if not dong:
            HopThoaiThongBao(self, "Chú ý", "Vui lòng chọn khách hàng cần xem lịch sử.", "canh_bao")
            return
        ma_kh = dong["ma_kh"]
        HopThoaiLichSuKhachHang(self, ma_khach_hang=ma_kh)


class HopThoaiBieuMauKhachHang(ctk.CTkToplevel):
    """Cửa sổ Modal thêm hoặc sửa thông tin khách hàng."""

    def __init__(self, cua_so_cha, tieu_de: str, khach_hang: Optional[KhachHang] = None, on_save=None):
        super().__init__(cua_so_cha)
        self.cua_so_cha = cua_so_cha
        self.khach_hang = khach_hang
        self.on_save = on_save
        self.title(tieu_de)
        self.resizable(False, False)

        chieu_rong = 500
        chieu_cao = 640

        frame = ctk.CTkFrame(self, corner_radius=10)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text=tieu_de, font=("Segoe UI", 16, "bold")).pack(pady=(5, 10))

        # Nút Xác nhận Lưu / Hủy (gắn dưới cùng để luôn hiển thị đầy đủ)
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.pack(side="bottom", pady=(10, 15))

        ctk.CTkButton(
            btn_frame,
            text="✓ Xác nhận lưu",
            font=("Segoe UI", 12, "bold"),
            fg_color="#10B981",
            hover_color="#059669",
            width=140,
            height=36,
            command=self._luu
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            btn_frame,
            text="✕ Hủy bỏ",
            font=("Segoe UI", 12),
            fg_color="#94A3B8",
            hover_color="#64748B",
            width=110,
            height=36,
            command=self._dong
        ).pack(side="left", padx=10)

        # Các trường thông tin nhập liệu
        # Họ tên
        ctk.CTkLabel(frame, text="Họ và tên (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.entry_ten = ctk.CTkEntry(frame, height=34)
        self.entry_ten.pack(fill="x", padx=15, pady=(2, 6))

        # Số điện thoại
        ctk.CTkLabel(frame, text="Số điện thoại (* 10 số):", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.entry_sdt = ctk.CTkEntry(frame, height=34)
        self.entry_sdt.pack(fill="x", padx=15, pady=(2, 6))

        # CCCD / Hộ chiếu
        ctk.CTkLabel(frame, text="Số CCCD / Hộ chiếu:", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.entry_cccd = ctk.CTkEntry(frame, height=34)
        self.entry_cccd.pack(fill="x", padx=15, pady=(2, 6))

        # Email
        ctk.CTkLabel(frame, text="Địa chỉ Email:", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.entry_email = ctk.CTkEntry(frame, height=34)
        self.entry_email.pack(fill="x", padx=15, pady=(2, 6))

        # Địa chỉ
        ctk.CTkLabel(frame, text="Địa chỉ thường trú:", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.entry_dia_chi = ctk.CTkEntry(frame, height=34)
        self.entry_dia_chi.pack(fill="x", padx=15, pady=(2, 6))

        # Ghi chú
        ctk.CTkLabel(frame, text="Ghi chú:", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.entry_ghi_chu = ctk.CTkEntry(frame, height=34)
        self.entry_ghi_chu.pack(fill="x", padx=15, pady=(2, 10))

        if self.khach_hang:
            self.entry_ten.insert(0, self.khach_hang.ho_ten)
            self.entry_sdt.insert(0, self.khach_hang.so_dien_thoai)
            self.entry_cccd.insert(0, self.khach_hang.cccd)
            self.entry_email.insert(0, self.khach_hang.email)
            self.entry_dia_chi.insert(0, self.khach_hang.dia_chi)
            self.entry_ghi_chu.insert(0, self.khach_hang.ghi_chu)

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
        sdt = self.entry_sdt.get().strip()
        cccd = self.entry_cccd.get().strip()
        email = self.entry_email.get().strip()
        dia_chi = self.entry_dia_chi.get().strip()
        ghi_chu = self.entry_ghi_chu.get().strip()

        if not ho_ten:
            HopThoaiThongBao(self, "Lỗi kiểm tra", "Vui lòng nhập họ và tên khách hàng.", "loi")
            return
        if not sdt:
            HopThoaiThongBao(self, "Lỗi kiểm tra", "Vui lòng nhập số điện thoại khách hàng.", "loi")
            return

        # Hộp thoại xác nhận trước khi lưu
        thao_tac = "cập nhật thông tin" if self.khach_hang else "đăng ký"
        xac_nhan = HopThoaiXacNhan(
            self,
            "Xác nhận lưu khách hàng",
            f"Bạn có chắc chắn muốn {thao_tac} khách hàng '{ho_ten}' không?"
        )
        if not xac_nhan.ket_qua:
            try:
                self.grab_set()
            except Exception:
                pass
            return

        service = self.cua_so_cha.service
        if self.khach_hang:
            tc, msg = service.sua_khach_hang(self.khach_hang.ma_khach_hang, ho_ten, sdt, email, cccd, dia_chi, ghi_chu)
        else:
            tc, msg, _ = service.them_khach_hang(ho_ten, sdt, email, cccd, dia_chi, ghi_chu)

        if tc:
            self._dong()
            if self.on_save:
                self.on_save()
            HopThoaiThongBao(self.cua_so_cha, "Thành công", msg, "thanh_cong")
        else:
            HopThoaiThongBao(self, "Lỗi kiểm tra", msg, "loi")


class HopThoaiLichSuKhachHang(ctk.CTkToplevel):
    """Cửa sổ Modal xem lịch sử giao dịch và phòng đã ở của khách hàng."""

    def __init__(self, cua_so_cha, ma_khach_hang: str):
        super().__init__(cua_so_cha)
        self.cua_so_cha = cua_so_cha
        self.ma_khach_hang = ma_khach_hang
        self.title("Lịch sử giao dịch khách hàng")
        self.resizable(True, True)

        chieu_rong = 750
        chieu_cao = 520

        frame_chinh = ctk.CTkFrame(self)
        frame_chinh.pack(fill="both", expand=True, padx=20, pady=20)

        khach = self.cua_so_cha.ql.ds_khach_hang.get(ma_khach_hang)
        ten_kh = khach.ho_ten if khach else ma_khach_hang
        sdt = khach.so_dien_thoai if khach else ""

        ctk.CTkLabel(
            frame_chinh,
            text=f"LỊCH SỬ KHÁCH HÀNG: {ten_kh.upper()} ({sdt})",
            font=("Segoe UI", 16, "bold"),
            text_color="#1E293B"
        ).pack(pady=(5, 10))

        # Tabview chia các mục: Đặt phòng, Lưu trú, Hóa đơn
        tabview = ctk.CTkTabview(frame_chinh)
        tabview.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        tab_dp = tabview.add("Phiếu đặt phòng")
        tab_lt = tabview.add("Lịch sử lưu trú")
        tab_hd = tabview.add("Hóa đơn thanh toán")

        # 1. Bảng Đặt phòng
        bang_dp = BangDuLieu(
            tab_dp,
            danh_sach_cot=[
                ("ma_dp", "Mã đặt", 80),
                ("ma_phong", "Phòng", 70),
                ("ngay_nhan", "Ngày nhận", 100),
                ("ngay_tra", "Ngày trả", 100),
                ("coc", "Tiền cọc", 100),
                ("trang_thai", "Trạng thái", 120),
            ]
        )
        bang_dp.pack(fill="both", expand=True, padx=5, pady=5)

        # 2. Bảng Lưu trú
        bang_lt = BangDuLieu(
            tab_lt,
            danh_sach_cot=[
                ("ma_lt", "Mã LT", 80),
                ("ma_phong", "Phòng", 80),
                ("nhan_thuc_te", "Thời gian nhận", 140),
                ("tra_thuc_te", "Thời gian trả", 140),
                ("trang_thai", "Trạng thái", 110),
            ]
        )
        bang_lt.pack(fill="both", expand=True, padx=5, pady=5)

        # 3. Bảng Hóa đơn
        bang_hd = BangDuLieu(
            tab_hd,
            danh_sach_cot=[
                ("ma_hd", "Mã HĐ", 90),
                ("ngay_lap", "Ngày lập", 140),
                ("tong_cong", "Tổng tiền", 120),
                ("da_tra", "Đã thanh toán", 120),
                ("con_lai", "Còn nợ", 100),
                ("trang_thai", "Trạng thái", 120),
            ]
        )
        bang_hd.pack(fill="both", expand=True, padx=5, pady=5)

        # Nạp dữ liệu
        lich_su = self.cua_so_cha.service.lay_lich_su_giao_dich(ma_khach_hang)

        dp_rows = [
            [dp.ma_dat_phong, dp.ma_phong, dp.ngay_nhan_du_kien, dp.ngay_tra_du_kien, dinh_dang_tien(dp.tien_dat_coc), dp.ten_trang_thai]
            for dp in lich_su["dat_phong"]
        ]
        bang_dp.nap_danh_sach(dp_rows)

        lt_rows = [
            [lt.ma_luu_tru, lt.ma_phong, dinh_dang_gio_hien_thi(lt.thoi_gian_nhan_thuc_te), dinh_dang_gio_hien_thi(lt.thoi_gian_tra_thuc_te), lt.ten_trang_thai]
            for lt in lich_su["luu_tru"]
        ]
        bang_lt.nap_danh_sach(lt_rows)

        hd_rows = [
            [hd.ma_hoa_don, dinh_dang_gio_hien_thi(hd.ngay_lap), dinh_dang_tien(hd.tong_cong), dinh_dang_tien(hd.da_thanh_toan), dinh_dang_tien(hd.con_lai), hd.ten_trang_thai]
            for hd in lich_su["hoa_don"]
        ]
        bang_hd.nap_danh_sach(hd_rows)

        # Nút Đóng
        ctk.CTkButton(frame_chinh, text="Đóng", width=100, height=32, command=self._dong).pack(pady=5)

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
