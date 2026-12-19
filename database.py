import math, shutil, sqlite3
from datetime import datetime
from config import TEP_CSDL, DINH_DANG_TG, NGUONG_NGAT_QUANG, NGUONG_PIN_YEU
from contextlib import closing

def thuc_thi(cau_lenh, tham_so=()):  # Chạy lệnh SQL và trả về các dòng kết quả.
    with closing(sqlite3.connect(TEP_CSDL)) as csdl, csdl:
        return csdl.execute(cau_lenh, tham_so).fetchall()

def khoi_tao_csdl():  # Tạo bảng lịch sử nếu bảng chưa tồn tại.
    thuc_thi("CREATE TABLE IF NOT EXISTS history (time TEXT, battery REAL, watt REAL, plugged INTEGER)")

def ghi_dong(phan_tram, cong_suat, dang_sac):  # Lưu thời điểm, mức pin, công suất ước tính và trạng thái sạc.
    thoi_gian = datetime.now().strftime(DINH_DANG_TG)
    thuc_thi("INSERT INTO history (time, battery, watt, plugged) VALUES (?, ?, ?, ?)",
            (thoi_gian, phan_tram, cong_suat, int(dang_sac)))

def doc_cac_ngay():  # Liệt kê các ngày có dữ liệu, từ mới đến cũ.
    return [dong[0] for dong in thuc_thi("SELECT DISTINCT substr(time, 1, 10) FROM history ORDER BY 1 DESC")]

def doc_cac_dong(ngay=None):  # Lấy dữ liệu của ngày đã chọn hoặc tối đa 500 bản ghi mới nhất nếu bỏ trống ngày.
    cau_lenh = "SELECT time, battery, watt, plugged FROM history"
    if ngay:
        cac_dong = thuc_thi(cau_lenh + " WHERE substr(time, 1, 10) = ? ORDER BY time, rowid", (ngay,))
    else:
        cac_dong = thuc_thi(cau_lenh + " ORDER BY time DESC, rowid DESC LIMIT 500")
    return [(datetime.strptime(chuoi_tg, DINH_DANG_TG), pin, cong_suat, bool(sac)) for chuoi_tg, pin, cong_suat, sac in cac_dong]

def xoa_cac_dong():  # Xóa mọi bản ghi và giữ lại cấu trúc bảng.
    thuc_thi("DELETE FROM history")

def sao_chep_csdl(duong_dan_dich):  # Sao chép tệp cơ sở dữ liệu đến đường dẫn đã chọn.
    shutil.copy2(TEP_CSDL, duong_dan_dich)

def tach_khoang_trong(danh_sach_dong):  # Chèn giá trị NaN để ngắt đường biểu đồ khi hai bản ghi cách nhau quá 10 phút.
    ket_qua = []
    for dong in danh_sach_dong:
        if ket_qua and (dong[0] - ket_qua[-1][0]).total_seconds() > NGUONG_NGAT_QUANG:
            ket_qua.append((ket_qua[-1][0], math.nan, math.nan, False))
        ket_qua.append(dong)
    return ket_qua

def ket_luan(danh_sach_dong):  # Tổng hợp mức pin thấp nhất, tốc độ hao pin, công suất và điện năng thành văn bản.
    giay_dung_pin = phan_tram_giam = dien_nang_wh = 0
    for dong_truoc, dong_sau in zip(danh_sach_dong, danh_sach_dong[1:]):
        so_giay = (dong_sau[0] - dong_truoc[0]).total_seconds()
        if so_giay > NGUONG_NGAT_QUANG:
            continue
        dien_nang_wh += dong_truoc[2] * so_giay / 3600
        if not dong_truoc[3]:
            giay_dung_pin += so_giay
            phan_tram_giam += max(0, dong_truoc[1] - dong_sau[1])
    if giay_dung_pin < 300:
        noi_dung = "Chưa đủ dữ liệu dùng pin (cần ít nhất 5 phút) để tính tốc độ hao pin."
    elif phan_tram_giam == 0:
        noi_dung = "Pin chưa giảm, chưa thể dự đoán thời gian sử dụng."
    else:
        toc_do_hao = phan_tram_giam / (giay_dung_pin / 3600)
        noi_dung = f"Pin hao ≈ {toc_do_hao:.1f}%/giờ, dùng liên tục khoảng {100 / toc_do_hao:.1f} giờ từ 100% đến hết."
    muc_thap_nhat = min(danh_sach_dong, key=lambda dong: dong[1])  # Dùng phần trăm pin ở vị trí 1 để tìm bản ghi có mức pin thấp nhất.
    cong_suat_tb = sum(dong[2] for dong in danh_sach_dong) / len(danh_sach_dong)
    noi_dung += f"\nPin thấp nhất {muc_thap_nhat[1]:g}% lúc {muc_thap_nhat[0]:%H:%M}"
    cham_nguong = muc_thap_nhat[1] <= NGUONG_PIN_YEU and not muc_thap_nhat[3]
    noi_dung += f", đã chạm ngưỡng cảnh báo {NGUONG_PIN_YEU}%." if cham_nguong else "."
    return noi_dung + f"\nCông suất trung bình {cong_suat_tb:.1f} W, điện năng ≈ {dien_nang_wh:.2f} Wh (ước tính từ tải CPU)."
