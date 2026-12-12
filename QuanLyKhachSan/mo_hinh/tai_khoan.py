"""
Module tai_khoan: Định nghĩa lớp TaiKhoan bảo mật mật khẩu bằng thuật toán PBKDF2-HMAC kèm salt riêng.
Tuyệt đối không lưu mật khẩu dạng văn bản thuần và hỗ trợ phân quyền Admin/Nhân viên.
"""

import hashlib
import hmac
import secrets
from typing import Any, Dict
from tien_ich.cau_hinh import VAI_TRO_NHAN_VIEN


class TaiKhoan:
    """
    Lớp biểu diễn tài khoản người dùng đăng nhập hệ thống.

    Thuộc tính:
        ma_tai_khoan: Mã tài khoản duy nhất (ví dụ: TK001).
        ten_dang_nhap: Tên đăng nhập vào phần mềm.
        mat_khau_hash: Chuỗi băm mã hóa mật khẩu (PBKDF2-HMAC-SHA256).
        salt: Chuỗi muối ngẫu nhiên riêng cho từng tài khoản để chống tấn công Rainbow table.
        vai_tro: Quyền hạn trong hệ thống ("Admin" hoặc "Nhân viên").
        ma_nhan_vien: Liên kết tới mã nhân viên tương ứng (ví dụ: NV001).
        trang_thai: Trạng thái kích hoạt (True: đang hoạt động, False: bị khóa).
    """

    def __init__(
        self,
        ma_tai_khoan: str,
        ten_dang_nhap: str,
        mat_khau_hash: str = "",
        salt: str = "",
        vai_tro: str = VAI_TRO_NHAN_VIEN,
        ma_nhan_vien: str = "",
        trang_thai: bool = True
    ):
        self.ma_tai_khoan = str(ma_tai_khoan).strip()
        self.ten_dang_nhap = str(ten_dang_nhap).strip().lower()
        self.mat_khau_hash = str(mat_khau_hash).strip()
        self.salt = str(salt).strip()
        self.vai_tro = str(vai_tro).strip() or VAI_TRO_NHAN_VIEN
        self.ma_nhan_vien = str(ma_nhan_vien).strip()
        self.trang_thai = bool(trang_thai)

    @staticmethod
    def _bam_mat_khau(mat_khau: str, salt: str) -> str:
        """
        Băm mật khẩu sử dụng thuật toán PBKDF2-HMAC-SHA256 với 100.000 vòng lặp.

        Tham số:
            mat_khau: Mật khẩu dạng chuỗi thuần người dùng nhập.
            salt: Chuỗi muối ngẫu nhiên (dạng hex).

        Trả về:
            Chuỗi hex đại diện cho kết quả băm mật khẩu.
        """
        mat_khau_bytes = mat_khau.encode("utf-8")
        salt_bytes = bytes.fromhex(salt)
        bam = hashlib.pbkdf2_hmac("sha256", mat_khau_bytes, salt_bytes, 100000)
        return bam.hex()

    def dat_mat_khau(self, mat_khau_moi: str) -> None:
        """
        Tạo salt mới và lưu trữ chuỗi băm của mật khẩu mới.

        Tham số:
            mat_khau_moi: Mật khẩu mới bằng văn bản thuần.
        """
        self.salt = secrets.token_hex(16)
        self.mat_khau_hash = self._bam_mat_khau(mat_khau_moi, self.salt)

    def kiem_tra_mat_khau(self, mat_khau_nhap: str) -> bool:
        """
        Kiểm tra mật khẩu nhập vào có khớp với mật khẩu đã lưu không.

        Tham số:
            mat_khau_nhap: Mật khẩu người dùng nhập khi đăng nhập.

        Trả về:
            True nếu mật khẩu đúng, False nếu sai.
        """
        if not self.salt or not self.mat_khau_hash:
            return False
        bam_thu = self._bam_mat_khau(mat_khau_nhap, self.salt)
        return hmac.compare_digest(bam_thu, self.mat_khau_hash)

    def to_dict(self) -> Dict[str, Any]:
        """Chuyển đổi thành Dictionary để lưu JSON."""
        return {
            "ma_tai_khoan": self.ma_tai_khoan,
            "ten_dang_nhap": self.ten_dang_nhap,
            "mat_khau_hash": self.mat_khau_hash,
            "salt": self.salt,
            "vai_tro": self.vai_tro,
            "ma_nhan_vien": self.ma_nhan_vien,
            "trang_thai": self.trang_thai
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TaiKhoan":
        """Khởi tạo đối tượng TaiKhoan từ Dictionary."""
        return cls(
            ma_tai_khoan=data.get("ma_tai_khoan", ""),
            ten_dang_nhap=data.get("ten_dang_nhap", ""),
            mat_khau_hash=data.get("mat_khau_hash", ""),
            salt=data.get("salt", ""),
            vai_tro=data.get("vai_tro", VAI_TRO_NHAN_VIEN),
            ma_nhan_vien=data.get("ma_nhan_vien", ""),
            trang_thai=bool(data.get("trang_thai", True))
        )

    def __repr__(self) -> str:
        return f"<TaiKhoan ma='{self.ma_tai_khoan}' user='{self.ten_dang_nhap}' vai_tro='{self.vai_tro}'>"
