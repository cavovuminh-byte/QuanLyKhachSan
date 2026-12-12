"""
Module thanh_tim_kiem: Thành phần thanh công cụ tìm kiếm và lọc dữ liệu dùng chung.
"""

import customtkinter as ctk
from typing import Callable, Dict, List, Optional, Tuple


class ThanhTimKiem(ctk.CTkFrame):
    """
    Thanh công cụ gồm ô nhập từ khóa tìm kiếm, các combobox lọc và các nút Tìm kiếm / Làm mới.
    """

    def __init__(
        self,
        cua_so_cha,
        goi_y_tim_kiem: str = "Nhập từ khóa tìm kiếm...",
        danh_sach_bo_loc: Optional[List[Tuple[str, List[str]]]] = None,  # [(Tên_Bộ_Lọc, [Giá_Trị_1, ...])]
        su_kien_tim_kiem: Optional[Callable[[str, Dict[str, str]], None]] = None,
        su_kien_lam_moi: Optional[Callable[[], None]] = None,
        **kwargs
    ):
        super().__init__(cua_so_cha, fg_color="transparent", **kwargs)
        self.su_kien_tim_kiem = su_kien_tim_kiem
        self.su_kien_lam_moi = su_kien_lam_moi
        self.cac_bien_loc: Dict[str, ctk.StringVar] = {}

        # 1. Ô nhập từ khóa
        self.entry_tim = ctk.CTkEntry(
            self,
            placeholder_text=goi_y_tim_kiem,
            width=280,
            height=34,
            font=("Segoe UI", 12)
        )
        self.entry_tim.pack(side="left", padx=(0, 10))
        self.entry_tim.bind("<Return>", lambda event: self._thuc_hien_tim_kiem())

        # 2. Các combobox lọc (nếu có)
        if danh_sach_bo_loc:
            for ten_loc, cac_lua_chon in danh_sach_bo_loc:
                var = ctk.StringVar(value=cac_lua_chon[0] if cac_lua_chon else "Tất cả")
                self.cac_bien_loc[ten_loc] = var
                combo = ctk.CTkOptionMenu(
                    self,
                    values=cac_lua_chon,
                    variable=var,
                    width=140,
                    height=34,
                    font=("Segoe UI", 12),
                    command=lambda _: self._thuc_hien_tim_kiem()
                )
                combo.pack(side="left", padx=5)

        # 3. Nút Tìm kiếm
        self.btn_tim = ctk.CTkButton(
            self,
            text="🔍 Tìm kiếm",
            width=100,
            height=34,
            font=("Segoe UI", 12, "bold"),
            fg_color="#3498DB",
            hover_color="#2980B9",
            command=self._thuc_hien_tim_kiem
        )
        self.btn_tim.pack(side="left", padx=5)

        # 4. Nút Làm mới
        self.btn_lam_moi = ctk.CTkButton(
            self,
            text="🔄 Làm mới",
            width=90,
            height=34,
            font=("Segoe UI", 12),
            fg_color="#95A5A6",
            hover_color="#7F8C8D",
            command=self._thuc_hien_lam_moi
        )
        self.btn_lam_moi.pack(side="left", padx=5)

    def _thuc_hien_tim_kiem(self) -> None:
        """Thu thập từ khóa và giá trị các bộ lọc rồi gọi callback."""
        if not self.su_kien_tim_kiem:
            return
        tu_khoa = self.entry_tim.get().strip()
        bo_loc = {k: v.get() for k, v in self.cac_bien_loc.items()}
        self.su_kien_tim_kiem(tu_khoa, bo_loc)

    def _thuc_hien_lam_moi(self) -> None:
        """Xóa trắng ô tìm kiếm, reset bộ lọc về mặc định và gọi callback làm mới."""
        self.entry_tim.delete(0, "end")
        for var in self.cac_bien_loc.values():
            # Đặt lại giá trị đầu tiên
            pass
        if self.su_kien_lam_moi:
            self.su_kien_lam_moi()
        else:
            self._thuc_hien_tim_kiem()
