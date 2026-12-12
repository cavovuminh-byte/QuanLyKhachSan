"""
Module quan_ly_dat_phong: Màn hình quản lý đặt phòng trước, tra cứu phòng khả dụng
theo khoảng ngày và hủy phiếu đặt phòng.
"""

import customtkinter as ctk
from typing import Optional
from luu_tru.quan_ly_du_lieu import QuanLyDuLieu
from xu_ly.xu_ly_dat_phong import XuLyDatPhong
from mo_hinh.dat_phong import DatPhong
from tien_ich.cau_hinh import (
    TRANG_THAI_DP_DA_DAT,
    TRANG_THAI_DP_DA_NHAN,
    TRANG_THAI_DP_DA_TRA,
    TRANG_THAI_DP_DA_HUY,
    TEN_TRANG_THAI_DP,
)
from tien_ich.dinh_dang import dinh_dang_tien, dinh_dang_ngay_hien_thi, chuyen_chuoi_sang_tien
from tien_ich.xu_ly_ngay import lay_ngay_hien_tai_iso
from .thanh_phan.bang_du_lieu import BangDuLieu
from .thanh_phan.thanh_tim_kiem import ThanhTimKiem
from .thanh_phan.hop_thoai import HopThoaiThongBao, HopThoaiXacNhan, can_giua_cua_so


