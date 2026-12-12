"""
Module xu_ly_luu_tru: Quản lý quy trình Check-in (Nhận phòng) và Check-out (Trả phòng),
đảm bảo phòng chống nhận phòng 2 lần và tự động chuyển đổi trạng thái phòng.
"""

from typing import Any, Dict, List, Optional, Tuple
from luu_tru.quan_ly_du_lieu import QuanLyDuLieu
from mo_hinh.luu_tru import LuuTru
from mo_hinh.dat_phong import DatPhong
from mo_hinh.hoa_don import HoaDon, ThanhToan
from tien_ich.cau_hinh import (
    TRANG_THAI_PHONG_TRONG,
    TRANG_THAI_PHONG_DANG_SU_DUNG,
    TRANG_THAI_PHONG_CAN_VE_SINH,
    TRANG_THAI_DP_DA_DAT,
    TRANG_THAI_DP_DA_NHAN,
    TRANG_THAI_DP_DA_TRA,
    TRANG_THAI_LT_DANG_O,
    TRANG_THAI_LT_DA_TRA,
    TRANG_THAI_HD_DA_TT,
    TRANG_THAI_HD_CHUA_TT,
)
from tien_ich.tao_ma import sinh_ma_tu_dong
from tien_ich.xu_ly_ngay import lay_thoi_gian_hien_tai_iso, tinh_so_ngay_o


