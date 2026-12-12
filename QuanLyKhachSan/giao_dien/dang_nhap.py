"""
Module dang_nhap: Màn hình đăng nhập hiện đại, căn giữa màn hình, bảo mật mật khẩu
và chuyển tiếp vào giao diện chính khi xác thực thành công.
"""

import customtkinter as ctk
from typing import Callable, Optional
from luu_tru.quan_ly_du_lieu import QuanLyDuLieu
from xu_ly.xu_ly_dang_nhap import XuLyDangNhap
from mo_hinh.tai_khoan import TaiKhoan
from .thanh_phan.hop_thoai import can_giua_cua_so, HopThoaiThongBao


class CuaSoDangNhap(ctk.CTkFrame):
    """
    Giao diện màn hình đăng nhập người dùng.
    """

    def __init__(
        self,
        cua_so_cha: ctk.CTk,
        quan_ly_du_lieu: QuanLyDuLieu,
        xu_ly_dang_nhap: XuLyDangNhap,
        khi_dang_nhap_thanh_cong: Callable[[TaiKhoan], None]
    ):
        super().__init__(cua_so_cha, fg_color="#F4F6F9")
        self.cua_so_cha = cua_so_cha
        self.ql = quan_ly_du_lieu
        self.xu_ly_dn = xu_ly_dang_nhap
        self.khi_dang_nhap_thanh_cong = khi_dang_nhap_thanh_cong

        self._hien_mat_khau = False
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self) -> None:
        """Thiết kế giao diện đăng nhập dạng thẻ Card nổi bật giữa màn hình."""
        # Khung thẻ Card đăng nhập
        card = ctk.CTkFrame(
            self,
            width=420,
            height=500,
            corner_radius=16,
            fg_color="#FFFFFF",
            border_width=1,
            border_color="#E2E8F0"
        )
        card.place(relx=0.5, rely=0.5, anchor="center")

        # Icon / Logo
        lbl_logo = ctk.CTkLabel(
            card,
            text="🏨",
            font=("Segoe UI", 48)
        )
        lbl_logo.pack(pady=(35, 5))

        # Tiêu đề ứng dụng
        lbl_tieu_de = ctk.CTkLabel(
            card,
            text="QUẢN LÝ KHÁCH SẠN",
            font=("Segoe UI", 20, "bold"),
            text_color="#1E293B"
        )
        lbl_tieu_de.pack(pady=(0, 2))

        lbl_phu = ctk.CTkLabel(
            card,
            text="Đăng nhập hệ thống để tiếp tục",
            font=("Segoe UI", 12),
            text_color="#64748B"
        )
        lbl_phu.pack(pady=(0, 25))

        # Khung Form nhập liệu
        form_frame = ctk.CTkFrame(card, fg_color="transparent")
        form_frame.pack(fill="x", padx=40)

        # 1. Tên đăng nhập
        lbl_user = ctk.CTkLabel(form_frame, text="Tên đăng nhập:", font=("Segoe UI", 12, "bold"), text_color="#334155")
        lbl_user.pack(anchor="w", pady=(0, 3))

        self.entry_user = ctk.CTkEntry(
            form_frame,
            placeholder_text="Nhập tài khoản (admin / letan)",
            height=40,
            font=("Segoe UI", 12),
            border_color="#CBD5E1"
        )
        self.entry_user.pack(fill="x", pady=(0, 15))
        self.entry_user.insert(0, "admin")  # Giá trị mẫu tiện đăng nhập

        # 2. Mật khẩu
        lbl_pass = ctk.CTkLabel(form_frame, text="Mật khẩu:", font=("Segoe UI", 12, "bold"), text_color="#334155")
        lbl_pass.pack(anchor="w", pady=(0, 3))

        pass_container = ctk.CTkFrame(form_frame, fg_color="transparent")
        pass_container.pack(fill="x", pady=(0, 10))

        self.entry_pass = ctk.CTkEntry(
            pass_container,
            placeholder_text="Nhập mật khẩu",
            show="*",
            height=40,
            font=("Segoe UI", 12),
            border_color="#CBD5E1"
        )
        self.entry_pass.pack(side="left", fill="x", expand=True)
        self.entry_pass.insert(0, "admin123")  # Mật khẩu mẫu

        # Nút ẩn/hiện mật khẩu
        self.btn_toggle_pass = ctk.CTkButton(
            pass_container,
            text="👁",
            width=40,
            height=40,
            fg_color="#E2E8F0",
            hover_color="#CBD5E1",
            text_color="#475569",
            command=self._chuyen_doi_hien_mat_khau
        )
        self.btn_toggle_pass.pack(side="left", padx=(5, 0))

        # Nhãn thông báo lỗi
        self.lbl_loi = ctk.CTkLabel(
            card,
            text="",
            font=("Segoe UI", 11),
            text_color="#E74C3C"
        )
        self.lbl_loi.pack(pady=(0, 10))

        # Nút Đăng nhập
        btn_dang_nhap = ctk.CTkButton(
            card,
            text="ĐĂNG NHẬP",
            font=("Segoe UI", 14, "bold"),
            height=44,
            width=340,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            corner_radius=8,
            command=self._xu_ly_dang_nhap
        )
        btn_dang_nhap.pack(pady=(0, 15))

        # Ghi chú tài khoản mặc định
        lbl_huong_dan = ctk.CTkLabel(
            card,
            text="Gợi ý: admin / admin123  hoặc  letan / 123456",
            font=("Segoe UI", 11, "italic"),
            text_color="#94A3B8"
        )
        lbl_huong_dan.pack(pady=(0, 20))

        # Phím tắt Enter để đăng nhập
        self.entry_user.bind("<Return>", lambda event: self._xu_ly_dang_nhap())
        self.entry_pass.bind("<Return>", lambda event: self._xu_ly_dang_nhap())

    def _chuyen_doi_hien_mat_khau(self) -> None:
        """Đảo trạng thái ẩn/hiện mật khẩu."""
        self._hien_mat_khau = not self._hien_mat_khau
        if self._hien_mat_khau:
            self.entry_pass.configure(show="")
            self.btn_toggle_pass.configure(text="🔒")
        else:
            self.entry_pass.configure(show="*")
            self.btn_toggle_pass.configure(text="👁")

    def _xu_ly_dang_nhap(self) -> None:
        """Kiểm tra và xử lý đăng nhập."""
        ten_dn = self.entry_user.get().strip()
        mat_khau = self.entry_pass.get()

        thanh_cong, thong_bao, tai_khoan = self.xu_ly_dn.dang_nhap(ten_dn, mat_khau)
        if thanh_cong and tai_khoan:
            self.lbl_loi.configure(text="")
            self.khi_dang_nhap_thanh_cong(tai_khoan)
        else:
            self.lbl_loi.configure(text=thong_bao)
