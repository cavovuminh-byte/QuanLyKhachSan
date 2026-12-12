"""
Module hop_thoai: Cung cấp các hộp thoại Modal (Thông báo, Xác nhận) chuẩn,
tuân thủ quy tắc căn giữa cửa sổ cha và quản lý grab an toàn.
"""

import tkinter as tk
import customtkinter as ctk
from typing import Optional, Callable


def can_giua_cua_so(cua_so_con: tk.Toplevel, cua_so_cha: tk.Misc, chieu_rong: int, chieu_cao: int) -> None:
    """
    Căn giữa cửa sổ con so với cửa sổ cha hoặc màn hình chính.

    Tham số:
        cua_so_con: Cửa sổ con (Toplevel).
        cua_so_cha: Cửa sổ cha (Tk hoặc Toplevel).
        chieu_rong: Chiều rộng mong muốn của cửa sổ con.
        chieu_cao: Chiều cao mong muốn của cửa sổ con.
    """
    cua_so_con.update_idletasks()
    try:
        cha_x = cua_so_cha.winfo_rootx()
        cha_y = cua_so_cha.winfo_rooty()
        cha_w = cua_so_cha.winfo_width()
        cha_h = cua_so_cha.winfo_height()

        # Nếu cửa sổ cha chưa kịp render kích thước thực
        if cha_w < 50 or cha_h < 50:
            cha_x = (cua_so_con.winfo_screenwidth() - chieu_rong) // 2
            cha_y = (cua_so_con.winfo_screenheight() - chieu_cao) // 2
            cua_so_con.geometry(f"{chieu_rong}x{chieu_cao}+{cha_x}+{cha_y}")
            return

        toa_do_x = cha_x + (cha_w - chieu_rong) // 2
        toa_do_y = cha_y + (cha_h - chieu_cao) // 2
        cua_so_con.geometry(f"{chieu_rong}x{chieu_cao}+{max(0, toa_do_x)}+{max(0, toa_do_y)}")
    except Exception:
        # Dự phòng căn giữa màn hình nếu không lấy được tọa độ cha
        man_hinh_w = cua_so_con.winfo_screenwidth()
        man_hinh_h = cua_so_con.winfo_screenheight()
        x = (man_hinh_w - chieu_rong) // 2
        y = (man_hinh_h - chieu_cao) // 2
        cua_so_con.geometry(f"{chieu_rong}x{chieu_cao}+{x}+{y}")


class HopThoaiThongBao(ctk.CTkToplevel):
    """
    Hộp thoại hiển thị thông báo (Thành công, Lỗi, Chú ý) dạng modal chuẩn.
    """

    def __init__(
        self,
        cua_so_cha: tk.Misc,
        tieu_de: str,
        noi_dung: str,
        loai: str = "thong_tin"  # "thanh_cong", "loi", "canh_bao", "thong_tin"
    ):
        super().__init__(cua_so_cha)
        self.title(tieu_de)
        self.resizable(False, False)

        # Cấu hình màu sắc theo loại thông báo
        mau_bieu_tuong = {
            "thanh_cong": ("#2ECC71", "✓"),
            "loi": ("#E74C3C", "✕"),
            "canh_bao": ("#F39C12", "⚠"),
            "thong_tin": ("#3498DB", "ℹ"),
        }.get(loai, ("#3498DB", "ℹ"))

        chieu_rong = 420
        chieu_cao = 200

        # Khung chứa chính
        frame_chinh = ctk.CTkFrame(self, corner_radius=10)
        frame_chinh.pack(fill="both", expand=True, padx=15, pady=15)

        # Icon thông báo
        lbl_icon = ctk.CTkLabel(
            frame_chinh,
            text=mau_bieu_tuong[1],
            text_color=mau_bieu_tuong[0],
            font=("Segoe UI", 32, "bold")
        )
        lbl_icon.pack(pady=(10, 0))

        # Tiêu đề
        lbl_tieu_de = ctk.CTkLabel(
            frame_chinh,
            text=tieu_de,
            font=("Segoe UI", 16, "bold")
        )
        lbl_tieu_de.pack(pady=(2, 5))

        # Nội dung thông báo
        lbl_noi_dung = ctk.CTkLabel(
            frame_chinh,
            text=noi_dung,
            wraplength=360,
            font=("Segoe UI", 13),
            justify="center"
        )
        lbl_noi_dung.pack(pady=5, padx=10)

        # Nút Đóng
        btn_dong = ctk.CTkButton(
            frame_chinh,
            text="Đồng ý",
            width=100,
            height=32,
            fg_color="#3498DB",
            hover_color="#2980B9",
            command=self._dong_hop_thoai
        )
        btn_dong.pack(pady=(10, 5))

        # Thiết lập modal
        self.transient(cua_so_cha)
        self.protocol("WM_DELETE_WINDOW", self._dong_hop_thoai)
        can_giua_cua_so(self, cua_so_cha, chieu_rong, chieu_cao)
        self.grab_set()
        self.wait_window(self)

    def _dong_hop_thoai(self) -> None:
        """Đóng hộp thoại và giải phóng grab đúng cách."""
        try:
            self.grab_release()
        except Exception:
            pass
        self.destroy()


