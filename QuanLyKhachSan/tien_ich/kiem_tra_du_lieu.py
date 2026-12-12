"""
Module kiem_tra_du_lieu: Kiểm tra tính hợp lệ của số điện thoại, email,
CCCD/hộ chiếu, và các trường dữ liệu bắt buộc trước khi lưu vào hệ thống.
"""

import re
from typing import Tuple, Union


def kiem_tra_so_dien_thoai(sdt: str) -> bool:
    """
    Kiểm tra số điện thoại có đúng định dạng Việt Nam (10 chữ số, bắt đầu bằng 0).

    Tham số:
        sdt: Chuỗi số điện thoại.

    Trả về:
        True nếu hợp lệ, False nếu không hợp lệ.
    """
    if not sdt:
        return False
    sdt_sach = str(sdt).strip()
    return bool(re.match(r"^0\d{9}$", sdt_sach))


def kiem_tra_email(email: str) -> bool:
    """
    Kiểm tra định dạng email theo chuẩn cơ bản.

    Tham số:
        email: Chuỗi địa chỉ email.

    Trả về:
        True nếu đúng định dạng email, False nếu không hợp lệ.
    """
    if not email:
        return False
    mau = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return bool(re.match(mau, str(email).strip()))


def kiem_tra_cccd(cccd: str) -> bool:
    """
    Kiểm tra số CCCD/CMND hoặc Hộ chiếu.
    CCCD Việt Nam gồm 12 chữ số; CMND cũ gồm 9 chữ số; hoặc chuỗi ký tự hộ chiếu 8-12 ký tự.

    Tham số:
        cccd: Chuỗi số giấy tờ tùy thân.

    Trả về:
        True nếu hợp lệ, False nếu không hợp lệ.
    """
    if not cccd:
        return False
    chuoi = str(cccd).strip()
    # 9 chữ số (CMND cũ), 12 chữ số (CCCD mới) hoặc ký tự hộ chiếu (chữ + số, 8-12 ký tự)
    if re.match(r"^\d{9}$", chuoi) or re.match(r"^\d{12}$", chuoi):
        return True
    if re.match(r"^[A-Z0-9]{8,12}$", chuoi.upper()):
        return True
    return False


def kiem_tra_khong_rong(gia_tri: str, ten_truong: str) -> Tuple[bool, str]:
    """
    Kiểm tra một trường bắt buộc có bị bỏ trống hay không.

    Tham số:
        gia_tri: Giá trị nhập vào.
        ten_truong: Tên trường dùng để hiển thị thông báo lỗi.

    Trả về:
        Tuple (HopLe: bool, ThongBao: str).
    """
    if gia_tri is None or str(gia_tri).strip() == "":
        return False, f"Trường '{ten_truong}' không được để trống."
    return True, ""


def kiem_tra_so_nguyen_duong(
    gia_tri: Union[str, int], ten_truong: str, cho_phep_bang_khong: bool = False
) -> Tuple[bool, str, int]:
    """
    Kiểm tra giá trị có phải là số nguyên không âm hoặc dương hay không.

    Tham số:
        gia_tri: Chuỗi hoặc số cần kiểm tra.
        ten_truong: Tên trường kiểm tra.
        cho_phep_bang_khong: True nếu chấp nhận giá trị 0.

    Trả về:
        Tuple (HopLe: bool, ThongBao: str, GiaTriSo: int).
    """
    try:
        so = int(gia_tri)
        if cho_phep_bang_khong and so < 0:
            return False, f"Trường '{ten_truong}' phải là số lớn hơn hoặc bằng 0.", 0
        if not cho_phep_bang_khong and so <= 0:
            return False, f"Trường '{ten_truong}' phải là số nguyên dương (> 0).", 0
        return True, "", so
    except (ValueError, TypeError):
        return False, f"Trường '{ten_truong}' phải là số nguyên hợp lệ.", 0
