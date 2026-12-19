import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import matplotlib.dates as mdates
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from config import (MAU_NEN_TAB, MAU_SO_LON, MAU_PHU, MAU_DUONG_PIN, MAU_DUONG_CONG_SUAT,
                    MAU_NGUONG, NGUONG_PIN_YEU, DINH_DANG_TG, trang_thai)
from database import doc_cac_ngay, doc_cac_dong, xoa_cac_dong, sao_chep_csdl, tach_khoang_trong, ket_luan
from hardware import quet_suc_khoe_pin
from ui_widgets import tao_nhan, tao_the, tao_nut

TIEU_DE = {"phan_tram": "MỨC PIN", "con_lai": "CÒN LẠI", "cong_suat": "CÔNG SUẤT ƯỚC TÍNH",
          "cpu": "CPU", "ram": "RAM"}
nhan_so_lieu = {}

def dung_the_giam_sat(trang_tab):  # Tạo các ô hiển thị chỉ số, thanh pin và vùng cảnh báo.
    global thanh_pin, nhan_canh_bao
    hang_the = tk.Frame(trang_tab, bg=MAU_NEN_TAB)
    hang_the.pack(fill="x", padx=14, pady=12)
    for khoa, tieu_de in TIEU_DE.items():
        o_the = tao_the(hang_the, tieu_de)
        o_the.pack(side="left", expand=True, fill="both", padx=3)
        nhan_so_lieu[khoa] = tao_nhan(o_the, "--", 20, MAU_SO_LON, True, pady=8)
        if khoa == "phan_tram":
            thanh_pin = ttk.Progressbar(o_the, maximum=100)
            thanh_pin.pack(fill="x")
    the_canh_bao = tao_the(trang_tab, f"CẢNH BÁO KHI PIN ≤ {NGUONG_PIN_YEU}%")
    the_canh_bao.pack(fill="x", padx=17)
    nhan_canh_bao = tao_nhan(the_canh_bao, "✔ An toàn", 12, MAU_PHU, True, pady=6)

def cap_nhat_giam_sat(thoi_gian_con, phan_tram_cpu, phan_tram_ram, pin_yeu):  # Cập nhật các chỉ số và cảnh báo trên thẻ Giám sát.
    nhan_so_lieu["phan_tram"].config(text=f"{trang_thai['phan_tram']:g}%" if trang_thai["co_pin"] else "--%")
    thanh_pin["value"] = trang_thai["phan_tram"]
    nhan_so_lieu["con_lai"].config(text=thoi_gian_con)
    nhan_so_lieu["cong_suat"].config(text=f"{trang_thai['cong_suat']} W")
    nhan_so_lieu["cpu"].config(text=f"{phan_tram_cpu:.0f}%")
    nhan_so_lieu["ram"].config(text=f"{phan_tram_ram:.0f}%")
    nhan_canh_bao.config(text="⚠ Pin yếu!" if pin_yeu else "✔ An toàn")

def dung_the_suc_khoe(trang_tab):  # Tạo nút quét và vùng hiển thị tình trạng pin.
    def quet_pin():  # Đọc báo cáo pin khi nhấn nút quét và hiển thị kết quả hoặc thông báo lỗi.
        try:
            thiet_ke, sac_day, ty_le_pin = quet_suc_khoe_pin()
        except Exception as loi:
            messagebox.showerror("Lỗi", f"Không đọc được báo cáo pin của Windows:\n{loi!r}")
            return
        nhan_dung_luong.config(text=f"Thiết kế: {thiet_ke} | Sạc đầy: {sac_day}")
        nhan_suc_khoe.config(text=f"{ty_le_pin:.1f}%")
        nhan_danh_gia.config(
            text="Tốt" if ty_le_pin >= 80 else "Trung bình, pin đã chai" if ty_le_pin >= 50 else "Kém, nên cân nhắc thay pin"
        )

    o_the = tao_the(trang_tab, "DUNG LƯỢNG PIN (mWh)")
    o_the.pack(fill="x", padx=14, pady=14)
    tao_nut(o_the, "🔍 Quét từ hệ thống", quet_pin).pack(anchor="w", pady=8)
    nhan_dung_luong = tao_nhan(o_the, "Thiết kế: -- | Sạc đầy: --")
    nhan_suc_khoe = tao_nhan(o_the, "--%", 30, MAU_SO_LON, True, pady=6)
    nhan_danh_gia = tao_nhan(o_the, "", 14, "white", True)

