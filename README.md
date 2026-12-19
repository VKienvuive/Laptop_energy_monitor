# Laptop Energy Monitor

## 1. Giới thiệu

Laptop Energy Monitor là ứng dụng Python trên Windows giúp người dùng theo dõi pin, mức sử dụng CPU và RAM, đồng thời xem lại quá trình sử dụng laptop theo từng ngày. Ứng dụng lưu lịch sử vào cơ sở dữ liệu SQLite ngay trên máy.

Người dùng có thể kiểm tra pin còn giữ được bao nhiêu dung lượng so với thiết kế ban đầu, xem thời điểm pin xuống thấp nhất trong ngày và ước tính thời gian sử dụng sau mỗi lần sạc đầy.

> **Lưu ý về độ chính xác**  
> Ứng dụng ước tính công suất (W) và điện năng (Wh) từ tải CPU. Hai chỉ số này chỉ mang tính tham khảo vì ứng dụng chưa đo trực tiếp điện năng tiêu thụ của toàn bộ laptop.

## 2. Chức năng

| Thẻ | Chức năng |
| --- | --- |
| **Giám sát** | Cập nhật khoảng 2 giây một lần (hẹn lần đọc tiếp theo sau khi đóng hộp thoại cảnh báo nếu có) các thông số gồm mức pin, thanh tiến trình đổi màu khi pin yếu, thời gian còn lại, công suất ước tính, tải CPU và mức sử dụng RAM. Hiển thị trạng thái nguồn (kể cả `Chưa xác định` và `Không có pin`), xử lý trường hợp thời gian còn lại không xác định hoặc không giới hạn, và cảnh báo khi máy đang dùng pin ở mức 20% trở xuống. |
| **Sức khỏe pin** | Đọc báo cáo pin XML của Windows, hỗ trợ cả laptop có nhiều pin, kiểm tra hợp lệ từng trường dung lượng, so sánh tổng dung lượng sạc đầy hiện tại với tổng dung lượng thiết kế và tự dọn tệp tạm sau khi đọc. |
| **Lịch sử** | Ghi dữ liệu khoảng 10 giây một lần khi hệ thống nhận diện được pin (lưu `NULL` nếu chưa xác định được trạng thái nguồn). Hiển thị tối đa 500 bản ghi mới nhất, hỗ trợ làm mới bảng, sao lưu cơ sở dữ liệu và xóa lịch sử. |
| **Thống kê** | Vẽ hai biểu đồ theo ngày cho mức pin và công suất (công suất vẽ dạng bậc thang, đánh dấu chấm tròn cho điểm đơn lẻ bị ngắt quãng và tự hiển thị thêm giây khi khoảng dữ liệu dưới 10 phút). Tổng hợp mức pin thấp nhất, thời điểm ghi nhận, tốc độ hao pin, thời lượng sử dụng dự kiến, công suất trung bình và điện năng ước tính. |

### Cách đọc các chỉ số

- **Mức pin** cho biết lượng pin còn lại ở thời điểm hiện tại.
- **Sức khỏe pin** được tính bằng tổng dung lượng sạc đầy hiện tại chia cho tổng dung lượng thiết kế rồi nhân với 100. Ví dụ, pin có dung lượng thiết kế 50.000 mWh và hiện sạc đầy được 40.000 mWh sẽ có sức khỏe 80%, kể cả khi máy đang hiển thị mức pin 100%.
- **Tốc độ hao pin** chỉ xuất hiện khi dữ liệu trong ngày có ít nhất 10 phút thuộc các khoảng hợp lệ xác định rõ đang dùng pin và tổng mức giảm đạt ít nhất 2 điểm phần trăm. Thời lượng dự kiến từ 100% đến hết pin giả định tốc độ hao pin giữ nguyên.

### Cách ước tính công suất và điện năng

Ứng dụng đọc tên CPU, tra bảng trong `config.py` theo hãng và hậu tố rồi chọn mức công suất tham chiếu. Nếu không đọc được tên CPU hoặc không tìm thấy quy tắc phù hợp, ứng dụng dùng **20 W** (`CONG_SUAT_MAC_DINH`).

```text
Công suất ước tính (W) = Công suất nền + (Tải CPU (%) / 100) × (Công suất tham chiếu (W) − Công suất nền)
```

Mức **công suất nền** mặc định là **8 W** (`MUC_NEN_CONG_SUAT`). Riêng với các CPU có mức tham chiếu thấp hơn 8 W (như dòng Intel **Y** có mức tham chiếu **4,5 W**), ứng dụng tự hạ mức nền xuống `0,4 × tham_chieu` (tức **1,8 W**, để công suất ước tính dao động từ **1,8 W** đến **4,5 W** theo tải CPU).

Ví dụ, với mức tham chiếu 45 W và tải CPU 50%, kết quả là **26,5 W**. Nếu duy trì mức này trong 30 phút, điện năng ước tính là **13,25 Wh**.

