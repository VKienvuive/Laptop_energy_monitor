import tkinter as tk
from tkinter import ttk, messagebox
import psutil

from config import (MAU_NEN_CHINH, MAU_NEN_TAB, MAU_PHU, NGUONG_PIN_YEU,
                    MUC_NEN_CONG_SUAT, trang_thai)
from database import khoi_tao_csdl, ghi_dong
from hardware import nhan_dien_cong_suat_cpu
from tabs import (dung_the_giam_sat, cap_nhat_giam_sat, dung_the_suc_khoe,
                  dung_the_lich_su, dung_the_thong_ke)
from ui_widgets import tao_nhan

def doc_cam_bien():  # Đọc pin, CPU và RAM mỗi 2 giây, cập nhật giao diện và cảnh báo khi pin yếu.
    cua_so.after(2000, doc_cam_bien)
    pin = psutil.sensors_battery()
    cpu = psutil.cpu_percent()
    co_pin = trang_thai["co_pin"] = pin is not None
    tham_chieu = max(trang_thai["cong_suat_tham_chieu"], MUC_NEN_CONG_SUAT)
    trang_thai["cong_suat"] = round(
        MUC_NEN_CONG_SUAT + cpu / 100 * (tham_chieu - MUC_NEN_CONG_SUAT), 1)
    trang_thai["phan_tram"] = round(pin.percent, 1) if pin else 0
    trang_thai["dang_sac"] = co_pin and pin.power_plugged is not False
    pin_yeu = co_pin and not trang_thai["dang_sac"] and trang_thai["phan_tram"] <= NGUONG_PIN_YEU

    if not co_pin:
        chu_trang_thai = con_lai = "Không có pin"
    elif trang_thai["dang_sac"]:
        chu_trang_thai, con_lai = "⚡ Đang cắm sạc", "Đang cắm sạc"
    else:
        chu_trang_thai = "🔋 Đang dùng pin"
        gio, phut = divmod(pin.secsleft // 60, 60)
        if gio > 24 or gio < 0 : con_lai = "Đang tính..."
        else : con_lai = f"{gio}h {phut}m"
    cap_nhat_giam_sat(con_lai, cpu, psutil.virtual_memory().percent, pin_yeu)
    nhan_trang_thai.config(text=chu_trang_thai)

    canh_bao_dau = pin_yeu and not trang_thai["da_canh_bao"]
    trang_thai["da_canh_bao"] = pin_yeu
    if canh_bao_dau:
        messagebox.showwarning("Pin yếu", f"Pin còn {trang_thai['phan_tram']:g}%, hãy cắm sạc!")

def ghi_dinh_ky():  # Ghi lịch sử mỗi 10 giây nếu máy nhận diện được pin.
    cua_so.after(10000, ghi_dinh_ky)
    if trang_thai["co_pin"]:
        ghi_dong(trang_thai["phan_tram"], trang_thai["cong_suat"], trang_thai["dang_sac"])

def chay_ung_dung():  # Khởi tạo cơ sở dữ liệu, tạo cửa sổ và bắt đầu theo dõi.
    global cua_so, nhan_trang_thai
    psutil.cpu_percent()  # lần gọi đầu luôn trả 0,0; gọi sớm để mẫu đầu tiên đúng
    nhan_dien_cong_suat_cpu()
    khoi_tao_csdl()
    cua_so = tk.Tk()
    cua_so.title("Laptop Energy Monitor")
    cua_so.geometry(f"1000x{min(820, cua_so.winfo_screenheight() - 80)}")
    cua_so.configure(bg=MAU_NEN_CHINH)

    ttk.Style(cua_so).theme_use("clam")
    thanh_tieu_de = tk.Frame(cua_so, bg=MAU_NEN_CHINH)
    thanh_tieu_de.pack(fill="x", padx=20, pady=12)
    tao_nhan(thanh_tieu_de, "⚡ Giám sát & phân tích điện năng", 16, "white", True, side="left")
    nhan_trang_thai = tao_nhan(thanh_tieu_de, "", 11, MAU_PHU, True, side="right")

    khung_tab = ttk.Notebook(cua_so)
    khung_tab.pack(fill="both", expand=True, padx=12, pady=(0, 12))
    for ten_tab, ham_dung_tab in (
        ("⚡ Giám sát", dung_the_giam_sat),
        ("🔋 Sức khỏe pin", dung_the_suc_khoe),
        ("📋 Lịch sử", dung_the_lich_su),
        ("📈 Thống kê", dung_the_thong_ke)
    ):
        trang_tab = tk.Frame(khung_tab, bg=MAU_NEN_TAB)
        khung_tab.add(trang_tab, text=ten_tab)
        ham_dung_tab(trang_tab)
    doc_cam_bien()
    ghi_dinh_ky()
    cua_so.mainloop()

if __name__ == "__main__":
    chay_ung_dung()
