"""
Module quan_ly_nhan_tra_phong: Màn hình Check-in (Nhận phòng) và Check-out (Trả phòng)
kèm tính tiền phòng, tiền dịch vụ, khấu trừ tiền cọc và in hóa đơn.
"""

import customtkinter as ctk
from typing import Optional
from luu_tru.quan_ly_du_lieu import QuanLyDuLieu
from xu_ly.xu_ly_luu_tru import XuLyLuuTru
from xu_ly.xu_ly_dat_phong import XuLyDatPhong
from xu_ly.xu_ly_dich_vu import XuLyDichVu
from xu_ly.xu_ly_hoa_don import XuLyHoaDon
from mo_hinh.luu_tru import LuuTru
from bao_cao.xuat_bao_cao import XuatBaoCao
from tien_ich.cau_hinh import TRANG_THAI_DP_DA_DAT, TRANG_THAI_LT_DANG_O, TRANG_THAI_PHONG_TRONG
from tien_ich.dinh_dang import dinh_dang_tien, dinh_dang_gio_hien_thi, dinh_dang_ngay_hien_thi, chuyen_chuoi_sang_tien
from tien_ich.xu_ly_ngay import lay_ngay_hien_tai_iso
from .thanh_phan.bang_du_lieu import BangDuLieu
from .thanh_phan.hop_thoai import HopThoaiThongBao, HopThoaiXacNhan, can_giua_cua_so, CuaSoXemVaInHoaDon


