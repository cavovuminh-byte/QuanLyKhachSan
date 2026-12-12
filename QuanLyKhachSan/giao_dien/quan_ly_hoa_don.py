"""
Module quan_ly_hoa_don: Màn hình quản lý danh sách hóa đơn thanh toán,
thu tiền bổ sung từng đợt, xem chi tiết và xuất file hóa đơn.
"""

import customtkinter as ctk
from typing import Optional
from luu_tru.quan_ly_du_lieu import QuanLyDuLieu
from xu_ly.xu_ly_hoa_don import XuLyHoaDon
from mo_hinh.hoa_don import HoaDon
from bao_cao.xuat_bao_cao import XuatBaoCao
from tien_ich.cau_hinh import TRANG_THAI_HD_DA_TT, TEN_TRANG_THAI_HD
from tien_ich.dinh_dang import dinh_dang_tien, dinh_dang_gio_hien_thi, chuyen_chuoi_sang_tien
from .thanh_phan.bang_du_lieu import BangDuLieu
from .thanh_phan.thanh_tim_kiem import ThanhTimKiem
from .thanh_phan.hop_thoai import HopThoaiThongBao, can_giua_cua_so, CuaSoXemVaInHoaDon


class ManHinhQuanLyHoaDon(ctk.CTkFrame):
    """Giao diện quản lý hóa đơn thanh toán."""

    def __init__(self, cua_so_cha, quan_ly_du_lieu: QuanLyDuLieu, xu_ly_hoa_don: XuLyHoaDon):
        super().__init__(cua_so_cha, fg_color="transparent")
        self.ql = quan_ly_du_lieu
        self.service = xu_ly_hoa_don

        self._xay_dung_giao_dien()
        self.tai_du_lieu_len_bang()

    def _xay_dung_giao_dien(self) -> None:
        """Thiết kế bố cục giao diện hóa đơn."""
        frame_top = ctk.CTkFrame(self, fg_color="transparent")
        frame_top.pack(fill="x", padx=20, pady=(15, 10))

        lbl_tieu_de = ctk.CTkLabel(
            frame_top,
            text="🧾 QUẢN LÝ HÓA ĐƠN & THANH TOÁN",
            font=("Segoe UI", 20, "bold"),
            text_color="#1E293B"
        )
        lbl_tieu_de.pack(side="left")

        btn_xuat_csv = ctk.CTkButton(
            frame_top,
            text="📥 Xuất Excel (CSV)",
            font=("Segoe UI", 12, "bold"),
            fg_color="#10B981",
            hover_color="#059669",
            height=36,
            command=self._xuat_file_csv
        )
        btn_xuat_csv.pack(side="right")

        # Bộ lọc trạng thái
        cac_tt = ["Tất cả trạng thái", "Đã thanh toán đủ", "Thanh toán một phần", "Chưa thanh toán"]
        bo_loc = [("trang_thai", cac_tt)]

        self.thanh_tim_kiem = ThanhTimKiem(
            self,
            goi_y_tim_kiem="Tìm theo mã HĐ, tên khách hàng hoặc SĐT...",
            danh_sach_bo_loc=bo_loc,
            su_kien_tim_kiem=self._tim_kiem_va_loc,
            su_kien_lam_moi=self.tai_du_lieu_len_bang
        )
        self.thanh_tim_kiem.pack(fill="x", padx=20, pady=(0, 10))

        # Bảng dữ liệu hóa đơn
        cot = [
            ("ma_hd", "Mã HĐ", 90),
            ("khach_hang", "Khách hàng", 170),
            ("ngay_lap", "Ngày lập", 140),
            ("tien_phong", "Tiền phòng", 120),
            ("tien_dv", "Tiền dịch vụ", 120),
            ("tong_cong", "Tổng cộng", 130),
            ("da_tra", "Đã thanh toán", 130),
            ("con_lai", "Còn nợ", 110),
            ("trang_thai", "Trạng thái", 140),
        ]
        self.bang = BangDuLieu(self, danh_sach_cot=cot, su_kien_nhap_dup=lambda d: self._xem_chi_tiet())
        self.bang.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        # Thanh nút thao tác
        frame_action = ctk.CTkFrame(self, fg_color="transparent")
        frame_action.pack(fill="x", padx=20, pady=(0, 15))

        ctk.CTkButton(
            frame_action,
            text="👁️ Xem chi tiết HĐ",
            fg_color="#3B82F6",
            hover_color="#2563EB",
            height=34,
            command=self._xem_chi_tiet
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            frame_action,
            text="💰 Nộp tiền bổ sung",
            fg_color="#10B981",
            hover_color="#059669",
            height=34,
            command=self._thanh_toan_bo_sung
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            frame_action,
            text="🖨️ Xem & In hóa đơn",
            fg_color="#6366F1",
            hover_color="#4F46E5",
            height=34,
            command=self._xuat_file_txt
        ).pack(side="left")

    def tai_du_lieu_len_bang(self) -> None:
        """Nạp danh sách hóa đơn lên bảng."""
        danh_sach = self.service.lay_danh_sach_hoa_don()
        hang_du_lieu = []
        for hd in danh_sach:
            kh = self.ql.ds_khach_hang.get(hd.ma_khach_hang)
            ten_kh = kh.ho_ten if kh else hd.ma_khach_hang
            hang_du_lieu.append([
                hd.ma_hoa_don,
                ten_kh,
                dinh_dang_gio_hien_thi(hd.ngay_lap),
                dinh_dang_tien(hd.tien_phong),
                dinh_dang_tien(hd.tien_dich_vu),
                dinh_dang_tien(hd.tong_cong),
                dinh_dang_tien(hd.da_thanh_toan),
                dinh_dang_tien(hd.con_lai),
                hd.ten_trang_thai
            ])
        self.bang.nap_danh_sach(hang_du_lieu)

    def _tim_kiem_va_loc(self, tu_khoa: str, bo_loc: dict) -> None:
        """Lọc danh sách hóa đơn theo trạng thái và từ khóa."""
        ten_tt = bo_loc.get("trang_thai", "Tất cả trạng thái")
        ma_tt = ""
        for k, v in TEN_TRANG_THAI_HD.items():
            if v == ten_tt:
                ma_tt = k
                break

        danh_sach = self.service.tim_kiem_hoa_don(tu_khoa=tu_khoa, trang_thai=ma_tt)
        hang_du_lieu = []
        for hd in danh_sach:
            kh = self.ql.ds_khach_hang.get(hd.ma_khach_hang)
            ten_kh = kh.ho_ten if kh else hd.ma_khach_hang
            hang_du_lieu.append([
                hd.ma_hoa_don,
                ten_kh,
                dinh_dang_gio_hien_thi(hd.ngay_lap),
                dinh_dang_tien(hd.tien_phong),
                dinh_dang_tien(hd.tien_dich_vu),
                dinh_dang_tien(hd.tong_cong),
                dinh_dang_tien(hd.da_thanh_toan),
                dinh_dang_tien(hd.con_lai),
                hd.ten_trang_thai
            ])
        self.bang.nap_danh_sach(hang_du_lieu)

    def _xem_chi_tiet(self) -> None:
        """Mở modal xem toàn bộ thông tin chi tiết hóa đơn."""
        dong = self.bang.lay_dong_dang_chon()
        if not dong:
            HopThoaiThongBao(self, "Chú ý", "Vui lòng chọn một hóa đơn trên bảng để xem.", "canh_bao")
            return
        HopThoaiChiTietHoaDon(self, ma_hoa_don=dong["ma_hd"])

    def _thanh_toan_bo_sung(self) -> None:
        """Thu thêm tiền cho hóa đơn còn nợ."""
        dong = self.bang.lay_dong_dang_chon()
        if not dong:
            HopThoaiThongBao(self, "Chú ý", "Vui lòng chọn hóa đơn cần nộp tiền bổ sung.", "canh_bao")
            return

        ma_hd = dong["ma_hd"]
        hd = self.ql.ds_hoa_don.get(ma_hd)
        if not hd or hd.con_lai <= 0:
            HopThoaiThongBao(self, "Thông báo", "Hóa đơn này đã được thanh toán đủ toàn bộ số tiền.", "thong_tin")
            return

        HopThoaiNopTienBoSung(self, hoa_don=hd, on_save=self.tai_du_lieu_len_bang)

    def _xuat_file_txt(self) -> None:
        """Xuất phiếu in dạng file .txt."""
        dong = self.bang.lay_dong_dang_chon()
        if not dong:
            HopThoaiThongBao(self, "Chú ý", "Vui lòng chọn hóa đơn cần xuất phiếu in .txt.", "canh_bao")
            return

        chi_tiet = self.service.lay_chi_tiet_hoa_don(dong["ma_hd"])
        if chi_tiet:
            file_path = XuatBaoCao.xuat_hoa_don_txt(chi_tiet)
            HopThoaiThongBao(self, "Thành công", f"Đã xuất hóa đơn thành công tại:\n{file_path.name}", "thanh_cong")

    def _xuat_file_csv(self) -> None:
        """Xuất danh sách hóa đơn ra file CSV."""
        danh_sach = self.service.lay_danh_sach_hoa_don()
        file_path = XuatBaoCao.xuat_bao_cao_doanh_thu_csv(danh_sach)
        HopThoaiThongBao(self, "Thành công", f"Đã xuất tệp bảng tính CSV thành công tại:\n{file_path.name}", "thanh_cong")


