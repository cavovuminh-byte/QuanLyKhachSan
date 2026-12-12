"""
Module test_hoa_don: Kiểm thử nghiệp vụ tính toán hóa đơn, thanh toán nhiều lần,
khấu trừ tiền đặt cọc và chống nhận phòng 2 lần.
"""

import shutil
import tempfile
import unittest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from luu_tru.quan_ly_du_lieu import QuanLyDuLieu
from xu_ly.xu_ly_dat_phong import XuLyDatPhong
from xu_ly.xu_ly_luu_tru import XuLyLuuTru
from xu_ly.xu_ly_dich_vu import XuLyDichVu
from xu_ly.xu_ly_hoa_don import XuLyHoaDon
from bao_cao.xuat_bao_cao import XuatBaoCao
from tien_ich.cau_hinh import TRANG_THAI_HD_DA_TT, TRANG_THAI_HD_MOT_PHAN


class TestHoaDonVaLuuTru(unittest.TestCase):
    """Bộ kiểm thử nghiệp vụ Lưu trú, Dịch vụ và Hóa đơn."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.ql = QuanLyDuLieu(Path(self.temp_dir))
        self.dp_service = XuLyDatPhong(self.ql)
        self.lt_service = XuLyLuuTru(self.ql)
        self.dv_service = XuLyDichVu(self.ql)
        self.hd_service = XuLyHoaDon(self.ql)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_chong_nhan_phong_hai_lan(self):
        """Kiểm thử: nhận phòng hai lần trên cùng một phiếu đặt phòng phải bị từ chối."""
        # 1. Tạo đặt phòng phòng P101 (đang trống)
        hop_le, _, dp = self.dp_service.tao_dat_phong(
            ma_khach_hang="KH001",
            ma_phong="P101",
            ngay_nhan="2026-11-01",
            ngay_tra="2026-11-03",
            tien_dat_coc=100000
        )
        self.assertTrue(hop_le)

        # 2. Check-in lần 1 -> Thành công
        thanh_cong1, msg1, lt1 = self.lt_service.nhan_phong_tu_dat_phong(dp.ma_dat_phong)
        self.assertTrue(thanh_cong1)
        self.assertIsNotNone(lt1)

        # 3. Cố gắng Check-in lần 2 trên cùng mã đặt phòng -> Phải bị từ chối!
        thanh_cong2, msg2, lt2 = self.lt_service.nhan_phong_tu_dat_phong(dp.ma_dat_phong)
        self.assertFalse(thanh_cong2)
        self.assertIn("đã được nhận phòng", msg2)
        self.assertIsNone(lt2)

    def test_tinh_hoa_don_chinh_xac_va_khong_cong_trung_coc(self):
        """
        Kiểm thử công thức tính hóa đơn:
        TongTien = TienPhong + TienDichVu + PhuPhi - GiamGia
        ConLai = TongTien - DaThanhToan
        Tiền cọc được tính vào DaThanhToan, không tính trùng.
        """
        # Tạo đặt phòng có cọc 200.000 VNĐ cho P101 (giá 350.000/đêm, 2 đêm = 700.000)
        _, _, dp = self.dp_service.tao_dat_phong(
            ma_khach_hang="KH001",
            ma_phong="P101",
            ngay_nhan="2026-11-01",
            ngay_tra="2026-11-03",
            tien_dat_coc=200000
        )
        # Check-in
        _, _, lt = self.lt_service.nhan_phong_tu_dat_phong(dp.ma_dat_phong)

        # Gọi thêm dịch vụ: 2 chai nước khoáng (15.000 x 2 = 30.000)
        self.dv_service.goi_dich_vu(lt.ma_luu_tru, "DV004", so_luong=2)

        # Trả phòng: Phụ phí 20.000, Giảm giá 50.000
        # Tiền phòng tối thiểu 1 đêm x 350.000 = 350.000
        # Tiền DV = 30.000
        # TongTien = 350.000 + 30.000 + 20.000 - 50.000 = 350.000
        # Tiền cọc đã trả = 200.000
        # Còn lại = 350.000 - 200.000 = 150.000
        # Khách trả nốt 150.000 tại quầy
        thanh_cong, _, hd = self.lt_service.xac_nhan_tra_phong(
            ma_luu_tru=lt.ma_luu_tru,
            phu_phi=20000,
            giam_gia=50000,
            so_tien_thanh_toan_them=150000,
            hinh_thuc_thanh_toan="Tiền mặt"
        )
        self.assertTrue(thanh_cong)
        self.assertIsNotNone(hd)
        self.assertEqual(hd.tien_dich_vu, 30000)
        self.assertEqual(hd.tong_cong, 350000)
        self.assertEqual(hd.da_thanh_toan, 350000)  # 200k cọc + 150k trả thêm
        self.assertEqual(hd.con_lai, 0)
        self.assertEqual(hd.trang_thai, TRANG_THAI_HD_DA_TT)

        # Kiểm tra danh sách phiếu thu thanh toán trong hệ thống:
        # 1 phiếu cọc 200k + 1 phiếu trả thêm 150k
        ds_tt = [tt for tt in self.ql.ds_thanh_toan.values() if tt.ma_hoa_don == hd.ma_hoa_don]
        self.assertEqual(len(ds_tt), 2)
        tong_phieu_thu = sum(tt.so_tien for tt in ds_tt)
        self.assertEqual(tong_phieu_thu, 350000)

    def test_thanh_toan_tung_dot(self):
        """Kiểm thử trả phòng còn nợ và ghi nhận thanh toán bổ sung đợt sau."""
        # Check-in vãng lai
        _, _, lt = self.lt_service.nhan_phong_vang_lai(
            ma_khach_hang="KH002",
            ma_phong="P101",
            ngay_tra_du_kien="2026-11-02",
            tien_dat_coc=0
        )
        # Check-out mà khách chưa nộp đủ tiền
        _, _, hd = self.lt_service.xac_nhan_tra_phong(
            ma_luu_tru=lt.ma_luu_tru,
            so_tien_thanh_toan_them=100000
        )
        self.assertGreater(hd.con_lai, 0)
        self.assertEqual(hd.trang_thai, TRANG_THAI_HD_MOT_PHAN)

        # Nộp thêm đợt 2
        so_no = hd.con_lai
        tc, _, tt = self.hd_service.ghi_nhan_thanh_toan_bo_sung(hd.ma_hoa_don, so_no)
        self.assertTrue(tc)
        self.assertEqual(hd.con_lai, 0)
        self.assertEqual(hd.trang_thai, TRANG_THAI_HD_DA_TT)

    def test_xuat_hoa_don_txt(self):
        """Kiểm thử xuất hóa đơn ra file text thành công."""
        chi_tiet = self.hd_service.lay_chi_tiet_hoa_don("HD001")
        self.assertIsNotNone(chi_tiet)
        path = XuatBaoCao.xuat_hoa_don_txt(chi_tiet)
        self.assertTrue(path.exists())
        self.assertGreater(path.stat().st_size, 0)


if __name__ == "__main__":
    unittest.main()
