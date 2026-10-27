# Giai đoạn 2 — EDA và kiểm tra chất lượng dữ liệu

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

Ví dụ từ **báo cáo lịch sử** `reports/stage1.md`: mẫu 100.000 dòng DNS có 98.290 DrDoS_DNS và 1.710 BENIGN. Dự đoán tất cả là tấn công đạt 98,29% Accuracy nhưng Recall_BENIGN bằng 0 và balanced accuracy bằng 0,5. Đây là minh họa vì sao cần Macro-F1, không phải thống kê toàn CICDDoS2019; cần chạy lại trên phiên bản raw được khóa.

### Bước 4 — Phân tích đặc trưng

- Với mỗi feature số: count hợp lệ, missing%, inf%, mean, std, min, p1, p25, median, p75, p99, max.
- Histogram và boxplot cho duration, packet count, byte count, tốc độ, inter-arrival time; ghi rõ đơn vị.
- Dùng trục log hoặc log1p để quan sát đuôi dài, chưa mặc nhiên áp biến đổi này cho model.
- Tính Pearson/Spearman trên train; phát hiện cột lặp, tỷ lệ tương quan cao. Với tập rất lớn, dùng mẫu train có seed và báo số mẫu.
- Xem phân bố theo lớp trên train; không lựa chọn đặc trưng từ importance tính trên toàn bộ dữ liệu.

### Bước 5 — Xác minh tính thời gian và nhóm

1. Tính flow count/giây hoặc/phút, tỷ lệ nhãn theo thời gian và độ dài các đợt tấn công.
2. Thử nhóm theo `(capture_id, destination_host)`; IP chỉ làm khóa, không vào feature. Với câu hỏi theo kết nối có thể dùng session/5-tuple nhưng phải đo độ dài nhóm vì một flow thường đã tổng hợp một kết nối.
3. Xuất số flow/nhóm, median/p95 độ dài nhóm, thời gian gián đoạn và số cửa sổ dự kiến với L = 16, 32, 64.
4. Kiểm tra tỷ lệ cửa sổ đổi nhãn và tỷ lệ flow mất do thiếu lịch sử; không nhóm theo nhãn hoặc tên file tấn công.
5. Đánh giá khả năng chia block theo thời gian mà mỗi split vẫn có cả hai lớp.

Một CSV chứa một kịch bản tấn công không tự động là một phiên liên tục. Không nối file theo tên rồi coi là trục thời gian. Nếu thiếu metadata để xác minh thứ tự, dừng track temporal và quay lại lựa chọn bản dữ liệu.

### Bước 6 — Lập danh sách leakage cần kiểm tra

- Label hoặc mã dẫn xuất còn trong X; tên file, row index, lịch phát tấn công, IP đặc thù testbed.
- Duplicate của cùng flow giữa file hoặc split; các cửa sổ chồng lấn cắt qua split.
- Port/protocol quá gắn với nhãn: không tự động loại, nhưng cần ablation và thảo luận khả năng tổng quát hóa.
- Đặc trưng hoàn chỉnh của flow không có tại thời điểm phát hiện sớm. Phạm vi hiện tại là **phát hiện khi flow hoàn tất**; phát hiện giữa flow cần dataset/features khác.
- Fit scaler, imputer, chọn feature hoặc resampling trước chia tập.

## 3. Lệnh EDA đã có trong dự án

Chạy từ thư mục gốc, trong môi trường đã cài `requirements.txt`:

```powershell
python src/stage1_eda.py DrDoS_DNS.csv --nrows 100000 --output-dir reports/cicddos2019/eda_sample/figures --report-dir reports/cicddos2019/eda_sample
```

Đây là khảo sát **100.000 dòng đầu**. Lệnh `--nrows 0` đọc toàn bộ vào RAM nên chỉ dùng khi đủ bộ nhớ. Script hiện tại hỗ trợ thống kê cơ bản và biểu đồ nhãn; các bảng thời gian, kiểm tra liên file và báo cáo nâng cao ở trên cần triển khai thêm.

Với dataset thứ hai, có thể truyền đường dẫn CSV thật làm đối số vị trí thay vì tên file. Không giả định CSV bất kỳ có timestamp/IP; kiểm tra header trước.

## 4. Thang đo và nghiệm thu

- 100% file trong phạm vi có thống kê hoặc ghi rõ lỗi parse; đối soát tổng số dòng.
- Có tỷ lệ missing/inf/duplicate, phân bố lớp và metadata theo file.
- Có biểu đồ cho cả hai lớp và support thực, không chỉ Accuracy hoặc hình trên mẫu thuận tiện.
- Mọi loại bỏ có lý do, số lượng và quy tắc tái lập.
- Có quyết định tạo nhóm, thứ tự, flow availability và split khả thi; chưa đạt các điều này thì chưa chuyển sang TCN.

## 5. Lưu ý

Khi đọc chunk, cộng counts bằng streaming; quantile/correlation có thể cần thuật toán xấp xỉ hoặc mẫu cố định. Ghi phương pháp và sai số nếu dùng xấp xỉ. Không cộng số duplicate từng chunk rồi gọi đó là duplicate toàn tập. Không xem label dùng trong khảo sát train là feature đầu vào.
