"""
Module xu_ly_dat_phong: Quản lý nghiệp vụ đặt phòng trước, thuật toán kiểm tra phòng khả dụng,
phòng chống trùng lặp lịch và tính giá tạm tính.
"""

from typing import Any, Dict, List, Optional, Tuple
from luu_tru.quan_ly_du_lieu import QuanLyDuLieu
from mo_hinh.dat_phong import DatPhong
from mo_hinh.phong import Phong
from tien_ich.cau_hinh import (
    TRANG_THAI_PHONG_BAO_TRI,
    TRANG_THAI_DP_DA_DAT,
    TRANG_THAI_DP_DA_NHAN,
    TRANG_THAI_DP_DA_HUY,
    TRANG_THAI_LT_DANG_O,
)
from tien_ich.tao_ma import sinh_ma_tu_dong
from tien_ich.xu_ly_ngay import (
    kiem_tra_ngay_hop_le_dat_phong,
    kiem_tra_chong_lan,
    tinh_so_ngay_o,
    lay_ngay_hien_tai_iso,
)


class XuLyDatPhong:
    """
    Lớp xử lý nghiệp vụ đặt phòng và kiểm tra lịch phòng khách sạn.
    """

    def __init__(self, quan_ly_du_lieu: QuanLyDuLieu):
        self.ql = quan_ly_du_lieu

    def kiem_tra_phong_kha_dung(
        self,
        ma_phong: str,
        ngay_nhan: str,
        ngay_tra: str,
        ma_dat_phong_bo_qua: Optional[str] = None
    ) -> Tuple[bool, str]:
        """
        Kiểm tra một phòng có khả dụng trong khoảng thời gian [ngay_nhan, ngay_tra) hay không.

        Quy tắc:
            1. Phòng phải tồn tại trong hệ thống.
            2. Phòng không trong trạng thái bảo trì ("bao_tri").
            3. Không bị trùng lịch với bất kỳ phiếu đặt phòng nào đang hiệu lực ("da_dat", "da_nhan").
            4. Không bị trùng với khách đang lưu trú thực tế tại phòng.

        Tham số:
            ma_phong: Mã phòng cần kiểm tra.
            ngay_nhan: Ngày nhận phòng dự kiến (YYYY-MM-DD).
            ngay_tra: Ngày trả phòng dự kiến (YYYY-MM-DD).
            ma_dat_phong_bo_qua: Mã phiếu đặt phòng bỏ qua khi sửa chính nó.

        Trả về:
            Tuple (KhaDung: bool, LyDo: str).
        """
        if ma_phong not in self.ql.ds_phong:
            return False, "Phòng không tồn tại."

        phong = self.ql.ds_phong[ma_phong]
        if phong.trang_thai == TRANG_THAI_PHONG_BAO_TRI:
            return False, f"Phòng '{phong.so_phong}' đang trong chế độ bảo trì, không thể nhận khách."

        hop_le, msg = kiem_tra_ngay_hop_le_dat_phong(ngay_nhan, ngay_tra)
        if not hop_le:
            return False, msg

        ngay_hom_nay = lay_ngay_hien_tai_iso()

        # 1. Kiểm tra với các phiếu đặt phòng khác
        for dp in self.ql.ds_dat_phong.values():
            if ma_dat_phong_bo_qua and dp.ma_dat_phong == ma_dat_phong_bo_qua:
                continue

            if dp.ma_phong == ma_phong and dp.trang_thai in (TRANG_THAI_DP_DA_DAT, TRANG_THAI_DP_DA_NHAN):
                if kiem_tra_chong_lan(ngay_nhan, ngay_tra, dp.ngay_nhan_du_kien, dp.ngay_tra_du_kien):
                    khach = self.ql.ds_khach_hang.get(dp.ma_khach_hang)
                    ten_khach = khach.ho_ten if khach else dp.ma_khach_hang
                    return False, (
                        f"Phòng '{phong.so_phong}' đã có khách đặt từ {dp.ngay_nhan_du_kien} "
                        f"đến {dp.ngay_tra_du_kien} ({ten_khach})."
                    )

        # 2. Kiểm tra với khách đang ở thực tế
        for lt in self.ql.ds_luu_tru.values():
            if lt.ma_phong == ma_phong and lt.trang_thai == TRANG_THAI_LT_DANG_O:
                # Nếu ngày nhận đặt phòng trùng hoặc nằm trước ngày trả dự kiến của khách đang ở
                # Lấy ngày nhận thực tế của khách đang ở
                ngay_nhan_o = lt.thoi_gian_nhan_thuc_te[:10]
                # Dự kiến khách đang ở sẽ ở ít nhất đến hôm nay + 1 ngày hoặc tìm đặt phòng tương ứng
                dp_goc = self.ql.ds_dat_phong.get(lt.ma_dat_phong)
                ngay_tra_o = dp_goc.ngay_tra_du_kien if dp_goc else ngay_hom_nay
                if kiem_tra_chong_lan(ngay_nhan, ngay_tra, ngay_nhan_o, max(ngay_tra_o, ngay_hom_nay)):
                    return False, f"Phòng '{phong.so_phong}' hiện đang có khách lưu trú trực tiếp."

        return True, "Phòng khả dụng."

    def lay_danh_sach_phong_trong_theo_ngay(
        self, ngay_nhan: str, ngay_tra: str, ma_loai: str = ""
    ) -> List[Phong]:
        """
        Lấy danh sách các phòng hoàn toàn trống và khả dụng trong khoảng thời gian chỉ định.
        """
        phong_kha_dung = []
        for p in self.ql.ds_phong.values():
            if ma_loai and p.ma_loai != ma_loai:
                continue
            kha_dung, _ = self.kiem_tra_phong_kha_dung(p.ma_phong, ngay_nhan, ngay_tra)
            if kha_dung:
                phong_kha_dung.append(p)
        return phong_kha_dung

    def tinh_gia_du_kien(self, ma_phong: str, ngay_nhan: str, ngay_tra: str) -> int:
        """
        Tính số tiền phòng dự kiến = số đêm lưu trú * đơn giá phòng.
        """
        phong = self.ql.ds_phong.get(ma_phong)
        if not phong:
            return 0
        so_ngay = tinh_so_ngay_o(ngay_nhan, ngay_tra)
        return so_ngay * phong.don_gia

    def tao_dat_phong(
        self,
        ma_khach_hang: str,
        ma_phong: str,
        ngay_nhan: str,
        ngay_tra: str,
        so_luong_khach: int = 1,
        tien_dat_coc: int = 0,
        ghi_chu: str = ""
    ) -> Tuple[bool, str, Optional[DatPhong]]:
        """
        Tạo mới một phiếu đặt phòng sau khi kiểm tra phòng khả dụng ngay trước khi lưu.
        """
        if ma_khach_hang not in self.ql.ds_khach_hang:
            return False, "Khách hàng không tồn tại trong hệ thống.", None

        if ma_phong not in self.ql.ds_phong:
            return False, "Phòng được chọn không hợp lệ.", None

        # Kiểm tra phòng khả dụng
        kha_dung, ly_do = self.kiem_tra_phong_kha_dung(ma_phong, ngay_nhan, ngay_tra)
        if not kha_dung:
            return False, ly_do, None

        if tien_dat_coc < 0:
            return False, "Tiền đặt cọc không được là số âm.", None

        gia_du_kien = self.tinh_gia_du_kien(ma_phong, ngay_nhan, ngay_tra)
        ma_dp = sinh_ma_tu_dong("DP", self.ql.ds_dat_phong.keys(), 3)

        dat_phong_moi = DatPhong(
            ma_dat_phong=ma_dp,
            ma_khach_hang=ma_khach_hang,
            ma_phong=ma_phong,
            ngay_nhan_du_kien=ngay_nhan,
            ngay_tra_du_kien=ngay_tra,
            so_luong_khach=int(so_luong_khach),
            gia_du_kien=gia_du_kien,
            tien_dat_coc=int(tien_dat_coc),
            trang_thai=TRANG_THAI_DP_DA_DAT,
            ghi_chu=ghi_chu.strip()
        )

        self.ql.ds_dat_phong[ma_dp] = dat_phong_moi
        self.ql.luu_dat_phong()
        return True, "Đặt phòng thành công!", dat_phong_moi

    def sua_dat_phong(
        self,
        ma_dat_phong: str,
        ma_phong: str,
        ngay_nhan: str,
        ngay_tra: str,
        so_luong_khach: int,
        tien_dat_coc: int,
        ghi_chu: str
    ) -> Tuple[bool, str]:
        """Sửa thông tin phiếu đặt phòng đang ở trạng thái 'da_dat'."""
        if ma_dat_phong not in self.ql.ds_dat_phong:
            return False, "Không tìm thấy phiếu đặt phòng."

        dp = self.ql.ds_dat_phong[ma_dat_phong]
        if dp.trang_thai != TRANG_THAI_DP_DA_DAT:
            return False, f"Không thể sửa phiếu đặt phòng đã '{dp.ten_trang_thai}'."

        kha_dung, ly_do = self.kiem_tra_phong_kha_dung(ma_phong, ngay_nhan, ngay_tra, ma_dat_phong_bo_qua=ma_dat_phong)
        if not kha_dung:
            return False, ly_do

        dp.ma_phong = ma_phong
        dp.ngay_nhan_du_kien = ngay_nhan
        dp.ngay_tra_du_kien = ngay_tra
        dp.so_luong_khach = int(so_luong_khach)
        dp.tien_dat_coc = int(tien_dat_coc)
        dp.gia_du_kien = self.tinh_gia_du_kien(ma_phong, ngay_nhan, ngay_tra)
        dp.ghi_chu = ghi_chu.strip()

        self.ql.luu_dat_phong()
        return True, "Cập nhật phiếu đặt phòng thành công!"

    def huy_dat_phong(self, ma_dat_phong: str, ly_do: str = "") -> Tuple[bool, str]:
        """Hủy phiếu đặt phòng (chuyển trạng thái sang 'da_huy')."""
        if ma_dat_phong not in self.ql.ds_dat_phong:
            return False, "Không tìm thấy phiếu đặt phòng."

        dp = self.ql.ds_dat_phong[ma_dat_phong]
        if dp.trang_thai != TRANG_THAI_DP_DA_DAT:
            return False, f"Không thể hủy phiếu ở trạng thái '{dp.ten_trang_thai}'."

        dp.trang_thai = TRANG_THAI_DP_DA_HUY
        if ly_do:
            dp.ghi_chu = (dp.ghi_chu + f" [Hủy: {ly_do}]").strip()

        self.ql.luu_dat_phong()
        return True, "Đã hủy phiếu đặt phòng thành công!"

    def tim_kiem_dat_phong(self, tu_khoa: str = "", trang_thai: str = "") -> List[DatPhong]:
        """
        Tìm kiếm phiếu đặt phòng theo mã đặt phòng, tên/SĐT khách hàng hoặc lọc trạng thái.
        """
        ket_qua = []
        tu_khoa_sach = tu_khoa.strip().lower()

        for dp in self.ql.ds_dat_phong.values():
            if trang_thai and dp.trang_thai != trang_thai:
                continue

            if tu_khoa_sach:
                khach = self.ql.ds_khach_hang.get(dp.ma_khach_hang)
                ten_khach = khach.ho_ten.lower() if khach else ""
                sdt = khach.so_dien_thoai if khach else ""

                if (
                    tu_khoa_sach not in dp.ma_dat_phong.lower()
                    and tu_khoa_sach not in dp.ma_phong.lower()
                    and tu_khoa_sach not in ten_khach
                    and tu_khoa_sach not in sdt
                ):
                    continue

            ket_qua.append(dp)

        return sorted(ket_qua, key=lambda x: x.ngay_nhan_du_kien, reverse=True)
