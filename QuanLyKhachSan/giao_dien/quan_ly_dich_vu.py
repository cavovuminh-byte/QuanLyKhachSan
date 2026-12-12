"""
Module quan_ly_dich_vu: Màn hình quản lý danh mục dịch vụ của khách sạn
và hộp thoại gọi thêm dịch vụ buồng phòng.
"""

import customtkinter as ctk
from typing import Optional
from luu_tru.quan_ly_du_lieu import QuanLyDuLieu
from xu_ly.xu_ly_dich_vu import XuLyDichVu
from mo_hinh.dich_vu import DichVu
from tien_ich.dinh_dang import dinh_dang_tien, chuyen_chuoi_sang_tien
from .thanh_phan.bang_du_lieu import BangDuLieu
from .thanh_phan.thanh_tim_kiem import ThanhTimKiem
from .thanh_phan.hop_thoai import HopThoaiThongBao, HopThoaiXacNhan, can_giua_cua_so


class ManHinhQuanLyDichVu(ctk.CTkFrame):
    """Giao diện quản lý danh mục dịch vụ khách sạn."""

    def __init__(self, cua_so_cha, quan_ly_du_lieu: QuanLyDuLieu, xu_ly_dich_vu: XuLyDichVu):
        super().__init__(cua_so_cha, fg_color="transparent")
        self.ql = quan_ly_du_lieu
        self.service = xu_ly_dich_vu

        self._xay_dung_giao_dien()
        self.tai_du_lieu_len_bang()

    def _xay_dung_giao_dien(self) -> None:
        """Thiết kế bố cục giao diện quản lý dịch vụ."""
        frame_top = ctk.CTkFrame(self, fg_color="transparent")
        frame_top.pack(fill="x", padx=20, pady=(15, 10))

        lbl_tieu_de = ctk.CTkLabel(
            frame_top,
            text="☕ QUẢN LÝ DỊCH VỤ KHÁCH SẠN",
            font=("Segoe UI", 20, "bold"),
            text_color="#1E293B"
        )
        lbl_tieu_de.pack(side="left")

        btn_them = ctk.CTkButton(
            frame_top,
            text="+ Thêm dịch vụ mới",
            font=("Segoe UI", 12, "bold"),
            fg_color="#10B981",
            hover_color="#059669",
            height=36,
            command=self._mo_hop_thoai_them
        )
        btn_them.pack(side="right")

        # Thanh tìm kiếm
        self.thanh_tim_kiem = ThanhTimKiem(
            self,
            goi_y_tim_kiem="Tìm theo tên dịch vụ, đơn vị tính hoặc mã DV...",
            su_kien_tim_kiem=self._tim_kiem,
            su_kien_lam_moi=self.tai_du_lieu_len_bang
        )
        self.thanh_tim_kiem.pack(fill="x", padx=20, pady=(0, 10))

        # Bảng dữ liệu dịch vụ
        cot = [
            ("ma_dv", "Mã DV", 90),
            ("ten_dv", "Tên dịch vụ", 200),
            ("don_gia", "Đơn giá hiện tại", 140),
            ("don_vi_tinh", "Đơn vị tính", 110),
            ("trang_thai", "Trạng thái", 140),
            ("mo_ta", "Mô tả chi tiết", 300),
        ]
        self.bang = BangDuLieu(self, danh_sach_cot=cot, su_kien_nhap_dup=lambda d: self._mo_hop_thoai_sua())
        self.bang.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        # Nút thao tác
        frame_action = ctk.CTkFrame(self, fg_color="transparent")
        frame_action.pack(fill="x", padx=20, pady=(0, 15))

        ctk.CTkButton(
            frame_action,
            text="✏️ Sửa dịch vụ",
            fg_color="#3B82F6",
            hover_color="#2563EB",
            width=120,
            height=34,
            command=self._mo_hop_thoai_sua
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            frame_action,
            text="🗑️ Xóa / Ngừng bán",
            fg_color="#EF4444",
            hover_color="#DC2626",
            width=140,
            height=34,
            command=self._xoa_dich_vu
        ).pack(side="left")

    def tai_du_lieu_len_bang(self) -> None:
        """Nạp danh sách dịch vụ lên bảng."""
        danh_sach = self.service.lay_danh_sach_dich_vu()
        hang_du_lieu = []
        for dv in danh_sach:
            tt_str = "Đang kinh doanh" if dv.trang_thai_kinh_doanh else "Ngừng cung cấp"
            hang_du_lieu.append([
                dv.ma_dich_vu,
                dv.ten_dich_vu,
                dinh_dang_tien(dv.don_gia),
                dv.don_vi_tinh,
                tt_str,
                dv.mo_ta
            ])
        self.bang.nap_danh_sach(hang_du_lieu)

    def _tim_kiem(self, tu_khoa: str, bo_loc: dict) -> None:
        """Lọc danh sách dịch vụ."""
        danh_sach = self.service.tim_kiem_dich_vu(tu_khoa)
        hang_du_lieu = []
        for dv in danh_sach:
            tt_str = "Đang kinh doanh" if dv.trang_thai_kinh_doanh else "Ngừng cung cấp"
            hang_du_lieu.append([
                dv.ma_dich_vu,
                dv.ten_dich_vu,
                dinh_dang_tien(dv.don_gia),
                dv.don_vi_tinh,
                tt_str,
                dv.mo_ta
            ])
        self.bang.nap_danh_sach(hang_du_lieu)

    def _mo_hop_thoai_them(self) -> None:
        HopThoaiBieuMauDichVu(self, tieu_de="Thêm dịch vụ mới", on_save=self.tai_du_lieu_len_bang)

    def _mo_hop_thoai_sua(self) -> None:
        dong = self.bang.lay_dong_dang_chon()
        if not dong:
            HopThoaiThongBao(self, "Chú ý", "Vui lòng chọn dịch vụ trên bảng để sửa.", "canh_bao")
            return
        dv = self.ql.ds_dich_vu.get(dong["ma_dv"])
        if dv:
            HopThoaiBieuMauDichVu(self, tieu_de=f"Sửa dịch vụ {dv.ten_dich_vu}", dich_vu=dv, on_save=self.tai_du_lieu_len_bang)

    def _xoa_dich_vu(self) -> None:
        dong = self.bang.lay_dong_dang_chon()
        if not dong:
            HopThoaiThongBao(self, "Chú ý", "Vui lòng chọn dịch vụ cần xóa.", "canh_bao")
            return

        ma_dv = dong["ma_dv"]
        ten_dv = dong["ten_dv"]

        xac_nhan = HopThoaiXacNhan(
            self,
            "Xác nhận xóa/ngừng bán",
            f"Bạn có chắc muốn xóa hoặc ngừng kinh doanh dịch vụ '{ten_dv}' ({ma_dv})?"
        )
        if xac_nhan.ket_qua:
            tc, msg = self.service.xoa_hoac_ngung_kinh_doanh(ma_dv)
            HopThoaiThongBao(self, "Thông báo", msg, "thanh_cong" if tc else "loi")
            self.tai_du_lieu_len_bang()


