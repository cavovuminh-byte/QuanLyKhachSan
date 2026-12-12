"""
Module dinh_dang: Cung cấp các hàm định dạng tiền tệ, ngày giờ và chuỗi hiển thị.
"""

from datetime import datetime
from typing import Union


def dinh_dang_tien(so_tien: Union[int, float]) -> str:
    """
    Định dạng số tiền theo chuẩn tiền tệ Việt Nam (VNĐ).

    Tham số:
        so_tien: Số tiền cần định dạng (số nguyên hoặc số thực).

    Trả về:
        Chuỗi tiền tệ đã định dạng, ví dụ: "1.500.000 VNĐ".
    """
    try:
        so_tien_nguyen = int(round(float(so_tien)))
        chuoi_so = f"{so_tien_nguyen:,}".replace(",", ".")
        return f"{chuoi_so} VNĐ"
    except (ValueError, TypeError):
        return "0 VNĐ"


def chuyen_chuoi_sang_tien(chuoi_tien: str) -> int:
    """
    Chuyển chuỗi định dạng tiền tệ thành số nguyên.

    Tham số:
        chuoi_tien: Chuỗi chứa số tiền (ví dụ: "1.500.000 VNĐ" hoặc "1500000").

    Trả về:
        Số nguyên tiền tệ.
    """
    if not chuoi_tien:
        return 0
    ky_tu_so = "".join(ch for ch in str(chuoi_tien) if ch.isdigit())
    return int(ky_tu_so) if ky_tu_so else 0


def dinh_dang_ngay_hien_thi(ngay_iso: str) -> str:
    """
    Chuyển ngày định dạng ISO (YYYY-MM-DD) sang định dạng hiển thị Việt Nam (DD/MM/YYYY).

    Tham số:
        ngay_iso: Chuỗi ngày định dạng "YYYY-MM-DD".

    Trả về:
        Chuỗi ngày định dạng "DD/MM/YYYY". Nếu không hợp lệ trả về chuỗi gốc.
    """
    if not ngay_iso:
        return ""
    try:
        dt = datetime.strptime(ngay_iso[:10], "%Y-%m-%d")
        return dt.strftime("%d/%m/%Y")
    except ValueError:
        return str(ngay_iso)


def chuyen_ngay_hien_thi_sang_iso(ngay_vn: str) -> str:
    """
    Chuyển ngày định dạng hiển thị Việt Nam (DD/MM/YYYY) sang định dạng ISO (YYYY-MM-DD).

    Tham số:
        ngay_vn: Chuỗi ngày "DD/MM/YYYY".

    Trả về:
        Chuỗi ngày "YYYY-MM-DD". Nếu không hợp lệ trả về chuỗi rỗng.
    """
    if not ngay_vn:
        return ""
    try:
        dt = datetime.strptime(ngay_vn.strip(), "%d/%m/%Y")
        return dt.strftime("%Y-%m-%d")
    except ValueError:
        return ""


def dinh_dang_gio_hien_thi(gio_iso: str) -> str:
    """
    Chuyển thời gian ISO hoặc chuỗi thời gian sang định dạng "DD/MM/YYYY HH:MM:SS".

    Tham số:
        gio_iso: Chuỗi thời gian chuẩn ISO (ví dụ: "2026-10-23T14:30:00" hoặc "2026-10-23 14:30:00").

    Trả về:
        Chuỗi hiển thị thân thiện "DD/MM/YYYY HH:MM:SS".
    """
    if not gio_iso:
        return ""
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            dt = datetime.strptime(gio_iso[:19], fmt)
            return dt.strftime("%d/%m/%Y %H:%M:%S")
        except ValueError:
            continue
    return str(gio_iso)


def chuan_hoa_ho_ten(ho_ten: str) -> str:
    """
    Chuẩn hóa viết hoa các chữ cái đầu của mỗi từ trong họ tên.

    Tham số:
        ho_ten: Chuỗi họ tên thô nhập từ người dùng.

    Trả về:
        Chuỗi họ tên đã được chuẩn hóa (ví dụ: "nguyen van a" -> "Nguyễn Văn A").
    """
    if not ho_ten:
        return ""
    tu_danh_sach = ho_ten.strip().split()
    return " ".join(t.capitalize() for t in tu_danh_sach)
