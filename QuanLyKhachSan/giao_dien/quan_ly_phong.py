"""
Module quan_ly_phong: Màn hình quản lý danh sách phòng, phân loại tầng,
trạng thái phòng và chuyển đổi trạng thái vệ sinh/bảo trì.
"""

import customtkinter as ctk
from typing import Optional
from luu_tru.quan_ly_du_lieu import QuanLyDuLieu
from xu_ly.xu_ly_phong import XuLyPhong
from mo_hinh.phong import Phong
from tien_ich.cau_hinh import (
    TRANG_THAI_PHONG_TRONG,
    TRANG_THAI_PHONG_DANG_SU_DUNG,
    TRANG_THAI_PHONG_CAN_VE_SINH,
    TRANG_THAI_PHONG_BAO_TRI,
    TEN_TRANG_THAI_PHONG,
)
from tien_ich.dinh_dang import dinh_dang_tien, chuyen_chuoi_sang_tien
from .thanh_phan.bang_du_lieu import BangDuLieu
from .thanh_phan.thanh_tim_kiem import ThanhTimKiem
from .thanh_phan.hop_thoai import HopThoaiThongBao, HopThoaiXacNhan, can_giua_cua_so


class ManHinhQuanLyPhong(ctk.CTkFrame):
    """Giao diện quản lý danh sách phòng khách sạn."""

    def __init__(self, cua_so_cha, quan_ly_du_lieu: QuanLyDuLieu, xu_ly_phong: XuLyPhong):
        super().__init__(cua_so_cha, fg_color="transparent")
        self.ql = quan_ly_du_lieu
        self.service = xu_ly_phong

        self._xay_dung_giao_dien()
        self.tai_du_lieu_len_bang()

    def _xay_dung_giao_dien(self) -> None:
        """Thiết kế bố cục giao diện quản lý phòng."""
        # 1. Thanh tiêu đề & nút thêm phòng
        frame_top = ctk.CTkFrame(self, fg_color="transparent")
        frame_top.pack(fill="x", padx=20, pady=(15, 10))

        lbl_tieu_de = ctk.CTkLabel(
            frame_top,
            text="🚪 QUẢN LÝ PHÒNG KHÁCH SẠN",
            font=("Segoe UI", 20, "bold"),
            text_color="#1E293B"
        )
        lbl_tieu_de.pack(side="left")

        btn_them = ctk.CTkButton(
            frame_top,
            text="+ Thêm phòng mới",
            font=("Segoe UI", 12, "bold"),
            fg_color="#10B981",
            hover_color="#059669",
            height=36,
            command=self._mo_hop_thoai_them
        )
        btn_them.pack(side="right")

        # 2. Thẻ đếm số lượng trạng thái phòng (KPI mini)
        self.frame_kpi = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_kpi.pack(fill="x", padx=20, pady=(0, 10))
        self._tao_cac_the_dem()

        # 3. Thanh tìm kiếm và bộ lọc
        cac_loai = ["Tất cả loại"] + [lp.ten_loai for lp in self.service.lay_danh_sach_loai_phong()]
        cac_tang = ["Tất cả tầng", "Tầng 1", "Tầng 2", "Tầng 3", "Tầng 4", "Tầng 5"]
        cac_tt = ["Tất cả trạng thái", "Trống, sẵn sàng", "Đang sử dụng", "Cần vệ sinh", "Đang bảo trì"]

        bo_loc = [
            ("loai_phong", cac_loai),
            ("tang", cac_tang),
            ("trang_thai", cac_tt)
        ]

        self.thanh_tim_kiem = ThanhTimKiem(
            self,
            goi_y_tim_kiem="Tìm theo số phòng, mã phòng...",
            danh_sach_bo_loc=bo_loc,
            su_kien_tim_kiem=self._tim_kiem_va_loc,
            su_kien_lam_moi=self.tai_du_lieu_len_bang
        )
        self.thanh_tim_kiem.pack(fill="x", padx=20, pady=(0, 10))

        # 4. Bảng danh sách phòng
        cot = [
            ("ma_phong", "Mã phòng", 90),
            ("so_phong", "Số phòng", 100),
            ("ten_loai", "Loại phòng", 140),
            ("tang", "Tầng", 70),
            ("don_gia", "Đơn giá / Đêm", 150),
            ("suc_chua", "Sức chứa", 90),
            ("trang_thai", "Trạng thái", 150),
            ("ghi_chu", "Ghi chú", 250),
        ]
        self.bang = BangDuLieu(self, danh_sach_cot=cot, su_kien_nhap_dup=lambda d: self._mo_hop_thoai_sua())
        self.bang.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        # 5. Thanh nút thao tác
        frame_action = ctk.CTkFrame(self, fg_color="transparent")
        frame_action.pack(fill="x", padx=20, pady=(0, 15))

        btn_sua = ctk.CTkButton(
            frame_action,
            text="✏️ Sửa phòng",
            fg_color="#3B82F6",
            hover_color="#2563EB",
            width=110,
            height=34,
            command=self._mo_hop_thoai_sua
        )
        btn_sua.pack(side="left", padx=(0, 10))

        btn_xoa = ctk.CTkButton(
            frame_action,
            text="🗑️ Xóa phòng",
            fg_color="#EF4444",
            hover_color="#DC2626",
            width=110,
            height=34,
            command=self._xoa_phong
        )
        btn_xoa.pack(side="left", padx=(0, 20))

        # Nút chuyển trạng thái nhanh
        btn_dondep = ctk.CTkButton(
            frame_action,
            text="🧹 Đã dọn dẹp (Trống)",
            fg_color="#10B981",
            hover_color="#059669",
            width=160,
            height=34,
            command=lambda: self._chuyen_trang_thai_nhanh(TRANG_THAI_PHONG_TRONG)
        )
        btn_dondep.pack(side="left", padx=(0, 10))

        btn_baotri = ctk.CTkButton(
            frame_action,
            text="🛠️ Bảo trì / Ngưng",
            fg_color="#F59E0B",
            hover_color="#D97706",
            width=150,
            height=34,
            command=lambda: self._chuyen_trang_thai_nhanh(TRANG_THAI_PHONG_BAO_TRI)
        )
        btn_baotri.pack(side="left")

    def _tao_cac_the_dem(self) -> None:
        """Tạo các ô thẻ đếm số lượng phòng."""
        thong_ke = self.service.thong_ke_trang_thai_phong()

        the_cau_hinh = [
            ("TỔNG SỐ PHÒNG", thong_ke["tong_so"], "#3B82F6"),
            ("PHÒNG TRỐNG", thong_ke["trong"], "#10B981"),
            ("ĐANG SỬ DỤNG", thong_ke["dang_su_dung"], "#EF4444"),
            ("CẦN VỆ SINH", thong_ke["can_ve_sinh"], "#F59E0B"),
            ("ĐANG BẢO TRÌ", thong_ke["bao_tri"], "#64748B"),
        ]

        # Xóa các widget cũ nếu có
        for w in self.frame_kpi.winfo_children():
            w.destroy()

        for idx, (tieu_de, so_luong, mau) in enumerate(the_cau_hinh):
            card = ctk.CTkFrame(self.frame_kpi, fg_color="#FFFFFF", corner_radius=8, border_width=1, border_color="#E2E8F0")
            card.pack(side="left", fill="x", expand=True, padx=(0 if idx == 0 else 8, 0))

            ctk.CTkLabel(card, text=tieu_de, font=("Segoe UI", 10, "bold"), text_color="#64748B").pack(pady=(6, 0))
            ctk.CTkLabel(card, text=str(so_luong), font=("Segoe UI", 18, "bold"), text_color=mau).pack(pady=(0, 6))

    def tai_du_lieu_len_bang(self) -> None:
        """Lấy danh sách phòng và nạp lên bảng."""
        self._tao_cac_the_dem()
        danh_sach = self.service.lay_danh_sach_phong()
        hang_du_lieu = []
        for p in sorted(danh_sach, key=lambda x: (x.tang, x.so_phong)):
            lp = self.ql.ds_loai_phong.get(p.ma_loai)
            ten_loai = lp.ten_loai if lp else p.ma_loai
            hang_du_lieu.append([
                p.ma_phong,
                p.so_phong,
                ten_loai,
                f"Tầng {p.tang}",
                dinh_dang_tien(p.don_gia),
                f"{p.suc_chua} người",
                p.ten_trang_thai,
                p.ghi_chu
            ])
        self.bang.nap_danh_sach(hang_du_lieu)

    def _tim_kiem_va_loc(self, tu_khoa: str, bo_loc: dict) -> None:
        """Lọc danh sách phòng theo từ khóa và các tiêu chí."""
        ten_loai_chon = bo_loc.get("loai_phong", "Tất cả loại")
        tang_chon_str = bo_loc.get("tang", "Tất cả tầng")
        trang_thai_chon = bo_loc.get("trang_thai", "Tất cả trạng thái")

        # Ánh xạ mã loại
        ma_loai = ""
        if ten_loai_chon != "Tất cả loại":
            for lp in self.ql.ds_loai_phong.values():
                if lp.ten_loai == ten_loai_chon:
                    ma_loai = lp.ma_loai
                    break

        # Ánh xạ tầng
        tang = None
        if tang_chon_str.startswith("Tầng "):
            tang = int(tang_chon_str.replace("Tầng ", ""))

        # Ánh xạ trạng thái
        ma_tt = ""
        for k, v in TEN_TRANG_THAI_PHONG.items():
            if v == trang_thai_chon:
                ma_tt = k
                break

        danh_sach = self.service.tim_kiem_va_loc_phong(
            tu_khoa=tu_khoa,
            ma_loai=ma_loai,
            tang=tang,
            trang_thai=ma_tt
        )

        hang_du_lieu = []
        for p in sorted(danh_sach, key=lambda x: (x.tang, x.so_phong)):
            lp = self.ql.ds_loai_phong.get(p.ma_loai)
            ten_loai = lp.ten_loai if lp else p.ma_loai
            hang_du_lieu.append([
                p.ma_phong,
                p.so_phong,
                ten_loai,
                f"Tầng {p.tang}",
                dinh_dang_tien(p.don_gia),
                f"{p.suc_chua} người",
                p.ten_trang_thai,
                p.ghi_chu
            ])
        self.bang.nap_danh_sach(hang_du_lieu)

    def _mo_hop_thoai_them(self) -> None:
        HopThoaiBieuMauPhong(self, tieu_de="Thêm phòng mới", on_save=self.tai_du_lieu_len_bang)

    def _mo_hop_thoai_sua(self) -> None:
        dong = self.bang.lay_dong_dang_chon()
        if not dong:
            HopThoaiThongBao(self, "Chú ý", "Vui lòng chọn một phòng trên bảng để sửa.", "canh_bao")
            return
        phong = self.ql.ds_phong.get(dong["ma_phong"])
        if phong:
            HopThoaiBieuMauPhong(self, tieu_de=f"Sửa thông tin phòng {phong.so_phong}", phong=phong, on_save=self.tai_du_lieu_len_bang)

    def _xoa_phong(self) -> None:
        dong = self.bang.lay_dong_dang_chon()
        if not dong:
            HopThoaiThongBao(self, "Chú ý", "Vui lòng chọn phòng cần xóa.", "canh_bao")
            return
        ma_phong = dong["ma_phong"]
        so_phong = dong["so_phong"]

        xac_nhan = HopThoaiXacNhan(
            self,
            "Xác nhận xóa",
            f"Bạn có chắc chắn muốn xóa phòng số '{so_phong}' ({ma_phong}) không?"
        )
        if xac_nhan.ket_qua:
            tc, msg = self.service.xoa_phong(ma_phong)
            if tc:
                HopThoaiThongBao(self, "Thành công", msg, "thanh_cong")
                self.tai_du_lieu_len_bang()
            else:
                HopThoaiThongBao(self, "Không thể xóa", msg, "loi")

    def _chuyen_trang_thai_nhanh(self, trang_thai_dich: str) -> None:
        """Đổi nhanh trạng thái của phòng đang chọn."""
        dong = self.bang.lay_dong_dang_chon()
        if not dong:
            HopThoaiThongBao(self, "Chú ý", "Vui lòng chọn một phòng để đổi trạng thái.", "canh_bao")
            return

        ma_phong = dong["ma_phong"]
        tc, msg = self.service.doi_trang_thai_phong(ma_phong, trang_thai_dich)
        if tc:
            HopThoaiThongBao(self, "Thành công", msg, "thanh_cong")
            self.tai_du_lieu_len_bang()
        else:
            HopThoaiThongBao(self, "Lỗi chuyển trạng thái", msg, "loi")