class ManHinhQuanLyDatPhong(ctk.CTkFrame):
    """Giao diện quản lý các phiếu đặt phòng của khách sạn."""

    def __init__(self, cua_so_cha, quan_ly_du_lieu: QuanLyDuLieu, xu_ly_dat_phong: XuLyDatPhong):
        super().__init__(cua_so_cha, fg_color="transparent")
        self.ql = quan_ly_du_lieu
        self.service = xu_ly_dat_phong

        self._xay_dung_giao_dien()
        self.tai_du_lieu_len_bang()

    def _xay_dung_giao_dien(self) -> None:
        """Thiết kế bố cục giao diện đặt phòng."""
        frame_top = ctk.CTkFrame(self, fg_color="transparent")
        frame_top.pack(fill="x", padx=20, pady=(15, 10))

        lbl_tieu_de = ctk.CTkLabel(
            frame_top,
            text="📅 QUẢN LÝ ĐẶT PHÒNG",
            font=("Segoe UI", 20, "bold"),
            text_color="#1E293B"
        )
        lbl_tieu_de.pack(side="left")

        btn_them = ctk.CTkButton(
            frame_top,
            text="+ Đặt phòng mới",
            font=("Segoe UI", 12, "bold"),
            fg_color="#10B981",
            hover_color="#059669",
            height=36,
            command=self._mo_hop_thoai_them
        )
        btn_them.pack(side="right")

        # Bộ lọc trạng thái
        cac_tt = ["Tất cả trạng thái", "Đã đặt (chờ nhận)", "Đã nhận phòng", "Đã trả phòng", "Đã hủy"]
        bo_loc = [("trang_thai", cac_tt)]

        self.thanh_tim_kiem = ThanhTimKiem(
            self,
            goi_y_tim_kiem="Tìm theo mã đặt, tên khách, SĐT hoặc số phòng...",
            danh_sach_bo_loc=bo_loc,
            su_kien_tim_kiem=self._tim_kiem_va_loc,
            su_kien_lam_moi=self.tai_du_lieu_len_bang
        )
        self.thanh_tim_kiem.pack(fill="x", padx=20, pady=(0, 10))

        # Bảng dữ liệu đặt phòng
        cot = [
            ("ma_dp", "Mã đặt", 85),
            ("khach_hang", "Khách hàng", 170),
            ("so_dien_thoai", "Số điện thoại", 115),
            ("so_phong", "Phòng", 85),
            ("ngay_nhan", "Ngày nhận", 100),
            ("ngay_tra", "Ngày trả", 100),
            ("so_khach", "Số khách", 80),
            ("gia_du_kien", "Tổng tiền dự kiến", 140),
            ("tien_coc", "Tiền đặt cọc", 120),
            ("trang_thai", "Trạng thái", 130),
            ("ghi_chu", "Ghi chú", 200),
        ]
        self.bang = BangDuLieu(self, danh_sach_cot=cot, su_kien_nhap_dup=lambda d: self._mo_hop_thoai_sua())
        self.bang.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        # Thanh nút thao tác
        frame_action = ctk.CTkFrame(self, fg_color="transparent")
        frame_action.pack(fill="x", padx=20, pady=(0, 15))

        ctk.CTkButton(
            frame_action,
            text="✏️ Sửa phiếu đặt",
            fg_color="#3B82F6",
            hover_color="#2563EB",
            width=120,
            height=34,
            command=self._mo_hop_thoai_sua
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            frame_action,
            text="❌ Hủy đặt phòng",
            fg_color="#EF4444",
            hover_color="#DC2626",
            width=130,
            height=34,
            command=self._huy_dat_phong
        ).pack(side="left", padx=(0, 20))

        lbl_chu_y = ctk.CTkLabel(
            frame_action,
            text="💡 Gợi ý: Để Check-in cho khách đến nhận phòng, chuyển qua mục 'Nhận / Trả Phòng'.",
            font=("Segoe UI", 11, "italic"),
            text_color="#64748B"
        )
        lbl_chu_y.pack(side="left")

    def tai_du_lieu_len_bang(self) -> None:
        """Nạp danh sách đặt phòng lên bảng."""
        danh_sach = self.service.tim_kiem_dat_phong()
        hang_du_lieu = []
        for dp in danh_sach:
            kh = self.ql.ds_khach_hang.get(dp.ma_khach_hang)
            p = self.ql.ds_phong.get(dp.ma_phong)
            ten_kh = kh.ho_ten if kh else dp.ma_khach_hang
            sdt = kh.so_dien_thoai if kh else ""
            so_p = p.so_phong if p else dp.ma_phong

            hang_du_lieu.append([
                dp.ma_dat_phong,
                ten_kh,
                sdt,
                so_p,
                dinh_dang_ngay_hien_thi(dp.ngay_nhan_du_kien),
                dinh_dang_ngay_hien_thi(dp.ngay_tra_du_kien),
                f"{dp.so_luong_khach} người",
                dinh_dang_tien(dp.gia_du_kien),
                dinh_dang_tien(dp.tien_dat_coc),
                dp.ten_trang_thai,
                dp.ghi_chu
            ])
        self.bang.nap_danh_sach(hang_du_lieu)

    def _tim_kiem_va_loc(self, tu_khoa: str, bo_loc: dict) -> None:
        """Lọc danh sách đặt phòng."""
        ten_tt = bo_loc.get("trang_thai", "Tất cả trạng thái")
        ma_tt = ""
        for k, v in TEN_TRANG_THAI_DP.items():
            if v == ten_tt:
                ma_tt = k
                break

        danh_sach = self.service.tim_kiem_dat_phong(tu_khoa=tu_khoa, trang_thai=ma_tt)
        hang_du_lieu = []
        for dp in danh_sach:
            kh = self.ql.ds_khach_hang.get(dp.ma_khach_hang)
            p = self.ql.ds_phong.get(dp.ma_phong)
            ten_kh = kh.ho_ten if kh else dp.ma_khach_hang
            sdt = kh.so_dien_thoai if kh else ""
            so_p = p.so_phong if p else dp.ma_phong

            hang_du_lieu.append([
                dp.ma_dat_phong,
                ten_kh,
                sdt,
                so_p,
                dinh_dang_ngay_hien_thi(dp.ngay_nhan_du_kien),
                dinh_dang_ngay_hien_thi(dp.ngay_tra_du_kien),
                f"{dp.so_luong_khach} người",
                dinh_dang_tien(dp.gia_du_kien),
                dinh_dang_tien(dp.tien_dat_coc),
                dp.ten_trang_thai,
                dp.ghi_chu
            ])
        self.bang.nap_danh_sach(hang_du_lieu)

    def _mo_hop_thoai_them(self) -> None:
        HopThoaiBieuMauDatPhong(self, tieu_de="Tạo phiếu đặt phòng mới", on_save=self.tai_du_lieu_len_bang)

    def _mo_hop_thoai_sua(self) -> None:
        dong = self.bang.lay_dong_dang_chon()
        if not dong:
            HopThoaiThongBao(self, "Chú ý", "Vui lòng chọn phiếu đặt phòng cần sửa.", "canh_bao")
            return
        dp = self.ql.ds_dat_phong.get(dong["ma_dp"])
        if dp:
            if dp.trang_thai != TRANG_THAI_DP_DA_DAT:
                HopThoaiThongBao(self, "Không thể sửa", f"Chỉ được sửa phiếu đặt phòng đang ở trạng thái 'Đã đặt (chờ nhận)'. Phiếu này đang là '{dp.ten_trang_thai}'.", "loi")
                return
            HopThoaiBieuMauDatPhong(self, tieu_de=f"Sửa phiếu đặt phòng {dp.ma_dat_phong}", dat_phong=dp, on_save=self.tai_du_lieu_len_bang)

    def _huy_dat_phong(self) -> None:
        dong = self.bang.lay_dong_dang_chon()
        if not dong:
            HopThoaiThongBao(self, "Chú ý", "Vui lòng chọn phiếu đặt phòng cần hủy.", "canh_bao")
            return

        ma_dp = dong["ma_dp"]
        dp = self.ql.ds_dat_phong.get(ma_dp)
        if not dp or dp.trang_thai != TRANG_THAI_DP_DA_DAT:
            HopThoaiThongBao(self, "Không thể hủy", "Chỉ có thể hủy phiếu đang ở trạng thái 'Đã đặt (chờ nhận)'.", "loi")
            return

        xac_nhan = HopThoaiXacNhan(
            self,
            "Xác nhận hủy đặt phòng",
            f"Bạn có chắc chắn muốn hủy phiếu đặt phòng '{ma_dp}' của khách '{dong['khach_hang']}'?"
        )
        if xac_nhan.ket_qua:
            tc, msg = self.service.huy_dat_phong(ma_dp, "Khách hủy theo yêu cầu")
            if tc:
                HopThoaiThongBao(self, "Thành công", msg, "thanh_cong")
                self.tai_du_lieu_len_bang()
            else:
                HopThoaiThongBao(self, "Lỗi", msg, "loi")