class ManHinhNhanTraPhong(ctk.CTkFrame):
    """Giao diện quản lý quy trình Nhận phòng và Trả phòng."""

    def __init__(
        self,
        cua_so_cha,
        quan_ly_du_lieu: QuanLyDuLieu,
        xu_ly_luu_tru: XuLyLuuTru,
        xu_ly_dat_phong: XuLyDatPhong,
        xu_ly_dich_vu: XuLyDichVu,
        xu_ly_hoa_don: XuLyHoaDon
    ):
        super().__init__(cua_so_cha, fg_color="transparent")
        self.ql = quan_ly_du_lieu
        self.service_lt = xu_ly_luu_tru
        self.service_dp = xu_ly_dat_phong
        self.service_dv = xu_ly_dich_vu
        self.service_hd = xu_ly_hoa_don

        self._xay_dung_giao_dien()
        self.tai_du_lieu()

    def _xay_dung_giao_dien(self) -> None:
        """Thiết kế bố cục hai Tab: Khách đang lưu trú & Phiếu đặt chờ nhận."""
        frame_top = ctk.CTkFrame(self, fg_color="transparent")
        frame_top.pack(fill="x", padx=20, pady=(15, 10))

        lbl_tieu_de = ctk.CTkLabel(
            frame_top,
            text="🔑 QUẢN LÝ NHẬN / TRẢ PHÒNG",
            font=("Segoe UI", 20, "bold"),
            text_color="#1E293B"
        )
        lbl_tieu_de.pack(side="left")

        btn_vang_lai = ctk.CTkButton(
            frame_top,
            text="+ Check-in vãng lai (Trực tiếp)",
            font=("Segoe UI", 12, "bold"),
            fg_color="#10B981",
            hover_color="#059669",
            height=36,
            command=self._mo_hop_thoai_checkin_vang_lai
        )
        btn_vang_lai.pack(side="right")

        # Tabview
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        self.tab_dang_o = self.tabview.add("🛏️ PHÒNG ĐANG CÓ KHÁCH Ở (TRẢ PHÒNG)")
        self.tab_cho_nhan = self.tabview.add("📋 PHIẾU ĐẶT PHÒNG CHỜ CHECK-IN")

        self._xay_dung_tab_dang_o()
        self._xay_dung_tab_cho_nhan()

    def _xay_dung_tab_dang_o(self) -> None:
        """Tab danh sách khách đang lưu trú tại khách sạn."""
        cot = [
            ("ma_lt", "Mã lưu trú", 90),
            ("so_phong", "Số phòng", 90),
            ("khach_hang", "Khách hàng", 180),
            ("so_dien_thoai", "Số điện thoại", 120),
            ("nhan_thuc_te", "Thời gian Check-in", 160),
            ("tien_coc", "Tiền cọc", 120),
            ("ghi_chu", "Ghi chú", 220),
        ]
        self.bang_dang_o = BangDuLieu(self.tab_dang_o, danh_sach_cot=cot, su_kien_nhap_dup=lambda d: self._mo_hop_thoai_tra_phong())
        self.bang_dang_o.pack(fill="both", expand=True, padx=10, pady=(10, 10))

        frame_btn = ctk.CTkFrame(self.tab_dang_o, fg_color="transparent")
        frame_btn.pack(fill="x", padx=10, pady=(0, 10))

        ctk.CTkButton(
            frame_btn,
            text="💳 Trả phòng & Tính tiền",
            fg_color="#EF4444",
            hover_color="#DC2626",
            font=("Segoe UI", 12, "bold"),
            height=36,
            command=self._mo_hop_thoai_tra_phong
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            frame_btn,
            text="☕ Gọi thêm dịch vụ buồng phòng",
            fg_color="#3B82F6",
            hover_color="#2563EB",
            height=36,
            command=self._mo_hop_thoai_goi_dich_vu
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            frame_btn,
            text="🖨️ In phiếu tạm tính",
            fg_color="#8B5CF6",
            hover_color="#7C3AED",
            height=36,
            command=self._in_phieu_tam_tinh
        ).pack(side="left")

    def _xay_dung_tab_cho_nhan(self) -> None:
        """Tab danh sách phiếu đặt phòng đang ở trạng thái 'da_dat' chờ khách tới nhận."""
        cot = [
            ("ma_dp", "Mã đặt", 90),
            ("khach_hang", "Khách hàng", 180),
            ("sdt", "Số điện thoại", 120),
            ("so_phong", "Số phòng", 90),
            ("ngay_nhan", "Ngày nhận", 110),
            ("ngay_tra", "Ngày trả", 110),
            ("tien_coc", "Tiền cọc", 120),
            ("ghi_chu", "Ghi chú", 200),
        ]
        self.bang_cho_nhan = BangDuLieu(self.tab_cho_nhan, danh_sach_cot=cot, su_kien_nhap_dup=lambda d: self._xac_nhan_checkin_tu_dat_phong())
        self.bang_cho_nhan.pack(fill="both", expand=True, padx=10, pady=(10, 10))

        frame_btn = ctk.CTkFrame(self.tab_cho_nhan, fg_color="transparent")
        frame_btn.pack(fill="x", padx=10, pady=(0, 10))

        ctk.CTkButton(
            frame_btn,
            text="🔑 Xác nhận Nhận phòng (Check-in)",
            fg_color="#10B981",
            hover_color="#059669",
            font=("Segoe UI", 12, "bold"),
            height=36,
            command=self._xac_nhan_checkin_tu_dat_phong
        ).pack(side="left")

    def tai_du_lieu(self) -> None:
        """Nạp lại cả hai bảng."""
        # 1. Khách đang ở
        ds_dang_o = self.service_lt.lay_danh_sach_dang_o()
        hang_dang_o = []
        for lt in ds_dang_o:
            kh = self.ql.ds_khach_hang.get(lt.ma_khach_hang)
            p = self.ql.ds_phong.get(lt.ma_phong)
            tien_coc = 0
            if lt.ma_dat_phong and lt.ma_dat_phong in self.ql.ds_dat_phong:
                tien_coc = self.ql.ds_dat_phong[lt.ma_dat_phong].tien_dat_coc

            hang_dang_o.append([
                lt.ma_luu_tru,
                p.so_phong if p else lt.ma_phong,
                kh.ho_ten if kh else lt.ma_khach_hang,
                kh.so_dien_thoai if kh else "",
                dinh_dang_gio_hien_thi(lt.thoi_gian_nhan_thuc_te),
                dinh_dang_tien(tien_coc),
                lt.ghi_chu
            ])
        self.bang_dang_o.nap_danh_sach(hang_dang_o)

        # 2. Phiếu đặt chờ nhận
        ds_cho_nhan = [dp for dp in self.ql.ds_dat_phong.values() if dp.trang_thai == TRANG_THAI_DP_DA_DAT]
        hang_cho_nhan = []
        for dp in sorted(ds_cho_nhan, key=lambda x: x.ngay_nhan_du_kien):
            kh = self.ql.ds_khach_hang.get(dp.ma_khach_hang)
            p = self.ql.ds_phong.get(dp.ma_phong)
            hang_cho_nhan.append([
                dp.ma_dat_phong,
                kh.ho_ten if kh else dp.ma_khach_hang,
                kh.so_dien_thoai if kh else "",
                p.so_phong if p else dp.ma_phong,
                dinh_dang_ngay_hien_thi(dp.ngay_nhan_du_kien),
                dinh_dang_ngay_hien_thi(dp.ngay_tra_du_kien),
                dinh_dang_tien(dp.tien_dat_coc),
                dp.ghi_chu
            ])
        self.bang_cho_nhan.nap_danh_sach(hang_cho_nhan)

    def _xac_nhan_checkin_tu_dat_phong(self) -> None:
        """Xử lý check-in từ phiếu đặt phòng."""
        dong = self.bang_cho_nhan.lay_dong_dang_chon()
        if not dong:
            HopThoaiThongBao(self, "Chú ý", "Vui lòng chọn phiếu đặt phòng cần nhận trên bảng.", "canh_bao")
            return

        ma_dp = dong["ma_dp"]
        xac_nhan = HopThoaiXacNhan(
            self,
            "Xác nhận Check-in",
            f"Xác nhận khách '{dong['khach_hang']}' nhận phòng '{dong['so_phong']}' ngay bây giờ?"
        )
        if xac_nhan.ket_qua:
            tc, msg, _ = self.service_lt.nhan_phong_tu_dat_phong(ma_dp)
            if tc:
                HopThoaiThongBao(self, "Thành công", msg, "thanh_cong")
                self.tai_du_lieu()
            else:
                HopThoaiThongBao(self, "Không thể nhận phòng", msg, "loi")

    def _mo_hop_thoai_checkin_vang_lai(self) -> None:
        """Mở modal check-in cho khách vãng lai."""
        HopThoaiCheckinVangLai(self, on_save=self.tai_du_lieu)

    def _mo_hop_thoai_goi_dich_vu(self) -> None:
        """Mở modal gọi dịch vụ buồng phòng cho khách đang ở."""
        dong = self.bang_dang_o.lay_dong_dang_chon()
        if not dong:
            HopThoaiThongBao(self, "Chú ý", "Vui lòng chọn phòng đang lưu trú cần gọi dịch vụ.", "canh_bao")
            return
        from .quan_ly_dich_vu import HopThoaiGoiDichVu
        HopThoaiGoiDichVu(self, ma_luu_tru=dong["ma_lt"], so_phong=dong["so_phong"], on_save=self.tai_du_lieu)

    def _mo_hop_thoai_tra_phong(self) -> None:
        """Mở modal thanh toán và trả phòng."""
        dong = self.bang_dang_o.lay_dong_dang_chon()
        if not dong:
            HopThoaiThongBao(self, "Chú ý", "Vui lòng chọn phòng cần trả trên danh sách.", "canh_bao")
            return
        HopThoaiTraPhong(self, ma_luu_tru=dong["ma_lt"], on_save=self.tai_du_lieu)

    def _in_phieu_tam_tinh(self) -> None:
        """In hoặc xem trước phiếu tạm tính cho phòng đang lưu trú."""
        dong = self.bang_dang_o.lay_dong_dang_chon()
        if not dong:
            HopThoaiThongBao(self, "Chú ý", "Vui lòng chọn phòng đang lưu trú cần in phiếu tạm tính.", "canh_bao")
            return

        ma_lt = dong["ma_lt"]
        chi_tiet = self.service_lt.tinh_toan_chi_phi_tra_phong(ma_lt)
        if not chi_tiet:
            HopThoaiThongBao(self, "Lỗi", "Không tìm thấy dữ liệu lưu trú.", "loi")
            return

        from mo_hinh.hoa_don import HoaDon
        from tien_ich.xu_ly_ngay import lay_thoi_gian_hien_tai_iso
        hd_tam = HoaDon(
            ma_hoa_don=f"TAM_{ma_lt}",
            ma_luu_tru=ma_lt,
            ma_khach_hang=chi_tiet["khach_hang"].ma_khach_hang if chi_tiet["khach_hang"] else "",
            ngay_lap=lay_thoi_gian_hien_tai_iso(),
            tien_phong=chi_tiet["tien_phong"],
            tien_dich_vu=chi_tiet["tien_dich_vu"],
            phu_phi=0,
            giam_gia=0,
            tong_cong=chi_tiet["tong_cong"],
            da_thanh_toan=chi_tiet["tien_coc"],
            con_lai=chi_tiet["con_lai"],
            trang_thai="Phiếu tạm tính"
        )
        chi_tiet_in = {
            "hoa_don": hd_tam,
            "khach_hang": chi_tiet["khach_hang"],
            "phong": chi_tiet["phong"],
            "luu_tru": self.ql.ds_luu_tru.get(ma_lt),
            "dich_vu": [
                {
                    "ten_dich_vu": (self.ql.ds_dich_vu.get(sd.ma_dich_vu).ten_dich_vu if self.ql.ds_dich_vu.get(sd.ma_dich_vu) else sd.ma_dich_vu),
                    "so_luong": sd.so_luong,
                    "don_vi_tinh": (self.ql.ds_dich_vu.get(sd.ma_dich_vu).don_vi_tinh if self.ql.ds_dich_vu.get(sd.ma_dich_vu) else "lượt"),
                    "thanh_tien": sd.thanh_tien
                }
                for sd in chi_tiet.get("dich_vu_da_dung", [])
            ],
            "thanh_toan": []
        }
        noi_dung = XuatBaoCao.tao_noi_dung_hoa_don_txt(chi_tiet_in)
        tep_tam = XuatBaoCao.xuat_hoa_don_txt(chi_tiet_in)
        CuaSoXemVaInHoaDon(
            self,
            noi_dung_hoa_don=noi_dung,
            duong_dan_file=tep_tam,
            tieu_de=f"PHIẾU TẠM TÍNH - PHÒNG {dong['so_phong']}"
        )


