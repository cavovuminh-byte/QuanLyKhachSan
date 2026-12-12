"""
Module bang_du_lieu: Thành phần bảng dữ liệu dùng chung (Custom Data Grid)
sử dụng ttk.Treeview được tạo kiểu chuyên nghiệp, hỗ trợ cuộn 2 chiều và sắp xếp theo cột.
"""

import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
from typing import Any, Callable, Dict, List, Optional, Tuple


class BangDuLieu(ctk.CTkFrame):
    """
    Thành phần hiển thị bảng danh sách dữ liệu đa cột dựa trên ttk.Treeview,
    tích hợp thanh cuộn ngang, dọc và tự động định dạng.
    """

    def __init__(
        self,
        cua_so_cha: tk.Misc,
        danh_sach_cot: List[Tuple[str, str, int]],  # (ID_Cot, TieuDe, DoRong)
        su_kien_nhap_dup: Optional[Callable[[Dict[str, Any]], None]] = None,
        **kwargs
    ):
        super().__init__(cua_so_cha, **kwargs)
        self.danh_sach_cot = danh_sach_cot
        self.su_kien_nhap_dup = su_kien_nhap_dup
        self._sap_xep_tang_dan = True

        # Thiết lập style cho Treeview
        self._thiet_lap_style()

        # Tạo container chứa Treeview và 2 thanh Scrollbar
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        ids_cot = [cot[0] for cot in danh_sach_cot]
        self.tree = ttk.Treeview(
            self,
            columns=ids_cot,
            show="headings",
            selectmode="browse",
            style="BangDuLieu.Treeview"
        )

        # Cấu hình thanh cuộn
        self.scrollbar_y = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.scrollbar_x = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=self.scrollbar_y.set, xscrollcommand=self.scrollbar_x.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        self.scrollbar_y.grid(row=0, column=1, sticky="ns")
        self.scrollbar_x.grid(row=1, column=0, sticky="ew")

        # Cấu hình tiêu đề và độ rộng từng cột
        for col_id, col_text, col_width in danh_sach_cot:
            self.tree.heading(
                col_id,
                text=col_text,
                command=lambda c=col_id: self._sap_xep_cot(c)
            )
            # Canh lề
            canh_le = "center" if "ma" in col_id or "so" in col_id or "trang_thai" in col_id else "w"
            if "gia" in col_id or "tien" in col_id:
                canh_le = "e"
            self.tree.column(col_id, width=col_width, minwidth=60, anchor=canh_le)

        # Gán sự kiện nhấp đúp chuột (Double Click)
        if self.su_kien_nhap_dup:
            self.tree.bind("<Double-1>", self._on_double_click)

    def _thiet_lap_style(self) -> None:
        """Cấu hình phong cách hiển thị hiện đại cho Treeview."""
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "BangDuLieu.Treeview",
            background="#FFFFFF",
            foreground="#2C3E50",
            rowheight=28,
            fieldbackground="#FFFFFF",
            font=("Segoe UI", 10)
        )
        style.configure(
            "BangDuLieu.Treeview.Heading",
            background="#34495E",
            foreground="#FFFFFF",
            relief="flat",
            font=("Segoe UI", 10, "bold")
        )
        style.map(
            "BangDuLieu.Treeview.Heading",
            background=[("active", "#2C3E50")]
        )
        style.map(
            "BangDuLieu.Treeview",
            background=[("selected", "#3498DB")],
            foreground=[("selected", "#FFFFFF")]
        )

    def xoa_toan_bo(self) -> None:
        """Xóa tất cả các dòng hiện có trên bảng."""
        for item in self.tree.get_children():
            self.tree.delete(item)

    def them_dong(self, gia_tri: List[Any], tags: Tuple[str, ...] = ()) -> str:
        """
        Thêm một dòng dữ liệu vào bảng.

        Tham số:
            gia_tri: Danh sách giá trị theo đúng thứ tự các cột.
            tags: Thẻ để tạo màu sắc nếu cần.

        Trả về:
            Item ID trên Treeview.
        """
        return self.tree.insert("", "end", values=gia_tri, tags=tags)

    def nap_danh_sach(self, danh_sach_hang: List[List[Any]]) -> None:
        """Xóa dữ liệu cũ và nạp danh sách các dòng mới."""
        self.xoa_toan_bo()
        for idx, hang in enumerate(danh_sach_hang):
            tag = "chan" if idx % 2 == 0 else "le"
            self.tree.insert("", "end", values=hang, tags=(tag,))

        # Đặt màu xen kẽ cho dễ nhìn
        self.tree.tag_configure("chan", background="#FFFFFF")
        self.tree.tag_configure("le", background="#F8F9F9")

    def lay_dong_dang_chon(self) -> Optional[Dict[str, Any]]:
        """
        Lấy thông tin của dòng đang được người dùng bấm chọn trên bảng.

        Trả về:
            Dictionary mapping {Tên_Cot: Giá_Trị} hoặc None nếu chưa chọn dòng nào.
        """
        chon = self.tree.selection()
        if not chon:
            return None
        gia_tri_hang = self.tree.item(chon[0], "values")
        ket_qua = {}
        for idx, cot in enumerate(self.danh_sach_cot):
            col_id = cot[0]
            ket_qua[col_id] = gia_tri_hang[idx] if idx < len(gia_tri_hang) else ""
        return ket_qua

    def _on_double_click(self, event) -> None:
        """Kích hoạt hàm callback khi người dùng nhấp đúp vào một dòng."""
        du_lieu = self.lay_dong_dang_chon()
        if du_lieu and self.su_kien_nhap_dup:
            self.su_kien_nhap_dup(du_lieu)

    def _sap_xep_cot(self, cot_id: str) -> None:
        """Sắp xếp các dòng trong bảng theo giá trị của cột được bấm."""
        danh_sach = [(self.tree.set(item, cot_id), item) for item in self.tree.get_children("")]

        # Thử ép kiểu số nếu có thể
        def _chuyen_doi(val):
            s = str(val[0]).replace(".", "").replace(" VNĐ", "").replace(",", "").strip()
            try:
                return float(s)
            except ValueError:
                return val[0].lower()

        danh_sach.sort(key=_chuyen_doi, reverse=not self._sap_xep_tang_dan)
        for index, (_, item) in enumerate(danh_sach):
            self.tree.move(item, "", index)

        self._sap_xep_tang_dan = not self._sap_xep_tang_dan
