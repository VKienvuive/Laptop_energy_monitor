import os, re, subprocess, tempfile
from config import BANG_CONG_SUAT_CPU, trang_thai

def nhan_dien_cong_suat_cpu():  # Tra công suất tham chiếu theo hãng và hậu tố CPU.
    """Đọc tên CPU Windows và ước tính mức công suất theo hậu tố."""
    try:
        ten_cpu = subprocess.check_output(
            ["powershell", "-NoProfile", "-Command",
             "(Get-CimInstance Win32_Processor | Select-Object -First 1 -ExpandProperty Name)"],
            text=True, timeout=8, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
        ).strip()
    except (OSError, subprocess.SubprocessError, UnicodeError):
        return

    ten = ten_cpu.upper()
    if "AMD" in ten or "RYZEN" in ten:
        hang = "amd"
    else:
        hang = "intel" if "INTEL" in ten or "CORE" in ten else ""
    khop = re.search(r"\b\d{3,5}(HX|HS|HK|HQ|[YUVPH])\b", ten)
    if not khop and hang == "amd":
        khop = re.search(r"\bAI\s+\d+\s+(HX|HS|H)\s+\d{3}\b", ten)
    hau_to = khop.group(1) if khop else ""
    if not hau_to and hang == "intel" and re.search(r"\b\d{4}G[147]\b", ten):
        hau_to = "U"

    muc_cong_suat = BANG_CONG_SUAT_CPU.get(hang, {}).get(hau_to)
    trang_thai["cong_suat_tham_chieu"] = muc_cong_suat or 20

def quet_suc_khoe_pin():  # So sánh dung lượng sạc đầy với dung lượng thiết kế để tính sức khỏe pin.
    """Trả về bộ (dung_luong_thiet_ke, dung_luong_sac_day, ty_le_pin) từ báo cáo pin Windows."""
    tep_tam = os.path.join(tempfile.gettempdir(), "battery.xml")
    subprocess.run(["powercfg", "/batteryreport", "/xml", "/output", tep_tam], check=True,
                   capture_output=True, timeout=30, creationflags=0x08000000)
    with open(tep_tam, "rb") as tep:
        du_lieu_tho = tep.read()
    noi_dung_xml = du_lieu_tho.decode("utf-16" if du_lieu_tho[:2] == b"\xff\xfe" else "utf-8", "ignore")
    dung_luong_thiet_ke = int(re.search(r"<DesignCapacity>(\d+)", noi_dung_xml).group(1))
    dung_luong_sac_day = int(re.search(r"<FullChargeCapacity>(\d+)", noi_dung_xml).group(1))
    return dung_luong_thiet_ke, dung_luong_sac_day, dung_luong_sac_day / dung_luong_thiet_ke * 100
