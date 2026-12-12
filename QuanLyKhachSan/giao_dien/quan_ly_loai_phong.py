"""
Module quan_ly_loai_phong: Màn hình quản lý danh mục Loại phòng (Standard, Superior, Deluxe, Suite, Family).
"""

import customtkinter as ctk
from typing import Optional
from luu_tru.quan_ly_du_lieu import QuanLyDuLieu
from xu_ly.xu_ly_phong import XuLyPhong
from mo_hinh.loai_phong import LoaiPhong
from tien_ich.dinh_dang import dinh_dang_tien, chuyen_chuoi_sang_tien
from .thanh_phan.bang_du_lieu import BangDuLieu
from .thanh_phan.thanh_tim_kiem import ThanhTimKiem
from .thanh_phan.hop_thoai import HopThoaiThongBao, HopThoaiXacNhan, can_giua_cua_so


class ManHinhQuanLyLoaiPhong(ctk.CTkFrame):
    """Giao diện quản lý loại phòng khách sạn."""

    def __init__(self, cua_so_cha, quan_ly_du_lieu: QuanLyDuLieu, xu_ly_phong: XuLyPhong):
        super().__init__(cua_so_cha, fg_color="transparent")
        self.ql = quan_ly_du_lieu
        self.service = xu_ly_phong

        self._xay_dung_giao_dien()
        self.tai_du_lieu_len_bang()

    def _xay_dung_giao_dien(self) -> None:
        """Khởi tạo bố cục các thành phần."""
        # 1. Thanh tiêu đề & nút thêm mới
        frame_top = ctk.CTkFrame(self, fg_color="transparent")
        frame_top.pack(fill="x", padx=20, pady=(15, 10))

        lbl_tieu_de = ctk.CTkLabel(
            frame_top,
            text="🏷️ QUẢN LÝ LOẠI PHÒNG",
            font=("Segoe UI", 20, "bold"),
            text_color="#1E293B"
        )
        lbl_tieu_de.pack(side="left")

        btn_them = ctk.CTkButton(
            frame_top,
            text="+ Thêm loại phòng mới",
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
            goi_y_tim_kiem="Tìm theo tên loại phòng hoặc mã...",
            su_kien_tim_kiem=self._tim_kiem,
            su_kien_lam_moi=self.tai_du_lieu_len_bang
        )
        self.thanh_tim_kiem.pack(fill="x", padx=20, pady=(0, 10))

        # 3. Bảng dữ liệu
        cot = [
            ("ma_loai", "Mã loại", 100),
            ("ten_loai", "Tên loại phòng", 180),
            ("don_gia_co_ban", "Đơn giá cơ bản", 160),
            ("so_nguoi_toi_da", "Số người tối đa", 130),
            ("mo_ta", "Mô tả đặc điểm", 350),
        ]
        self.bang = BangDuLieu(self, danh_sach_cot=cot, su_kien_nhap_dup=lambda d: self._mo_hop_thoai_sua())
        self.bang.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        # 4. Thanh nút thao tác bên dưới
        frame_bottom = ctk.CTkFrame(self, fg_color="transparent")
        frame_bottom.pack(fill="x", padx=20, pady=(0, 15))

        btn_sua = ctk.CTkButton(
            frame_bottom,
            text="✏️ Sửa thông tin",
            fg_color="#3B82F6",
            hover_color="#2563EB",
            width=120,
            height=34,
            command=self._mo_hop_thoai_sua
        )
        btn_sua.pack(side="left", padx=(0, 10))

        btn_xoa = ctk.CTkButton(
            frame_bottom,
            text="🗑️ Xóa loại phòng",
            fg_color="#EF4444",
            hover_color="#DC2626",
            width=120,
            height=34,
            command=self._xoa_loai_phong
        )
        btn_xoa.pack(side="left")

    def tai_du_lieu_len_bang(self) -> None:
        """Đọc danh sách từ bộ nhớ và đưa lên bảng."""
        danh_sach = self.service.lay_danh_sach_loai_phong()
        hang_du_lieu = []
        for lp in danh_sach:
            hang_du_lieu.append([
                lp.ma_loai,
                lp.ten_loai,
                dinh_dang_tien(lp.don_gia_co_ban),
                f"{lp.so_nguoi_toi_da} người",
                lp.mo_ta
            ])
        self.bang.nap_danh_sach(hang_du_lieu)

    def _tim_kiem(self, tu_khoa: str, bo_loc: dict) -> None:
        """Lọc danh sách theo từ khóa."""
        tk = tu_khoa.lower()
        danh_sach = self.service.lay_danh_sach_loai_phong()
        ket_qua = []
        for lp in danh_sach:
            if tk in lp.ma_loai.lower() or tk in lp.ten_loai.lower() or tk in lp.mo_ta.lower():
                ket_qua.append([
                    lp.ma_loai,
                    lp.ten_loai,
                    dinh_dang_tien(lp.don_gia_co_ban),
                    f"{lp.so_nguoi_toi_da} người",
                    lp.mo_ta
                ])
        self.bang.nap_danh_sach(ket_qua)

    def _mo_hop_thoai_them(self) -> None:
        """Mở popup thêm loại phòng mới."""
        HopThoaiBieuMauLoaiPhong(self, tieu_de="Thêm loại phòng mới", on_save=self.tai_du_lieu_len_bang)

    def _mo_hop_thoai_sua(self) -> None:
        """Mở popup sửa loại phòng đang chọn."""
        dong = self.bang.lay_dong_dang_chon()
        if not dong:
            HopThoaiThongBao(self, "Chú ý", "Vui lòng chọn một loại phòng trên bảng để sửa.", "canh_bao")
            return
        ma_loai = dong["ma_loai"]
        lp = self.ql.ds_loai_phong.get(ma_loai)
        if lp:
            HopThoaiBieuMauLoaiPhong(self, tieu_de=f"Sửa loại phòng {lp.ten_loai}", loai_phong=lp, on_save=self.tai_du_lieu_len_bang)

    def _xoa_loai_phong(self) -> None:
        """Xóa loại phòng sau khi xác nhận."""
        dong = self.bang.lay_dong_dang_chon()
        if not dong:
            HopThoaiThongBao(self, "Chú ý", "Vui lòng chọn loại phòng cần xóa.", "canh_bao")
            return

        ma_loai = dong["ma_loai"]
        ten_loai = dong["ten_loai"]

        xac_nhan = HopThoaiXacNhan(
            self,
            "Xác nhận xóa",
            f"Bạn có chắc chắn muốn xóa loại phòng '{ten_loai}' ({ma_loai}) không?"
        )
        if xac_nhan.ket_qua:
            thanh_cong, msg = self.service.xoa_loai_phong(ma_loai)
            if thanh_cong:
                HopThoaiThongBao(self, "Thành công", msg, "thanh_cong")
                self.tai_du_lieu_len_bang()
            else:
                HopThoaiThongBao(self, "Không thể xóa", msg, "loi")


