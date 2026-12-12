"""
Module test_dat_phong: Kiểm thử các quy tắc nghiệp vụ đặt phòng và thuật toán chống trùng lịch.
"""

import shutil
import tempfile
import unittest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from luu_tru.quan_ly_du_lieu import QuanLyDuLieu
from xu_ly.xu_ly_dat_phong import XuLyDatPhong
from tien_ich.cau_hinh import TRANG_THAI_PHONG_BAO_TRI, TRANG_THAI_DP_DA_HUY


class TestDatPhongNghiepVu(unittest.TestCase):
    """Bộ kiểm thử nghiệp vụ đặt phòng và kiểm tra phòng khả dụng."""

    def setUp(self):
        """Khởi tạo môi trường dữ liệu tạm thời cho mỗi ca kiểm thử."""
        self.temp_dir = tempfile.mkdtemp()
        self.ql = QuanLyDuLieu(Path(self.temp_dir))
        self.service = XuLyDatPhong(self.ql)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_ngay_tra_truoc_ngay_nhan_bi_tu_choi(self):
        """Kiểm thử ngày trả trước ngày nhận bị từ chối."""
        hop_le, msg, dp = self.service.tao_dat_phong(
            ma_khach_hang="KH001",
            ma_phong="P101",
            ngay_nhan="2026-11-15",
            ngay_tra="2026-11-10",
            so_luong_khach=2
        )
        self.assertFalse(hop_le)
        self.assertIn("sau ngày nhận", msg)
        self.assertIsNone(dp)

    def test_dat_phong_bao_tri_bi_tu_choi(self):
        """Kiểm thử không cho phép đặt phòng đang trong trạng thái bảo trì."""
        # Phòng P203 trong dữ liệu mẫu là phòng bảo trì
        hop_le, msg, dp = self.service.tao_dat_phong(
            ma_khach_hang="KH001",
            ma_phong="P203",
            ngay_nhan="2026-11-01",
            ngay_tra="2026-11-05"
        )
        self.assertFalse(hop_le)
        self.assertIn("bảo trì", msg.lower())
        self.assertIsNone(dp)

    def test_dat_phong_trung_lich_bi_tu_choi(self):
        """Kiểm thử đặt phòng trùng khoảng thời gian với khách khác bị từ chối."""
        # Đặt lần 1 thành công: ngày 10 đến ngày 15
        hop_le1, _, dp1 = self.service.tao_dat_phong(
            ma_khach_hang="KH001",
            ma_phong="P101",
            ngay_nhan="2026-11-10",
            ngay_tra="2026-11-15"
        )
        self.assertTrue(hop_le1)
        self.assertIsNotNone(dp1)

        # Đặt lần 2 trùng khoảng (ngày 12 đến 17) -> Phải bị từ chối!
        hop_le2, msg2, dp2 = self.service.tao_dat_phong(
            ma_khach_hang="KH002",
            ma_phong="P101",
            ngay_nhan="2026-11-12",
            ngay_tra="2026-11-17"
        )
        self.assertFalse(hop_le2)
        self.assertIn("đã có khách đặt", msg2)
        self.assertIsNone(dp2)

    def test_dat_phong_lien_tiep_khong_chong_lan_hop_le(self):
        """Kiểm thử khách sau nhận phòng vào đúng ngày khách trước trả phòng là hợp lệ."""
        # Khách 1: 10/11 -> 15/11
        hop_le1, _, _ = self.service.tao_dat_phong(
            ma_khach_hang="KH001",
            ma_phong="P101",
            ngay_nhan="2026-11-10",
            ngay_tra="2026-11-15"
        )
        self.assertTrue(hop_le1)

        # Khách 2: 15/11 -> 20/11 (Không chồng lấn) -> Thành công!
        hop_le2, msg2, dp2 = self.service.tao_dat_phong(
            ma_khach_hang="KH002",
            ma_phong="P101",
            ngay_nhan="2026-11-15",
            ngay_tra="2026-11-20"
        )
        self.assertTrue(hop_le2)
        self.assertIsNotNone(dp2)

    def test_huy_dat_phong(self):
        """Kiểm thử chức năng hủy đặt phòng."""
        hop_le, _, dp = self.service.tao_dat_phong(
            ma_khach_hang="KH001",
            ma_phong="P101",
            ngay_nhan="2026-12-01",
            ngay_tra="2026-12-05"
        )
        self.assertTrue(hop_le)

        thanh_cong, _ = self.service.huy_dat_phong(dp.ma_dat_phong, "Khách đổi lịch trình")
        self.assertTrue(thanh_cong)
        self.assertEqual(self.ql.ds_dat_phong[dp.ma_dat_phong].trang_thai, TRANG_THAI_DP_DA_HUY)


if __name__ == "__main__":
    unittest.main()
