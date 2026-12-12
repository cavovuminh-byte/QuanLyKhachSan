"""
Module xuat_bao_cao: Xuất hóa đơn thanh toán ra tệp văn bản .txt và
xuất báo cáo thống kê doanh thu ra định dạng .txt hoặc .csv.
"""

import csv
import os
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Tuple
from tien_ich.cau_hinh import THU_MUC_BAO_CAO, TEN_UNG_DUNG
from tien_ich.dinh_dang import dinh_dang_tien, dinh_dang_gio_hien_thi


class XuatBaoCao:
    """
    Lớp xử lý xuất phiếu in hóa đơn và báo cáo doanh thu ra các tệp văn bản.
    """

    @staticmethod
    def tao_noi_dung_hoa_don_txt(chi_tiet_hd: Dict[str, Any]) -> str:
        """
        Tạo chuỗi nội dung văn bản định dạng hóa đơn đẹp mắt, căn chỉnh đều cột.

        Tham số:
            chi_tiet_hd: Dictionary chứa thông tin hóa đơn từ XuLyHoaDon.lay_chi_tiet_hoa_don.

        Trả về:
            Chuỗi văn bản hóa đơn hoàn chỉnh.
        """
        hd = chi_tiet_hd["hoa_don"]
        kh = chi_tiet_hd.get("khach_hang")
        phong = chi_tiet_hd.get("phong")
        lt = chi_tiet_hd.get("luu_tru")

        dong_phan_cach = "=" * 65
        dong_gach_ngan = "-" * 65

        noi_dung = []
        noi_dung.append(dong_phan_cach)
        noi_dung.append(f"{TEN_UNG_DUNG:^65}")
        noi_dung.append(f"{'HÓA ĐƠN THANH TOÁN TIỀN PHÒNG & DỊCH VỤ':^65}")
        noi_dung.append(dong_phan_cach)
        noi_dung.append(f"Mã hóa đơn: {hd.ma_hoa_don:<25} Ngày lập: {dinh_dang_gio_hien_thi(hd.ngay_lap)}")
        noi_dung.append(f"Khách hàng: {kh.ho_ten if kh else 'Vãng lai':<25} SĐT: {kh.so_dien_thoai if kh else ''}")
        noi_dung.append(f"Số phòng  : {phong.so_phong if phong else 'N/A':<25} Mã lưu trú: {hd.ma_luu_tru}")
        if lt:
            noi_dung.append(f"Nhận phòng: {dinh_dang_gio_hien_thi(lt.thoi_gian_nhan_thuc_te)}")
            noi_dung.append(f"Trả phòng : {dinh_dang_gio_hien_thi(lt.thoi_gian_tra_thuc_te)}")
        noi_dung.append(dong_gach_ngan)

        # Tiền phòng
        noi_dung.append(f"{'1. Tiền phòng:':<45} {dinh_dang_tien(hd.tien_phong):>19}")

        # Dịch vụ
        noi_dung.append(f"{'2. Tiền dịch vụ phát sinh:':<45} {dinh_dang_tien(hd.tien_dich_vu):>19}")
        for idx, dv in enumerate(chi_tiet_hd.get("dich_vu", []), 1):
            dong_dv = f"   {idx}. {dv['ten_dich_vu']} (x{dv['so_luong']} {dv['don_vi_tinh']})"
            noi_dung.append(f"{dong_dv:<45} {dinh_dang_tien(dv['thanh_tien']):>19}")

        # Phụ phí & Giảm giá
        if hd.phu_phi > 0:
            noi_dung.append(f"{'3. Phụ phí khác:':<45} {dinh_dang_tien(hd.phu_phi):>19}")
        if hd.giam_gia > 0:
            noi_dung.append(f"{'4. Giảm giá/Chiết khấu:':<45} -{dinh_dang_tien(hd.giam_gia):>18}")

        noi_dung.append(dong_gach_ngan)
        noi_dung.append(f"{'TỔNG CỘNG TIỀN THANH TOÁN:':<45} {dinh_dang_tien(hd.tong_cong):>19}")
        noi_dung.append(f"{'Đã thanh toán (bao gồm tiền cọc):':<45} {dinh_dang_tien(hd.da_thanh_toan):>19}")
        noi_dung.append(f"{'SỐ TIỀN CÒN PHẢI TRẢ:':<45} {dinh_dang_tien(hd.con_lai):>19}")
        noi_dung.append(f"Trạng thái: {hd.ten_trang_thai}")
        noi_dung.append(dong_gach_ngan)

        # Lịch sử thu tiền
        noi_dung.append("LỊCH SỬ CÁC ĐỢT NỘP TIỀN:")
        for tt in chi_tiet_hd.get("thanh_toan", []):
            noi_dung.append(
                f" - {dinh_dang_gio_hien_thi(tt.thoi_gian)}: {dinh_dang_tien(tt.so_tien)} ({tt.hinh_thuc}) - Thu bởi: {tt.nguoi_thu}"
            )

        noi_dung.append(dong_phan_cach)
        noi_dung.append(f"{'Xin chân thành cảm ơn Quý khách & Hẹn gặp lại!':^65}")
        noi_dung.append(dong_phan_cach)

        return "\n".join(noi_dung)

    @staticmethod
    def xuat_hoa_don_txt(chi_tiet_hd: Dict[str, Any]) -> Path:
        """
        Xuất chi tiết hóa đơn thanh toán ra file text formatted đẹp mắt để in cho khách.

        Tham số:
            chi_tiet_hd: Dictionary chứa thông tin hóa đơn từ XuLyHoaDon.lay_chi_tiet_hoa_don.

        Trả về:
            Đường dẫn file .txt vừa xuất.
        """
        THU_MUC_BAO_CAO.mkdir(parents=True, exist_ok=True)
        hd = chi_tiet_hd["hoa_don"]
        ten_file = f"HoaDon_{hd.ma_hoa_don}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        duong_dan = THU_MUC_BAO_CAO / ten_file

        noi_dung = XuatBaoCao.tao_noi_dung_hoa_don_txt(chi_tiet_hd)
        with open(duong_dan, "w", encoding="utf-8") as f:
            f.write(noi_dung)

        return duong_dan

    @staticmethod
    def mo_tep_hoa_don(duong_dan_file: Path) -> Tuple[bool, str]:
        """
        Mở tệp hóa đơn bằng ứng dụng xem văn bản mặc định của Windows (ví dụ Notepad).
        """
        duong_dan = Path(duong_dan_file)
        if not duong_dan.exists():
            return False, f"Tệp không tồn tại: {duong_dan.name}"
        try:
            if hasattr(os, "startfile"):
                os.startfile(str(duong_dan))
            else:
                subprocess.Popen(["notepad.exe", str(duong_dan)])
            return True, "Đã mở tệp hóa đơn thành công!"
        except Exception as e:
            return False, f"Không thể mở tệp: {str(e)}"

    @staticmethod
    def in_hoa_don(duong_dan_file: Path) -> Tuple[bool, str]:
        """
        Gửi tệp hóa đơn trực tiếp tới máy in mặc định của hệ thống Windows.
        Nếu máy tính chưa cấu hình máy in, tự động mở tệp để người dùng xem và bấm Ctrl+P để in.
        """
        duong_dan = Path(duong_dan_file)
        if not duong_dan.exists():
            return False, f"Tệp hóa đơn không tồn tại: {duong_dan.name}"
        try:
            if hasattr(os, "startfile"):
                try:
                    os.startfile(str(duong_dan), "print")
                    return True, "Lệnh in đã được gửi tới máy in mặc định!"
                except Exception:
                    # Dự phòng nếu máy tính chưa có máy in mặc định
                    os.startfile(str(duong_dan))
                    return True, "Đã mở hóa đơn trong Notepad. Bạn có thể bấm Ctrl + P để in trực tiếp."
            else:
                subprocess.Popen(["notepad.exe", str(duong_dan)])
                return True, "Đã mở hóa đơn trong trình xem văn bản."
        except Exception as e:
            return False, f"Lỗi khi thực hiện in: {str(e)}"

    @staticmethod
    def xuat_bao_cao_doanh_thu_txt(
        thong_tin_thong_ke: Dict[str, Any],
        danh_sach_hoa_don: List[Any],
        tu_ngay: str = "",
        den_ngay: str = ""
    ) -> Path:
        """
        Xuất báo cáo tổng hợp doanh thu ra tệp văn bản .txt.
        """
        THU_MUC_BAO_CAO.mkdir(parents=True, exist_ok=True)
        thoi_gian_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        ten_file = f"BaoCao_DoanhThu_{thoi_gian_str}.txt"
        duong_dan = THU_MUC_BAO_CAO / ten_file

        dong_phan_cach = "=" * 80
        dong_gach = "-" * 80

        noi_dung = []
        noi_dung.append(dong_phan_cach)
        noi_dung.append(f"{TEN_UNG_DUNG:^80}")
        noi_dung.append(f"{'BÁO CÁO DOANH THU KHÁCH SẠN':^80}")
        khoang_tg = f"Từ ngày: {tu_ngay or 'Ban đầu'} đến ngày: {den_ngay or 'Hiện tại'}"
        noi_dung.append(f"{khoang_tg:^80}")
        noi_dung.append(dong_phan_cach)

        noi_dung.append(f"1. Tổng tiền phòng     : {dinh_dang_tien(thong_tin_thong_ke['tien_phong'])}")
        noi_dung.append(f"2. Tổng tiền dịch vụ   : {dinh_dang_tien(thong_tin_thong_ke['tien_dich_vu'])}")
        noi_dung.append(f"3. Tổng phụ phí        : {dinh_dang_tien(thong_tin_thong_ke['phu_phi'])}")
        noi_dung.append(f"4. Tổng giảm giá       : {dinh_dang_tien(thong_tin_thong_ke['giam_gia'])}")
        noi_dung.append(f"5. Doanh thu ghi nhận  : {dinh_dang_tien(thong_tin_thong_ke['tong_ghi_nhan'])}")
        noi_dung.append(f"6. Thực thu (Tiền mặt/CK): {dinh_dang_tien(thong_tin_thong_ke['thuc_thu'])}")
        noi_dung.append(dong_gach)

        noi_dung.append("DANH SÁCH CHI TIẾT CÁC HÓA ĐƠN:")
        tieu_de_cot = f"{'Mã HĐ':<10} {'Ngày lập':<20} {'Tiền phòng':<15} {'Tiền DV':<15} {'Tổng cộng':<15} {'Trạng thái'}"
        noi_dung.append(tieu_de_cot)
        noi_dung.append(dong_gach)

        for hd in danh_sach_hoa_don:
            dong = (
                f"{hd.ma_hoa_don:<10} "
                f"{dinh_dang_gio_hien_thi(hd.ngay_lap):<20} "
                f"{dinh_dang_tien(hd.tien_phong):<15} "
                f"{dinh_dang_tien(hd.tien_dich_vu):<15} "
                f"{dinh_dang_tien(hd.tong_cong):<15} "
                f"{hd.ten_trang_thai}"
            )
            noi_dung.append(dong)

        noi_dung.append(dong_phan_cach)
        noi_dung.append(f"Báo cáo được xuất tự động lúc: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        noi_dung.append(dong_phan_cach)

        with open(duong_dan, "w", encoding="utf-8") as f:
            f.write("\n".join(noi_dung))

        return duong_dan

    @staticmethod
    def xuat_bao_cao_doanh_thu_csv(
        danh_sach_hoa_don: List[Any],
        tu_ngay: str = "",
        den_ngay: str = ""
    ) -> Path:
        """
        Xuất danh sách hóa đơn ra định dạng bảng tính CSV tương thích Excel (UTF-8 BOM).
        """
        THU_MUC_BAO_CAO.mkdir(parents=True, exist_ok=True)
        thoi_gian_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        ten_file = f"BaoCao_HoaDon_{thoi_gian_str}.csv"
        duong_dan = THU_MUC_BAO_CAO / ten_file

        with open(duong_dan, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                "Mã hóa đơn",
                "Mã lưu trú",
                "Mã khách hàng",
                "Ngày lập",
                "Tiền phòng",
                "Tiền dịch vụ",
                "Phụ phí",
                "Giảm giá",
                "Tổng cộng",
                "Đã thanh toán",
                "Còn lại",
                "Trạng thái",
                "Ghi chú"
            ])
            for hd in danh_sach_hoa_don:
                writer.writerow([
                    hd.ma_hoa_don,
                    hd.ma_luu_tru,
                    hd.ma_khach_hang,
                    hd.ngay_lap,
                    hd.tien_phong,
                    hd.tien_dich_vu,
                    hd.phu_phi,
                    hd.giam_gia,
                    hd.tong_cong,
                    hd.da_thanh_toan,
                    hd.con_lai,
                    hd.ten_trang_thai,
                    hd.ghi_chu
                ])

        return duong_dan
