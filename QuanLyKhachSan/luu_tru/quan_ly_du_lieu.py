"""
Module quan_ly_du_lieu: Quản lý toàn bộ dữ liệu trong bộ nhớ (Repository) và đồng bộ với các file .txt.
Cung cấp cơ chế nạp dữ liệu mẫu ban đầu nếu các file chưa tồn tại, tuyệt đối không ghi đè dữ liệu cũ khi khởi động lại.
"""

from pathlib import Path
from typing import Dict, List, Optional
from tien_ich.cau_hinh import (
    THU_MUC_DU_LIEU,
    TRANG_THAI_PHONG_TRONG,
    TRANG_THAI_PHONG_DANG_SU_DUNG,
    TRANG_THAI_PHONG_CAN_VE_SINH,
    TRANG_THAI_PHONG_BAO_TRI,
    TRANG_THAI_DP_DA_DAT,
    TRANG_THAI_DP_DA_NHAN,
    TRANG_THAI_DP_DA_TRA,
    TRANG_THAI_LT_DANG_O,
    TRANG_THAI_LT_DA_TRA,
    TRANG_THAI_HD_DA_TT,
    VAI_TRO_ADMIN,
    VAI_TRO_NHAN_VIEN,
    TRANG_THAI_NV_DANG_LAM,
)
from mo_hinh import (
    LoaiPhong,
    Phong,
    KhachHang,
    NhanVien,
    TaiKhoan,
    DatPhong,
    LuuTru,
    DichVu,
    SuDungDichVu,
    HoaDon,
    ThanhToan,
)
from .doc_ghi_file import SafeJSONFile


