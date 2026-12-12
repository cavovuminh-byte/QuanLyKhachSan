"""
Module thong_ke: Màn hình Báo cáo Thống kê & Dashboard phân tích doanh thu,
công suất phòng, tích hợp biểu đồ trực quan matplotlib.
"""

from datetime import datetime
import customtkinter as ctk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from luu_tru.quan_ly_du_lieu import QuanLyDuLieu
from xu_ly.xu_ly_thong_ke import XuLyThongKe
from bao_cao.xuat_bao_cao import XuatBaoCao
from tien_ich.dinh_dang import dinh_dang_tien
from .thanh_phan.hop_thoai import HopThoaiThongBao


class ManHinhThongKe(ctk.CTkScrollableFrame):
    """Giao diện Dashboard và Báo cáo thống kê toàn diện của khách sạn."""

    def __init__(self, cua_so_cha, quan_ly_du_lieu: QuanLyDuLieu, xu_ly_thong_ke: XuLyThongKe):
        super().__init__(cua_so_cha, fg_color="transparent")
        self.ql = quan_ly_du_lieu
        self.service = xu_ly_thong_ke
        self.nam_hien_tai = datetime.now().year

        self._xay_dung_giao_dien()
        self.cap_nhat_du_lieu_thong_ke()

    def _xay_dung_giao_dien(self) -> None:
        """Thiết kế bố cục trực quan cho màn hình thống kê."""
        # 1. Thanh tiêu đề & nút xuất báo cáo
        frame_top = ctk.CTkFrame(self, fg_color="transparent")
        frame_top.pack(fill="x", padx=10, pady=(10, 15))

        lbl_tieu_de = ctk.CTkLabel(
            frame_top,
            text="📈 BÁO CÁO THỐNG KÊ & PHÂN TÍCH DOANH THU",
            font=("Segoe UI", 20, "bold"),
            text_color="#1E293B"
        )
        lbl_tieu_de.pack(side="left")

        # Nút xuất báo cáo
        f_btn_xuat = ctk.CTkFrame(frame_top, fg_color="transparent")
        f_btn_xuat.pack(side="right")

        ctk.CTkButton(
            f_btn_xuat,
            text="📄 Xuất báo cáo TXT",
            fg_color="#6366F1",
            hover_color="#4F46E5",
            font=("Segoe UI", 12, "bold"),
            height=34,
            command=self._xuat_bao_cao_txt
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            f_btn_xuat,
            text="📊 Xuất hóa đơn CSV",
            fg_color="#10B981",
            hover_color="#059669",
            font=("Segoe UI", 12, "bold"),
            height=34,
            command=self._xuat_bao_cao_csv
        ).pack(side="left", padx=5)

        # 2. Hàng thẻ chỉ số tổng quan (KPI Cards)
        self.frame_kpi = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_kpi.pack(fill="x", padx=10, pady=(0, 15))

        # 3. Khung lọc thời gian
        frame_filter = ctk.CTkFrame(self, fg_color="#FFFFFF", corner_radius=10, border_width=1, border_color="#E2E8F0")
        frame_filter.pack(fill="x", padx=10, pady=(0, 15))

        ctk.CTkLabel(frame_filter, text="Khoảng thời gian thống kê:", font=("Segoe UI", 12, "bold")).pack(side="left", padx=15, pady=10)

        ctk.CTkLabel(frame_filter, text="Từ ngày:").pack(side="left", padx=5)
        self.entry_tu_ngay = ctk.CTkEntry(frame_filter, width=120, placeholder_text="YYYY-MM-DD")
        self.entry_tu_ngay.pack(side="left", padx=5)

        ctk.CTkLabel(frame_filter, text="Đến ngày:").pack(side="left", padx=5)
        self.entry_den_ngay = ctk.CTkEntry(frame_filter, width=120, placeholder_text="YYYY-MM-DD")
        self.entry_den_ngay.pack(side="left", padx=5)

        ctk.CTkButton(
            frame_filter,
            text="Lọc dữ liệu",
            width=90,
            fg_color="#3B82F6",
            hover_color="#2563EB",
            command=self.cap_nhat_du_lieu_thong_ke
        ).pack(side="left", padx=15)

        # 4. Khung chi tiết doanh thu
        self.frame_doanh_thu = ctk.CTkFrame(self, fg_color="#FFFFFF", corner_radius=10, border_width=1, border_color="#E2E8F0")
        self.frame_doanh_thu.pack(fill="x", padx=10, pady=(0, 15))

        # 5. Khung chứa 2 biểu đồ matplotlib
        self.frame_bieu_do = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_bieu_do.pack(fill="both", expand=True, padx=10, pady=(0, 15))

    def _ve_the_kpi(self, du_lieu_kpi: dict) -> None:
        """Vẽ lại các thẻ KPI tổng quan."""
        for w in self.frame_kpi.winfo_children():
            w.destroy()

        the_list = [
            ("TỔNG PHÒNG", f"{du_lieu_kpi['tong_phong']}", "#3B82F6", "🏨"),
            ("TỶ LỆ LẤP ĐẦY", f"{du_lieu_kpi['ty_le_lap_day']}%", "#10B981", "📈"),
            ("TỔNG KHÁCH HÀNG", f"{du_lieu_kpi['tong_khach_hang']}", "#8B5CF6", "👥"),
            ("THỰC THU TOÀN HỆ THỐNG", dinh_dang_tien(du_lieu_kpi["tong_thuc_thu"]), "#059669", "💰"),
            ("CÒN PHẢI THU", dinh_dang_tien(du_lieu_kpi["tong_con_no"]), "#EF4444", "⏳"),
        ]

        for tieu_de, gia_tri, mau, icon in the_list:
            card = ctk.CTkFrame(self.frame_kpi, fg_color="#FFFFFF", corner_radius=10, border_width=1, border_color="#E2E8F0")
            card.pack(side="left", fill="both", expand=True, padx=5)

            ctk.CTkLabel(card, text=f"{icon} {tieu_de}", font=("Segoe UI", 11, "bold"), text_color="#64748B").pack(pady=(10, 2), padx=10, anchor="w")
            ctk.CTkLabel(card, text=gia_tri, font=("Segoe UI", 16, "bold"), text_color=mau).pack(pady=(0, 10), padx=10, anchor="w")

    def _ve_chi_tiet_doanh_thu(self, dt: dict) -> None:
        """Hiển thị bảng chi tiết các nguồn thu."""
        for w in self.frame_doanh_thu.winfo_children():
            w.destroy()

        ctk.CTkLabel(self.frame_doanh_thu, text="CƠ CẤU DOANH THU & DÒNG TIỀN", font=("Segoe UI", 14, "bold"), text_color="#1E293B").pack(anchor="w", padx=15, pady=(10, 5))

        f_grid = ctk.CTkFrame(self.frame_doanh_thu, fg_color="transparent")
        f_grid.pack(fill="x", padx=15, pady=(0, 10))

        muc_list = [
            ("1. Doanh thu tiền phòng:", dinh_dang_tien(dt["tien_phong"])),
            ("2. Doanh thu tiền dịch vụ:", dinh_dang_tien(dt["tien_dich_vu"])),
            ("3. Thu phụ phí phát sinh:", dinh_dang_tien(dt["phu_phi"])),
            ("4. Khuyến mãi & Giảm giá:", f"-{dinh_dang_tien(dt['giam_gia'])}"),
            ("5. Tổng doanh thu ghi nhận:", dinh_dang_tien(dt["tong_ghi_nhan"])),
            ("6. THỰC THU (TIỀN MẶT / CHUYỂN KHOẢN):", dinh_dang_tien(dt["thuc_thu"])),
        ]

        for idx, (ten, tien) in enumerate(muc_list):
            r = idx // 2
            c = (idx % 2) * 2
            ctk.CTkLabel(f_grid, text=ten, font=("Segoe UI", 12, "bold" if "THỰC THU" in ten or "Tổng" in ten else "normal")).grid(row=r, column=c, sticky="w", padx=10, pady=4)
            mau = "#10B981" if "THỰC THU" in ten else ("#DC2626" if "Giảm giá" in ten else "#1E293B")
            ctk.CTkLabel(f_grid, text=tien, font=("Segoe UI", 12, "bold"), text_color=mau).grid(row=r, column=c+1, sticky="e", padx=10, pady=4)

    def _ve_bieu_do_matplotlib(self) -> None:
        """Vẽ biểu đồ matplotlib: Doanh thu 12 tháng & Cơ cấu dịch vụ."""
        for w in self.frame_bieu_do.winfo_children():
            w.destroy()

        # Tạo figure với 2 subplot
        fig = Figure(figsize=(10, 4.2), dpi=100)
        fig.patch.set_facecolor("#FFFFFF")

        # 1. Biểu đồ cột: Doanh thu phòng và dịch vụ 12 tháng
        ax1 = fig.add_subplot(121)
        thang, tien_phong, tien_dv = self.service.lay_doanh_thu_theo_12_thang(self.nam_hien_tai)

        x = range(len(thang))
        width = 0.4
        # Đơn vị: Triệu VNĐ cho đồ thị dễ nhìn
        phong_trieu = [v / 1_000_000 for v in tien_phong]
        dv_trieu = [v / 1_000_000 for v in tien_dv]

        ax1.bar([i - width/2 for i in x], phong_trieu, width=width, label="Tiền phòng", color="#3B82F6")
        ax1.bar([i + width/2 for i in x], dv_trieu, width=width, label="Dịch vụ", color="#10B981")
        ax1.set_title(f"Doanh thu theo tháng năm {self.nam_hien_tai} (Tr.VNĐ)", fontsize=11, fontweight="bold")
        ax1.set_xticks(list(x))
        ax1.set_xticklabels(thang, fontsize=8)
        ax1.legend(fontsize=8)
        ax1.grid(axis="y", linestyle="--", alpha=0.5)

        # 2. Biểu đồ tròn: Tỷ lệ cơ cấu phòng hoặc dịch vụ
        ax2 = fig.add_subplot(122)
        thong_ke_phong = self.service.thong_ke_tong_quan_dashboard()
        labels = ["Trống", "Đang ở", "Cần dọn", "Bảo trì"]
        sizes = [
            thong_ke_phong["phong_trong"],
            thong_ke_phong["phong_dang_o"],
            thong_ke_phong["phong_ve_sinh"],
            thong_ke_phong["phong_bao_tri"]
        ]
        colors = ["#10B981", "#EF4444", "#F59E0B", "#94A3B8"]

        # Nếu tất cả bằng 0
        if sum(sizes) == 0:
            sizes = [1, 0, 0, 0]

        ax2.pie(sizes, labels=labels, autopct="%1.1f%%", startangle=140, colors=colors, textprops={"fontsize": 9})
        ax2.set_title("Tỷ lệ trạng thái phòng hiện tại", fontsize=11, fontweight="bold")

        fig.tight_layout()

        # Nhúng vào Tkinter
        canvas = FigureCanvasTkAgg(fig, master=self.frame_bieu_do)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def cap_nhat_du_lieu_thong_ke(self) -> None:
        """Đọc dữ liệu, tính toán và vẽ lại toàn bộ giao diện thống kê."""
        tu_ngay = self.entry_tu_ngay.get().strip()
        den_ngay = self.entry_den_ngay.get().strip()

        kpi = self.service.thong_ke_tong_quan_dashboard()
        self._ve_the_kpi(kpi)

        dt = self.service.thong_ke_doanh_thu_theo_khoang_thoi_gian(tu_ngay, den_ngay)
        self._ve_chi_tiet_doanh_thu(dt)

        self._ve_bieu_do_matplotlib()

    def _xuat_bao_cao_txt(self) -> None:
        tu_ngay = self.entry_tu_ngay.get().strip()
        den_ngay = self.entry_den_ngay.get().strip()

        dt = self.service.thong_ke_doanh_thu_theo_khoang_thoi_gian(tu_ngay, den_ngay)
        ds_hd = self.ql.ds_hoa_don.values()

        file_path = XuatBaoCao.xuat_bao_cao_doanh_thu_txt(dt, list(ds_hd), tu_ngay, den_ngay)
        HopThoaiThongBao(self, "Thành công", f"Đã xuất báo cáo doanh thu ra file:\n{file_path.name}", "thanh_cong")

    def _xuat_bao_cao_csv(self) -> None:
        ds_hd = self.ql.ds_hoa_don.values()
        file_path = XuatBaoCao.xuat_bao_cao_doanh_thu_csv(list(ds_hd))
        HopThoaiThongBao(self, "Thành công", f"Đã xuất file bảng tính CSV thành công:\n{file_path.name}", "thanh_cong")
