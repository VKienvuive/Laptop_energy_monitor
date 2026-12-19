# Laptop Energy Monitor

Ứng dụng Python dành cho laptop Windows giúp theo dõi mức pin, CPU và RAM, kiểm tra sức khỏe pin và xem lại những thời điểm pin giảm nhanh trong ngày. Dữ liệu được lưu trên máy bằng SQLite.

> **Công suất (W) và điện năng (Wh) là số ước tính từ tải CPU.** Ứng dụng chưa đo trực tiếp mức tiêu thụ điện của toàn bộ laptop.

## 1. Cài đặt và khởi chạy

Khuyến nghị dùng Windows 10 hoặc 11 và Python 3.11 hoặc 3.12 có sẵn pip, Tkinter và SQLite. Ứng dụng dùng PowerShell để đọc tên CPU và `powercfg` để tạo báo cáo pin.

1. Nếu tải dự án dưới dạng ZIP, hãy giải nén vào thư mục có quyền ghi.
2. Mở thư mục chứa `main.py` và `requirements.txt` trong File Explorer. Nhập `cmd` vào thanh địa chỉ rồi nhấn **Enter**.
3. Chạy lần lượt hai lệnh dưới đây để cài thư viện và mở ứng dụng.

```bat
python -m pip install -r requirements.txt
python main.py
```

Ở những lần sau, chỉ cần chạy `python main.py` trong cùng thư mục và môi trường Python.

Nếu gặp lỗi `ImportError: cannot import name 'khoi_tao_csdl'`, hãy kiểm tra [database.py](database.py). Tệp này cần có các hàm làm việc với SQLite như `khoi_tao_csdl()` và `ghi_dong()`. Nếu nội dung trùng với [config.py](config.py), hãy khôi phục đúng tệp cơ sở dữ liệu từ bản sao dự án.

## 2. Sử dụng bốn thẻ chức năng

| Thẻ | Cách sử dụng |
| --- | --- |
| **Giám sát** | Xem mức pin, thời gian còn lại, trạng thái nguồn, công suất ước tính, tải CPU và mức sử dụng RAM. Khi máy đang dùng pin và mức pin còn **20% trở xuống**, ứng dụng hiển thị cảnh báo. |
| **Sức khỏe pin** | Nhấn **Quét từ hệ thống** để xem dung lượng thiết kế, dung lượng sạc đầy hiện tại và tỷ lệ sức khỏe pin. |
| **Lịch sử** | Nhấn **Làm mới** để xem tối đa 500 bản ghi gần nhất. Chọn **Sao lưu DB** để lưu một bản sao của toàn bộ cơ sở dữ liệu. |
| **Thống kê** | Chọn ngày và nhấn **Phân tích** để xem hai biểu đồ đường cùng kết quả tổng hợp. Thẻ này sử dụng tất cả bản ghi của ngày đã chọn, kể cả các bản ghi nằm ngoài 500 dòng hiển thị trong Lịch sử. |

> **Trước khi xóa lịch sử**, hãy sao lưu dữ liệu cần giữ. Sau khi bạn xác nhận, ứng dụng xóa bản ghi của **tất cả các ngày** và làm mới bảng Lịch sử. Thẻ Thống kê cập nhật khi bạn mở lại thẻ.

### Các mốc thời gian

| Mốc | Ý nghĩa |
| --- | --- |
| Khoảng 2 giây | Đọc lại thông số hệ thống và cập nhật thẻ Giám sát. |
| Khoảng 10 giây | Ghi thêm một bản ghi nếu hệ thống nhận diện được pin, kể cả khi đang cắm sạc. Lần ghi đầu tiên diễn ra ngay khi khởi động nếu có pin. |
| Từ 5 phút | Bắt đầu tính tốc độ hao pin dựa trên tổng thời gian dùng pin trong ngày. Thời gian này có thể đến từ nhiều lần sử dụng. |
| Trên 10 phút | Nếu hai bản ghi liên tiếp cách nhau hơn 10 phút, ứng dụng ngắt đường biểu đồ và bỏ qua khoảng đó khi tính điện năng và tốc độ hao pin. Khoảng đúng 10 phút vẫn được tính. |

Hai biểu đồ dùng trục thời gian theo giờ và phút. Khi chỉ có một bản ghi, bạn có thể chưa thấy đường biểu diễn. Hãy chờ thêm bản ghi rồi nhấn **Phân tích**.

## 3. Cách đọc kết quả

### Mức pin và sức khỏe pin

**Mức pin** cho biết lượng pin còn lại ở thời điểm hiện tại. **Sức khỏe pin** cho biết pin còn sạc đầy được bao nhiêu so với dung lượng thiết kế ban đầu.

```text
Sức khỏe pin (%) = Dung lượng sạc đầy hiện tại / Dung lượng thiết kế × 100
```

Ví dụ, pin có dung lượng thiết kế 50.000 mWh và hiện sạc đầy được 40.000 mWh sẽ có sức khỏe 80%, ngay cả khi máy đang báo đầy pin. Ứng dụng xếp loại **Tốt** từ 80% trở lên, **Trung bình** từ 50% đến dưới 80% và **Kém** dưới 50%.

### Tốc độ hao pin và thời lượng dự kiến

Với mỗi khoảng giữa hai bản ghi hợp lệ, ứng dụng xem trạng thái nguồn ở đầu khoảng. Nếu máy đang dùng pin, ứng dụng cộng thời gian vào tổng thời gian dùng pin và chỉ cộng phần trăm pin bị giảm. Những lần pin tăng không bù trừ cho những lần giảm trước đó.