class HopThoaiBieuMauDichVu(ctk.CTkToplevel):
    """Cửa sổ Modal thêm hoặc sửa thông tin dịch vụ."""

    def __init__(self, cua_so_cha, tieu_de: str, dich_vu: Optional[DichVu] = None, on_save=None):
        super().__init__(cua_so_cha)
        self.cua_so_cha = cua_so_cha
        self.dich_vu = dich_vu
        self.on_save = on_save
        self.title(tieu_de)
        self.resizable(False, False)

        chieu_rong = 460
        chieu_cao = 460

        frame = ctk.CTkFrame(self, corner_radius=10)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text=tieu_de, font=("Segoe UI", 16, "bold")).pack(pady=(5, 15))

        # Tên dịch vụ
        ctk.CTkLabel(frame, text="Tên dịch vụ (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.entry_ten = ctk.CTkEntry(frame, height=34)
        self.entry_ten.pack(fill="x", padx=15, pady=(2, 10))

        # Đơn giá & Đơn vị tính
        f_row = ctk.CTkFrame(frame, fg_color="transparent")
        f_row.pack(fill="x", padx=15, pady=4)

        f_gia = ctk.CTkFrame(f_row, fg_color="transparent")
        f_gia.pack(side="left", fill="x", expand=True, padx=(0, 5))
        ctk.CTkLabel(f_gia, text="Đơn giá (VNĐ) (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        self.entry_gia = ctk.CTkEntry(f_gia, height=34)
        self.entry_gia.pack(fill="x")

        f_dvt = ctk.CTkFrame(f_row, fg_color="transparent")
        f_dvt.pack(side="left", fill="x", expand=True, padx=(5, 0))
        ctk.CTkLabel(f_dvt, text="Đơn vị tính (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        self.entry_dvt = ctk.CTkEntry(f_dvt, height=34)
        self.entry_dvt.pack(fill="x")
        self.entry_dvt.insert(0, "lượt")

        # Mô tả
        ctk.CTkLabel(frame, text="Mô tả dịch vụ:", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15, pady=(8, 0))
        self.entry_mo_ta = ctk.CTkEntry(frame, height=34)
        self.entry_mo_ta.pack(fill="x", padx=15, pady=(2, 10))

        # Trạng thái kinh doanh
        self.var_kd = ctk.BooleanVar(value=True)
        self.chk_kd = ctk.CTkCheckBox(frame, text="Đang hoạt động kinh doanh", variable=self.var_kd)
        self.chk_kd.pack(anchor="w", padx=15, pady=8)

        if self.dich_vu:
            self.entry_ten.insert(0, self.dich_vu.ten_dich_vu)
            self.entry_gia.insert(0, str(self.dich_vu.don_gia))
            self.entry_dvt.delete(0, "end")
            self.entry_dvt.insert(0, self.dich_vu.don_vi_tinh)
            self.entry_mo_ta.insert(0, self.dich_vu.mo_ta)
            self.var_kd.set(self.dich_vu.trang_thai_kinh_doanh)

        # Nút Lưu / Hủy
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.pack(pady=15)

        ctk.CTkButton(btn_frame, text="Lưu dịch vụ", fg_color="#10B981", hover_color="#059669", width=120, height=36, command=self._luu).pack(side="left", padx=10)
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
        ten = self.entry_ten.get().strip()
        gia_str = self.entry_gia.get().strip()
        dvt = self.entry_dvt.get().strip()
        mo_ta = self.entry_mo_ta.get().strip()
        kd = self.var_kd.get()

        gia = chuyen_chuoi_sang_tien(gia_str)
        service = self.cua_so_cha.service

        if self.dich_vu:
            tc, msg = service.sua_dich_vu(self.dich_vu.ma_dich_vu, ten, gia, dvt, mo_ta, kd)
        else:
            tc, msg, _ = service.them_dich_vu(ten, gia, dvt, mo_ta, kd)

        if tc:
            HopThoaiThongBao(self.cua_so_cha, "Thành công", msg, "thanh_cong")
            if self.on_save:
                self.on_save()
            self._dong()
        else:
            HopThoaiThongBao(self, "Lỗi kiểm tra", msg, "loi")


class HopThoaiGoiDichVu(ctk.CTkToplevel):
    """Hộp thoại gọi dịch vụ buồng phòng cho khách đang lưu trú."""

    def __init__(self, cua_so_cha, ma_luu_tru: str, so_phong: str, on_save=None):
        super().__init__(cua_so_cha)
        self.cua_so_cha = cua_so_cha
        self.ma_luu_tru = ma_luu_tru
        self.on_save = on_save
        self.title("Gọi dịch vụ buồng phòng")
        self.resizable(False, False)

        chieu_rong = 460
        chieu_cao = 420

        frame = ctk.CTkFrame(self, corner_radius=10)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text=f"GỌI DỊCH VỤ - PHÒNG {so_phong}", font=("Segoe UI", 16, "bold"), text_color="#1E293B").pack(pady=(5, 12))

        # Chọn dịch vụ
        ctk.CTkLabel(frame, text="Chọn dịch vụ cần cung cấp (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.ds_dv = self.cua_so_cha.ql.ds_dich_vu.values()
        ds_dv_kd = [dv for dv in self.ds_dv if dv.trang_thai_kinh_doanh]
        ds_dv_str = [f"{dv.ten_dich_vu} ({dinh_dang_tien(dv.don_gia)} / {dv.don_vi_tinh}) - [{dv.ma_dich_vu}]" for dv in ds_dv_kd] or ["Không có dịch vụ"]
        self.var_dv = ctk.StringVar(value=ds_dv_str[0])
        self.combo_dv = ctk.CTkOptionMenu(frame, values=ds_dv_str, variable=self.var_dv, height=34)
        self.combo_dv.pack(fill="x", padx=15, pady=(2, 10))

        # Số lượng
        ctk.CTkLabel(frame, text="Số lượng (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.entry_sl = ctk.CTkEntry(frame, height=34)
        self.entry_sl.pack(fill="x", padx=15, pady=(2, 10))
        self.entry_sl.insert(0, "1")

        # Ghi chú
        ctk.CTkLabel(frame, text="Ghi chú thêm:", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.entry_gc = ctk.CTkEntry(frame, height=34)
        self.entry_gc.pack(fill="x", padx=15, pady=(2, 15))

        # Nút Xác nhận & Hủy
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.pack(pady=10)

        ctk.CTkButton(btn_frame, text="Ghi nhận dịch vụ", fg_color="#10B981", hover_color="#059669", width=140, height=36, command=self._luu).pack(side="left", padx=10)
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
        dv_str = self.var_dv.get()
        sl_str = self.entry_sl.get().strip()
        gc = self.entry_gc.get().strip()

        m = re.search(r"\[(DV\d+)\]", dv_str)
        if not m:
            HopThoaiThongBao(self, "Lỗi", "Vui lòng chọn dịch vụ hợp lệ.", "loi")
            return
        ma_dv = m.group(1)

        try:
            sl = int(sl_str)
            if sl <= 0:
                raise ValueError
        except ValueError:
            HopThoaiThongBao(self, "Lỗi", "Số lượng phải là số nguyên dương (> 0).", "loi")
            return

        tc, msg, _ = self.cua_so_cha.service_dv.goi_dich_vu(self.ma_luu_tru, ma_dv, sl, gc)
        if tc:
            HopThoaiThongBao(self.cua_so_cha, "Thành công", msg, "thanh_cong")
            if self.on_save:
                self.on_save()
            self._dong()
        else:
            HopThoaiThongBao(self, "Lỗi", msg, "loi")