Khi thống kê theo ngày, ứng dụng nhân công suất ở đầu mỗi khoảng với thời gian giữa hai bản ghi tính bằng giờ, sau đó cộng các kết quả. Phép tính bao gồm cả lúc cắm sạc, lúc dùng pin và lúc chưa rõ nguồn điện. Biểu đồ công suất được vẽ dạng bậc thang (`steps-post`) để khớp với phép tính theo công suất đầu khoảng.

Nếu hai bản ghi cách nhau hơn 10 phút hoặc có chênh lệch thời gian không dương (ví dụ đồng hồ hệ thống bị lùi giờ), ứng dụng bỏ qua khoảng đó khi tính điện năng và tốc độ hao pin; đường biểu đồ được ngắt tại các khoảng gián đoạn hơn 10 phút hoặc bị lùi giờ (`< 0` giây).

## 3. Công nghệ sử dụng

| Công nghệ | Vai trò |
| --- | --- |
| Python | Xử lý dữ liệu, đọc XML (`xml.etree.ElementTree`), điều phối các tác vụ định kỳ và kết nối các mô-đun. |
| Tkinter và ttk | Xây dựng cửa sổ, các thẻ chức năng, thanh tiến trình có kiểu màu riêng, bảng dữ liệu và hộp thoại. |
| psutil | Đọc trạng thái pin, thời gian dùng pin còn lại và mức sử dụng CPU, RAM. |
| Matplotlib | Vẽ biểu đồ theo thời gian (dạng đường, bậc thang, chấm tròn điểm lẻ) và nhúng biểu đồ vào cửa sổ Tkinter. |
| SQLite và mô-đun `sqlite3` | Lưu và truy vấn lịch sử trên máy, không cần cài máy chủ cơ sở dữ liệu. |
| PowerShell và `powercfg` | Đọc tên CPU và tạo báo cáo pin dạng XML trên Windows. |

## 4. Cấu trúc dự án

Đặt các tệp sau trong cùng thư mục `Laptop_energy_monitor`.

| Tệp | Nhiệm vụ |
| --- | --- |
| [main.py](main.py) | Khởi động ứng dụng, cấu hình giao diện và kiểu thanh pin, tạo cửa sổ và bốn thẻ, lên lịch cập nhật chỉ số, tính công suất, xử lý trạng thái nguồn (`Chưa xác định` / `Đang cắm sạc` / `Đang dùng pin` / `Không có pin`) cùng thời gian còn lại, cảnh báo pin yếu và ghi lịch sử. |
| [config.py](config.py) | Khai báo đường dẫn cơ sở dữ liệu, định dạng thời gian, ngưỡng cảnh báo, màu sắc, phông chữ, mức nền, mức công suất mặc định (`CONG_SUAT_MAC_DINH = 20`), bảng công suất CPU và trạng thái dùng chung. |
| [hardware.py](hardware.py) | Nhận diện CPU Intel hoặc AMD, chọn mức công suất tham chiếu và đọc/cộng tổng dung lượng pin từ báo cáo XML của Windows (kiểm tra lỗi từng trường, hỗ trợ nhiều pin và dọn tệp tạm). |
| [database.py](database.py) | Tạo bảng, ghi và truy vấn dữ liệu (hỗ trợ giá trị `NULL` cho trạng thái nguồn chưa xác định), sao lưu, xóa lịch sử, xử lý khoảng gián đoạn/lùi giờ và tính các chỉ số thống kê. |
| [tabs.py](tabs.py) | Xây dựng nội dung bốn thẻ, xử lý thao tác của người dùng (xóa lịch sử đồng thời làm mới thẻ Thống kê), đổi màu thanh pin, cập nhật bảng lịch sử và vẽ biểu đồ (`steps-post`, đánh dấu điểm lẻ, tự thêm giây khi dữ liệu dưới 10 phút). |
| [ui_widgets.py](ui_widgets.py) | Cung cấp các hàm tạo nhãn, khung thông tin và nút bấm có kiểu hiển thị thống nhất. |
| [requirements.txt](requirements.txt) | Liệt kê hai thư viện cần cài bằng pip là `psutil` và `matplotlib`. |
| [.gitignore](.gitignore) | Yêu cầu Git bỏ qua môi trường ảo, bộ nhớ đệm Python, dữ liệu cá nhân, bản sao lưu và tệp sinh ra khi đóng gói. |
| README.md | Giới thiệu dự án và hướng dẫn cài đặt, sử dụng. |

Khi khởi động lần đầu, ứng dụng tự tạo **`history.db`** bên cạnh `main.py`. Bảng `history` gồm bốn trường là `time` (thời gian), `battery` (mức pin), `watt` (công suất ước tính) và `plugged` (`1` khi cắm sạc, `0` khi dùng pin, `NULL` khi chưa xác định). Tệp này chứa lịch sử cá nhân và đã được khai báo trong `.gitignore`.

## 5. Yêu cầu hệ thống

