"""
Module tao_ma: Cung cấp thuật toán tự động sinh mã định danh duy nhất
theo tiền tố quy định (VD: KH001, DP001, HD001).
"""

import re
from typing import Iterable


def sinh_ma_tu_dong(tien_to: str, danh_sach_ma_hien_tai: Iterable[str], do_dai_so: int = 3) -> str:
    """
    Sinh mã tự động tăng dần dựa trên danh sách các mã hiện có trong hệ thống.

    Thuật toán:
        1. Tìm tất cả các mã có định dạng `<tien_to><số>`.
        2. Trích xuất phần số lớn nhất.
        3. Tăng số lớn nhất lên 1 và định dạng bù 0 theo `do_dai_so`.

    Tham số:
        tien_to: Tiền tố của mã (ví dụ: "KH", "P", "HD").
        danh_sach_ma_hien_tai: Tập hợp hoặc danh sách các mã đang có.
        do_dai_so: Số chữ số tối thiểu sau tiền tố (mặc định là 3: 001, 002,...).

    Trả về:
        Mã mới duy nhất (ví dụ: "KH006").
    """
    mau_so = re.compile(rf"^{re.escape(tien_to)}(\d+)$")
    so_lon_nhat = 0

    for ma in danh_sach_ma_hien_tai:
        if not ma:
            continue
        khop = mau_so.match(str(ma).strip())
        if khop:
            try:
                so = int(khop.group(1))
                if so > so_lon_nhat:
                    so_lon_nhat = so
            except ValueError:
                continue

    so_moi = so_lon_nhat + 1
    return f"{tien_to}{so_moi:0{do_dai_so}d}"