class HopThoaiChiTietHoaDon(ctk.CTkToplevel):
    """Cửa sổ Modal xem đầy đủ thông tin hóa đơn."""

    def __init__(self, cua_so_cha, ma_hoa_don: str):
        super().__init__(cua_so_cha)
        self.cua_so_cha = cua_so_cha
        self.ma_hoa_don = ma_hoa_don
        self.title(f"Chi tiết hóa đơn {ma_hoa_don}")
        self.resizable(False, False)

        chieu_rong = 650
        chieu_cao = 620

        frame = ctk.CTkFrame(self, corner_radius=10)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        chi_tiet = self.cua_so_cha.service.lay_chi_tiet_hoa_don(ma_hoa_don)
        if not chi_tiet:
            self.destroy()
            return

        hd = chi_tiet["hoa_don"]
        kh = chi_tiet["khach_hang"]
        phong = chi_tiet["phong"]

        ctk.CTkLabel(frame, text=f"CHI TIẾT HÓA ĐƠN: {hd.ma_hoa_don}", font=("Segoe UI", 16, "bold"), text_color="#1E293B").pack(pady=(5, 10))

        # Tóm tắt chung
        f_info = ctk.CTkFrame(frame, fg_color="#F8FAFC", corner_radius=8, border_width=1, border_color="#CBD5E1")
        f_info.pack(fill="x", padx=15, pady=(0, 10))

        ctk.CTkLabel(f_info, text=f"Khách hàng: {kh.ho_ten if kh else 'Vãng lai'} ({kh.so_dien_thoai if kh else ''})", font=("Segoe UI", 12, "bold")).grid(row=0, column=0, sticky="w", padx=12, pady=3)
        ctk.CTkLabel(f_info, text=f"Phòng: {phong.so_phong if phong else 'N/A'}", font=("Segoe UI", 12, "bold")).grid(row=0, column=1, sticky="w", padx=12, pady=3)
        ctk.CTkLabel(f_info, text=f"Ngày lập: {dinh_dang_gio_hien_thi(hd.ngay_lap)}", font=("Segoe UI", 11)).grid(row=1, column=0, sticky="w", padx=12, pady=2)
        ctk.CTkLabel(f_info, text=f"Trạng thái: {hd.ten_trang_thai}", font=("Segoe UI", 11, "bold"), text_color="#2563EB").grid(row=1, column=1, sticky="w", padx=12, pady=2)

        # Bảng dịch vụ
        ctk.CTkLabel(frame, text="Dịch vụ đã sử dụng:", font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=15)
        bang_dv = BangDuLieu(
            frame,
            danh_sach_cot=[
                ("ten_dv", "Tên dịch vụ", 180),
                ("sl", "Số lượng", 70),
                ("don_gia", "Đơn giá", 110),
                ("thanh_tien", "Thành tiền", 120),
            ],
            height=110
        )
        bang_dv.pack(fill="x", padx=15, pady=(2, 10))

        dv_hang = []
        for dv in chi_tiet.get("dich_vu", []):
            dv_hang.append([
                dv["ten_dich_vu"],
                f"{dv['so_luong']} {dv['don_vi_tinh']}",
                dinh_dang_tien(dv["don_gia"]),
                dinh_dang_tien(dv["thanh_tien"])
            ])
        bang_dv.nap_danh_sach(dv_hang)

        # Lịch sử các lần thu tiền
        ctk.CTkLabel(frame, text="Lịch sử các đợt nộp tiền:", font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=15)
        bang_tt = BangDuLieu(
            frame,
            danh_sach_cot=[
                ("thoi_gian", "Thời gian", 150),
                ("so_tien", "Số tiền", 120),
                ("hinh_thuc", "Hình thức", 110),
                ("ghi_chu", "Diễn giải", 170),
            ],
            height=100
        )
        bang_tt.pack(fill="x", padx=15, pady=(2, 10))

        tt_hang = []
        for tt in chi_tiet.get("thanh_toan", []):
            tt_hang.append([
                dinh_dang_gio_hien_thi(tt.thoi_gian),
                dinh_dang_tien(tt.so_tien),
                tt.hinh_thuc,
                tt.ghi_chu
            ])
        bang_tt.nap_danh_sach(tt_hang)

        # Tóm tắt tổng tiền
        f_tong = ctk.CTkFrame(frame, fg_color="#F1F5F9", corner_radius=8, padx=15, pady=8)
        f_tong.pack(fill="x", padx=15, pady=5)

        ctk.CTkLabel(f_tong, text=f"Tiền phòng: {dinh_dang_tien(hd.tien_phong)} | Tiền DV: {dinh_dang_tien(hd.tien_dich_vu)} | Phụ phí: {dinh_dang_tien(hd.phu_phi)} | Giảm giá: -{dinh_dang_tien(hd.giam_gia)}", font=("Segoe UI", 11)).pack(anchor="w")
        ctk.CTkLabel(f_tong, text=f"TỔNG CỘNG: {dinh_dang_tien(hd.tong_cong)}  -  ĐÃ THANH TOÁN: {dinh_dang_tien(hd.da_thanh_toan)}  -  CÒN LẠI: {dinh_dang_tien(hd.con_lai)}", font=("Segoe UI", 12, "bold"), text_color="#DC2626").pack(anchor="w", pady=(3, 0))

        # Nút Đóng & Xuất file
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.pack(pady=10)

        ctk.CTkButton(
            btn_frame,
            text="🖨️ Xuất hóa đơn .txt",
            fg_color="#6366F1",
            hover_color="#4F46E5",
            width=150,
            height=34,
            command=lambda: [XuatBaoCao.xuat_hoa_don_txt(chi_tiet), HopThoaiThongBao(self, "Thành công", "Đã xuất file text thành công!", "thanh_cong")]
        ).pack(side="left", padx=10)

        ctk.CTkButton(btn_frame, text="Đóng", fg_color="#94A3B8", hover_color="#64748B", width=90, height=34, command=self._dong).pack(side="left", padx=10)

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


