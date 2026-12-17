import os, sys

THU_MUC_GOC = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))
TEP_CSDL = os.path.join(THU_MUC_GOC, "history.db")
DINH_DANG_TG = "%Y-%m-%d %H:%M:%S"
NGUONG_PIN_YEU = 20
NGUONG_NGAT_QUANG = 600

MAU_NEN_CHINH = "#542630"
MAU_NEN_TAB = "#3D1C25"
MAU_THE = "#713542"
MAU_CHU = "#FFF1F2"
MAU_SO_LON = "#FFFFFF"
MAU_NUT = "#C43D50"
PHONG_CHU = "Segoe UI"

BANG_CONG_SUAT_CPU = {
    "intel": {"Y": 4.5, "U": 28, "V": 28, "P": 45, "H": 45, "HK": 45, "HQ": 45, "HX": 55},
    "amd":   {"U": 28, "HS": 54, "H": 45, "HX": 55},
}

trang_thai = {
    "cong_suat_tdp": 45,
    "ten_cpu": "Chưa xác định",
    "da_canh_bao": False,
}
