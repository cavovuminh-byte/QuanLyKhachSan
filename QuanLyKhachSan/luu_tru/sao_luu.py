"""
Module sao_luu: Quản lý tính năng sao lưu (Backup) và phục hồi (Restore)
toàn bộ cơ sở dữ liệu file text của hệ thống.
"""

import shutil
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List
from tien_ich.cau_hinh import THU_MUC_DU_LIEU, THU_MUC_SAO_LUU


class QuanLySaoLuu:
    """
    Lớp cung cấp các chức năng sao lưu dữ liệu sang thư mục riêng và khôi phục khi cần thiết.
    """

    @staticmethod
    def tao_ban_sao_luu(ghi_chu: str = "") -> Path:
        """
        Tạo một bản sao lưu toàn bộ các tệp dữ liệu .txt hiện có vào thư mục sao_luu/.

        Tham số:
            ghi_chu: Mô tả lý do sao lưu (ví dụ: 'truoc_khi_xoa_phong').

        Trả về:
            Đường dẫn thư mục chứa bản sao lưu vừa tạo.
        """
        THU_MUC_SAO_LUU.mkdir(parents=True, exist_ok=True)
        thoi_gian = datetime.now().strftime("%Y%m%d_%H%M%S")
        ten_thu_muc = f"backup_{thoi_gian}" + (f"_{ghi_chu}" if ghi_chu else "")
        thu_muc_dich = THU_MUC_SAO_LUU / ten_thu_muc
        thu_muc_dich.mkdir(parents=True, exist_ok=True)

        for tep in THU_MUC_DU_LIEU.glob("*.txt"):
            shutil.copy2(tep, thu_muc_dich / tep.name)

        return thu_muc_dich

    @staticmethod
    def lay_danh_sach_ban_sao_luu() -> List[Dict[str, Any]]:
        """
        Lấy danh sách các bản sao lưu hiện có trong thư mục sao_luu/.

        Trả về:
            Danh sách thông tin các bản sao lưu (tên thư mục, đường dẫn, số lượng tệp).
        """
        ket_qua = []
        if not THU_MUC_SAO_LUU.exists():
            return ket_qua

        for muc in sorted(THU_MUC_SAO_LUU.iterdir(), reverse=True):
            if muc.is_dir() and muc.name.startswith("backup_"):
                so_tep = len(list(muc.glob("*.txt")))
                ket_qua.append({
                    "ten": muc.name,
                    "duong_dan": muc,
                    "so_tep": so_tep
                })
        return ket_qua

    @staticmethod
    def khoi_phuc_tu_ban_sao(duong_dan_ban_sao: Path) -> bool:
        """
        Phục hồi dữ liệu từ một thư mục sao lưu đã chọn về thư mục dữ liệu chính.

        Tham số:
            duong_dan_ban_sao: Đường dẫn thư mục sao lưu cần phục hồi.

        Trả về:
            True nếu phục hồi thành công, False nếu có lỗi.
        """
        duong_dan = Path(duong_dan_ban_sao)
        if not duong_dan.exists() or not duong_dan.is_dir():
            return False

        # Sao lưu an toàn dữ liệu hiện tại trước khi ghi đè
        QuanLySaoLuu.tao_ban_sao_luu("truoc_khi_phuc_hoi")

        for tep in duong_dan.glob("*.txt"):
            shutil.copy2(tep, THU_MUC_DU_LIEU / tep.name)

        return True