class QuanLyDuLieu:
    """
    Lớp trung tâm quản lý toàn bộ các thực thể dữ liệu trong bộ nhớ và đồng bộ với các tệp JSON .txt.
    """

    def __init__(self, thu_muc_du_lieu: Optional[Path] = None):
        """
        Khởi tạo đối tượng QuanLyDuLieu và liên kết các file tương ứng.

        Tham số:
            thu_muc_du_lieu: Đường dẫn thư mục dữ liệu (mặc định lấy từ cấu hình).
        """
        self.thu_muc = Path(thu_muc_du_lieu) if thu_muc_du_lieu else THU_MUC_DU_LIEU
        self.thu_muc.mkdir(parents=True, exist_ok=True)

        # Định nghĩa các file lưu trữ an toàn
        self.file_loai_phong = SafeJSONFile(self.thu_muc / "loai_phong.txt")
        self.file_phong = SafeJSONFile(self.thu_muc / "phong.txt")
        self.file_khach_hang = SafeJSONFile(self.thu_muc / "khach_hang.txt")
        self.file_nhan_vien = SafeJSONFile(self.thu_muc / "nhan_vien.txt")
        self.file_tai_khoan = SafeJSONFile(self.thu_muc / "tai_khoan.txt")
        self.file_dat_phong = SafeJSONFile(self.thu_muc / "dat_phong.txt")
        self.file_luu_tru = SafeJSONFile(self.thu_muc / "luu_tru.txt")
        self.file_dich_vu = SafeJSONFile(self.thu_muc / "dich_vu.txt")
        self.file_su_dung_dv = SafeJSONFile(self.thu_muc / "su_dung_dich_vu.txt")
        self.file_hoa_don = SafeJSONFile(self.thu_muc / "hoa_don.txt")
        self.file_thanh_toan = SafeJSONFile(self.thu_muc / "thanh_toan.txt")

        # Bộ đệm dữ liệu trong bộ nhớ (In-memory Cache)
        self.ds_loai_phong: Dict[str, LoaiPhong] = {}
        self.ds_phong: Dict[str, Phong] = {}
        self.ds_khach_hang: Dict[str, KhachHang] = {}
        self.ds_nhan_vien: Dict[str, NhanVien] = {}
        self.ds_tai_khoan: Dict[str, TaiKhoan] = {}
        self.ds_dat_phong: Dict[str, DatPhong] = {}
        self.ds_luu_tru: Dict[str, LuuTru] = {}
        self.ds_dich_vu: Dict[str, DichVu] = {}
        self.ds_su_dung_dv: Dict[str, SuDungDichVu] = {}
        self.ds_hoa_don: Dict[str, HoaDon] = {}
        self.ds_thanh_toan: Dict[str, ThanhToan] = {}

        # Nạp dữ liệu hoặc khởi tạo dữ liệu mẫu nếu hệ thống mới tinh
        self.khoi_dong_du_lieu()

    def khoi_dong_du_lieu(self) -> None:
        """
        Nạp dữ liệu từ các file. Nếu các file quan trọng chưa hề tồn tại, tạo dữ liệu mẫu lần đầu.
        Tuyệt đối không ghi đè nếu file đã tồn tại.
        """
        file_chinh = self.thu_muc / "phong.txt"
        if not file_chinh.exists():
            self._tao_du_lieu_mau_ban_dau()
        else:
            self.tai_toan_bo_du_lieu()

    def tai_toan_bo_du_lieu(self) -> None:
        """Đọc toàn bộ các file .txt vào bộ nhớ."""
        # 1. Loại phòng
        self.ds_loai_phong = {
            item["ma_loai"]: LoaiPhong.from_dict(item)
            for item in self.file_loai_phong.doc_du_lieu()
            if "ma_loai" in item
        }

        # 2. Phòng
        self.ds_phong = {
            item["ma_phong"]: Phong.from_dict(item)
            for item in self.file_phong.doc_du_lieu()
            if "ma_phong" in item
        }

        # 3. Khách hàng
        self.ds_khach_hang = {
            item["ma_khach_hang"]: KhachHang.from_dict(item)
            for item in self.file_khach_hang.doc_du_lieu()
            if "ma_khach_hang" in item
        }

        # 4. Nhân viên
        self.ds_nhan_vien = {
            item["ma_nhan_vien"]: NhanVien.from_dict(item)
            for item in self.file_nhan_vien.doc_du_lieu()
            if "ma_nhan_vien" in item
        }

        # 5. Tài khoản
        self.ds_tai_khoan = {
            item["ma_tai_khoan"]: TaiKhoan.from_dict(item)
            for item in self.file_tai_khoan.doc_du_lieu()
            if "ma_tai_khoan" in item
        }

        # 6. Đặt phòng
        self.ds_dat_phong = {
            item["ma_dat_phong"]: DatPhong.from_dict(item)
            for item in self.file_dat_phong.doc_du_lieu()
            if "ma_dat_phong" in item
        }

        # 7. Lưu trú
        self.ds_luu_tru = {
            item["ma_luu_tru"]: LuuTru.from_dict(item)
            for item in self.file_luu_tru.doc_du_lieu()
            if "ma_luu_tru" in item
        }

        # 8. Dịch vụ
        self.ds_dich_vu = {
            item["ma_dich_vu"]: DichVu.from_dict(item)
            for item in self.file_dich_vu.doc_du_lieu()
            if "ma_dich_vu" in item
        }

        # 9. Sử dụng dịch vụ
        self.ds_su_dung_dv = {
            item["ma_su_dung"]: SuDungDichVu.from_dict(item)
            for item in self.file_su_dung_dv.doc_du_lieu()
            if "ma_su_dung" in item
        }

        # 10. Hóa đơn
        self.ds_hoa_don = {
            item["ma_hoa_don"]: HoaDon.from_dict(item)
            for item in self.file_hoa_don.doc_du_lieu()
            if "ma_hoa_don" in item
        }

        # 11. Thanh toán
        self.ds_thanh_toan = {
            item["ma_thanh_toan"]: ThanhToan.from_dict(item)
            for item in self.file_thanh_toan.doc_du_lieu()
            if "ma_thanh_toan" in item
        }

    def _tao_du_lieu_mau_ban_dau(self) -> None:
        """Khởi tạo dữ liệu chuẩn mẫu (Seed Data) khi cài đặt ứng dụng lần đầu."""
        # 1. 5 Loại phòng mẫu
        loai_phong_mau = [
            LoaiPhong("LP01", "Standard", 350000, 2, "Phòng tiêu chuẩn 1 giường đôi, wifi, điều hòa"),
            LoaiPhong("LP02", "Superior", 500000, 2, "Phòng cao cấp hướng vườn, có ban công thoáng mát"),
            LoaiPhong("LP03", "Deluxe", 750000, 3, "Phòng sang trọng hướng thành phố, bồn tắm nằm riêng"),
            LoaiPhong("LP04", "Suite", 1200000, 4, "Phòng hoàng gia gồm phòng khách và phòng ngủ riêng"),
            LoaiPhong("LP05", "Family", 900000, 4, "Phòng rộng rãi 2 giường đôi phù hợp cho cả gia đình"),
        ]
        self.ds_loai_phong = {lp.ma_loai: lp for lp in loai_phong_mau}

        # 2. 15 Phòng mẫu trải dài 3 tầng
        phong_mau = [
            # Tầng 1
            Phong("P101", "101", "LP01", 1, 350000, 2, TRANG_THAI_PHONG_TRONG, "Tầng 1 gần sảnh"),
            Phong("P102", "102", "LP01", 1, 350000, 2, TRANG_THAI_PHONG_DANG_SU_DUNG, "Khách đang ở"),
            Phong("P103", "103", "LP02", 1, 500000, 2, TRANG_THAI_PHONG_TRONG, ""),
            Phong("P104", "104", "LP02", 1, 500000, 2, TRANG_THAI_PHONG_CAN_VE_SINH, "Khách vừa check-out"),
            Phong("P105", "105", "LP05", 1, 900000, 4, TRANG_THAI_PHONG_TRONG, "Phòng gia đình tầng trệt"),
            # Tầng 2
            Phong("P201", "201", "LP01", 2, 350000, 2, TRANG_THAI_PHONG_TRONG, ""),
            Phong("P202", "202", "LP02", 2, 500000, 2, TRANG_THAI_PHONG_TRONG, ""),
            Phong("P203", "203", "LP02", 2, 500000, 2, TRANG_THAI_PHONG_BAO_TRI, "Đang bảo dưỡng điều hòa"),
            Phong("P204", "204", "LP03", 2, 750000, 3, TRANG_THAI_PHONG_TRONG, ""),
            Phong("P205", "205", "LP03", 2, 750000, 3, TRANG_THAI_PHONG_DANG_SU_DUNG, "Khách VIP đang ở"),
            # Tầng 3
            Phong("P301", "301", "LP03", 3, 750000, 3, TRANG_THAI_PHONG_TRONG, ""),
            Phong("P302", "302", "LP03", 3, 750000, 3, TRANG_THAI_PHONG_TRONG, ""),
            Phong("P303", "303", "LP04", 3, 1200000, 4, TRANG_THAI_PHONG_TRONG, "View đẹp nhìn toàn cảnh"),
            Phong("P304", "304", "LP04", 3, 1200000, 4, TRANG_THAI_PHONG_TRONG, ""),
            Phong("P305", "305", "LP05", 3, 900000, 4, TRANG_THAI_PHONG_TRONG, ""),
        ]
        self.ds_phong = {p.ma_phong: p for p in phong_mau}

        # 3. 5 Khách hàng mẫu
        khach_hang_mau = [
            KhachHang("KH001", "Nguyễn Văn An", "0000000001", "demo@example.com", "000000000002", "TP. Hồ Chí Minh", "Khách thân thiết"),
            KhachHang("KH002", "Trần Thị Bình", "0000000003", "demo@example.com", "000000000004", "Hà Nội", "Khách VIP"),
            KhachHang("KH003", "Lê Hoàng Cường", "0000000005", "demo@example.com", "000000000006", "Đà Nẵng", ""),
            KhachHang("KH004", "Phạm Minh Dũng", "0000000007", "demo@example.com", "000000000008", "Cần Thơ", ""),
            KhachHang("KH005", "Hoàng Thu Hương", "0000000009", "demo@example.com", "000000000010", "Hải Phòng", ""),
        ]
        self.ds_khach_hang = {kh.ma_khach_hang: kh for kh in khach_hang_mau}

        # 4. 5 Nhân viên mẫu
        nhan_vien_mau = [
            NhanVien("NV001", "Nguyễn Quản Trị", "1990-01-01", "Nam", "0000000011", "Quản lý", "2022-01-01", TRANG_THAI_NV_DANG_LAM),
            NhanVien("NV002", "Trần Lễ Tân", "1996-05-15", "Nữ", "0000000012", "Lễ tân", "2023-03-01", TRANG_THAI_NV_DANG_LAM),
            NhanVien("NV003", "Lê Thu Ngân", "1998-08-20", "Nữ", "0000000013", "Lễ tân", "2023-06-15", TRANG_THAI_NV_DANG_LAM),
            NhanVien("NV004", "Phạm Buồng Phòng", "1992-11-10", "Nam", "0000000014", "Buồng phòng", "2022-05-10", TRANG_THAI_NV_DANG_LAM),
            NhanVien("NV005", "Hoàng Kế Toán", "1993-04-25", "Nữ", "0000000015", "Kế toán", "2022-08-01", TRANG_THAI_NV_DANG_LAM),
        ]
        self.ds_nhan_vien = {nv.ma_nhan_vien: nv for nv in nhan_vien_mau}

        # 5. Tài khoản đăng nhập mẫu (Admin và Lễ tân)
        tk_admin = TaiKhoan("TK001", "admin", vai_tro=VAI_TRO_ADMIN, ma_nhan_vien="NV001")
        tk_admin.dat_mat_khau("admin123")

        tk_letan = TaiKhoan("TK002", "letan", vai_tro=VAI_TRO_NHAN_VIEN, ma_nhan_vien="NV002")
        tk_letan.dat_mat_khau("123456")

        self.ds_tai_khoan = {
            tk_admin.ma_tai_khoan: tk_admin,
            tk_letan.ma_tai_khoan: tk_letan,
        }

        # 6. 8 Dịch vụ mẫu
        dich_vu_mau = [
            DichVu("DV001", "Giặt ủi quần áo", 50000, "kg", "Giặt sấy ủi phẳng thơm tho"),
            DichVu("DV002", "Ăn sáng buffet", 120000, "phần", "Buffet Á-Âu tại nhà hàng tầng 1"),
            DichVu("DV003", "Thuê xe máy", 150000, "ngày", "Xe tay ga AirBlade/Vision kèm 2 mũ bảo hiểm"),
            DichVu("DV004", "Nước khoáng Lavie 500ml", 15000, "chai", "Nước khoáng thiên nhiên tại minibar"),
            DichVu("DV005", "Nước ngọt lon", 20000, "lon", "Coca, Pepsi, 7Up, Redbull"),
            DichVu("DV006", "Đưa đón sân bay", 250000, "chuyến", "Xe riêng 4 chỗ có máy lạnh"),
            DichVu("DV007", "Cà phê phin sữa đá", 30000, "ly", "Cà phê Robusta thơm ngon đậm vị"),
            DichVu("DV008", "Mì ly ăn liền", 25000, "hộp", "Mì Omachi / Hảo Hảo kèm xúc xích"),
        ]
        self.ds_dich_vu = {dv.ma_dich_vu: dv for dv in dich_vu_mau}

        # 7. Phiếu đặt phòng mẫu
        dp1 = DatPhong("DP001", "KH001", "P102", "2026-10-22", "2026-10-25", 2, 1050000, 300000, TRANG_THAI_DP_DA_NHAN, "Yêu cầu phòng yên tĩnh")
        dp2 = DatPhong("DP002", "KH002", "P205", "2026-10-23", "2026-10-26", 2, 2250000, 500000, TRANG_THAI_DP_DA_NHAN, "Khách VIP")
        dp3 = DatPhong("DP003", "KH003", "P303", "2026-10-27", "2026-10-30", 3, 3600000, 1000000, TRANG_THAI_DP_DA_DAT, "Check-in muộn lúc 18h")
        self.ds_dat_phong = {dp1.ma_dat_phong: dp1, dp2.ma_dat_phong: dp2, dp3.ma_dat_phong: dp3}

        # 8. Lượt lưu trú mẫu
        lt1 = LuuTru("LT001", "P102", "KH001", "DP001", "2026-10-22 14:00:00", "", TRANG_THAI_LT_DANG_O, "Khách đã cọc 300.000")
        lt2 = LuuTru("LT002", "P205", "KH002", "DP002", "2026-10-23 12:30:00", "", TRANG_THAI_LT_DANG_O, "Khách VIP cọc 500.000")
        self.ds_luu_tru = {lt1.ma_luu_tru: lt1, lt2.ma_luu_tru: lt2}

        # 9. Sử dụng dịch vụ mẫu
        sd1 = SuDungDichVu("SD001", "LT001", "DV004", 2, 15000, "2026-10-22 19:30:00", "2 chai Lavie")
        sd2 = SuDungDichVu("SD002", "LT002", "DV002", 2, 120000, "2026-10-23 07:30:00", "2 suất buffet sáng")
        self.ds_su_dung_dv = {sd1.ma_su_dung: sd1, sd2.ma_su_dung: sd2}

        # 10. Hóa đơn và thanh toán đã hoàn tất lịch sử mẫu (để phục vụ báo cáo)
        hd_cu = HoaDon("HD001", "LT000", "KH004", "2026-10-20 11:30:00", 700000, 150000, 0, 50000, 800000, 800000, 0, TRANG_THAI_HD_DA_TT, "Đã thanh toán đủ")
        tt_cu = ThanhToan("TT001", "HD001", 800000, "Chuyển khoản", "2026-10-20 11:35:00", "Lễ tân", "Chuyển khoản VNPAY")
        self.ds_hoa_don = {hd_cu.ma_hoa_don: hd_cu}
        self.ds_thanh_toan = {tt_cu.ma_thanh_toan: tt_cu}

        # Lưu xuống tất cả các file lần đầu
        self.luu_toan_bo_du_lieu()

    # Các hàm ghi dữ liệu cho từng thực thể
    def luu_loai_phong(self) -> None:
        """Ghi danh sách loại phòng xuống file loai_phong.txt."""
        du_lieu = [lp.to_dict() for lp in self.ds_loai_phong.values()]
        self.file_loai_phong.ghi_du_lieu(du_lieu)

    def luu_phong(self) -> None:
        """Ghi danh sách phòng xuống file phong.txt."""
        du_lieu = [p.to_dict() for p in self.ds_phong.values()]
        self.file_phong.ghi_du_lieu(du_lieu)

    def luu_khach_hang(self) -> None:
        """Ghi danh sách khách hàng xuống file khach_hang.txt."""
        du_lieu = [kh.to_dict() for kh in self.ds_khach_hang.values()]
        self.file_khach_hang.ghi_du_lieu(du_lieu)

    def luu_nhan_vien(self) -> None:
        """Ghi danh sách nhân viên xuống file nhan_vien.txt."""
        du_lieu = [nv.to_dict() for nv in self.ds_nhan_vien.values()]
        self.file_nhan_vien.ghi_du_lieu(du_lieu)

    def luu_tai_khoan(self) -> None:
        """Ghi danh sách tài khoản xuống file tai_khoan.txt."""
        du_lieu = [tk.to_dict() for tk in self.ds_tai_khoan.values()]
        self.file_tai_khoan.ghi_du_lieu(du_lieu)

    def luu_dat_phong(self) -> None:
        """Ghi danh sách đặt phòng xuống file dat_phong.txt."""
        du_lieu = [dp.to_dict() for dp in self.ds_dat_phong.values()]
        self.file_dat_phong.ghi_du_lieu(du_lieu)

    def luu_luu_tru(self) -> None:
        """Ghi danh sách lưu trú xuống file luu_tru.txt."""
        du_lieu = [lt.to_dict() for lt in self.ds_luu_tru.values()]
        self.file_luu_tru.ghi_du_lieu(du_lieu)

    def luu_dich_vu(self) -> None:
        """Ghi danh mục dịch vụ xuống file dich_vu.txt."""
        du_lieu = [dv.to_dict() for dv in self.ds_dich_vu.values()]
        self.file_dich_vu.ghi_du_lieu(du_lieu)

    def luu_su_dung_dv(self) -> None:
        """Ghi danh sách sử dụng dịch vụ xuống file su_dung_dich_vu.txt."""
        du_lieu = [sd.to_dict() for sd in self.ds_su_dung_dv.values()]
        self.file_su_dung_dv.ghi_du_lieu(du_lieu)

    def luu_hoa_don(self) -> None:
        """Ghi danh sách hóa đơn xuống file hoa_don.txt."""
        du_lieu = [hd.to_dict() for hd in self.ds_hoa_don.values()]
        self.file_hoa_don.ghi_du_lieu(du_lieu)

    def luu_thanh_toan(self) -> None:
        """Ghi lịch sử thanh toán xuống file thanh_toan.txt."""
        du_lieu = [tt.to_dict() for tt in self.ds_thanh_toan.values()]
        self.file_thanh_toan.ghi_du_lieu(du_lieu)

    def luu_toan_bo_du_lieu(self) -> None:
        """Lưu toàn bộ 11 thực thể xuống các tệp .txt tương ứng."""
        self.luu_loai_phong()
        self.luu_phong()
        self.luu_khach_hang()
        self.luu_nhan_vien()
        self.luu_tai_khoan()
        self.luu_dat_phong()
        self.luu_luu_tru()
        self.luu_dich_vu()
        self.luu_su_dung_dv()
        self.luu_hoa_don()
        self.luu_thanh_toan()