class HopThoaiXacNhan(ctk.CTkToplevel):
    """
    Hộp thoại modal hỏi người dùng xác nhận thao tác (Đồng ý / Hủy bỏ).
    """

    def __init__(
        self,
        cua_so_cha: tk.Misc,
        tieu_de: str,
        noi_dung: str
    ):
        super().__init__(cua_so_cha)
        self.title(tieu_de)
        self.resizable(False, False)
        self.ket_qua = False

        chieu_rong = 440
        chieu_cao = 200

        frame_chinh = ctk.CTkFrame(self, corner_radius=10)
        frame_chinh.pack(fill="both", expand=True, padx=15, pady=15)

        lbl_icon = ctk.CTkLabel(
            frame_chinh,
            text="?",
            text_color="#F39C12",
            font=("Segoe UI", 36, "bold")
        )
        lbl_icon.pack(pady=(5, 0))

        lbl_tieu_de = ctk.CTkLabel(
            frame_chinh,
            text=tieu_de,
            font=("Segoe UI", 16, "bold")
        )
        lbl_tieu_de.pack(pady=(2, 5))

        lbl_noi_dung = ctk.CTkLabel(
            frame_chinh,
            text=noi_dung,
            wraplength=380,
            font=("Segoe UI", 13),
            justify="center"
        )
        lbl_noi_dung.pack(pady=5, padx=10)

        # Nút bấm Xác nhận / Hủy
        frame_nut = ctk.CTkFrame(frame_chinh, fg_color="transparent")
        frame_nut.pack(pady=(10, 5))

        btn_xac_nhan = ctk.CTkButton(
            frame_nut,
            text="Xác nhận",
            width=110,
            height=32,
            fg_color="#27AE60",
            hover_color="#219150",
            command=self._dong_y
        )
        btn_xac_nhan.pack(side="left", padx=10)

        btn_huy = ctk.CTkButton(
            frame_nut,
            text="Hủy bỏ",
            width=110,
            height=32,
            fg_color="#95A5A6",
            hover_color="#7F8C8D",
            command=self._huy_bo
        )
        btn_huy.pack(side="left", padx=10)

        self.transient(cua_so_cha)
        self.protocol("WM_DELETE_WINDOW", self._huy_bo)
        can_giua_cua_so(self, cua_so_cha, chieu_rong, chieu_cao)
        self.grab_set()
        self.wait_window(self)

    def _dong_y(self) -> None:
        self.ket_qua = True
        try:
            self.grab_release()
        except Exception:
            pass
        self.destroy()

    def _huy_bo(self) -> None:
        self.ket_qua = False
        try:
            self.grab_release()
        except Exception:
            pass
        self.destroy()


