"""
Module xu_ly_ngay: Xử lý các phép toán ngày tháng, tính số đêm lưu trú,
kiểm tra tính hợp lệ và chống trùng lặp thời gian đặt phòng.
"""

from datetime import datetime, date
from typing import Tuple


def lay_ngay_hien_tai_iso() -> str:
    """
    Lấy ngày hiện tại theo định dạng ISO (YYYY-MM-DD).

    Trả về:
        Chuỗi ngày hiện tại (ví dụ: "2026-10-23").
    """
    return date.today().strftime("%Y-%m-%d")


def lay_thoi_gian_hien_tai_iso() -> str:
    """
    Lấy ngày giờ hiện tại theo định dạng chuẩn "YYYY-MM-DD HH:MM:SS".

    Trả về:
        Chuỗi ngày giờ hiện tại (ví dụ: "2026-10-23 14:30:00").
    """
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def chuyen_chuoi_sang_date(ngay_iso: str) -> date:
    """
    Chuyển chuỗi ISO 'YYYY-MM-DD' thành đối tượng date.

    Tham số:
        ngay_iso: Chuỗi ngày 'YYYY-MM-DD'.

    Trả về:
        Đối tượng date.
    """
    return datetime.strptime(ngay_iso[:10], "%Y-%m-%d").date()


def tinh_so_ngay_o(ngay_nhan_iso: str, ngay_tra_iso: str) -> int:
    """
    Tính số ngày/đêm lưu trú giữa ngày nhận và ngày trả.
    Quy tắc nghiệp vụ: Nếu ngày trả trùng ngày nhận hoặc chênh lệch 0, tính tối thiểu 1 ngày.

    Tham số:
        ngay_nhan_iso: Ngày nhận phòng dự kiến hoặc thực tế ('YYYY-MM-DD').
        ngay_tra_iso: Ngày trả phòng dự kiến hoặc thực tế ('YYYY-MM-DD').

    Trả về:
        Số đêm/ngày lưu trú (tối thiểu 1).
    """
    d_nhan = chuyen_chuoi_sang_date(ngay_nhan_iso)
    d_tra = chuyen_chuoi_sang_date(ngay_tra_iso)
    so_ngay = (d_tra - d_nhan).days
    return max(1, so_ngay)


def kiem_tra_ngay_hop_le_dat_phong(ngay_nhan_iso: str, ngay_tra_iso: str) -> Tuple[bool, str]:
    """
    Kiểm tra tính hợp lệ của khoảng thời gian đặt phòng.
    Quy tắc: Ngày trả phải sau ngày nhận.

    Tham số:
        ngay_nhan_iso: Chuỗi ngày nhận 'YYYY-MM-DD'.
        ngay_tra_iso: Chuỗi ngày trả 'YYYY-MM-DD'.

    Trả về:
        Tuple (HopLe: bool, ThongBaoLoi: str).
    """
    try:
        d_nhan = chuyen_chuoi_sang_date(ngay_nhan_iso)
        d_tra = chuyen_chuoi_sang_date(ngay_tra_iso)
    except (ValueError, TypeError):
        return False, "Định dạng ngày không hợp lệ (yêu cầu YYYY-MM-DD)."

    if d_tra <= d_nhan:
        return False, "Ngày trả phòng phải sau ngày nhận phòng ít nhất 1 ngày."

    return True, ""


def kiem_tra_chong_lan(nhan1_iso: str, tra1_iso: str, nhan2_iso: str, tra2_iso: str) -> bool:
    """
    Kiểm tra hai khoảng thời gian lưu trú có bị chồng lấn hay không.
    Hai khoảng [A, B) và [C, D) chồng lấn khi: max(A, C) < min(B, D).
    Chú ý: Khách trả phòng lúc 12:00 ngày D và khách sau nhận phòng lúc 14:00 ngày D
    không bị coi là chồng lấn (tức là tra1 == nhan2 thì không trùng).

    Tham số:
        nhan1_iso: Ngày nhận của khoảng 1 ('YYYY-MM-DD').
        tra1_iso: Ngày trả của khoảng 1 ('YYYY-MM-DD').
        nhan2_iso: Ngày nhận của khoảng 2 ('YYYY-MM-DD').
        tra2_iso: Ngày trả của khoảng 2 ('YYYY-MM-DD').

    Trả về:
        True nếu bị chồng lấn (trùng lịch), False nếu không trùng.
    """
    d_nhan1 = chuyen_chuoi_sang_date(nhan1_iso)
    d_tra1 = chuyen_chuoi_sang_date(tra1_iso)
    d_nhan2 = chuyen_chuoi_sang_date(nhan2_iso)
    d_tra2 = chuyen_chuoi_sang_date(tra2_iso)

    return max(d_nhan1, d_nhan2) < min(d_tra1, d_tra2)
