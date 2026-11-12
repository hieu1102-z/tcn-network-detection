# Giai đoạn 2 — EDA và kiểm tra chất lượng dữ liệu

Cập nhật 12/11/2026: EDA phục vụ hai benchmark khoảng 200.000 flow theo [03](03_tien_xu_ly_va_chia_tap.md). Tái dùng báo cáo/audit chỉ khi source hash và schema đúng bản CSV hiện tại; EDA của bản CICIDS2017 thiếu metadata trước đây không thay được EDA bản flow mới.

## 1. Mục tiêu, input và output

**Mục tiêu:** hiểu dữ liệu, xác định lỗi và chọn protocol chia tập khả thi trước tuning.

**Input:** raw và manifest của giai đoạn 1; schema và mapping nhãn dự kiến.

**Output:** `eda_report.md`, `quality_summary.csv`, `label_distribution.csv`, `feature_statistics.csv`, `temporal_coverage.csv`, danh sách cột loại/giữ và biểu đồ trong `reports/<dataset>/eda/`.

Thực hiện độc lập cho cả hai dataset. EDA tổng quan trước chia chỉ dùng kiểm tra cấu trúc, chất lượng và thiết kế protocol. Việc chọn đặc trưng bằng tương quan với nhãn, chọn clipping, biến đổi hoặc siêu tham số chỉ dùng train; không dùng test để tối ưu các quyết định này.

## 2. Quy trình chi tiết

### Bước 1 — Kiểm kê schema

- Strip khoảng trắng tên cột; phát hiện tên bị trùng sau chuẩn hóa, cột index, nhãn, metadata và feature.
- Đếm dòng/cột từng file, kiểu dữ liệu, đơn vị, tỷ lệ ép kiểu thất bại và schema khác nhau.
- Kiểm tra timestamp với format/day-first/timezone khai báo rõ; giữ cả chuỗi gốc và giá trị parse.
- Sinh `row_id` ổn định từ hash file và chỉ số bản ghi gốc trước khi lọc/sắp xếp.

### Bước 2 — Khảo sát chất lượng

| Vấn đề | Thống kê cần xuất | Hành động dự kiến |
| --- | --- | --- |
| NaN, +inf, -inf | Theo cột, file, nhãn | Inf → NaN; imputation học trên train |
| Nhãn trống/lạ | Số lượng và ví dụ | Quarantine; kiểm tra mapping |
| Trùng bản ghi | Trong và giữa file | Phân biệt duplicate thu thập với flow giống nhau hợp lệ |
| Định danh trùng, nhãn khác | Count và nhóm mâu thuẫn | Kiểm tra nguồn; quarantine nếu chưa giải quyết |
| Hằng hoặc gần hằng | Unique count, tỷ lệ giá trị phổ biến | Quyết định bỏ trên train |
| Giá trị âm/vượt miền | Theo định nghĩa đặc trưng | Không xóa tất cả giá trị âm nếu chưa xác minh ý nghĩa |
| Lỗi timestamp | Missing, parse fail, đảo thứ tự | Sửa có quy tắc hoặc loại khỏi track temporal |
| Thiếu feature theo file | Ma trận file × feature | Kiểm tra xem missingness có tiết lộ tên file/nhãn |

Không tính trùng chỉ trên feature đã làm tròn rồi xóa hàng loạt: nhiều flow hợp lệ có cùng thống kê. Dùng dấu vết nguồn và metadata xác định bản ghi lặp; trình bày tiêu chí cụ thể.

### Bước 3 — Phân tích nhãn và mất cân bằng

1. Xuất count và phần trăm từng nhãn gốc/chuẩn hóa theo file và thời gian.
2. Tính tỷ lệ lớp lớn nhất/lớp nhỏ nhất và Accuracy của dự đoán luôn lớp lớn nhất.
3. Vẽ bar chart cả thang tuyến tính và log nếu cần.
4. Kiểm tra BENIGN nằm ở những khoảng thời gian nào, có nhóm/capture chỉ chứa một nhãn không.
5. Không cân bằng toàn dataset để vẽ phân bố chính; hình lấy mẫu phải ghi cách lấy mẫu.

Ví dụ từ [báo cáo EDA final CICDDoS2019](../reports/cicddos2019/eda/all/eda_report.md): trong 50.063.112 dòng đã quét có 56.863 BENIGN. Dự đoán tất cả là ATTACK đạt Accuracy nhị phân khoảng 99,8864% nhưng Recall_BENIGN bằng 0 và balanced accuracy bằng 0,5. Đây là phép tính từ phân bố nhãn, không phải kết quả huấn luyện; minh họa vì sao cần Macro-F1 và metric từng lớp. Phạm vi là các CSV hiện có, chưa khẳng định đầy đủ mọi phần của bản phát hành gốc.