class XuLyLuuTru:
    """
    Lớp xử lý nghiệp vụ nhận phòng và trả phòng.
    """

    def __init__(self, quan_ly_du_lieu: QuanLyDuLieu):
        self.ql = quan_ly_du_lieu

    def lay_danh_sach_dang_o(self) -> List[LuuTru]:
        """Lấy danh sách các lượt khách đang lưu trú thực tế tại khách sạn."""
        return [lt for lt in self.ql.ds_luu_tru.values() if lt.trang_thai == TRANG_THAI_LT_DANG_O]

    def lay_luu_tru_theo_phong(self, ma_phong: str) -> Optional[LuuTru]:
        """Tìm lượt lưu trú đang ở tại phòng cụ thể."""
        for lt in self.ql.ds_luu_tru.values():
            if lt.ma_phong == ma_phong and lt.trang_thai == TRANG_THAI_LT_DANG_O:
                return lt
        return None

    def nhan_phong_tu_dat_phong(self, ma_dat_phong: str) -> Tuple[bool, str, Optional[LuuTru]]:
        """
        Thực hiện Check-in cho khách hàng đã có phiếu đặt phòng trước.

        Quy tắc:
            1. Phiếu đặt phòng phải tồn tại và đang ở trạng thái 'da_dat' (chống nhận phòng 2 lần).
            2. Phòng phải ở trạng thái sẵn sàng đón khách ('trong'). Nếu 'can_ve_sinh' hoặc 'bao_tri', từ chối.
            3. Tạo lượt lưu trú LuuTru mới với thời gian nhận thực tế.
            4. Cập nhật trạng thái phòng sang 'dang_su_dung'.
            5. Cập nhật phiếu đặt phòng sang 'da_nhan'.
        """
        if ma_dat_phong not in self.ql.ds_dat_phong:
            return False, "Không tìm thấy thông tin phiếu đặt phòng.", None

        dp = self.ql.ds_dat_phong[ma_dat_phong]

        # Chống nhận phòng 2 lần
        if dp.trang_thai == TRANG_THAI_DP_DA_NHAN:
            return False, "Phiếu đặt phòng này đã được nhận phòng trước đó.", None
        if dp.trang_thai != TRANG_THAI_DP_DA_DAT:
            return False, f"Không thể nhận phòng vì phiếu đặt phòng đang ở trạng thái '{dp.ten_trang_thai}'.", None

        phong = self.ql.ds_phong.get(dp.ma_phong)
        if not phong:
            return False, "Phòng liên kết với phiếu đặt này không tồn tại.", None

        # Kiểm tra phòng sẵn sàng
        if phong.trang_thai != TRANG_THAI_PHONG_TRONG:
            return False, f"Phòng '{phong.so_phong}' hiện đang ở trạng thái '{phong.ten_trang_thai}', chưa sẵn sàng nhận khách.", None

        # Tiến hành tạo lượt lưu trú
        ma_lt = sinh_ma_tu_dong("LT", self.ql.ds_luu_tru.keys(), 3)
        thoi_gian_nhan = lay_thoi_gian_hien_tai_iso()

        luu_tru_moi = LuuTru(
            ma_luu_tru=ma_lt,
            ma_phong=dp.ma_phong,
            ma_khach_hang=dp.ma_khach_hang,
            ma_dat_phong=dp.ma_dat_phong,
            thoi_gian_nhan_thuc_te=thoi_gian_nhan,
            trang_thai=TRANG_THAI_LT_DANG_O,
            ghi_chu=dp.ghi_chu
        )

        # Cập nhật trạng thái
        dp.trang_thai = TRANG_THAI_DP_DA_NHAN
        phong.trang_thai = TRANG_THAI_PHONG_DANG_SU_DUNG

        self.ql.ds_luu_tru[ma_lt] = luu_tru_moi
        self.ql.luu_luu_tru()
        self.ql.luu_dat_phong()
        self.ql.luu_phong()

        return True, f"Nhận phòng '{phong.so_phong}' thành công!", luu_tru_moi

    def nhan_phong_vang_lai(
        self,
        ma_khach_hang: str,
        ma_phong: str,
        ngay_tra_du_kien: str,
        tien_dat_coc: int = 0,
        ghi_chu: str = ""
    ) -> Tuple[bool, str, Optional[LuuTru]]:
        """
        Check-in trực tiếp cho khách vãng lai (không đặt trước qua mạng).
        """
        if ma_khach_hang not in self.ql.ds_khach_hang:
            return False, "Không tìm thấy khách hàng trong danh bạ.", None

        phong = self.ql.ds_phong.get(ma_phong)
        if not phong:
            return False, "Phòng không tồn tại.", None

        if phong.trang_thai != TRANG_THAI_PHONG_TRONG:
            return False, f"Phòng '{phong.so_phong}' không sẵn sàng (đang {phong.ten_trang_thai}).", None

        # Tạo phiếu đặt phòng đồng thời để lưu vết
        from tien_ich.xu_ly_ngay import lay_ngay_hien_tai_iso
        ngay_nhan = lay_ngay_hien_tai_iso()
        so_ngay = tinh_so_ngay_o(ngay_nhan, ngay_tra_du_kien)
        gia_du_kien = so_ngay * phong.don_gia

        ma_dp = sinh_ma_tu_dong("DP", self.ql.ds_dat_phong.keys(), 3)
        dp = DatPhong(
            ma_dat_phong=ma_dp,
            ma_khach_hang=ma_khach_hang,
            ma_phong=ma_phong,
            ngay_nhan_du_kien=ngay_nhan,
            ngay_tra_du_kien=ngay_tra_du_kien,
            so_luong_khach=phong.suc_chua,
            gia_du_kien=gia_du_kien,
            tien_dat_coc=tien_dat_coc,
            trang_thai=TRANG_THAI_DP_DA_NHAN,
            ghi_chu=f"Khách vãng lai. {ghi_chu}".strip()
        )
        self.ql.ds_dat_phong[ma_dp] = dp

        # Tạo lượt lưu trú
        ma_lt = sinh_ma_tu_dong("LT", self.ql.ds_luu_tru.keys(), 3)
        lt = LuuTru(
            ma_luu_tru=ma_lt,
            ma_phong=ma_phong,
            ma_khach_hang=ma_khach_hang,
            ma_dat_phong=ma_dp,
            thoi_gian_nhan_thuc_te=lay_thoi_gian_hien_tai_iso(),
            trang_thai=TRANG_THAI_LT_DANG_O,
            ghi_chu=ghi_chu
        )

        phong.trang_thai = TRANG_THAI_PHONG_DANG_SU_DUNG

        self.ql.ds_luu_tru[ma_lt] = lt
        self.ql.luu_dat_phong()
        self.ql.luu_luu_tru()
        self.ql.luu_phong()

        return True, f"Check-in vãng lai thành công cho phòng '{phong.so_phong}'!", lt

    def tinh_toan_chi_phi_tra_phong(
        self,
        ma_luu_tru: str,
        phu_phi: int = 0,
        giam_gia: int = 0
    ) -> Dict[str, Any]:
        """
        Tính toán chi tiết chi phí trước khi bấm xác nhận Check-out:
        - Tiền phòng thực tế (theo số ngày ở thực tế).
        - Tổng tiền các dịch vụ đã sử dụng.
        - Khoản cọc đã thu trước đó (được tính vào khoản đã thanh toán).
        - Số tiền còn lại phải thu.
        """
        lt = self.ql.ds_luu_tru.get(ma_luu_tru)
        if not lt:
            return {}

        phong = self.ql.ds_phong.get(lt.ma_phong)
        don_gia_phong = phong.don_gia if phong else 0

        # Tính số ngày ở
        from tien_ich.xu_ly_ngay import lay_ngay_hien_tai_iso
        ngay_nhan = lt.thoi_gian_nhan_thuc_te[:10]
        ngay_tra = lay_ngay_hien_tai_iso()
        so_ngay = tinh_so_ngay_o(ngay_nhan, ngay_tra)
        tien_phong = so_ngay * don_gia_phong

        # Lấy danh sách dịch vụ đã dùng
        ds_su_dung = [sd for sd in self.ql.ds_su_dung_dv.values() if sd.ma_luu_tru == ma_luu_tru]
        tien_dich_vu = sum(sd.thanh_tien for sd in ds_su_dung)

        # Lấy tiền đặt cọc từ phiếu đặt phòng gốc nếu có
        tien_coc = 0
        if lt.ma_dat_phong and lt.ma_dat_phong in self.ql.ds_dat_phong:
            tien_coc = self.ql.ds_dat_phong[lt.ma_dat_phong].tien_dat_coc

        # Tính tổng cộng và số tiền còn lại
        tong_cong = max(0, tien_phong + tien_dich_vu + phu_phi - giam_gia)
        con_lai = max(0, tong_cong - tien_coc)

        return {
            "ma_luu_tru": ma_luu_tru,
            "phong": phong,
            "khach_hang": self.ql.ds_khach_hang.get(lt.ma_khach_hang),
            "ngay_nhan": lt.thoi_gian_nhan_thuc_te,
            "ngay_tra": lay_thoi_gian_hien_tai_iso(),
            "so_ngay": so_ngay,
            "tien_phong": tien_phong,
            "tien_dich_vu": tien_dich_vu,
            "phu_phi": phu_phi,
            "giam_gia": giam_gia,
            "tong_cong": tong_cong,
            "tien_coc": tien_coc,
            "con_lai": con_lai,
            "dich_vu_da_dung": ds_su_dung
        }

    def xac_nhan_tra_phong(
        self,
        ma_luu_tru: str,
        phu_phi: int = 0,
        giam_gia: int = 0,
        so_tien_thanh_toan_them: int = 0,
        hinh_thuc_thanh_toan: str = "Tiền mặt",
        nguoi_thu: str = "Lễ tân",
        ghi_chu: str = ""
    ) -> Tuple[bool, str, Optional[HoaDon]]:
        """
        Xác nhận hoàn tất quy trình Check-out:
        1. Tạo hóa đơn chính thức HoaDon.
        2. Nếu có cọc, ghi nhận thanh toán tiền cọc.
        3. Nếu khách trả thêm tiền lúc check-out, ghi nhận thanh toán bổ sung.
        4. Chuyển phòng sang trạng thái 'can_ve_sinh'.
        5. Cập nhật lượt lưu trú sang 'da_tra' với thời gian trả thực tế.
        6. Cập nhật phiếu đặt phòng sang 'da_tra'.
        """
        if ma_luu_tru not in self.ql.ds_luu_tru:
            return False, "Không tìm thấy thông tin lưu trú.", None

        lt = self.ql.ds_luu_tru[ma_luu_tru]
        if lt.trang_thai != TRANG_THAI_LT_DANG_O:
            return False, f"Lượt lưu trú này đã trả phòng trước đó.", None

        chi_tiet = self.tinh_toan_chi_phi_tra_phong(ma_luu_tru, phu_phi, giam_gia)
        if not chi_tiet:
            return False, "Không thể tính toán chi phí trả phòng.", None

        thoi_gian_tra = lay_thoi_gian_hien_tai_iso()
        tien_phong = chi_tiet["tien_phong"]
        tien_dich_vu = chi_tiet["tien_dich_vu"]
        tong_cong = chi_tiet["tong_cong"]
        tien_coc = chi_tiet["tien_coc"]

        # Tổng tiền đã thu = tiền cọc + số tiền khách nộp thêm
        tong_da_tra = tien_coc + int(so_tien_thanh_toan_them)
        con_lai = max(0, tong_cong - tong_da_tra)

        # 1. Tạo hóa đơn
        ma_hd = sinh_ma_tu_dong("HD", self.ql.ds_hoa_don.keys(), 3)
        hoa_don = HoaDon(
            ma_hoa_don=ma_hd,
            ma_luu_tru=ma_luu_tru,
            ma_khach_hang=lt.ma_khach_hang,
            ngay_lap=thoi_gian_tra,
            tien_phong=tien_phong,
            tien_dich_vu=tien_dich_vu,
            phu_phi=phu_phi,
            giam_gia=giam_gia,
            tong_cong=tong_cong,
            da_thanh_toan=tong_da_tra,
            con_lai=con_lai,
            ghi_chu=ghi_chu
        )
        self.ql.ds_hoa_don[ma_hd] = hoa_don

        # 2. Ghi nhận phiếu thanh toán tiền cọc (nếu có cọc > 0)
        if tien_coc > 0:
            ma_tt_coc = sinh_ma_tu_dong("TT", self.ql.ds_thanh_toan.keys(), 3)
            tt_coc = ThanhToan(
                ma_thanh_toan=ma_tt_coc,
                ma_hoa_don=ma_hd,
                so_tien=tien_coc,
                hinh_thuc="Tiền cọc trước",
                thoi_gian=lt.thoi_gian_nhan_thuc_te,
                nguoi_thu=nguoi_thu,
                ghi_chu="Khấu trừ từ tiền đặt cọc phòng"
            )
            self.ql.ds_thanh_toan[ma_tt_coc] = tt_coc

        # 3. Ghi nhận phiếu thanh toán cho phần tiền trả thêm lúc check-out (nếu > 0)
        if so_tien_thanh_toan_them > 0:
            ma_tt_them = sinh_ma_tu_dong("TT", self.ql.ds_thanh_toan.keys(), 3)
            tt_them = ThanhToan(
                ma_thanh_toan=ma_tt_them,
                ma_hoa_don=ma_hd,
                so_tien=so_tien_thanh_toan_them,
                hinh_thuc=hinh_thuc_thanh_toan,
                thoi_gian=thoi_gian_tra,
                nguoi_thu=nguoi_thu,
                ghi_chu="Thanh toán khi trả phòng (Check-out)"
            )
            self.ql.ds_thanh_toan[ma_tt_them] = tt_them

        # 4. Cập nhật lưu trú
        lt.thoi_gian_tra_thuc_te = thoi_gian_tra
        lt.trang_thai = TRANG_THAI_LT_DA_TRA

        # 5. Cập nhật phòng -> Cần vệ sinh
        phong = self.ql.ds_phong.get(lt.ma_phong)
        if phong:
            phong.trang_thai = TRANG_THAI_PHONG_CAN_VE_SINH

        # 6. Cập nhật đặt phòng -> Đã trả
        if lt.ma_dat_phong and lt.ma_dat_phong in self.ql.ds_dat_phong:
            self.ql.ds_dat_phong[lt.ma_dat_phong].trang_thai = TRANG_THAI_DP_DA_TRA

        # Lưu xuống đĩa
        self.ql.luu_hoa_don()
        self.ql.luu_thanh_toan()
        self.ql.luu_luu_tru()
        self.ql.luu_phong()
        self.ql.luu_dat_phong()

        return True, f"Trả phòng thành công! Đã tạo hóa đơn {ma_hd}.", hoa_don