- **Hệ điều hành** — Khuyến nghị Windows 10 hoặc 11 có PowerShell và `powercfg` để sử dụng đầy đủ chức năng phần cứng.
- **Python** — Khuyến nghị Python 3.11 hoặc 3.12 có pip, Tkinter và SQLite. Dự án chưa quy định phiên bản Python tối thiểu.
- **Phần cứng** — Laptop có pin được hệ điều hành nhận diện. Chức năng đánh giá sức khỏe pin cần báo cáo XML có mục `Batteries` với đủ `DesignCapacity` (> 0) và `FullChargeCapacity` cho từng pin.
- **Quyền truy cập** — Người dùng cần quyền ghi vào thư mục dự án để lưu lịch sử và thư mục tạm của Windows để tạo rồi xóa báo cáo pin tạm thời.

## 6. Hướng dẫn cài đặt và sử dụng

### Bước 1. Mở thư mục dự án

Nếu tải dự án dưới dạng ZIP, hãy giải nén trước. Mở thư mục chứa `main.py` và `requirements.txt` trong File Explorer, nhập `powershell` vào thanh địa chỉ rồi nhấn Enter.

### Bước 2. Cài thư viện và khởi chạy
Cài thư viện bằng lệnh :\
python -m pip install psutil matplotlib.

### Bước 3. Sử dụng ứng dụng

1. Mở **Giám sát** để xem thông số hiện tại. Ứng dụng tự ghi lịch sử khi nhận diện được pin, kể cả lúc cắm sạc.
2. Chọn **Sức khỏe pin → Quét từ hệ thống** để xem dung lượng và tỷ lệ sức khỏe pin. Ứng dụng xếp loại **Tốt** từ 80% trở lên, **Trung bình** từ 50% đến dưới 80% và **Kém** dưới 50%.
3. Sau khoảng 10 giây, mở **Lịch sử → Làm mới** để kiểm tra bản ghi mới. Chọn **Sao lưu DB** và lưu bản sao với tên khác nếu cần giữ dữ liệu.
4. Mở **Thống kê**, chọn ngày có dữ liệu và nhấn **Phân tích** để cập nhật biểu đồ và kết luận. Nếu mới có 1 bản ghi hoặc có điểm lẻ bị ngắt quãng, điểm đó được đánh dấu bằng chấm tròn; hãy chờ có thêm bản ghi rồi phân tích lại để xem đường nối.

> **Cẩn thận khi xóa dữ liệu**  
> Sau khi bạn xác nhận, nút **Xóa lịch sử** sẽ xóa toàn bộ bản ghi của tất cả các ngày (kể cả những bản ghi nằm ngoài 500 dòng đang hiển thị), đồng thời làm mới cả bảng **Lịch sử** và thẻ **Thống kê**. Hãy sao lưu trước nếu cần giữ lại lịch sử.

## 7. Hạn chế

- Công thức công suất dùng tải CPU và mức nền cố định theo mô hình. Màn hình, GPU, ổ đĩa và các thiết bị ngoại vi đều có thể làm mức tiêu thụ thực tế khác đáng kể so với kết quả hiển thị.
- Các CPU cùng hậu tố có thể có giới hạn công suất khác nhau. Với dòng CPU có mức tham chiếu thấp hơn 8 W như Intel Y (4,5 W), công suất nền tự hạ theo `0,4 × tham_chieu` (tức **1,8 W → 4,5 W** thay vì giữ mức nền cố định 8 W); đây vẫn chỉ là hệ số xấp xỉ.
- Việc đọc tên CPU và quét sức khỏe pin phụ thuộc vào công cụ của Windows. Nếu hệ thống không nhận diện được pin, ứng dụng vẫn hiển thị CPU và RAM nhưng sẽ không ghi lịch sử mới.
- Ứng dụng chỉ thu thập dữ liệu khi đang chạy. Nếu đóng cửa sổ hoặc máy ngủ trong thời gian dài, thống kê có thể thiếu một phần hoạt động trong ngày.
- Cơ sở dữ liệu tiếp tục tăng theo thời gian vì ứng dụng chưa tự dọn bản ghi cũ. Giao diện hiện chỉ hỗ trợ xóa toàn bộ lịch sử.

## 8. Hướng phát triển

1. **Cải thiện độ chính xác** bằng cách ưu tiên số liệu công suất xả pin khi thiết bị hỗ trợ, cho phép hiệu chỉnh mức tham chiếu và có cách ước tính riêng cho các CPU công suất rất thấp.
2. **Mở rộng thống kê** để so sánh theo tuần, tháng và tách riêng điện năng ước tính khi dùng pin với khi cắm sạc.
3. **Quản lý lịch sử linh hoạt hơn** bằng bộ lọc theo khoảng ngày, tùy chọn xóa dữ liệu cũ, khôi phục bản sao lưu và xuất CSV hoặc Excel.
4. **Bổ sung tùy chọn cá nhân** để thay đổi ngưỡng cảnh báo, chu kỳ cập nhật và chu kỳ ghi dữ liệu ngay trên giao diện.
5. **Hỗ trợ chạy nền** ở khay hệ thống và đóng gói thành tệp thực thi Windows để người dùng có thể chạy ứng dụng mà không cần cài Python riêng.
## Thông tin sinh viên :
- Họ và tên : Vũ Trung Kiên.
- Lớp hành chính : T26CQHT01-B.
- Môn : Nhập môn tin học lập trình.
- Mã SV : B26DCCN354.