class HopThoaiBieuMauPhong(ctk.CTkToplevel):
    """Cửa sổ Modal thêm hoặc sửa thông tin phòng."""

    def __init__(self, cua_so_cha, tieu_de: str, phong: Optional[Phong] = None, on_save=None):
        super().__init__(cua_so_cha)
        self.cua_so_cha = cua_so_cha
        self.phong = phong
        self.on_save = on_save
        self.title(tieu_de)
        self.resizable(False, False)

        chieu_rong = 500
        chieu_cao = 540

        frame = ctk.CTkFrame(self, corner_radius=10)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text=tieu_de, font=("Segoe UI", 16, "bold")).pack(pady=(5, 12))

        # Số phòng & Tầng
        f_row1 = ctk.CTkFrame(frame, fg_color="transparent")
        f_row1.pack(fill="x", padx=15, pady=4)

        f_so = ctk.CTkFrame(f_row1, fg_color="transparent")
        f_so.pack(side="left", fill="x", expand=True, padx=(0, 5))
        ctk.CTkLabel(f_so, text="Số phòng (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        self.entry_so = ctk.CTkEntry(f_so, height=34)
        self.entry_so.pack(fill="x")

        f_tang = ctk.CTkFrame(f_row1, fg_color="transparent")
        f_tang.pack(side="left", fill="x", expand=True, padx=(5, 0))
        ctk.CTkLabel(f_tang, text="Tầng (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        self.entry_tang = ctk.CTkEntry(f_tang, height=34)
        self.entry_tang.pack(fill="x")

        # Loại phòng
        ctk.CTkLabel(frame, text="Loại phòng (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15, pady=(8, 0))
        self.ds_loai = list(self.cua_so_cha.ql.ds_loai_phong.values())
        ten_cac_loai = [lp.ten_loai for lp in self.ds_loai] or ["Standard"]
        self.var_loai = ctk.StringVar(value=ten_cac_loai[0])
        self.combo_loai = ctk.CTkOptionMenu(frame, values=ten_cac_loai, variable=self.var_loai, height=34, command=self._on_chon_loai)
        self.combo_loai.pack(fill="x", padx=15, pady=2)

        # Đơn giá & Sức chứa
        f_row2 = ctk.CTkFrame(frame, fg_color="transparent")
        f_row2.pack(fill="x", padx=15, pady=8)

        f_gia = ctk.CTkFrame(f_row2, fg_color="transparent")
        f_gia.pack(side="left", fill="x", expand=True, padx=(0, 5))
        ctk.CTkLabel(f_gia, text="Đơn giá / Đêm (VNĐ) (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        self.entry_gia = ctk.CTkEntry(f_gia, height=34)
        self.entry_gia.pack(fill="x")

        f_sc = ctk.CTkFrame(f_row2, fg_color="transparent")
        f_sc.pack(side="left", fill="x", expand=True, padx=(5, 0))
        ctk.CTkLabel(f_sc, text="Sức chứa (người):", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        self.entry_sc = ctk.CTkEntry(f_sc, height=34)
        self.entry_sc.pack(fill="x")

        # Trạng thái phòng
        ctk.CTkLabel(frame, text="Trạng thái ban đầu:", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15, pady=(4, 0))
        danh_sach_tt = list(TEN_TRANG_THAI_PHONG.values())
        self.var_tt = ctk.StringVar(value=TEN_TRANG_THAI_PHONG[TRANG_THAI_PHONG_TRONG])
        self.combo_tt = ctk.CTkOptionMenu(frame, values=danh_sach_tt, variable=self.var_tt, height=34)
        self.combo_tt.pack(fill="x", padx=15, pady=2)

        # Ghi chú
        ctk.CTkLabel(frame, text="Ghi chú về phòng:", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15, pady=(8, 0))
        self.entry_ghi_chu = ctk.CTkEntry(frame, height=34)
        self.entry_ghi_chu.pack(fill="x", padx=15, pady=2)

        # Nạp dữ liệu cũ nếu là sửa
        if self.phong:
            self.entry_so.insert(0, self.phong.so_phong)
            self.entry_tang.insert(0, str(self.phong.tang))
            self.entry_gia.insert(0, str(self.phong.don_gia))
            self.entry_sc.insert(0, str(self.phong.suc_chua))
            self.entry_ghi_chu.insert(0, self.phong.ghi_chu)
            self.var_tt.set(self.phong.ten_trang_thai)

            lp = self.cua_so_cha.ql.ds_loai_phong.get(self.phong.ma_loai)
            if lp:
                self.var_loai.set(lp.ten_loai)
        else:
            self.entry_tang.insert(0, "1")
            self.entry_sc.insert(0, "2")
            if self.ds_loai:
                self.entry_gia.insert(0, str(self.ds_loai[0].don_gia_co_ban))

        # Nút Lưu & Hủy
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.pack(pady=15)

        ctk.CTkButton(btn_frame, text="Lưu phòng", fg_color="#10B981", hover_color="#059669", width=120, height=36, command=self._luu).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Hủy bỏ", fg_color="#94A3B8", hover_color="#64748B", width=120, height=36, command=self._dong).pack(side="left", padx=10)

        self.transient(cua_so_cha)
        self.protocol("WM_DELETE_WINDOW", self._dong)
        can_giua_cua_so(self, cua_so_cha, chieu_rong, chieu_cao)
        self.grab_set()
        self.wait_window(self)

    def _on_chon_loai(self, ten_loai_duoc_chon: str) -> None:
        """Tự động điền giá theo loại phòng khi chọn combobox."""
        if not self.phong:  # Chỉ tự động điền khi tạo mới
            for lp in self.ds_loai:
                if lp.ten_loai == ten_loai_duoc_chon:
                    self.entry_gia.delete(0, "end")
                    self.entry_gia.insert(0, str(lp.don_gia_co_ban))
                    self.entry_sc.delete(0, "end")
                    self.entry_sc.insert(0, str(lp.so_nguoi_toi_da))
                    break

    def _dong(self) -> None:
        try:
            self.grab_release()
        except Exception:
            pass
        self.destroy()

    def _luu(self) -> None:
        so_phong = self.entry_so.get().strip()
        tang_str = self.entry_tang.get().strip()
        gia_str = self.entry_gia.get().strip()
        sc_str = self.entry_sc.get().strip()
        ghi_chu = self.entry_ghi_chu.get().strip()
        ten_loai = self.var_loai.get()
        ten_tt = self.var_tt.get()

        if not so_phong:
            HopThoaiThongBao(self, "Lỗi", "Vui lòng nhập số phòng.", "loi")
            return

        try:
            tang = int(tang_str)
            if tang <= 0:
                raise ValueError
        except ValueError:
            HopThoaiThongBao(self, "Lỗi", "Số tầng phải là số nguyên dương.", "loi")
            return

        gia = chuyen_chuoi_sang_tien(gia_str)
        if gia <= 0:
            HopThoaiThongBao(self, "Lỗi", "Đơn giá phòng phải lớn hơn 0.", "loi")
            return

        try:
            suc_chua = int(sc_str)
            if suc_chua <= 0:
                raise ValueError
        except ValueError:
            suc_chua = 2

        # Lấy mã loại
        ma_loai = ""
        for lp in self.ds_loai:
            if lp.ten_loai == ten_loai:
                ma_loai = lp.ma_loai
                break

        # Lấy mã trạng thái
        ma_tt = TRANG_THAI_PHONG_TRONG
        for k, v in TEN_TRANG_THAI_PHONG.items():
            if v == ten_tt:
                ma_tt = k
                break

        service = self.cua_so_cha.service
        if self.phong:
            tc, msg = service.sua_phong(
                self.phong.ma_phong, so_phong, ma_loai, tang, gia, suc_chua, ma_tt, ghi_chu
            )
        else:
            tc, msg, _ = service.them_phong(
                so_phong, ma_loai, tang, gia, suc_chua, ma_tt, ghi_chu
            )

        if tc:
            HopThoaiThongBao(self.cua_so_cha, "Thành công", msg, "thanh_cong")
            if self.on_save:
                self.on_save()
            self._dong()
        else:
            HopThoaiThongBao(self, "Lỗi", msg, "loi")
