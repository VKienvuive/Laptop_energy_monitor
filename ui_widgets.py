import tkinter as tk
from config import MAU_THE, MAU_CHU, MAU_NUT, PHONG_CHU

def label(khung_cha, noi_dung="", co_chu=10, mau_chu=MAU_CHU, in_dam=False, **pack):
    widget = tk.Label(
        khung_cha, text=noi_dung, bg=khung_cha["bg"], fg=mau_chu,
        font=(PHONG_CHU, co_chu, "bold" if in_dam else "normal")
    )
    widget.pack(anchor="w", **pack)
    return widget

def card(khung_cha, tieu_de):
    khung_the = tk.Frame(khung_cha, bg=MAU_THE, padx=15, pady=12)
    label(khung_the, tieu_de, 10, "#93c5fd", True)
    return khung_the

def button(khung_cha, noi_dung, ham_xu_ly):
    return tk.Button(
        khung_cha, text=noi_dung, command=ham_xu_ly, bg=MAU_NUT, fg="white", relief="flat",
        font=(PHONG_CHU, 10, "bold"), padx=12, pady=5
    )