class CuaSoXemVaInHoaDon(ctk.CTkToplevel):
    """
    Cửa sổ Modal xem trước hóa đơn và cung cấp các nút chức năng:
    - In trực tiếp tới máy in mặc định
    - Mở tệp hóa đơn văn bản .txt bằng trình xem Windows (Notepad)
    - Sao chép toàn bộ nội dung hóa đơn vào Clipboard
    """

    def __init__(
        self,
        cua_so_cha: tk.Misc,
        noi_dung_hoa_don: str,
        duong_dan_file=None,
        tieu_de: str = "HÓA ĐƠN THANH TOÁN (PHIẾU THU)"
    ):
        super().__init__(cua_so_cha)
        self.cua_so_cha = cua_so_cha
        self.noi_dung = noi_dung_hoa_don
        self.duong_dan_file = duong_dan_file
        self.title(tieu_de)
        self.resizable(True, True)

        chieu_rong = 680
        chieu_cao = 650

        frame_chinh = ctk.CTkFrame(self, corner_radius=10)
        frame_chinh.pack(fill="both", expand=True, padx=15, pady=15)

        # Header
        f_header = ctk.CTkFrame(frame_chinh, fg_color="transparent")
        f_header.pack(fill="x", padx=10, pady=(5, 10))

        lbl_tieu_de = ctk.CTkLabel(
            f_header,
            text=f"🧾 {tieu_de.upper()}",
            font=("Segoe UI", 16, "bold"),
            text_color="#1E293B"
        )
        lbl_tieu_de.pack(side="left")

        if self.duong_dan_file:
            lbl_file = ctk.CTkLabel(
                f_header,
                text=f"Tệp: {self.duong_dan_file.name}",
                font=("Segoe UI", 11, "italic"),
                text_color="#64748B"
            )
            lbl_file.pack(side="right")

        # Khung văn bản hiển thị nội dung Hóa đơn (Monospace font chuẩn hóa đơn)
        self.txt_bill = ctk.CTkTextbox(
            frame_chinh,
            font=("Consolas", 11),
            fg_color="#FFFFFF",
            text_color="#1E293B",
            border_width=1,
            border_color="#CBD5E1",
            corner_radius=6,
            wrap="none"
        )
        self.txt_bill.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.txt_bill.insert("1.0", noi_dung_hoa_don)
        self.txt_bill.configure(state="disabled")  # Chỉ đọc

        # Thanh nút thao tác in ấn
        f_nut = ctk.CTkFrame(frame_chinh, fg_color="transparent")
        f_nut.pack(fill="x", padx=10, pady=(5, 5))

        # Nút In ra máy in
        btn_in = ctk.CTkButton(
            f_nut,
            text="🖨️ In hóa đơn (Print)",
            fg_color="#10B981",
            hover_color="#059669",
            font=("Segoe UI", 12, "bold"),
            height=36,
            command=self._in_hoa_don
        )
        btn_in.pack(side="left", padx=(0, 8))

        # Nút Mở file text
        btn_mo_tep = ctk.CTkButton(
            f_nut,
            text="📄 Mở tệp hóa đơn (.txt)",
            fg_color="#3B82F6",
            hover_color="#2563EB",
            font=("Segoe UI", 12),
            height=36,
            command=self._mo_tep
        )
        btn_mo_tep.pack(side="left", padx=(0, 8))

        # Nút Sao chép nội dung
        btn_copy = ctk.CTkButton(
            f_nut,
            text="📋 Sao chép",
            fg_color="#64748B",
            hover_color="#475569",
            font=("Segoe UI", 12),
            width=100,
            height=36,
            command=self._sao_chep
        )
        btn_copy.pack(side="left", padx=(0, 8))

        # Nút Đóng
        btn_dong = ctk.CTkButton(
            f_nut,
            text="Đóng",
            fg_color="#94A3B8",
            hover_color="#64748B",
            font=("Segoe UI", 12),
            width=80,
            height=36,
            command=self._dong
        )
        btn_dong.pack(side="right")

        self.transient(cua_so_cha)
        self.protocol("WM_DELETE_WINDOW", self._dong)
        can_giua_cua_so(self, cua_so_cha, chieu_rong, chieu_cao)
        self.grab_set()
        self.wait_window(self)

    def _in_hoa_don(self) -> None:
        """Gửi lệnh in tới máy in hoặc mở Notepad."""
        from bao_cao.xuat_bao_cao import XuatBaoCao
        if self.duong_dan_file:
            tc, msg = XuatBaoCao.in_hoa_don(self.duong_dan_file)
            HopThoaiThongBao(self, "In hóa đơn", msg, "thanh_cong" if tc else "canh_bao")
        else:
            HopThoaiThongBao(self, "Thông báo", "Chưa có tệp lưu trữ trên đĩa để gửi tới máy in.", "canh_bao")

    def _mo_tep(self) -> None:
        """Mở tệp hóa đơn trực tiếp bằng trình xem mặc định của Windows."""
        from bao_cao.xuat_bao_cao import XuatBaoCao
        if self.duong_dan_file:
            tc, msg = XuatBaoCao.mo_tep_hoa_don(self.duong_dan_file)
            if not tc:
                HopThoaiThongBao(self, "Lỗi mở tệp", msg, "loi")
        else:
            HopThoaiThongBao(self, "Thông báo", "Tệp hóa đơn chưa được tạo trên đĩa.", "canh_bao")

    def _sao_chep(self) -> None:
        """Sao chép toàn bộ nội dung hóa đơn vào Clipboard."""
        try:
            self.clipboard_clear()
            self.clipboard_append(self.noi_dung)
            HopThoaiThongBao(self, "Thành công", "Đã sao chép nội dung hóa đơn vào Clipboard!", "thanh_cong")
        except Exception:
            pass

    def _dong(self) -> None:
        try:
            self.grab_release()
        except Exception:
            pass
        self.destroy()
