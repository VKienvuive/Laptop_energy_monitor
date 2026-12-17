import tkinter as tk
from tkinter import ttk, messagebox
import psutil

from config import MAU_NEN_CHINH, MAU_NEN_TAB, NGUONG_PIN_YEU, trang_thai
from database import init_db, log_row
from hardware import detect_cpu_power
from tabs import (build_monitor, update_monitor, build_health,
                  build_history, build_stats)
from ui_widgets import label

def tick():
    cua_so.after(2000, tick)
    pin = psutil.sensors_battery()
    cpu = psutil.cpu_percent()
    co_pin = trang_thai["co_pin"] = pin is not None
    trang_thai["cong_suat"] = round(8 + cpu / 100 * (trang_thai["cong_suat_tdp"] - 8), 1)
    trang_thai["phan_tram"] = round(pin.percent, 1) if pin else 0
    trang_thai["dang_sac"] = co_pin and pin.power_plugged is not False
    pin_yeu = co_pin and not trang_thai["dang_sac"] and trang_thai["phan_tram"] <= NGUONG_PIN_YEU

    if not co_pin:
        status = con_lai = "Không có pin"
    elif trang_thai["dang_sac"]:
        status, con_lai = "⚡ Đang cắm sạc", "Đang cắm sạc"
    else:
        status = "🔋 Đang dùng pin"
        gio, phut = divmod(pin.secsleft // 60, 60)
        con_lai = f"{gio}h {phut}m" if pin.secsleft > 0 else "Đang tính..."
    update_monitor(con_lai, cpu, psutil.virtual_memory().percent, pin_yeu)
    nhan_trang_thai.config(text=status)

    canh_bao_dau = pin_yeu and not trang_thai["da_canh_bao"]
    trang_thai["da_canh_bao"] = pin_yeu
    if canh_bao_dau:
        messagebox.showwarning("Pin yếu", f"Pin còn {trang_thai['phan_tram']:g}%, hãy cắm sạc!")

def log():
    cua_so.after(10000, log)
    if trang_thai["co_pin"]:
        log_row(trang_thai["phan_tram"], trang_thai["cong_suat"], trang_thai["dang_sac"])

def main():
    global cua_so, nhan_trang_thai
    detect_cpu_power()
    init_db()
    cua_so = tk.Tk()
    cua_so.title("Laptop Energy Monitor")
    cua_so.geometry(f"1000x{min(820, cua_so.winfo_screenheight() - 80)}")
    cua_so.configure(bg=MAU_NEN_CHINH)

    ttk.Style(cua_so).theme_use("clam")
    thanh_tieu_de = tk.Frame(cua_so, bg=MAU_NEN_CHINH)
    thanh_tieu_de.pack(fill="x", padx=20, pady=12)
    label(thanh_tieu_de, "⚡ Giám sát & phân tích điện năng", 16, "white", True, side="left")
    nhan_trang_thai = label(thanh_tieu_de, "", 11, "#93c5fd", True, side="right")
    cpu_info = f"CPU: {trang_thai['ten_cpu']} | {trang_thai['quy_tac_cpu']}"
    label(cua_so, cpu_info, 9, "#93c5fd", padx=22, pady=(0, 6))

    khung_tab = ttk.Notebook(cua_so)
    khung_tab.pack(fill="both", expand=True, padx=12, pady=(0, 12))
    for ten_tab, ham_dung_tab in (
        ("⚡ Giám sát", build_monitor),
        ("🔋 Sức khỏe pin", build_health),
        ("📋 Lịch sử", build_history),
        ("📈 Thống kê", build_stats)
    ):
        trang_tab = tk.Frame(khung_tab, bg=MAU_NEN_TAB)
        khung_tab.add(trang_tab, text=ten_tab)
        ham_dung_tab(trang_tab)
    tick()
    log()
    cua_so.mainloop()

if __name__ == "__main__":
    main()