class HopThoaiNopTienBoSung(ctk.CTkToplevel):
    """Cửa sổ Modal nộp tiền bổ sung cho hóa đơn còn nợ."""

    def __init__(self, cua_so_cha, hoa_don: HoaDon, on_save=None):
        super().__init__(cua_so_cha)
        self.cua_so_cha = cua_so_cha
        self.hoa_don = hoa_don
        self.on_save = on_save
        self.title(f"Nộp tiền bổ sung - {hoa_don.ma_hoa_don}")
        self.resizable(False, False)

        chieu_rong = 440
        chieu_cao = 380

        frame = ctk.CTkFrame(self, corner_radius=10)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text="THU TIỀN BỔ SUNG", font=("Segoe UI", 16, "bold"), text_color="#1E293B").pack(pady=(5, 12))

        lbl_no = ctk.CTkLabel(
            frame,
            text=f"Số tiền hóa đơn còn nợ: {dinh_dang_tien(hoa_don.con_lai)}",
            font=("Segoe UI", 13, "bold"),
            text_color="#DC2626"
        )
        lbl_no.pack(pady=(0, 10))

        # Số tiền nộp
        ctk.CTkLabel(frame, text="Số tiền nộp lần này (VNĐ) (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.entry_tien = ctk.CTkEntry(frame, height=34)
        self.entry_tien.pack(fill="x", padx=15, pady=(2, 10))
        self.entry_tien.insert(0, str(hoa_don.con_lai))

        # Phương thức
        ctk.CTkLabel(frame, text="Phương thức thanh toán:", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.combo_ht = ctk.CTkOptionMenu(frame, values=["Tiền mặt", "Chuyển khoản", "Quẹt thẻ POS"], height=34)
        self.combo_ht.pack(fill="x", padx=15, pady=(2, 10))

        # Ghi chú
        ctk.CTkLabel(frame, text="Ghi chú:", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.entry_gc = ctk.CTkEntry(frame, height=34)
        self.entry_gc.pack(fill="x", padx=15, pady=(2, 15))

        # Nút bấm
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.pack(pady=10)

        ctk.CTkButton(btn_frame, text="Xác nhận thu tiền", fg_color="#10B981", hover_color="#059669", width=140, height=36, command=self._luu).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Hủy bỏ", fg_color="#94A3B8", hover_color="#64748B", width=90, height=36, command=self._dong).pack(side="left", padx=10)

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
        so_tien = chuyen_chuoi_sang_tien(self.entry_tien.get())
        ht = self.combo_ht.get()
        gc = self.entry_gc.get().strip()

        tc, msg, _ = self.cua_so_cha.service.ghi_nhan_thanh_toan_bo_sung(
            self.hoa_don.ma_hoa_don, so_tien, ht, "Lễ tân", gc
        )
        if tc:
            HopThoaiThongBao(self.cua_so_cha, "Thành công", msg, "thanh_cong")
            if self.on_save:
                self.on_save()
            self._dong()
        else:
            HopThoaiThongBao(self, "Lỗi nộp tiền", msg, "loi")