### Bước 4 — Phân tích đặc trưng

- Với mỗi feature số: count hợp lệ, missing%, inf%, mean, std, min, p1, p25, median, p75, p99, max.
- Histogram và boxplot cho duration, packet count, byte count, tốc độ, inter-arrival time; ghi rõ đơn vị.
- Dùng trục log hoặc log1p để quan sát đuôi dài, chưa mặc nhiên áp biến đổi này cho model.
- Tính Pearson/Spearman trên train; phát hiện cột lặp, tỷ lệ tương quan cao. Với tập rất lớn, dùng mẫu train có seed và báo số mẫu.
- Xem phân bố theo lớp trên train; không lựa chọn đặc trưng từ importance tính trên toàn bộ dữ liệu.

### Bước 5 — Xác minh tính thời gian và nhóm

1. Tính flow count/giây hoặc/phút, tỷ lệ nhãn theo thời gian và độ dài các đợt tấn công.
2. Thử nhóm theo `(capture_id, destination_host)`; IP chỉ làm khóa, không vào feature. Với câu hỏi theo kết nối có thể dùng session/5-tuple nhưng phải đo độ dài nhóm vì một flow thường đã tổng hợp một kết nối.
3. Xuất số flow/nhóm, gap/span/precision, độ dài nhóm và phân bố valid_length với L=16, G=120 giây, H=600 giây khởi đầu; block tối đa 64 flow, không cắt theo nhãn.
4. Protocol chính giữ target thiếu history bằng left-padding+mask: báo tỷ lệ singleton/short history và nhãn đổi trong window, không gọi padding là flow thật.
5. Báo class support và nhóm theo block/component cho split mục tiêu 70/15/15. Đây là group benchmark trong capture, không dùng feasibility temporal cũ để chọn protocol mới.

Một CSV chứa một kịch bản tấn công không tự động là một phiên liên tục. Không nối file theo tên rồi coi là trục thời gian. Nếu thiếu metadata để xác minh thứ tự, dừng track temporal và quay lại lựa chọn bản dữ liệu.

### Bước 6 — Lập danh sách leakage cần kiểm tra

- Label hoặc mã dẫn xuất còn trong X; tên file, row index, lịch phát tấn công, IP đặc thù testbed.
- Duplicate của cùng flow giữa file hoặc split; các cửa sổ chồng lấn cắt qua split.
- Port/protocol quá gắn với nhãn: không tự động loại, nhưng cần ablation và thảo luận khả năng tổng quát hóa.
- Đặc trưng hoàn chỉnh của flow không có tại thời điểm phát hiện sớm. Phạm vi hiện tại là **phát hiện khi flow hoàn tất**; phát hiện giữa flow cần dataset/features khác.
- Fit scaler, imputer, chọn feature hoặc resampling trước chia tập.

## 3. Lệnh EDA đã có trong dự án

### 3.1. Phạm vi báo cáo chính thức

Tạo **báo cáo từng CSV và báo cáo tổng hợp dataset**. Quét toàn bộ dữ liệu cho counts, nhãn, missing, inf và kiểm tra trùng liên file; có thể đọc theo chunk. 10.000 dòng đầu chỉ dùng kiểm tra nhanh. Quantile, correlation và hình nặng có thể dùng mẫu đại diện xuyên suốt dữ liệu với seed, ghi rõ cỡ mẫu; không gọi thống kê trên mẫu là toàn bộ.

Các script theo dataset hiện có hỗ trợ:

```powershell
python src/eda-cicddos2019.py --row 0 --chunk 100000 --all --output-dir reports/cicddos2019/eda_v2
python src/eda-cicddos2019.py --row 0 --chunk 100000 --file --output-dir reports/cicddos2019/eda_v2
python src/eda-cicids2017.py --row 0 --chunk 50000 --all --encoding cp1252 --output-dir reports/cicids2017/eda_v2
python src/eda-cicids2017.py --row 0 --chunk 50000 --file --encoding cp1252 --output-dir reports/cicids2017/eda_v2
```

Với output-dir trên, `--all` ghi tại `reports/<dataset>/eda_v2/all/eda_report.md`; `--file` tại `reports/<dataset>/eda_v2/files/<file_stem>/eda_report.md`. Dùng thư mục mới nếu `eda_v2` đã có kết quả cần giữ. Hai chế độ chạy riêng, không ghép flag; ưu tiên `--all` và tái dùng bảng theo file/audit, chỉ chạy thêm `--file` khi cần báo cáo chi tiết chưa có để tránh quét raw lặp lại. Đối chiếu row count và cấu hình trước khi gọi là quét toàn bộ. Xem thêm [hướng dẫn chạy hiện có](../notes/huong-dan-chay-eda.md).