def dung_the_lich_su(trang_tab):  # Tạo bảng lịch sử và các nút làm mới, sao lưu, xóa.
    trang_tab.bind("<Map>", tai_lich_su)
    global bang_lich_su
    thanh_nut = tk.Frame(trang_tab, bg=MAU_NEN_TAB)
    thanh_nut.pack(side="bottom", fill="x", padx=14, pady=(0, 12))
    tao_nut(thanh_nut, "🔄 Làm mới", tai_lich_su).pack(side="left")
    tao_nut(thanh_nut, "📦 Sao lưu DB", sao_luu_csdl).pack(side="left", padx=8)
    tao_nut(thanh_nut, "🗑 Xóa lịch sử", xoa_lich_su).pack(side="right")
    cac_cot = ("Thời gian", "Pin (%)", "Công suất (W)", "Trạng thái")
    bang_lich_su = ttk.Treeview(trang_tab, columns=cac_cot, show="headings")
    for cot in cac_cot:
        bang_lich_su.heading(cot, text=cot)
        bang_lich_su.column(cot, anchor="center", width=150)
    bang_lich_su.pack(fill="both", expand=True, padx=14, pady=12)

def tai_lich_su(su_kien=None):  # Nạp lại các bản ghi mới nhất vào bảng lịch sử.
    bang_lich_su.delete(*bang_lich_su.get_children())
    for thoi_gian, phan_tram, cong_suat, dang_sac in doc_cac_dong():
        bang_lich_su.insert(
            "", "end",
            values=(thoi_gian.strftime(DINH_DANG_TG), phan_tram, cong_suat, "Cắm sạc" if dang_sac else "Dùng pin")
        )

def sao_luu_csdl():  # Cho người dùng chọn nơi lưu và tạo bản sao cơ sở dữ liệu.
    duong_dan = filedialog.asksaveasfilename(defaultextension=".db", filetypes=[("SQLite Database", "*.db")])
    if not duong_dan:
        return
    try:
        sao_chep_csdl(duong_dan)
        messagebox.showinfo("Sao lưu dữ liệu", "Đã sao lưu cơ sở dữ liệu thành công.")
    except OSError as loi:
        messagebox.showerror("Không thể sao lưu dữ liệu", str(loi))

def xoa_lich_su():  # Yêu cầu xác nhận trước khi xóa dữ liệu và làm mới bảng.
    if messagebox.askyesno("Xác nhận", "Xóa toàn bộ lịch sử?"):
        xoa_cac_dong()
        tai_lich_su()

def dung_the_thong_ke(trang_tab):  # Tạo ô chọn ngày, hai biểu đồ và vùng kết luận.
    trang_tab.bind("<Map>", tai_cac_ngay)
    global truc_pin, truc_cong_suat, vung_ve, hop_chon_ngay, nhan_ket_luan
    thanh_chon = tk.Frame(trang_tab, bg=MAU_NEN_TAB)
    thanh_chon.pack(pady=10)
    hop_chon_ngay = ttk.Combobox(thanh_chon, state="readonly", width=16)
    hop_chon_ngay.pack(side="left", padx=6)
    hop_chon_ngay.bind("<<ComboboxSelected>>", phan_tich)
    tao_nut(thanh_chon, "Phân tích", phan_tich).pack(side="left")
    the_ket_luan = tao_the(trang_tab, "KẾT LUẬN")
    the_ket_luan.pack(side="bottom", fill="x", padx=14, pady=(0, 12))
    nhan_ket_luan = tao_nhan(the_ket_luan)
    nhan_ket_luan.config(justify="left", wraplength=900)
    khung_bieu_do = Figure(figsize=(8, 4), dpi=100)
    truc_pin, truc_cong_suat = khung_bieu_do.subplots(1, 2)
    vung_ve = FigureCanvasTkAgg(khung_bieu_do, trang_tab)
    vung_ve.get_tk_widget().pack(fill="both", expand=True, padx=14, pady=(0, 8))

def tai_cac_ngay(su_kien=None):  # Cập nhật danh sách ngày có dữ liệu và phân tích ngày đang chọn.
    ngay = doc_cac_ngay()
    hop_chon_ngay["values"] = ngay
    if hop_chon_ngay.get() not in ngay:
        hop_chon_ngay.set(ngay[0] if ngay else "")
    phan_tich()

def phan_tich(su_kien=None):  # Vẽ biểu đồ pin và công suất, rồi hiển thị kết luận cho ngày đã chọn.
    ngay = hop_chon_ngay.get()
    danh_sach_dong = doc_cac_dong(ngay) if ngay else []
    cac_diem = tach_khoang_trong(danh_sach_dong)
    thoi_gian = [diem[0] for diem in cac_diem]
    for truc, tieu_de, chi_so_cot, mau_duong in (
        (truc_pin, "Mức pin (%)", 1, MAU_DUONG_PIN),
        (truc_cong_suat, "Công suất (W)", 2, MAU_DUONG_CONG_SUAT)
    ):
        truc.clear()
        truc.set_title(tieu_de)
        truc.grid(alpha=.3)
        truc.plot(thoi_gian, [diem[chi_so_cot] for diem in cac_diem], color=mau_duong)
        truc.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
        truc.tick_params(axis="x", rotation=30)
    truc_pin.axhline(NGUONG_PIN_YEU, color=MAU_NGUONG, ls="--")
    vung_ve.figure.tight_layout()
    vung_ve.draw()
    nhan_ket_luan.config(text=ket_luan(danh_sach_dong) if danh_sach_dong else "Chưa có dữ liệu cho ngày này.")
