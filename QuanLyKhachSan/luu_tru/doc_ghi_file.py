"""
Module doc_ghi_file: Xử lý đọc và ghi file an toàn dưới định dạng JSON với cấu trúc bọc {"version": 1, "data": [...]}.
Sử dụng kỹ thuật ghi file tạm và os.replace() để đảm bảo tính nguyên tử (atomic write).
Xử lý phát hiện file lỗi mà không ghi đè dữ liệu rỗng.
"""

import json
import os
import shutil
import threading
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


class FileStorageError(Exception):
    """Ngoại lệ riêng cho các lỗi đọc/ghi tệp lưu trữ."""
    pass


class SafeJSONFile:
    """
    Lớp quản lý thao tác đọc/ghi file an toàn theo định dạng JSON bọc trong file .txt.
    Mỗi file có cấu trúc chuẩn:
    {
        "version": 1,
        "data": [...]
    }
    """

    _khoa_ghi = threading.Lock()

    def __init__(self, duong_dan_file: Path, phien_ban_mac_dinh: int = 1):
        """
        Khởi tạo đối tượng SafeJSONFile.

        Tham số:
            duong_dan_file: Đường dẫn tệp .txt lưu trữ dữ liệu.
            phien_ban_mac_dinh: Phiên bản cấu trúc dữ liệu (mặc định là 1).
        """
        self.duong_dan = Path(duong_dan_file)
        self.phien_ban_mac_dinh = phien_ban_mac_dinh

    def doc_du_lieu(self) -> List[Dict[str, Any]]:
        """
        Đọc danh sách dữ liệu từ tệp .txt chứa JSON.

        Trả về:
            Danh sách các dictionary dữ liệu. Nếu tệp chưa tồn tại, trả về danh sách rỗng.

        Ngoại lệ:
            FileStorageError: Khi file bị lỗi cú pháp JSON hoặc lỗi đọc, tự động sao lưu bản lỗi.
        """
        if not self.duong_dan.exists():
            return []

        try:
            with open(self.duong_dan, "r", encoding="utf-8") as f:
                noi_dung = f.read().strip()
                if not noi_dung:
                    return []
                du_lieu_json = json.loads(noi_dung)

            if isinstance(du_lieu_json, dict) and "data" in du_lieu_json:
                return du_lieu_json["data"]
            elif isinstance(du_lieu_json, list):
                # Hỗ trợ dự phòng nếu file lưu danh sách trực tiếp
                return du_lieu_json
            else:
                return []

        except json.JSONDecodeError as e:
            # Khi tệp JSON bị hỏng, tuyệt đối không tự ý xóa hay ghi đè dữ liệu rỗng
            thoi_gian_sao_luu = datetime.now().strftime("%Y%m%d_%H%M%S")
            ten_file_loi = self.duong_dan.with_suffix(f".loi_{thoi_gian_sao_luu}.bak")
            shutil.copy2(self.duong_dan, ten_file_loi)
            thong_bao = (
                f"Lỗi phân tích cú pháp JSON trong tệp '{self.duong_dan.name}' tại dòng {e.lineno}: {e.msg}. "
                f"Bản sao lưu tệp lỗi đã được lưu tại '{ten_file_loi.name}'. Hệ thống từ chối ghi đè dữ liệu rỗng."
            )
            raise FileStorageError(thong_bao) from e
        except Exception as e:
            raise FileStorageError(f"Không thể đọc tệp '{self.duong_dan.name}': {str(e)}") from e

    def ghi_du_lieu(self, danh_sach_du_lieu: List[Dict[str, Any]]) -> None:
        """
        Ghi danh sách dữ liệu vào tệp theo nguyên lý Atomic Write:
        1. Ghi vào file tạm (.tmp) cùng thư mục.
        2. Ép flush dữ liệu xuống đĩa cứng (os.fsync).
        3. Dùng os.replace() để thay thế nguyên tử file cũ bằng file tạm.

        Tham số:
            danh_sach_du_lieu: Danh sách các dictionary cần lưu trữ.
        """
        with self._khoa_ghi:
            # Đảm bảo thư mục cha tồn tại
            self.duong_dan.parent.mkdir(parents=True, exist_ok=True)

            file_tam = self.duong_dan.with_suffix(".tmp")
            cau_truc_luu = {
                "version": self.phien_ban_mac_dinh,
                "data": danh_sach_du_lieu
            }

            try:
                with open(file_tam, "w", encoding="utf-8") as f:
                    json.dump(cau_truc_luu, f, ensure_ascii=False, indent=2)
                    f.flush()
                    os.fsync(f.fileno())

                # Thay thế an toàn
                os.replace(file_tam, self.duong_dan)
            except Exception as e:
                if file_tam.exists():
                    try:
                        file_tam.unlink()
                    except OSError:
                        pass
                raise FileStorageError(f"Ghi tệp an toàn thất bại '{self.duong_dan.name}': {str(e)}") from e