class HopThoaiBieuMauDatPhong(ctk.CTkToplevel):
    """Cửa sổ Modal tạo mới hoặc chỉnh sửa phiếu đặt phòng."""

    def __init__(self, cua_so_cha, tieu_de: str, dat_phong: Optional[DatPhong] = None, on_save=None):
        super().__init__(cua_so_cha)
        self.cua_so_cha = cua_so_cha
        self.dat_phong = dat_phong
        self.on_save = on_save
        self.title(tieu_de)
        self.resizable(False, False)

        chieu_rong = 540
        chieu_cao = 620

        frame = ctk.CTkFrame(self, corner_radius=10)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text=tieu_de, font=("Segoe UI", 16, "bold")).pack(pady=(5, 12))

        # Chọn khách hàng
        ctk.CTkLabel(frame, text="Khách hàng (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.ds_khach = list(self.cua_so_cha.ql.ds_khach_hang.values())
        danh_sach_kh_str = [f"{kh.ho_ten} - {kh.so_dien_thoai} ({kh.ma_khach_hang})" for kh in self.ds_khach] or ["Chưa có khách hàng"]
        self.var_khach = ctk.StringVar(value=danh_sach_kh_str[0])
        self.combo_khach = ctk.CTkOptionMenu(frame, values=danh_sach_kh_str, variable=self.var_khach, height=34)
        self.combo_khach.pack(fill="x", padx=15, pady=(2, 8))

        # Ngày nhận & Ngày trả
        f_ngay = ctk.CTkFrame(frame, fg_color="transparent")
        f_ngay.pack(fill="x", padx=15, pady=4)

        f_nhan = ctk.CTkFrame(f_ngay, fg_color="transparent")
        f_nhan.pack(side="left", fill="x", expand=True, padx=(0, 5))
        ctk.CTkLabel(f_nhan, text="Ngày nhận (YYYY-MM-DD) (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        self.entry_nhan = ctk.CTkEntry(f_nhan, height=34)
        self.entry_nhan.pack(fill="x")

        f_tra = ctk.CTkFrame(f_ngay, fg_color="transparent")
        f_tra.pack(side="left", fill="x", expand=True, padx=(5, 0))
        ctk.CTkLabel(f_tra, text="Ngày trả (YYYY-MM-DD) (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        self.entry_tra = ctk.CTkEntry(f_tra, height=34)
        self.entry_tra.pack(fill="x")

        # Nút kiểm tra phòng khả dụng
        btn_check = ctk.CTkButton(
            frame,
            text="🔍 Kiểm tra phòng trống theo ngày",
            fg_color="#3B82F6",
            hover_color="#2563EB",
            height=32,
            command=self._kiem_tra_phong_trong
        )
        btn_check.pack(fill="x", padx=15, pady=8)

        # Chọn phòng
        ctk.CTkLabel(frame, text="Phòng khả dụng (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.var_phong = ctk.StringVar(value="")
        self.combo_phong = ctk.CTkOptionMenu(frame, values=["Nhấn kiểm tra phòng trống trước"], variable=self.var_phong, height=34)
        self.combo_phong.pack(fill="x", padx=15, pady=(2, 8))

        # Số lượng khách & Tiền đặt cọc
        f_row = ctk.CTkFrame(frame, fg_color="transparent")
        f_row.pack(fill="x", padx=15, pady=4)

        f_so_k = ctk.CTkFrame(f_row, fg_color="transparent")
        f_so_k.pack(side="left", fill="x", expand=True, padx=(0, 5))
        ctk.CTkLabel(f_so_k, text="Số lượng khách:", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        self.entry_so_k = ctk.CTkEntry(f_so_k, height=34)
        self.entry_so_k.pack(fill="x")

        f_coc = ctk.CTkFrame(f_row, fg_color="transparent")
        f_coc.pack(side="left", fill="x", expand=True, padx=(5, 0))
        ctk.CTkLabel(f_coc, text="Tiền đặt cọc (VNĐ):", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        self.entry_coc = ctk.CTkEntry(f_coc, height=34)
        self.entry_coc.pack(fill="x")

        # Ghi chú
        ctk.CTkLabel(frame, text="Ghi chú yêu cầu:", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15, pady=(6, 0))
        self.entry_ghi_chu = ctk.CTkEntry(frame, height=34)
        self.entry_ghi_chu.pack(fill="x", padx=15, pady=(2, 15))

        # Điền dữ liệu mặc định
        hom_nay = lay_ngay_hien_tai_iso()
        self.entry_nhan.insert(0, hom_nay)
        self.entry_tra.insert(0, hom_nay)  # Hoặc +1 ngày
        self.entry_so_k.insert(0, "2")
        self.entry_coc.insert(0, "0")

        # Nếu là sửa phiếu
        if self.dat_phong:
            self.entry_nhan.delete(0, "end")
            self.entry_nhan.insert(0, self.dat_phong.ngay_nhan_du_kien)
            self.entry_tra.delete(0, "end")
            self.entry_tra.insert(0, self.dat_phong.ngay_tra_du_kien)
            self.entry_so_k.delete(0, "end")
            self.entry_so_k.insert(0, str(self.dat_phong.so_luong_khach))
            self.entry_coc.delete(0, "end")
            self.entry_coc.insert(0, str(self.dat_phong.tien_dat_coc))
            self.entry_ghi_chu.insert(0, self.dat_phong.ghi_chu)

            # Chọn đúng khách hàng
            for item in danh_sach_kh_str:
                if self.dat_phong.ma_khach_hang in item:
                    self.var_khach.set(item)
                    break

            # Kiểm tra phòng trống
            self._kiem_tra_phong_trong()
            # Chọn lại phòng cũ
            p_cu = self.cua_so_cha.ql.ds_phong.get(self.dat_phong.ma_phong)
            if p_cu:
                self.var_phong.set(f"Phòng {p_cu.so_phong} ({p_cu.ma_phong}) - {dinh_dang_tien(p_cu.don_gia)}")

        # Nút bấm Lưu & Hủy
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.pack(pady=10)

        ctk.CTkButton(btn_frame, text="Xác nhận đặt phòng", fg_color="#10B981", hover_color="#059669", width=150, height=36, command=self._luu).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Hủy bỏ", fg_color="#94A3B8", hover_color="#64748B", width=110, height=36, command=self._dong).pack(side="left", padx=10)

        self.transient(cua_so_cha)
        self.protocol("WM_DELETE_WINDOW", self._dong)
        can_giua_cua_so(self, cua_so_cha, chieu_rong, chieu_cao)
        self.grab_set()
        self.wait_window(self)

    def _kiem_tra_phong_trong(self) -> None:
        """Tìm các phòng khả dụng trong khoảng ngày nhận - ngày trả."""
        nhan = self.entry_nhan.get().strip()
        tra = self.entry_tra.get().strip()

        if not nhan or not tra:
            HopThoaiThongBao(self, "Chú ý", "Vui lòng nhập ngày nhận và ngày trả trước.", "canh_bao")
            return

        ma_dp_bo_qua = self.dat_phong.ma_dat_phong if self.dat_phong else None
        danh_sach_trong = []

        for p in self.cua_so_cha.ql.ds_phong.values():
            kha_dung, _ = self.cua_so_cha.service.kiem_tra_phong_kha_dung(
                p.ma_phong, nhan, tra, ma_dat_phong_bo_qua=ma_dp_bo_qua
            )
            if kha_dung:
                danh_sach_trong.append(f"Phòng {p.so_phong} ({p.ma_phong}) - {dinh_dang_tien(p.don_gia)}")

        if not danh_sach_trong:
            self.combo_phong.configure(values=["Hết phòng trống trong khoảng ngày này"])
            self.var_phong.set("Hết phòng trống")
            HopThoaiThongBao(self, "Thông báo", "Không có phòng nào khả dụng trong khoảng thời gian này.", "canh_bao")
        else:
            self.combo_phong.configure(values=danh_sach_trong)
            self.var_phong.set(danh_sach_trong[0])

    def _dong(self) -> None:
        try:
            self.grab_release()
        except Exception:
            pass
        self.destroy()

    def _luu(self) -> None:
        nhan = self.entry_nhan.get().strip()
        tra = self.entry_tra.get().strip()
        so_k_str = self.entry_so_k.get().strip()
        coc_str = self.entry_coc.get().strip()
        ghi_chu = self.entry_ghi_chu.get().strip()
        kh_str = self.var_khach.get()
        phong_str = self.var_phong.get()

        # Trích xuất mã khách hàng (trong ngoặc đơn cuối)
        import re
        m_kh = re.search(r"\((KH\d+)\)", kh_str)
        if not m_kh:
            HopThoaiThongBao(self, "Lỗi", "Vui lòng chọn khách hàng hợp lệ.", "loi")
            return
        ma_kh = m_kh.group(1)

        # Trích xuất mã phòng
        m_p = re.search(r"\((P\d+)\)", phong_str)
        if not m_p:
            HopThoaiThongBao(self, "Lỗi", "Vui lòng chọn một phòng trống khả dụng.", "loi")
            return
        ma_phong = m_p.group(1)

        try:
            so_k = int(so_k_str)
            if so_k <= 0:
                raise ValueError
        except ValueError:
            so_k = 1

        tien_coc = chuyen_chuoi_sang_tien(coc_str)
        service = self.cua_so_cha.service

        if self.dat_phong:
            tc, msg = service.sua_dat_phong(
                self.dat_phong.ma_dat_phong, ma_phong, nhan, tra, so_k, tien_coc, ghi_chu
            )
        else:
            tc, msg, _ = service.tao_dat_phong(
                ma_kh, ma_phong, nhan, tra, so_k, tien_coc, ghi_chu
            )

        if tc:
            HopThoaiThongBao(self.cua_so_cha, "Thành công", msg, "thanh_cong")
            if self.on_save:
                self.on_save()
            self._dong()
        else:
            HopThoaiThongBao(self, "Không thể đặt phòng", msg, "loi")