Ví dụ, nếu mức pin giảm từ 80% xuống 77% trong 5 phút, tốc độ hao quy đổi là 36 điểm phần trăm mỗi giờ. Nếu tốc độ này giữ nguyên, một lần sạc đầy sẽ dùng được khoảng **2,8 giờ**. Dự báo này tính từ mức 100%, còn thời gian ở thẻ **Giám sát** do hệ điều hành ước tính từ mức pin hiện tại.

### Công suất và điện năng

Ứng dụng tra hãng và hậu tố CPU trong [config.py](config.py) để chọn công suất tham chiếu. Nếu không đọc được tên CPU hoặc không tìm thấy giá trị phù hợp, ứng dụng dùng **20 W**. Mức nền là **8 W**.

```text
Mức dùng để tính (W) = max(Công suất tham chiếu, 8)
Công suất ước tính (W) = 8 + (Tải CPU (%) / 100) × (Mức dùng để tính − 8)
Điện năng từng khoảng (Wh) = Công suất đầu khoảng (W) × Số giây / 3600
```

Với CPU có mức tham chiếu 45 W và tải 50%, ứng dụng hiển thị **26,5 W**. Nếu duy trì mức này trong 30 phút và ghi dữ liệu đều đặn, tổng điện năng ước tính là **13,25 Wh**.

- **Công suất trung bình** là trung bình cộng của các mẫu trong ngày.
- **Điện năng trong ngày** là tổng điện năng của các khoảng được tính, gồm cả lúc dùng pin và cắm sạc.
- **Mức pin thấp nhất** đi kèm thời điểm đầu tiên ghi nhận mức đó trong ngày.

## 4. Mã nguồn và dữ liệu

| Tệp | Nhiệm vụ |
| --- | --- |
| [main.py](main.py) | Khởi động giao diện Tkinter, đọc thông số bằng psutil, ước tính công suất, cảnh báo pin yếu và hẹn giờ ghi dữ liệu. |
| [config.py](config.py) | Lưu đường dẫn, ngưỡng cảnh báo, màu sắc, bảng công suất CPU và trạng thái dùng chung. |
| [hardware.py](hardware.py) | Đọc tên CPU bằng PowerShell và dùng biểu thức chính quy (`re`) để lấy dung lượng pin từ báo cáo XML do `powercfg` tạo. |
| [database.py](database.py) | Tạo bảng SQLite, ghi và truy vấn lịch sử, sao lưu, xóa dữ liệu và tính các chỉ số theo ngày. |
| [tabs.py](tabs.py) | Tạo bốn thẻ, xử lý thao tác của người dùng và vẽ biểu đồ bằng Matplotlib. |
| [ui_widgets.py](ui_widgets.py) | Tạo nhãn, khung thông tin và nút bấm dùng chung. |
| [requirements.txt](requirements.txt) | Liệt kê hai thư viện cần cài thêm là `psutil` và `matplotlib`. |
| [.gitignore](.gitignore) | Giúp Git bỏ qua môi trường ảo, bộ nhớ đệm, tệp cơ sở dữ liệu và thư mục đóng gói. |

Khi chạy lần đầu, ứng dụng tự tạo `history.db` trong thư mục chứa `main.py`. Bảng `history` lưu thời điểm (`time`), mức pin (`battery`), công suất ước tính (`watt`) và trạng thái nguồn (`plugged`, với `1` là cắm sạc và `0` là dùng pin). CPU và RAM chỉ hiển thị trên giao diện.

## 5. Hạn chế hiện tại

- Nếu đã dùng pin đủ 5 phút mà mức pin chưa giảm, phép tính thời lượng dự kiến có thể gặp lỗi chia cho 0. Hãy chờ ứng dụng ghi nhận mức giảm rồi nhấn **Phân tích** lại.
- Công thức công suất chưa tính riêng màn hình, GPU và thiết bị ngoại vi. Với CPU có mức tham chiếu dưới 8 W, chẳng hạn Intel Y ở mức 4,5 W trong bảng, kết quả luôn là 8 W.
- Nếu Windows không nhận diện được pin, ứng dụng vẫn hiển thị CPU và RAM nhưng không ghi lịch sử. Khi có pin mà trạng thái nguồn chưa xác định, ứng dụng có thể hiển thị đang cắm sạc. Thời gian còn lại cũng có thể hiển thị sai nếu hệ điều hành chưa cung cấp số liệu.
- Khi quét sức khỏe pin, ứng dụng chỉ lấy giá trị đầu tiên của mỗi trường dung lượng. Máy có nhiều pin có thể cho kết quả chưa đầy đủ. Tệp `battery.xml` vẫn nằm trong thư mục tạm của Windows sau khi quét.
- Ứng dụng chỉ ghi dữ liệu khi đang chạy và chưa tự xóa bản ghi cũ. Giới hạn 500 dòng chỉ áp dụng cho bảng hiển thị.

## 6. Hướng phát triển

- Xử lý trường hợp mức pin chưa giảm và trạng thái nguồn chưa xác định.
- Hỗ trợ máy nhiều pin, tự dọn báo cáo tạm và ưu tiên số đo công suất xả pin khi thiết bị hỗ trợ.
- Bổ sung bộ lọc theo khoảng ngày, so sánh theo tuần hoặc tháng và tách điện năng khi cắm sạc khỏi điện năng khi dùng pin.
- Cho phép tùy chỉnh ngưỡng cảnh báo, xuất dữ liệu và chạy nền ở khay hệ thống.

## Thông tin sinh viên

| Họ và tên | Mã sinh viên | Lớp hành chính | Môn học |
| --- | --- | --- | --- |
| Vũ Trung Kiên | B26DCCN354 | T26CQHT01-B | Nhập môn tin học lập trình |
