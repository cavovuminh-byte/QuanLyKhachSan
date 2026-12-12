"""
Module cau_hinh: Quản lý các hằng số, đường dẫn và cấu hình toàn hệ thống.
"""

from pathlib import Path

# Đường dẫn thư mục gốc của dự án
THU_MUC_GOC = Path(__file__).resolve().parent.parent

# Các đường dẫn thư mục con
THU_MUC_DU_LIEU = THU_MUC_GOC / "du_lieu"
THU_MUC_SAO_LUU = THU_MUC_GOC / "sao_luu"
THU_MUC_BAO_CAO = THU_MUC_GOC / "bao_cao"
THU_MUC_TAI_NGUYEN = THU_MUC_GOC / "tai_nguyen"
THU_MUC_HINH_ANH = THU_MUC_TAI_NGUYEN / "hinh_anh"

# Đảm bảo các thư mục cần thiết luôn tồn tại
for thu_muc in [THU_MUC_DU_LIEU, THU_MUC_SAO_LUU, THU_MUC_BAO_CAO, THU_MUC_TAI_NGUYEN]:
    thu_muc.mkdir(parents=True, exist_ok=True)

# Tên ứng dụng và phiên bản
TEN_UNG_DUNG = "HỆ THỐNG QUẢN LÝ KHÁCH SẠN"
PHIEN_BAN = "1.0.0"

# Cấu hình giao diện CustomTkinter
THEME_GIAO_DIEN = "blue"  # "blue", "green", "dark-blue"
CHE_DO_GIAO_DIEN = "light"  # "light", "dark", "system"

# Trạng thái phòng
TRANG_THAI_PHONG_TRONG = "trong"
TRANG_THAI_PHONG_DANG_SU_DUNG = "dang_su_dung"
TRANG_THAI_PHONG_CAN_VE_SINH = "can_ve_sinh"
TRANG_THAI_PHONG_BAO_TRI = "bao_tri"

TEN_TRANG_THAI_PHONG = {
    TRANG_THAI_PHONG_TRONG: "Trống, sẵn sàng",
    TRANG_THAI_PHONG_DANG_SU_DUNG: "Đang sử dụng",
    TRANG_THAI_PHONG_CAN_VE_SINH: "Cần vệ sinh",
    TRANG_THAI_PHONG_BAO_TRI: "Đang bảo trì",
}

# Màu sắc hiển thị trạng thái phòng
MAU_TRANG_THAI_PHONG = {
    TRANG_THAI_PHONG_TRONG: "#2ECC71",       # Xanh lá
    TRANG_THAI_PHONG_DANG_SU_DUNG: "#E74C3C", # Đỏ
    TRANG_THAI_PHONG_CAN_VE_SINH: "#F39C12",  # Cam
    TRANG_THAI_PHONG_BAO_TRI: "#95A5A6",      # Xám
}

# Trạng thái đặt phòng
TRANG_THAI_DP_DA_DAT = "da_dat"
TRANG_THAI_DP_DA_NHAN = "da_nhan"
TRANG_THAI_DP_DA_TRA = "da_tra"
TRANG_THAI_DP_DA_HUY = "da_huy"

TEN_TRANG_THAI_DP = {
    TRANG_THAI_DP_DA_DAT: "Đã đặt (chờ nhận)",
    TRANG_THAI_DP_DA_NHAN: "Đã nhận phòng",
    TRANG_THAI_DP_DA_TRA: "Đã trả phòng",
    TRANG_THAI_DP_DA_HUY: "Đã hủy",
}

# Trạng thái lưu trú
TRANG_THAI_LT_DANG_O = "dang_o"
TRANG_THAI_LT_DA_TRA = "da_tra"

TEN_TRANG_THAI_LT = {
    TRANG_THAI_LT_DANG_O: "Đang lưu trú",
    TRANG_THAI_LT_DA_TRA: "Đã trả phòng",
}

# Trạng thái hóa đơn
TRANG_THAI_HD_CHUA_TT = "chua_thanh_toan"
TRANG_THAI_HD_MOT_PHAN = "da_thanh_toan_mot_phan"
TRANG_THAI_HD_DA_TT = "da_thanh_toan"

TEN_TRANG_THAI_HD = {
    TRANG_THAI_HD_CHUA_TT: "Chưa thanh toán",
    TRANG_THAI_HD_MOT_PHAN: "Thanh toán một phần",
    TRANG_THAI_HD_DA_TT: "Đã thanh toán đủ",
}

# Phân quyền người dùng
VAI_TRO_ADMIN = "Admin"
VAI_TRO_NHAN_VIEN = "Nhân viên"

# Trạng thái nhân viên
TRANG_THAI_NV_DANG_LAM = "dang_lam"
TRANG_THAI_NV_NGHI_VIEC = "nghi_viec"

TEN_TRANG_THAI_NV = {
    TRANG_THAI_NV_DANG_LAM: "Đang làm việc",
    TRANG_THAI_NV_NGHI_VIEC: "Đã nghỉ việc",
}
