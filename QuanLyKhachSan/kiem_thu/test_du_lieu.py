"""
Module test_du_lieu: Kiểm thử tầng lưu trữ, xử lý file JSON an toàn và tính toàn vẹn dữ liệu.
Bao gồm đầy đủ các ca kiểm tra bắt buộc theo tài liệu đặc tả dự án.
"""

import os
import shutil
import tempfile
import unittest
from pathlib import Path

# Thêm thư mục gốc vào sys.path để import chuẩn
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from luu_tru.doc_ghi_file import SafeJSONFile, FileStorageError
from luu_tru.quan_ly_du_lieu import QuanLyDuLieu
from xu_ly.xu_ly_phong import XuLyPhong
from xu_ly.xu_ly_khach_hang import XuLyKhachHang
from tien_ich.tao_ma import sinh_ma_tu_dong
from tien_ich.kiem_tra_du_lieu import kiem_tra_so_dien_thoai, kiem_tra_email, kiem_tra_cccd
from tien_ich.xu_ly_ngay import kiem_tra_chong_lan, tinh_so_ngay_o


class TestDocGhiFile(unittest.TestCase):
    """Bộ kiểm thử cho lớp SafeJSONFile và xử lý ngoại lệ file."""

    def setUp(self):
        """Khởi tạo thư mục tạm trước mỗi ca kiểm thử."""
        self.temp_dir = tempfile.mkdtemp()
        self.file_path = Path(self.temp_dir) / "test_data.txt"

    def tearDown(self):
        """Xóa thư mục tạm sau mỗi ca kiểm thử."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_doc_ghi_co_ban(self):
        """1. Kiểm thử ghi và đọc lại dữ liệu JSON thành công."""
        storage = SafeJSONFile(self.file_path)
        du_lieu_mau = [{"id": 1, "ten": "Phong 101"}, {"id": 2, "ten": "Phong 102"}]

        storage.ghi_du_lieu(du_lieu_mau)
        self.assertTrue(self.file_path.exists())

        du_lieu_doc = storage.doc_du_lieu()
        self.assertEqual(len(du_lieu_doc), 2)
        self.assertEqual(du_lieu_doc[0]["ten"], "Phong 101")

    def test_file_chua_ton_tai_tra_ve_danh_sach_rong(self):
        """Kiểm thử file chưa tồn tại thì đọc ra danh sách rỗng, không báo lỗi sập."""
        file_chua_co = Path(self.temp_dir) / "chua_co.txt"
        storage = SafeJSONFile(file_chua_co)
        self.assertEqual(storage.doc_du_lieu(), [])

    def test_file_loi_json_khong_ghi_de_va_tao_backup(self):
        """11. Kiểm thử: khi file bị lỗi cú pháp JSON, hệ thống phải raise FileStorageError và tạo file .bak an toàn."""
        with open(self.file_path, "w", encoding="utf-8") as f:
            f.write("DAY LA NOI DUNG HONG { [ ]")

        storage = SafeJSONFile(self.file_path)
        with self.assertRaises(FileStorageError):
            storage.doc_du_lieu()

        # Kiểm tra bản sao lưu
        cac_file_bak = list(Path(self.temp_dir).glob("*.bak"))
        self.assertGreater(len(cac_file_bak), 0, "Hệ thống phải tạo bản sao lưu file hỏng")


class TestTienIch(unittest.TestCase):
    """Kiểm thử các hàm tiện ích và xử lý nghiệp vụ."""

    def test_sinh_ma_tu_dong(self):
        """Kiểm thử thuật toán sinh mã tự tăng."""
        danh_sach_hien_tai = ["KH001", "KH002", "KH005"]
        ma_moi = sinh_ma_tu_dong("KH", danh_sach_hien_tai, 3)
        self.assertEqual(ma_moi, "KH006")

        ma_dau_tien = sinh_ma_tu_dong("P", [], 3)
        self.assertEqual(ma_dau_tien, "P001")

    def test_kiem_tra_so_dien_thoai(self):
        """Kiểm thử định dạng số điện thoại Việt Nam."""
        self.assertTrue(kiem_tra_so_dien_thoai("0901234567"))
        self.assertTrue(kiem_tra_so_dien_thoai("0388999888"))
        self.assertFalse(kiem_tra_so_dien_thoai("1234567890"))
        self.assertFalse(kiem_tra_so_dien_thoai("090123456"))
        self.assertFalse(kiem_tra_so_dien_thoai("09012345678"))

    def test_kiem_tra_email(self):
        """Kiểm thử định dạng email."""
        self.assertTrue(kiem_tra_email("test@example.com"))
        self.assertTrue(kiem_tra_email("user.name+tag@sub.domain.vn"))
        self.assertFalse(kiem_tra_email("khong_co_a_cong"))
        self.assertFalse(kiem_tra_email("user@domain"))

    def test_kiem_tra_cccd(self):
        """Kiểm thử CCCD (12 số), CMND (9 số), hoặc hộ chiếu."""
        self.assertTrue(kiem_tra_cccd("079090000001"))
        self.assertTrue(kiem_tra_cccd("123456789"))
        self.assertTrue(kiem_tra_cccd("B1234567"))
        self.assertFalse(kiem_tra_cccd("123"))

    def test_kiem_tra_chong_lan_ngay(self):
        """Kiểm thử thuật toán chống trùng lịch đặt phòng."""
        self.assertTrue(kiem_tra_chong_lan("2026-10-10", "2026-10-15", "2026-10-12", "2026-10-17"))
        self.assertFalse(kiem_tra_chong_lan("2026-10-10", "2026-10-15", "2026-10-15", "2026-10-20"))
        self.assertFalse(kiem_tra_chong_lan("2026-10-01", "2026-10-05", "2026-10-10", "2026-10-15"))

    def test_tinh_so_ngay_o(self):
        """Kiểm thử tính số ngày/đêm lưu trú."""
        self.assertEqual(tinh_so_ngay_o("2026-10-10", "2026-10-13"), 3)
        self.assertEqual(tinh_so_ngay_o("2026-10-10", "2026-10-10"), 1)


class TestQuanLyDuLieuVaRangBuoc(unittest.TestCase):
    """Kiểm thử toàn vẹn dữ liệu, chống ghi đè và các ràng buộc nghiệp vụ."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.ql = QuanLyDuLieu(Path(self.temp_dir))
        self.phong_service = XuLyPhong(self.ql)
        self.kh_service = XuLyKhachHang(self.ql)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_khoi_tao_du_lieu_mau_va_khong_ghi_de_khi_chay_lai(self):
        """2. Kiểm thử: khởi động lại không bao giờ ghi đè dữ liệu người dùng đã sửa đổi."""
        # Sửa thông tin 1 phòng
        phong = self.ql.ds_phong["P101"]
        phong.ghi_chu = "Ghi chú tùy chỉnh của khách sạn"
        self.ql.luu_phong()

        # Tạo lại đối tượng QuanLyDuLieu trên cùng thư mục đó (mô phỏng khởi động lại chương trình)
        ql_moi = QuanLyDuLieu(Path(self.temp_dir))
        self.assertEqual(ql_moi.ds_phong["P101"].ghi_chu, "Ghi chú tùy chỉnh của khách sạn")

    def test_them_phong_trung_so_phong_bi_tu_choi(self):
        """3. Kiểm thử thêm phòng trùng số phòng bị từ chối."""
        # Phòng 101 đã có sẵn trong dữ liệu mẫu
        tc, msg, p = self.phong_service.them_phong(
            so_phong="101",
            ma_loai="LP01",
            tang=1,
            don_gia=350000
        )
        self.assertFalse(tc)
        self.assertIn("đã tồn tại", msg)
        self.assertIsNone(p)

    def test_them_khach_hang_thieu_thong_tin_bi_tu_choi(self):
        """4. Kiểm thử thêm khách hàng thiếu tên hoặc sai số điện thoại bị từ chối."""
        # Thiếu họ tên
        tc1, msg1, _ = self.kh_service.them_khach_hang(ho_ten="", so_dien_thoai="0901234567")
        self.assertFalse(tc1)
        self.assertIn("không được để trống", msg1)

        # Số điện thoại sai định dạng
        tc2, msg2, _ = self.kh_service.them_khach_hang(ho_ten="Nguyen Van Test", so_dien_thoai="12345")
        self.assertFalse(tc2)
        self.assertIn("không hợp lệ", msg2)

    def test_tim_kiem_khong_co_ket_qua(self):
        """10. Kiểm thử tìm kiếm không có kết quả trả về danh sách rỗng, không sập chương trình."""
        ket_qua = self.kh_service.tim_kiem_khach_hang("TU_KHOA_KHONG_THE_CO_123456789")
        self.assertEqual(ket_qua, [])


if __name__ == "__main__":
    unittest.main()