class HopThoaiBieuMauLoaiPhong(ctk.CTkToplevel):
    """Cửa sổ Modal thêm hoặc sửa loại phòng."""

    def __init__(self, cua_so_cha, tieu_de: str, loai_phong: Optional[LoaiPhong] = None, on_save=None):
        super().__init__(cua_so_cha)
        self.cua_so_cha = cua_so_cha
        self.loai_phong = loai_phong
        self.on_save = on_save
        self.title(tieu_de)
        self.resizable(False, False)

        chieu_rong = 480
        chieu_cao = 490

        frame = ctk.CTkFrame(self, corner_radius=10)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        lbl_tieu_de = ctk.CTkLabel(frame, text=tieu_de, font=("Segoe UI", 16, "bold"))
        lbl_tieu_de.pack(pady=(5, 12))

        # Nút Xác nhận Lưu / Hủy (gắn dưới cùng để luôn hiển thị đầy đủ)
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.pack(side="bottom", pady=(10, 15))

        ctk.CTkButton(
            btn_frame,
            text="✓ Xác nhận lưu",
            font=("Segoe UI", 12, "bold"),
            fg_color="#10B981",
            hover_color="#059669",
            width=130,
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
        # Tên loại
        ctk.CTkLabel(frame, text="Tên loại phòng (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.entry_ten = ctk.CTkEntry(frame, height=34)
        self.entry_ten.pack(fill="x", padx=15, pady=(2, 8))

        # Đơn giá cơ bản
        ctk.CTkLabel(frame, text="Đơn giá cơ bản theo ngày (VNĐ) (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.entry_gia = ctk.CTkEntry(frame, height=34)
        self.entry_gia.pack(fill="x", padx=15, pady=(2, 8))

        # Số người tối đa
        ctk.CTkLabel(frame, text="Số người tối đa (*):", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.entry_so_nguoi = ctk.CTkEntry(frame, height=34)
        self.entry_so_nguoi.pack(fill="x", padx=15, pady=(2, 8))

        # Mô tả
        ctk.CTkLabel(frame, text="Mô tả đặc điểm:", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=15)
        self.entry_mo_ta = ctk.CTkEntry(frame, height=34)
        self.entry_mo_ta.pack(fill="x", padx=15, pady=(2, 10))

        # Điền dữ liệu nếu sửa
        if self.loai_phong:
            self.entry_ten.insert(0, self.loai_phong.ten_loai)
            self.entry_gia.insert(0, str(self.loai_phong.don_gia_co_ban))
            self.entry_so_nguoi.insert(0, str(self.loai_phong.so_nguoi_toi_da))
            self.entry_mo_ta.insert(0, self.loai_phong.mo_ta)
        else:
            self.entry_so_nguoi.insert(0, "2")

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
        so_nguoi_str = self.entry_so_nguoi.get().strip()
        mo_ta = self.entry_mo_ta.get().strip()

        if not ten:
            HopThoaiThongBao(self, "Lỗi", "Vui lòng nhập tên loại phòng.", "loi")
            return

        gia = chuyen_chuoi_sang_tien(gia_str)
        if gia <= 0:
            HopThoaiThongBao(self, "Lỗi", "Đơn giá cơ bản phải lớn hơn 0.", "loi")
            return

        try:
            so_nguoi = int(so_nguoi_str)
            if so_nguoi <= 0:
                raise ValueError
        except ValueError:
            HopThoaiThongBao(self, "Lỗi", "Số người tối đa phải là số nguyên dương (> 0).", "loi")
            return

        service = self.cua_so_cha.service
        thao_tac = "cập nhật" if self.loai_phong else "thêm mới"
        xac_nhan = HopThoaiXacNhan(
            self,
            "Xác nhận lưu loại phòng",
            f"Bạn có chắc chắn muốn {thao_tac} loại phòng '{ten}' không?"
        )
        if not xac_nhan.ket_qua:
            try:
                self.grab_set()
            except Exception:
                pass
            return

        if self.loai_phong:
            tc, msg = service.sua_loai_phong(self.loai_phong.ma_loai, ten, gia, so_nguoi, mo_ta)
        else:
            tc, msg, _ = service.them_loai_phong(ten, gia, so_nguoi, mo_ta)

        if tc:
            self._dong()
            if self.on_save:
                self.on_save()
            HopThoaiThongBao(self.cua_so_cha, "Thành công", msg, "thanh_cong")
        else:
            HopThoaiThongBao(self, "Lỗi", msg, "loi")
