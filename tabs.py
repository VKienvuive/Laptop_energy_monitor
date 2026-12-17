import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import matplotlib.dates as mdates
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from config import MAU_NEN_TAB, MAU_SO_LON, NGUONG_PIN_YEU, DINH_DANG_TG, trang_thai
from database import read_days, read_rows, clear_rows, copy_db, split_gaps, conclude
from hardware import scan_battery_health
from ui_widgets import label, card, button

TIEU_DE = {"phan_tram": "MỨC PIN", "con_lai": "CÒN LẠI", "cong_suat": "CÔNG SUẤT ƯỚC TÍNH",
          "cpu": "CPU", "ram": "RAM"}
nhan_so_lieu = {}

def build_monitor(trang_tab):
    global thanh_pin, nhan_canh_bao
    hang_the = tk.Frame(trang_tab, bg=MAU_NEN_TAB)
    hang_the.pack(fill="x", padx=14, pady=12)
    for khoa, tieu_de in TIEU_DE.items():
        o_the = card(hang_the, tieu_de)
        o_the.pack(side="left", expand=True, fill="both", padx=3)
        nhan_so_lieu[khoa] = label(o_the, "--", 20, MAU_SO_LON, True, pady=8)
        if khoa == "phan_tram":
            thanh_pin = ttk.Progressbar(o_the, maximum=100)
            thanh_pin.pack(fill="x")
    the_canh_bao = card(trang_tab, f"CẢNH BÁO KHI PIN ≤ {NGUONG_PIN_YEU}%")
    the_canh_bao.pack(fill="x", padx=17)
    nhan_canh_bao = label(the_canh_bao, "✔ An toàn", 12, "#93c5fd", True, pady=6)

def update_monitor(thoi_gian_con, phan_tram_cpu, phan_tram_ram, pin_yeu):
    nhan_so_lieu["phan_tram"].config(text=f"{trang_thai['phan_tram']:g}%" if trang_thai["co_pin"] else "--%")
    thanh_pin["value"] = trang_thai["phan_tram"]
    nhan_so_lieu["con_lai"].config(text=thoi_gian_con)
    nhan_so_lieu["cong_suat"].config(text=f"{trang_thai['cong_suat']} W")
    nhan_so_lieu["cpu"].config(text=f"{phan_tram_cpu:.0f}%")
    nhan_so_lieu["ram"].config(text=f"{phan_tram_ram:.0f}%")
    nhan_canh_bao.config(text="⚠ Pin yếu!" if pin_yeu else "✔ An toàn")

def build_health(trang_tab):
    def run_scan():
        try:
            thiet_ke, sac_day, ty_le_pin = scan_battery_health()
        except Exception as loi:
            messagebox.showerror("Lỗi", f"Không đọc được báo cáo pin (máy không có pin hoặc không hỗ trợ):\n{loi}")
            return
        nhan_dung_luong.config(text=f"Thiết kế: {thiet_ke} | Sạc đầy: {sac_day}")
        nhan_suc_khoe.config(text=f"{ty_le_pin:.1f}%")
        nhan_danh_gia.config(
            text="Tốt" if ty_le_pin >= 80 else "Trung bình, pin đã chai" if ty_le_pin >= 50 else "Kém, nên cân nhắc thay pin"
        )

    o_the = card(trang_tab, "DUNG LƯỢNG PIN (mWh)")
    o_the.pack(fill="x", padx=14, pady=14)
    button(o_the, "🔍 Quét từ hệ thống", run_scan).pack(anchor="w", pady=8)
    nhan_dung_luong = label(o_the, "Thiết kế: -- | Sạc đầy: --")
    nhan_suc_khoe = label(o_the, "--%", 30, MAU_SO_LON, True, pady=6)
    nhan_danh_gia = label(o_the, "", 14, "white", True)

