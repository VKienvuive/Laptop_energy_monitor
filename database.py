import math, shutil, sqlite3
from datetime import datetime
from config import TEP_CSDL, DINH_DANG_TG, NGUONG_NGAT_QUANG, NGUONG_PIN_YEU
from contextlib import closing

def execute(sql, params=()):
    with closing(sqlite3.connect(TEP_CSDL)) as db, db:
        return db.execute(sql, params).fetchall()

def init_db():
    execute("CREATE TABLE IF NOT EXISTS history (time TEXT, battery REAL, watt REAL, plugged INTEGER)")

def log_row(phan_tram, cong_suat, dang_sac):
    thoi_gian = datetime.now().strftime(DINH_DANG_TG)
    execute("INSERT INTO history (time, battery, watt, plugged) VALUES (?, ?, ?, ?)",
            (thoi_gian, phan_tram, cong_suat, int(dang_sac)))

def read_days():
    return [row[0] for row in execute("SELECT DISTINCT substr(time, 1, 10) FROM history ORDER BY 1 DESC")]

def read_rows(ngay=None):
    sql = "SELECT time, battery, watt, plugged FROM history"
    if ngay:
        rows = execute(sql + " WHERE substr(time, 1, 10) = ? ORDER BY time, rowid", (ngay,))
    else:
        rows = execute(sql + " ORDER BY time DESC, rowid DESC LIMIT 500")
    return [(datetime.strptime(t, DINH_DANG_TG), pin, watt, bool(sac)) for t, pin, watt, sac in rows]

def clear_rows():
    execute("DELETE FROM history")

def copy_db(duong_dan_dich):
    shutil.copy2(TEP_CSDL, duong_dan_dich)

def split_gaps(danh_sach_dong):
    ket_qua = []
    for dong in danh_sach_dong:
        if ket_qua and (dong[0] - ket_qua[-1][0]).total_seconds() > NGUONG_NGAT_QUANG:
            ket_qua.append((ket_qua[-1][0], math.nan, math.nan, False))
        ket_qua.append(dong)
    return ket_qua

def conclude(danh_sach_dong):
    giay_dung_pin = phan_tram_giam = dien_nang_wh = 0
    for dong_truoc, dong_sau in zip(danh_sach_dong, danh_sach_dong[1:]):
        so_giay = (dong_sau[0] - dong_truoc[0]).total_seconds()
        if so_giay > NGUONG_NGAT_QUANG:
            continue
        dien_nang_wh += dong_truoc[2] * so_giay / 3600
        if not dong_truoc[3]:
            giay_dung_pin += so_giay
            phan_tram_giam += max(0, dong_truoc[1] - dong_sau[1])
    if giay_dung_pin >= 600 and phan_tram_giam >= 2:
        toc_do_hao = phan_tram_giam / (giay_dung_pin / 3600)
        noi_dung = f"Pin hao ≈ {toc_do_hao:.1f}%/giờ, dùng liên tục khoảng {100 / toc_do_hao:.1f} giờ từ 100% đến hết."
    else:
        noi_dung = "Chưa đủ dữ liệu dùng pin (cần ít nhất 10 phút và pin giảm 2%) để tính tốc độ hao pin."
    muc_thap_nhat = min(danh_sach_dong, key=lambda dong: dong[1])
    cong_suat_tb = sum(dong[2] for dong in danh_sach_dong) / len(danh_sach_dong)
    noi_dung += f"\nPin thấp nhất {muc_thap_nhat[1]:g}% lúc {muc_thap_nhat[0]:%H:%M}"
    noi_dung += f", đã chạm ngưỡng cảnh báo {NGUONG_PIN_YEU}%." if muc_thap_nhat[1] <= NGUONG_PIN_YEU else "."
    return noi_dung + f"\nCông suất trung bình {cong_suat_tb:.1f} W, điện năng ≈ {dien_nang_wh:.2f} Wh (ước tính từ tải CPU)."