### 3.2. Khảo sát nhanh bằng script theo dataset

Chạy từ thư mục gốc, trong môi trường đã cài `requirements.txt`:

```powershell
python src/eda-cicddos2019.py --row 100000 --chunk 50000 --file --output-dir reports/cicddos2019/eda_sample
python src/eda-cicids2017.py --row 100000 --chunk 50000 --file --output-dir reports/cicids2017/eda_sample --encoding cp1252
```

Các lệnh này khảo sát **100.000 dòng đầu mỗi CSV**, tạo báo cáo riêng cho từng file. Đây không phải mẫu ngẫu nhiên của toàn dataset. Dùng `--row 0 --chunk 100000` để quét toàn bộ và `--all` để tổng hợp, kiểm tra trùng liên file. Script `scripts/audit_flow_csv.py` đã có để kiểm toán full CSV theo file: row/label counts, timestamp parse/precision/ranges và duration bất thường. Phân tích block/mask/coverage của protocol mới vẫn cần bổ sung; không coi audit thời gian là learned preprocessing.

`--data-dir` chỉ định thư mục chứa CSV; đối số vị trí là số dòng, không phải đường dẫn file. Không giả định CSV bất kỳ có timestamp/IP; kiểm tra header trước.

## 4. Thang đo và nghiệm thu

- 100% file trong phạm vi có thống kê hoặc ghi rõ lỗi parse; đối soát tổng số dòng.
- Có tỷ lệ missing/inf/duplicate, phân bố lớp và metadata theo file.
- Có biểu đồ và support cho BENIGN, từng loại tấn công và bản gộp nhị phân; không chỉ hình trên mẫu thuận tiện.
- Mọi loại bỏ có lý do, số lượng và quy tắc tái lập.
- Có quyết định tạo nhóm, thứ tự, flow availability và split khả thi; chưa đạt các điều này thì chưa chuyển sang TCN.

## 5. Lưu ý

Khi đọc chunk, cộng counts bằng streaming; quantile/correlation có thể cần thuật toán xấp xỉ hoặc mẫu cố định. Ghi phương pháp và sai số nếu dùng xấp xỉ. Không cộng số duplicate từng chunk rồi gọi đó là duplicate toàn tập. Không xem label dùng trong khảo sát train là feature đầu vào.

## 6. EDA phục vụ PCAP, anomaly và botnet

- Theo host/window, khảo sát số đích/cổng đích unique, flow rate, tỷ lệ TCP SYN và lượng byte; so sánh normal với scan/flood khi có nhãn.
- Theo cặp host–đích, khảo sát inter-connection intervals, mean/std/CV và số lần kết nối để chuẩn bị beaconing. Đều đặn không đủ kết luận botnet vì dịch vụ hợp lệ cũng có thể định kỳ.
- Theo graph window, thống kê số node/edge, degree và thành phần liên thông; không suy ra topology C2 chỉ từ nhãn Bot.
- Xác minh độ đầy đủ capture, timestamp, packet loss và các cột không có khi chạy online. Track realtime dùng đặc trưng từ dữ liệu đã khả dụng; các thống kê full-flow chỉ dành cho track flow hoàn tất nếu chưa trích lại snapshot.

## 7. Đầu ra nhanh cần cho benchmark mới

- Gộp full counts/chất lượng vào lượt metadata indexing khi cùng reader/policy; reuse source hashes để tránh quét lại không cần thiết.
- Thống kê toàn nguồn bằng streaming; quantile/correlation/biểu đồ dùng reservoir có seed, tối đa khoảng 50.000 dòng theo ngân sách; báo rõ mẫu. Không tạo pairplot mọi cột.
- Sau sampling/split, bổ sung raw → cleaned → selected counts theo lớp/file, quota thực tế, block/component sizes, split support và valid-length/span coverage.
- Benchmark phân tầng có tỷ lệ khác raw. Validation/test giữ phân bố benchmark đã khóa, không resample theo model; không gọi đó là phân bố traffic tự nhiên.
- EDA toàn raw phục vụ chất lượng/phạm vi/sampling. Feature selection theo nhãn, imputation/scaling/weighting chỉ học trên train sau khóa split. Các output yêu cầu mới chưa mặc nhiên có đủ trong EDA script hiện tại.