class HopThoaiCheckinVangLai(ctk.CTkToplevel):
    """Cửa sổ Modal Check-in trực tiếp cho khách không đặt trước."""

    def __init__(self, cua_so_cha, on_save=None):
        super().__init__(cua_so_cha)
        self.cua_so_cha = cua_so_cha
        self.on_save = on_save
        self.title("Check-in khách vãng lai")
        self.resizable(False, False)

        chieu_rong = 500
        chieu_cao = 520

        frame = ctk.CTkFrame(self, corner_radius=10)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text="CHECK-IN KHÁCH VÃNG LAI", font=("Segoe UI", 16, "bold")).pack(pady=(5, 15))

        # Chọn khách hàng
        ctk.CTkLabel(frame, text="Khách hàng (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        ds_khach = list(self.cua_so_cha.ql.ds_khach_hang.values())
        ds_kh_str = [f"{kh.ho_ten} - {kh.so_dien_thoai} ({kh.ma_khach_hang})" for kh in ds_khach] or ["Chưa có khách"]
        self.var_kh = ctk.StringVar(value=ds_kh_str[0])
        self.combo_kh = ctk.CTkOptionMenu(frame, values=ds_kh_str, variable=self.var_kh, height=34)
        self.combo_kh.pack(fill="x", padx=15, pady=(2, 10))

        # Chọn phòng trống
        ctk.CTkLabel(frame, text="Phòng trống sẵn sàng (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        ds_phong_trong = [p for p in self.cua_so_cha.ql.ds_phong.values() if p.trang_thai == TRANG_THAI_PHONG_TRONG]
        ds_p_str = [f"Phòng {p.so_phong} ({p.ma_phong}) - {dinh_dang_tien(p.don_gia)}" for p in ds_phong_trong] or ["Không có phòng trống"]
        self.var_p = ctk.StringVar(value=ds_p_str[0])
        self.combo_p = ctk.CTkOptionMenu(frame, values=ds_p_str, variable=self.var_p, height=34)
        self.combo_p.pack(fill="x", padx=15, pady=(2, 10))

        # Ngày trả dự kiến
        ctk.CTkLabel(frame, text="Ngày trả dự kiến (YYYY-MM-DD) (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.entry_tra = ctk.CTkEntry(frame, height=34)
        self.entry_tra.pack(fill="x", padx=15, pady=(2, 10))
        self.entry_tra.insert(0, lay_ngay_hien_tai_iso())

        # Tiền cọc
        ctk.CTkLabel(frame, text="Tiền đặt cọc trước (VNĐ):", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.entry_coc = ctk.CTkEntry(frame, height=34)
        self.entry_coc.pack(fill="x", padx=15, pady=(2, 10))
        self.entry_coc.insert(0, "0")

        # Ghi chú
        ctk.CTkLabel(frame, text="Ghi chú:", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.entry_ghi_chu = ctk.CTkEntry(frame, height=34)
        self.entry_ghi_chu.pack(fill="x", padx=15, pady=(2, 15))

        # Nút Lưu
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.pack(pady=10)

        ctk.CTkButton(btn_frame, text="Nhận phòng ngay", fg_color="#10B981", hover_color="#059669", width=140, height=36, command=self._luu).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Hủy bỏ", fg_color="#94A3B8", hover_color="#64748B", width=110, height=36, command=self._dong).pack(side="left", padx=10)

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
        kh_str = self.var_kh.get()
        p_str = self.var_p.get()
        ngay_tra = self.entry_tra.get().strip()
        coc_str = self.entry_coc.get().strip()
        ghi_chu = self.entry_ghi_chu.get().strip()

        m_kh = re.search(r"\((KH\d+)\)", kh_str)
        m_p = re.search(r"\((P\d+)\)", p_str)

        if not m_kh or not m_p:
            HopThoaiThongBao(self, "Lỗi", "Vui lòng chọn khách hàng và phòng trống hợp lệ.", "loi")
            return

        ma_kh = m_kh.group(1)
        ma_phong = m_p.group(1)
        tien_coc = chuyen_chuoi_sang_tien(coc_str)

        tc, msg, _ = self.cua_so_cha.service_lt.nhan_phong_vang_lai(ma_kh, ma_phong, ngay_tra, tien_coc, ghi_chu)
        if tc:
            HopThoaiThongBao(self.cua_so_cha, "Thành công", msg, "thanh_cong")
            if self.on_save:
                self.on_save()
            self._dong()
        else:
            HopThoaiThongBao(self, "Không thể nhận phòng", msg, "loi")


class HopThoaiTraPhong(ctk.CTkToplevel):
    """Cửa sổ Modal tính toán chi phí, khấu trừ cọc, lập hóa đơn và Check-out."""

    def __init__(self, cua_so_cha, ma_luu_tru: str, on_save=None):
        super().__init__(cua_so_cha)
        self.cua_so_cha = cua_so_cha
        self.ma_luu_tru = ma_luu_tru
        self.on_save = on_save
        self.title("Xác nhận trả phòng & Thanh toán")
        self.resizable(False, False)

        chieu_rong = 680
        chieu_cao = 680

        frame = ctk.CTkFrame(self, corner_radius=10)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text="THANH TOÁN & TRẢ PHÒNG (CHECK-OUT)", font=("Segoe UI", 16, "bold"), text_color="#1E293B").pack(pady=(5, 10))

        # Lấy thông tin chi phí
        self.chi_tiet = self.cua_so_cha.service_lt.tinh_toan_chi_phi_tra_phong(ma_luu_tru)
        if not self.chi_tiet:
            HopThoaiThongBao(self, "Lỗi", "Không tìm thấy dữ liệu lượt lưu trú.", "loi")
            self._dong()
            return

        kh = self.chi_tiet["khach_hang"]
        phong = self.chi_tiet["phong"]

        # Khung tóm tắt thông tin phòng & khách
        frame_info = ctk.CTkFrame(frame, fg_color="#F8FAFC", corner_radius=8, border_width=1, border_color="#E2E8F0")
        frame_info.pack(fill="x", padx=15, pady=(0, 10))

        ctk.CTkLabel(frame_info, text=f"Khách hàng: {kh.ho_ten if kh else ''} ({kh.so_dien_thoai if kh else ''})", font=("Segoe UI", 12, "bold")).grid(row=0, column=0, sticky="w", padx=15, pady=4)
        ctk.CTkLabel(frame_info, text=f"Số phòng: {phong.so_phong if phong else ''}", font=("Segoe UI", 12, "bold")).grid(row=0, column=1, sticky="w", padx=15, pady=4)
        ctk.CTkLabel(frame_info, text=f"Nhận phòng: {dinh_dang_gio_hien_thi(self.chi_tiet['ngay_nhan'])}", font=("Segoe UI", 11)).grid(row=1, column=0, sticky="w", padx=15, pady=2)
        ctk.CTkLabel(frame_info, text=f"Số ngày tính tiền: {self.chi_tiet['so_ngay']} ngày/đêm", font=("Segoe UI", 11)).grid(row=1, column=1, sticky="w", padx=15, pady=2)

        # Bảng danh sách dịch vụ đã dùng
        ctk.CTkLabel(frame, text="Dịch vụ phát sinh trong thời gian lưu trú:", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        cot_dv = [
            ("ten_dv", "Tên dịch vụ", 180),
            ("so_luong", "SL", 60),
            ("don_gia", "Đơn giá", 110),
            ("thanh_tien", "Thành tiền", 120),
        ]
        self.bang_dv = BangDuLieu(frame, danh_sach_cot=cot_dv, height=120)
        self.bang_dv.pack(fill="x", padx=15, pady=(2, 10))

        dv_hang = []
        for sd in self.chi_tiet.get("dich_vu_da_dung", []):
            dv = self.cua_so_cha.ql.ds_dich_vu.get(sd.ma_dich_vu)
            dv_hang.append([
                dv.ten_dich_vu if dv else sd.ma_dich_vu,
                f"{sd.so_luong}",
                dinh_dang_tien(sd.don_gia_thoi_diem),
                dinh_dang_tien(sd.thanh_tien)
            ])
        self.bang_dv.nap_danh_sach(dv_hang)

        # Tính toán chi phí & Phụ phí/Giảm giá
        frame_tinh = ctk.CTkFrame(frame, fg_color="transparent")
        frame_tinh.pack(fill="x", padx=15, pady=5)

        # Cột trái: Phụ phí & Giảm giá
        f_left = ctk.CTkFrame(frame_tinh, fg_color="transparent")
        f_left.pack(side="left", fill="both", expand=True, padx=(0, 10))

        ctk.CTkLabel(f_left, text="Phụ phí phát sinh (VNĐ):", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        self.entry_phu_phi = ctk.CTkEntry(f_left, height=32)
        self.entry_phu_phi.pack(fill="x", pady=(2, 6))
        self.entry_phu_phi.insert(0, "0")
        self.entry_phu_phi.bind("<KeyRelease>", lambda e: self._tinh_lai())

        ctk.CTkLabel(f_left, text="Giảm giá / Ưu đãi (VNĐ):", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        self.entry_giam_gia = ctk.CTkEntry(f_left, height=32)
        self.entry_giam_gia.pack(fill="x", pady=(2, 6))
        self.entry_giam_gia.insert(0, "0")
        self.entry_giam_gia.bind("<KeyRelease>", lambda e: self._tinh_lai())

        # Cột phải: Tổng kết tiền
        f_right = ctk.CTkFrame(frame_tinh, fg_color="#F1F5F9", corner_radius=8, padx=12, pady=8)
        f_right.pack(side="right", fill="both", expand=True)

        self.lbl_tien_phong = ctk.CTkLabel(f_right, text=f"Tiền phòng: {dinh_dang_tien(self.chi_tiet['tien_phong'])}", font=("Segoe UI", 11))
        self.lbl_tien_phong.pack(anchor="w")

        self.lbl_tien_dv = ctk.CTkLabel(f_right, text=f"Tiền dịch vụ: {dinh_dang_tien(self.chi_tiet['tien_dich_vu'])}", font=("Segoe UI", 11))
        self.lbl_tien_dv.pack(anchor="w")

        self.lbl_tien_coc = ctk.CTkLabel(f_right, text=f"Tiền cọc đã trừ: -{dinh_dang_tien(self.chi_tiet['tien_coc'])}", font=("Segoe UI", 11, "bold"), text_color="#2563EB")
        self.lbl_tien_coc.pack(anchor="w")

        self.lbl_tong_cong = ctk.CTkLabel(f_right, text=f"TỔNG CỘNG: {dinh_dang_tien(self.chi_tiet['tong_cong'])}", font=("Segoe UI", 13, "bold"), text_color="#DC2626")
        self.lbl_tong_cong.pack(anchor="w", pady=(4, 0))

        self.lbl_con_lai = ctk.CTkLabel(f_right, text=f"CÒN PHẢI THU: {dinh_dang_tien(self.chi_tiet['con_lai'])}", font=("Segoe UI", 13, "bold"), text_color="#10B981")
        self.lbl_con_lai.pack(anchor="w")

        # Khung thanh toán tại quầy
        frame_tt = ctk.CTkFrame(frame, fg_color="transparent")
        frame_tt.pack(fill="x", padx=15, pady=8)

        f_thu = ctk.CTkFrame(frame_tt, fg_color="transparent")
        f_thu.pack(side="left", fill="x", expand=True, padx=(0, 5))
        ctk.CTkLabel(f_thu, text="Số tiền khách nộp lúc này (VNĐ) (*):", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        self.entry_nop = ctk.CTkEntry(f_thu, height=34)
        self.entry_nop.pack(fill="x")
        self.entry_nop.insert(0, str(self.chi_tiet["con_lai"]))

        f_ht = ctk.CTkFrame(frame_tt, fg_color="transparent")
        f_ht.pack(side="left", fill="x", expand=True, padx=(5, 0))
        ctk.CTkLabel(f_ht, text="Hình thức thanh toán:", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        self.combo_ht = ctk.CTkOptionMenu(f_ht, values=["Tiền mặt", "Chuyển khoản", "Quẹt thẻ POS"], height=34)
        self.combo_ht.pack(fill="x")

        # Nút hành động
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.pack(pady=10)

        ctk.CTkButton(
            btn_frame,
            text="👁️ Xem trước Bill",
            fg_color="#3B82F6",
            hover_color="#2563EB",
            font=("Segoe UI", 12),
            height=36,
            command=self._xem_truoc_bill
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            btn_frame,
            text="💳 Xác nhận Trả phòng & In Bill",
            fg_color="#EF4444",
            hover_color="#DC2626",
            font=("Segoe UI", 12, "bold"),
            height=36,
            command=self._xac_nhan_tra_phong
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            btn_frame,
            text="Đóng",
            fg_color="#94A3B8",
            hover_color="#64748B",
            width=80,
            height=36,
            command=self._dong
        ).pack(side="left", padx=5)

        self.transient(cua_so_cha)
        self.protocol("WM_DELETE_WINDOW", self._dong)
        can_giua_cua_so(self, cua_so_cha, chieu_rong, chieu_cao)
        self.grab_set()
        self.wait_window(self)

    def _xem_truoc_bill(self) -> None:
        """Xem trước hóa đơn với các chi phí phụ thu và giảm giá hiện tại."""
        phu_phi = chuyen_chuoi_sang_tien(self.entry_phu_phi.get())
        giam_gia = chuyen_chuoi_sang_tien(self.entry_giam_gia.get())
        so_tien_nop = chuyen_chuoi_sang_tien(self.entry_nop.get())

        tien_p = self.chi_tiet["tien_phong"]
        tien_dv = self.chi_tiet["tien_dich_vu"]
        tien_coc = self.chi_tiet["tien_coc"]
        tong = max(0, tien_p + tien_dv + phu_phi - giam_gia)
        da_tra = tien_coc + so_tien_nop
        con_lai = max(0, tong - da_tra)

        from mo_hinh.hoa_don import HoaDon
        from tien_ich.xu_ly_ngay import lay_thoi_gian_hien_tai_iso
        hd_tam = HoaDon(
            ma_hoa_don=f"XEM_{self.ma_luu_tru}",
            ma_luu_tru=self.ma_luu_tru,
            ma_khach_hang=self.chi_tiet["khach_hang"].ma_khach_hang if self.chi_tiet["khach_hang"] else "",
            ngay_lap=lay_thoi_gian_hien_tai_iso(),
            tien_phong=tien_p,
            tien_dich_vu=tien_dv,
            phu_phi=phu_phi,
            giam_gia=giam_gia,
            tong_cong=tong,
            da_thanh_toan=da_tra,
            con_lai=con_lai,
            trang_thai="Xem trước hóa đơn"
        )
        chi_tiet_in = {
            "hoa_don": hd_tam,
            "khach_hang": self.chi_tiet["khach_hang"],
            "phong": self.chi_tiet["phong"],
            "luu_tru": self.cua_so_cha.ql.ds_luu_tru.get(self.ma_luu_tru),
            "dich_vu": [
                {
                    "ten_dich_vu": (self.cua_so_cha.ql.ds_dich_vu.get(sd.ma_dich_vu).ten_dich_vu if self.cua_so_cha.ql.ds_dich_vu.get(sd.ma_dich_vu) else sd.ma_dich_vu),
                    "so_luong": sd.so_luong,
                    "don_vi_tinh": (self.cua_so_cha.ql.ds_dich_vu.get(sd.ma_dich_vu).don_vi_tinh if self.cua_so_cha.ql.ds_dich_vu.get(sd.ma_dich_vu) else "lượt"),
                    "thanh_tien": sd.thanh_tien
                }
                for sd in self.chi_tiet.get("dich_vu_da_dung", [])
            ],
            "thanh_toan": []
        }
        noi_dung = XuatBaoCao.tao_noi_dung_hoa_don_txt(chi_tiet_in)
        tep_tam = XuatBaoCao.xuat_hoa_don_txt(chi_tiet_in)
        CuaSoXemVaInHoaDon(
            self,
            noi_dung_hoa_don=noi_dung,
            duong_dan_file=tep_tam,
            tieu_de=f"XEM TRƯỚC BILL - PHÒNG {self.chi_tiet['phong'].so_phong if self.chi_tiet['phong'] else ''}"
        )

    def _tinh_lai(self) -> None:
        """Cập nhật lại tổng tiền khi thay đổi phụ phí/giảm giá."""
        phu_phi = chuyen_chuoi_sang_tien(self.entry_phu_phi.get())
        giam_gia = chuyen_chuoi_sang_tien(self.entry_giam_gia.get())

        tien_p = self.chi_tiet["tien_phong"]
        tien_dv = self.chi_tiet["tien_dich_vu"]
        tien_coc = self.chi_tiet["tien_coc"]

        tong = max(0, tien_p + tien_dv + phu_phi - giam_gia)
        con_lai = max(0, tong - tien_coc)

        self.lbl_tong_cong.configure(text=f"TỔNG CỘNG: {dinh_dang_tien(tong)}")
        self.lbl_con_lai.configure(text=f"CÒN PHẢI THU: {dinh_dang_tien(con_lai)}")

        self.entry_nop.delete(0, "end")
        self.entry_nop.insert(0, str(con_lai))

    def _dong(self) -> None:
        try:
            self.grab_release()
        except Exception:
            pass
        self.destroy()

    def _xac_nhan_tra_phong(self) -> None:
        phu_phi = chuyen_chuoi_sang_tien(self.entry_phu_phi.get())
        giam_gia = chuyen_chuoi_sang_tien(self.entry_giam_gia.get())
        so_tien_nop = chuyen_chuoi_sang_tien(self.entry_nop.get())
        hinh_thuc = self.combo_ht.get()

        tc, msg, hoa_don = self.cua_so_cha.service_lt.xac_nhan_tra_phong(
            ma_luu_tru=self.ma_luu_tru,
            phu_phi=phu_phi,
            giam_gia=giam_gia,
            so_tien_thanh_toan_them=so_tien_nop,
            hinh_thuc_thanh_toan=hinh_thuc,
            nguoi_thu="Lễ tân"
        )

        if tc and hoa_don:
            # Tự động xuất hóa đơn dạng text và mở giao diện In Bill
            chi_tiet_hd = self.cua_so_cha.service_hd.lay_chi_tiet_hoa_don(hoa_don.ma_hoa_don)
            if chi_tiet_hd:
                file_hd = XuatBaoCao.xuat_hoa_don_txt(chi_tiet_hd)
                noi_dung_bill = XuatBaoCao.tao_noi_dung_hoa_don_txt(chi_tiet_hd)

                # Đóng modal trả phòng
                self._dong()
                if self.on_save:
                    self.on_save()

                # Hiển thị ngay cửa sổ xem và in hóa đơn
                CuaSoXemVaInHoaDon(
                    self.cua_so_cha,
                    noi_dung_hoa_don=noi_dung_bill,
                    duong_dan_file=file_hd,
                    tieu_de=f"HÓA ĐƠN THANH TOÁN - {hoa_don.ma_hoa_don}"
                )
                return
            if self.on_save:
                self.on_save()
            self._dong()
        else:
            HopThoaiThongBao(self, "Lỗi trả phòng", msg, "loi")
