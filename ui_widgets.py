import tkinter as tk
from config import MAU_THE, MAU_CHU, MAU_NUT, MAU_PHU, PHONG_CHU

def tao_nhan(khung_cha, noi_dung="", co_chu=10, mau_chu=MAU_CHU, in_dam=False, **tham_so_pack):  # Tạo nhãn văn bản và đặt vào khung cha.
    thanh_phan = tk.Label(
        khung_cha, text=noi_dung, bg=khung_cha["bg"], fg=mau_chu,
        font=(PHONG_CHU, co_chu, "bold" if in_dam else "normal")
    )
    thanh_phan.pack(anchor="w", **tham_so_pack)
    return thanh_phan

def tao_the(khung_cha, tieu_de):  # Tạo khung thông tin có tiêu đề theo mẫu chung.
    khung_the = tk.Frame(khung_cha, bg=MAU_THE, padx=15, pady=12)
    tao_nhan(khung_the, tieu_de, 10, MAU_PHU, True)
    return khung_the

def tao_nut(khung_cha, noi_dung, ham_xu_ly):  # Tạo nút và gắn hàm xử lý khi nhấn.
    return tk.Button(
        khung_cha, text=noi_dung, command=ham_xu_ly, bg=MAU_NUT, fg="white", relief="flat",
        font=(PHONG_CHU, 10, "bold"), padx=12, pady=5
    )