def build_history(trang_tab):
    trang_tab.bind("<Map>", load_history)
    global bang_lich_su
    thanh_nut = tk.Frame(trang_tab, bg=MAU_NEN_TAB)
    thanh_nut.pack(side="bottom", fill="x", padx=14, pady=(0, 12))
    button(thanh_nut, "🔄 Làm mới", load_history).pack(side="left")
    button(thanh_nut, "📦 Sao lưu DB", backup_db).pack(side="left", padx=8)
    button(thanh_nut, "🗑 Xóa lịch sử", clear_history).pack(side="right")
    cac_cot = ("Thời gian", "Pin (%)", "Công suất (W)", "Trạng thái")
    bang_lich_su = ttk.Treeview(trang_tab, columns=cac_cot, show="headings")
    for cot in cac_cot:
        bang_lich_su.heading(cot, text=cot)
        bang_lich_su.column(cot, anchor="center", width=150)
    bang_lich_su.pack(fill="both", expand=True, padx=14, pady=12)

def load_history(event=None):
    bang_lich_su.delete(*bang_lich_su.get_children())
    for thoi_gian, phan_tram, cong_suat, dang_sac in read_rows():
        bang_lich_su.insert(
            "", "end",
            values=(thoi_gian.strftime(DINH_DANG_TG), phan_tram, cong_suat, "Cắm sạc" if dang_sac else "Dùng pin")
        )

def backup_db():
    duong_dan = filedialog.asksaveasfilename(defaultextension=".db", filetypes=[("SQLite Database", "*.db")])
    if not duong_dan:
        return
    try:
        copy_db(duong_dan)
        messagebox.showinfo("Sao lưu dữ liệu", "Đã sao lưu cơ sở dữ liệu thành công.")
    except OSError as loi:
        messagebox.showerror("Không thể sao lưu dữ liệu", str(loi))

def clear_history():
    if messagebox.askyesno("Xác nhận", "Xóa toàn bộ lịch sử?"):
        clear_rows()
        load_history()

def build_stats(trang_tab):
    trang_tab.bind("<Map>", load_days)
    global truc_pin, truc_cong_suat, vung_ve, hop_chon_ngay, nhan_ket_luan
    thanh_chon = tk.Frame(trang_tab, bg=MAU_NEN_TAB)
    thanh_chon.pack(pady=10)
    hop_chon_ngay = ttk.Combobox(thanh_chon, state="readonly", width=16)
    hop_chon_ngay.pack(side="left", padx=6)
    hop_chon_ngay.bind("<<ComboboxSelected>>", analyze)
    button(thanh_chon, "Phân tích", analyze).pack(side="left")
    the_ket_luan = card(trang_tab, "KẾT LUẬN")
    the_ket_luan.pack(side="bottom", fill="x", padx=14, pady=(0, 12))
    nhan_ket_luan = label(the_ket_luan)
    nhan_ket_luan.config(justify="left", wraplength=900)
    khung_bieu_do = Figure(figsize=(8, 4), dpi=100)
    truc_pin, truc_cong_suat = khung_bieu_do.subplots(1, 2)
    vung_ve = FigureCanvasTkAgg(khung_bieu_do, trang_tab)
    vung_ve.get_tk_widget().pack(fill="both", expand=True, padx=14, pady=(0, 8))

def load_days(event=None):
    ngay = read_days()
    hop_chon_ngay["values"] = ngay
    if hop_chon_ngay.get() not in ngay:
        hop_chon_ngay.set(ngay[0] if ngay else "")
    analyze()

def analyze(su_kien=None):
    ngay = hop_chon_ngay.get()
    danh_sach_dong = read_rows(ngay) if ngay else []
    cac_diem = split_gaps(danh_sach_dong)
    thoi_gian = [diem[0] for diem in cac_diem]
    for truc, tieu_de, chi_so_cot, mau_duong in (
        (truc_pin, "Mức pin (%)", 1, "#2563eb"),
        (truc_cong_suat, "Công suất (W)", 2, "#0ea5e9")
    ):
        truc.clear()
        truc.set_title(tieu_de)
        truc.grid(alpha=.3)
        truc.plot(thoi_gian, [diem[chi_so_cot] for diem in cac_diem], color=mau_duong)
        truc.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
        truc.tick_params(axis="x", rotation=30)
    truc_pin.axhline(NGUONG_PIN_YEU, color="#ef4444", ls="--")
    vung_ve.figure.tight_layout()
    vung_ve.draw()
    nhan_ket_luan.config(text=conclude(danh_sach_dong) if danh_sach_dong else "Chưa có dữ liệu cho ngày này.")
