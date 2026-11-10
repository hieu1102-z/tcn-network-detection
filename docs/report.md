# Báo cáo đề tài: Phát hiện tấn công mạng bằng TCN mở rộng

**Phiên bản:** tổng hợp kết quả EDA và preprocess, cập nhật ngày 10/11/2026.
**Dữ liệu thực nghiệm:** CICDDoS2019 và CICIDS2017, theo các CSV hiện có của dự án.  
**Trạng thái:** đã hoàn thành EDA và preprocess benchmark dạng bảng cho cả hai dataset, xuất train/validation/test và kiểm tra tính nhất quán; chưa hoàn thành xác minh temporal, huấn luyện và đánh giá mô hình.

## Tóm tắt

Đề tài hướng tới phân loại lưu lượng bình thường và các loại tấn công, đồng thời nghiên cứu khả năng khai thác lịch sử luồng bằng TCN mở rộng. Giai đoạn hiện tại đã khảo sát 50.063.112 bản ghi CICDDoS2019 và 2.830.743 bản ghi CICIDS2017 bằng phương pháp đọc theo chunk, kết hợp thống kê toàn tập và lấy mẫu ngẫu nhiên cho các phép phân tích tốn bộ nhớ.

EDA phát hiện mất cân bằng mạnh, giá trị thiếu/vô cực, giá trị âm cần xác minh, cột hằng và các lớp rất hiếm. CICDDoS2019 có BENIGN chỉ chiếm 0,113583%; CICIDS2017 có 308.381 bản ghi lặp theo phép so sánh EDA. Những phát hiện này là cơ sở thiết kế preprocess. Quy trình đã tạo benchmark 199.616 dòng CICIDS2017 và 199.999 dòng CICDDoS2019, chia nguyên nhóm predictor để hạn chế rò rỉ do dòng trùng, fit transformer chỉ trên train và xuất CSV cho thực nghiệm bảng. Chưa có kết quả Accuracy, F1 hay bằng chứng TCN vượt baseline; các phần mô hình và đánh giá vẫn là kế hoạch.

## 1. Bài toán và mục tiêu nghiên cứu

### 1.1. Bài toán

Đầu vào là đặc trưng thống kê của các network flow. Mục tiêu chính là phân loại đa lớp gồm BENIGN và từng loại tấn công trong mỗi dataset; phân loại nhị phân BENIGN/ATTACK là thực nghiệm bổ sung. Hai dataset được xử lý và đánh giá độc lập, không trộn rồi chia ngẫu nhiên.

Đơn vị dự đoán dự kiến là flow sau khi hoàn tất. Với mô hình chuỗi, nhãn đích là nhãn flow cuối cửa sổ. Việc phát hiện trong khi flow chưa kết thúc cần bộ đặc trưng và quy trình riêng, hiện chưa thực hiện.

### 1.2. Mục tiêu và giới hạn hiện tại

1. Hiểu phân bố, chất lượng và khác biệt đặc trưng giữa các lớp.
2. Xây dựng phép chia tập có kiểm soát leakage, bảo toàn nhãn và metadata.
3. Huấn luyện các baseline và TCN trên cùng dữ liệu đánh giá.
4. Kiểm chứng đóng góp của mô hình mở rộng bằng thực nghiệm đối chứng.
5. Chuẩn bị hướng triển khai offline/realtime và kiểm thử lab theo phạm vi đề tài.

Hiện đã có EDA mô tả, benchmark và phép chia theo nhóm predictor cho track bảng. Xác minh thời gian/host/session và các mục tiêu mô hình chưa hoàn thành. Tính phù hợp của TCN phụ thuộc khả năng dựng chuỗi có ý nghĩa; không mặc định thứ tự dòng CSV là thứ tự hành vi.

## 2. Dữ liệu và phương pháp EDA đã thực hiện

### 2.1. Phạm vi dữ liệu

| Hạng mục | CICDDoS2019 | CICIDS2017 |
|---|---:|---:|
| CSV đã quét | 11 | 8 |
| Bản ghi đã đọc | 50.063.112 | 2.830.743 |
| Số cột trong báo cáo, gồm nhãn/metadata | 88 | 79 |
| Số nhãn quan sát | 13 | 15 |
| Mẫu ngẫu nhiên tổng quan | 200.000 | 200.000 |
| Giới hạn mẫu phân tầng mỗi nhãn | 2.000 | 2.000 |
| Chunk size | 100.000 | 100.000 |

“Toàn bộ” ở đây là toàn bộ CSV trong lần chạy, không khẳng định đã tải đủ mọi phần của bản phát hành gốc. Cần bổ sung manifest, checksum và xác minh nguồn/phiên bản. CICDDoS2019 có Flow ID, IP và Timestamp; bản CICIDS2017 hiện dùng không có các trường này.

### 2.2. Cách tính và khả năng tái lập

- `--row 0 --all`: đọc mọi dòng và tổng hợp một báo cáo mỗi dataset.
- Count, mean, std, min/max, missing/inf và phân bố nhãn được tổng hợp trên mọi dòng quét; mean/std xét các giá trị số hữu hạn.
- Phân vị, Pearson, histogram, boxplot và ngoại lai tổng quan tính trên mẫu ngẫu nhiên 200.000 dòng, seed 42.
- Scatter/pairplot dùng thêm giới hạn `--plot-sample`; con số cụ thể cần lưu từ lệnh chạy/log vì báo cáo hiện chưa lưu toàn bộ cấu hình thực thi.
- Phân vị theo nhãn dùng mẫu ngẫu nhiên tối đa 2.000 dòng mỗi lớp; bộ lấy mẫu riêng dùng seed 43. Lớp ít hơn giới hạn được giữ toàn bộ.
- `label_quality.csv` tổng hợp chất lượng theo cột/nhãn trên mọi dòng đọc; các giá trị âm chỉ là cảnh báo, chưa phải kết luận lỗi miền.
- Kiểm tra trùng sử dụng fingerprint 128-bit lưu SQLite, bỏ cột `Unnamed:*`, vẫn giữ các trường khác, kể cả nhãn/metadata. Có xác suất va chạm nhỏ và phụ thuộc cách biểu diễn chuỗi; chưa kiểm tra trùng feature có nhãn mâu thuẫn.

Mẫu phân tầng giúp quan sát lớp hiếm, không khắc phục việc thiếu bản ghi gốc. Hình ATTACK gộp từ mẫu phân tầng không phản ánh hỗn hợp tự nhiên giữa các lớp tấn công. Bộ nhớ DataFrame ghi trong báo cáo là của mẫu, không phải peak RAM toàn tiến trình.

### 2.3. Nguồn bằng chứng

- [Báo cáo CICDDoS2019](../reports/cicddos2019/eda/all/eda_report.md), [quyết định chất lượng](../reports/cicddos2019/eda/all/quality_decisions.md).
- [Báo cáo CICIDS2017](../reports/cicids2017/eda/all/eda_report.md), [quyết định chất lượng](../reports/cicids2017/eda/all/quality_decisions.md).
- Mã nguồn: [EDA CICDDoS2019](../src/eda-cicddos2019.py), [EDA CICIDS2017](../src/eda-cicids2017.py), [phân tích theo nhãn](../src/eda_labels.py).

## 3. Kết quả EDA CICDDoS2019

### 3.1. Phân bố nhãn

| Nhãn | Số dòng | Tỷ lệ (%) |
|---|---:|---:|
| TFTP | 20.082.580 | 40,114526 |
| DrDoS_SNMP | 5.159.870 | 10,306730 |
| DrDoS_DNS | 5.071.011 | 10,129236 |
| DrDoS_MSSQL | 4.522.492 | 9,033581 |
| DrDoS_NetBIOS | 4.093.279 | 8,176238 |
| DrDoS_UDP | 3.134.645 | 6,261387 |
| DrDoS_SSDP | 2.610.611 | 5,214640 |
| DrDoS_LDAP | 2.179.930 | 4,354364 |
| Syn | 1.582.289 | 3,160589 |
| DrDoS_NTP | 1.202.642 | 2,402252 |
| UDP-lag | 366.461 | 0,731998 |
| BENIGN | 56.863 | 0,113583 |
| WebDDoS | 439 | 0,000877 |

Nguồn: [labels.csv](../reports/cicddos2019/eda/all/tables/labels.csv). Tổng tấn công là 50.006.249 dòng, khoảng 99,886417%. Dự đoán mọi dòng là ATTACK đã cho Accuracy nhị phân khoảng 99,8864% nhưng Recall_BENIGN bằng 0. Đây là phép tính từ phân bố, không phải kết quả huấn luyện. Do đó Accuracy riêng lẻ không đủ đánh giá.

### 3.2. Chất lượng dữ liệu

| Phát hiện | Kết quả | Nhận xét |
|---|---:|---|
| NaN tại Flow Bytes/s | 249.024; 0,497420% số dòng | Cần chính sách imputation |
| +inf tại Flow Bytes/s | 1.114.212 | Chuyển thành missing có log khi tiền xử lý |
| +inf tại Flow Packets/s | 1.363.236 | Không đưa trực tiếp vào model |
| Ô âm trong các cột số bổ sung | 122.301.922 ô, 6 cột | Nhiều ô trên một dòng; không phải số dòng lỗi |
| Cột hằng trên giá trị hữu hạn | 12 | Xác nhận trên train trước khi loại |
| Duplicate theo fingerprint hiện tại | 0 | Không chứng minh không có duplicate theo feature/nhãn mâu thuẫn |
| Nhãn thiếu | 0 | Vẫn cần mapping nhãn tường minh |

Các giá trị âm tập trung ở Init_Win_bytes_backward (49.748.607 ô), Init_Win_bytes_forward (47.963.383), min_seg_size_forward (9.903.535), Fwd Header Length và bản `.1` (mỗi cột 7.343.100), Bwd Header Length (197). Hai cột Init_Win có thể chứa sentinel; phải xác minh theo extractor/protocol trước khi quyết định. Không xóa hơn 122 triệu “dòng” vì đây là số ô cộng theo cột.

12 cột hằng đều bằng 0 trên phần hữu hạn: sáu cột Fwd/Bwd Avg Bytes/Bulk, Avg Packets/Bulk, Avg Bulk Rate; Bwd PSH Flags, Bwd URG Flags, Fwd URG Flags, ECE Flag Count, FIN Flag Count và PSH Flag Count. Danh sách này là phát hiện của phạm vi CSV hiện tại, không suy rộng mọi phiên bản dataset.

Nguồn: [missing/inf](../reports/cicddos2019/eda/all/tables/missing_and_infinity.csv), [chất lượng theo nhãn](../reports/cicddos2019/eda/all/tables/label_quality.csv), [cột hằng](../reports/cicddos2019/eda/all/tables/constant_features.csv).

### 3.3. Khác biệt đặc trưng theo nhãn

| Nhãn | Median Flow Duration, đơn vị gốc | Median Flow Packets/s hữu hạn |
|---|---:|---:|
| BENIGN | 20.851,5 | 191,985 |
| DrDoS_DNS | 1 | 2.000.000 |
| DrDoS_NTP | 999 | 42.289,910 |
| TFTP | 2.997.872 | 1,334 |
| WebDDoS | 173 | 11.904,762 |

Các giá trị lấy từ [feature_stats_by_label.csv](../reports/cicddos2019/eda/all/tables/feature_stats_by_label.csv), không phải median toàn tập, trừ lớp WebDDoS được lấy đủ 439 dòng. Số giá trị hữu hạn của từng feature có thể nhỏ hơn số mẫu lớp, ví dụ Flow Packets/s của BENIGN có 1.984/2.000 giá trị hữu hạn.

DNS có Q1–Q3 Flow Duration là 1–2, BENIGN là 656,5–79.171; khác biệt ở vùng trung tâm gợi ý đây là nhóm feature đáng thử nghiệm. Tuy nhiên TFTP có duration dài và tốc độ median thấp: không thể diễn giải mọi DDoS là “mọi flow đều có packet rate cao”. IQR của TFTP rất rộng; khác biệt median chưa chứng minh tách lớp hay quan hệ nhân quả. Đơn vị thời gian phải được xác minh trước khi chuyển sang giây/tạo cửa sổ.

![CICDDoS2019: duration theo nhãn; hình lấy mẫu phân tầng](../reports/cicddos2019/eda/all/figures/by_label_1.png)

### 3.4. Giá trị của mẫu phân tầng

Mẫu tổng quan có 204 BENIGN và chỉ 3 WebDDoS. Mẫu phân tầng tăng lên 2.000 BENIGN và giữ đủ 439 WebDDoS; các lớp còn lại có 2.000 dòng/lớp. Vì vậy hình theo nhãn có cơ sở mô tả tốt hơn cho hai lớp này, nhưng 439 bản ghi vẫn giới hạn độ chắc chắn khi chia tập và đánh giá WebDDoS. Nguồn: [sample_support.csv](../reports/cicddos2019/eda/all/tables/sample_support.csv).

## 4. Kết quả EDA CICIDS2017

### 4.1. Phân bố nhãn

| Nhãn | Số dòng | Tỷ lệ (%) |
|---|---:|---:|
| BENIGN | 2.273.097 | 80,300366 |
| DoS Hulk | 231.073 | 8,162981 |
| PortScan | 158.930 | 5,614427 |
| DDoS | 128.027 | 4,522735 |
| DoS GoldenEye | 10.293 | 0,363615 |
| FTP-Patator | 7.938 | 0,280421 |
| SSH-Patator | 5.897 | 0,208320 |
| DoS slowloris | 5.796 | 0,204752 |
| DoS Slowhttptest | 5.499 | 0,194260 |
| Bot | 1.966 | 0,069452 |
| Web Attack — Brute Force | 1.507 | 0,053237 |
| Web Attack — XSS | 652 | 0,023033 |
| Infiltration | 36 | 0,001272 |
| Web Attack — Sql Injection | 21 | 0,000742 |
| Heartbleed | 11 | 0,000389 |

Nguồn: [labels.csv](../reports/cicids2017/eda/all/tables/labels.csv). Ba nhãn Web Attack trong raw chứa ký tự thay thế `�`; dấu gạch trong bảng EDA là cách trình bày dễ đọc. Bước preprocess tại mục 6 đã áp dụng mapping tường minh sang nhãn canonical và giữ `label_raw` trong metadata.

Tổng tấn công là 557.646 dòng (19,699634%). Dự đoán toàn BENIGN đạt Accuracy 80,3004% nhưng bỏ sót mọi tấn công. Khác CICDDoS2019, BENIGN là lớp đa số; không thể dùng chung giả định lớp thiểu số cho hai dataset.

### 4.2. Chất lượng dữ liệu

| Phát hiện | Kết quả | Hệ quả |
|---|---:|---|
| NaN Flow Bytes/s | 1.358; 0,047973% số dòng | Cần xử lý missing |
| +inf Flow Bytes/s / Flow Packets/s | 1.509 / 2.867 | Tổng 4.376 ô, không phải 4.376 dòng độc lập |
| Ô âm | 2.446.321, trên 13 cột | Xác minh miền và sentinel |
| Flow Duration âm | 115 dòng; min = -13 | Cần kiểm tra quy tắc duration/IAT/rate |
| Duplicate theo phép so sánh hiện tại | 308.381, khoảng 10,8940% | Nguy cơ giao cắt split nếu chia theo dòng |
| Cột hằng hữu hạn | 8 | Xác nhận trên train |
| Nhãn thiếu | 0 | Vẫn có lỗi biểu diễn ký tự ở nhãn Web Attack |

Nguồn: [chất lượng theo nhãn](../reports/cicids2017/eda/all/tables/label_quality.csv), [thống kê số](../reports/cicids2017/eda/all/tables/descriptive_statistics.csv), [quyết định chất lượng](../reports/cicids2017/eda/all/quality_decisions.md).

Tám cột hằng gồm sáu cột bulk Fwd/Bwd và Bwd PSH Flags, Bwd URG Flags. Fwd Header Length xuất hiện thêm bản `.1`; chưa có kiểm tra equality toàn tập để quyết định loại bản sao. Không đồng nhất tương quan cao với hai cột giống hoàn toàn.

Do không có IP/timestamp/Flow ID trong các CSV hiện dùng, nhiều flow khác nhau có thể có cùng vector thống kê. Không tự động gọi mọi dòng trùng là lỗi thu thập; cần công bố chính sách nhóm bản ghi trùng và đánh giá mức độ ảnh hưởng. Đồng thời phép so sánh đang bao gồm Label, nên còn cần kiểm tra cùng feature nhưng nhãn khác nhau.

### 4.3. Đặc trưng và lớp hiếm

| Nhãn | Median Flow Duration, đơn vị gốc | Median Flow Packets/s hữu hạn |
|---|---:|---:|
| BENIGN | 30.948 | 124,506 |
| PortScan | 48 | 41.666,667 |
| DDoS | 1.892.042,5 | 2,522 |
| DoS Slowhttptest | 63.116.607,5 | 0,111 |
| Heartbleed | 119.261.118 | 40,835 |

Nguồn: [feature_stats_by_label.csv](../reports/cicids2017/eda/all/tables/feature_stats_by_label.csv). PortScan có Q1–Q3 duration 42–61, BENIGN là 170–496.453,5; Slowhttptest có khoảng 20.998.214,75–63.154.320,75. Các mẫu cho thấy nhiều kiểu tấn công có dấu hiệu khác nhau, không thể diễn giải tất cả qua một ngưỡng tốc độ. Chưa có kiểm định hay đánh giá mô hình xác nhận khả năng phân loại.

![CICIDS2017: duration theo nhãn; hình lấy mẫu phân tầng](../reports/cicids2017/eda/all/figures/by_label_1.png)

Mẫu tổng quan chỉ có một dòng mỗi lớp Infiltration, Sql Injection và Heartbleed. Mẫu phân tầng giữ đủ lần lượt 36, 21 và 11 dòng; Bot giữ đủ 1.966 dòng. Việc lấy đủ lớp không làm tăng lượng thông tin gốc: Heartbleed/Sql Injection vẫn rất ít để chia train/validation/test và ước lượng recall ổn định. Mốc cảnh báo 30 chỉ là quy ước của script, không phải chứng nhận đủ mẫu thống kê. Nguồn: [sample_support.csv](../reports/cicids2017/eda/all/tables/sample_support.csv).

## 5. Ngoại lai, tương quan và giới hạn diễn giải

Histogram, boxplot, scatter/pairplot và heatmap Pearson đã được sinh trong hai báo cáo nguồn. Các phân tích này dùng mẫu; hệ số tương quan hoặc hình phân tách không thay thế đánh giá trên holdout. Cần kiểm tra thêm Spearman, equality cột và quan hệ theo từng lớp trên train khi lựa chọn feature.

Trên mẫu tổng quan CICDDoS2019, Fwd IAT Min có Q1 = Q3 = 1, IQR = 0; 30,3555% giá trị bị gắn cờ IQR nhưng chỉ 0,0005% bị gắn cờ Z-score. Trên CICIDS2017, Fwd IAT Mean có tỷ lệ gắn cờ IQR 23,845% và Z-score 1,4805%. Nguồn: bảng [ngoại lai CICDDoS2019](../reports/cicddos2019/eda/all/tables/outliers.csv) và [CICIDS2017](../reports/cicids2017/eda/all/tables/outliers.csv).

Sự khác nhau giữa hai tiêu chí cho thấy không nên xóa mọi điểm “ngoại lai”. Dữ liệu rời rạc, đuôi dài, phân bố hỗn hợp và hành vi tấn công có thể tạo ra các giá trị này. Chỉ clipping/loại bỏ sau khi xác minh miền và đánh giá trên train/validation, không học ngưỡng từ test.

Các hạn chế còn lại:

- Chưa khóa nguồn, hash và phiên bản dữ liệu; chưa xác minh phần train/test chính thức của CICDDoS2019.
- Chưa kiểm toán Timestamp, nhóm host/session, thời gian flow hoàn tất hay khả năng chia block đủ lớp.
- Chưa chứng minh hành vi quét theo số cổng unique/host hoặc beaconing; khác biệt feature theo nhãn chưa đủ cho các kết luận hành vi đó.
- Các bảng chất lượng không cung cấp danh sách row_id của từng lỗi; số ô lỗi có thể chồng lấn.
- Tính hằng được xét trên giá trị hữu hạn; cần kiểm tra missing/inf và xác nhận lại trên train.
- Báo cáo EDA toàn tập chỉ phục vụ kiểm kê và thiết kế protocol; mọi lựa chọn học được từ dữ liệu phải fit/tuning trên train/validation.

## 6. Quy trình preprocess và kết quả đã thực hiện

### 6.1. Phạm vi và căn cứ thiết kế

Preprocess phục vụ track phân loại đa lớp dạng bảng, xử lý độc lập hai dataset. Do dung lượng và thời gian môn học, nhóm chọn benchmark khoảng 200.000 dòng mỗi dataset thay vì materialize toàn bộ CICDDoS2019. Ngưỡng được chọn từ counts EDA và giới hạn tài nguyên, chưa phải cỡ mẫu tối ưu được chứng minh qua đường học. EDA được dùng để thiết kế policy; pipeline không đọc kết quả hoặc SQLite của audit độc lập cũ.

```text
CSV raw bất biến → kiểm kê nguồn/hash/schema/nhãn
 → cleaning và kiểm tra miền theo chunk
 → chọn benchmark tối đa K dòng hợp lệ mỗi lớp, seed 42
 → nhóm predictor float32 trong benchmark
 → chia nguyên nhóm train/validation/test, mục tiêu 70/15/15
 → fit imputer/encoder/constant filter/scaler chỉ trên toàn bộ train
 → transform và xuất shard + metadata + manifest
 → kiểm tra, export train.csv / validate.csv / tests.csv
```

Mã thực thi gồm [CLI preprocess](../src/preprocess.py), [pipeline](../src/preprocessing/pipeline.py), [bộ chọn benchmark](../src/preprocessing/benchmark.py), [chia nhóm](../src/preprocessing/splitting.py) và [export CSV](../src/export_processed_csv.py). Lệnh tái lập ở [notes/run.md](../notes/run.md).

### 6.2. Kiểm kê nguồn và cleaning

Raw không bị ghi đè. Pipeline lưu tên nguồn, SHA-256, header và schema; mỗi dòng có định danh `source_sha256:record_index`, trong đó chỉ số bản ghi tính trước lọc. Nhãn được ánh xạ tường minh theo adapter dataset, gồm các alias Web Attack chứa ký tự thay thế của CICIDS2017; giữ nhãn gốc trong metadata. Nhãn thiếu hoặc lạ làm dừng để sửa mapping, không tự đoán hoặc gộp thành ATTACK.

Các quy tắc được khóa trước huấn luyện:

| Thành phần | Cách xử lý |
|---|---|
| IP, Flow ID, Timestamp, index nguồn | Không đưa vào X; giữ metadata nguồn khi hiện diện |
| Source Port, Destination Port | Giữ trong X nếu có; quan sát không missing phải hữu hạn, nguyên và thuộc 0–65535; sai miền cách ly |
| Inbound, SimillarHTTP | Loại khỏi X theo policy cố định |
| Các trường có sentinel/âm khó diễn giải | Loại `Init_Win_bytes_forward`, `Init_Win_bytes_backward`, `min_seg_size_forward`, `Fwd Header Length`, `Fwd Header Length.1`, `Bwd Header Length` nếu hiện diện |
| Missing và ±inf ở feature số thông thường | Chuẩn hóa thành NaN; impute median học từ train |
| Parse số thất bại | Cách ly với lý do `numeric_parse_failure` |
| Flow Duration âm | Cách ly `negative_duration` |
| Âm hữu hạn ở các cột còn giữ khác | Giữ và đếm; không abs/clip, chưa chứng nhận hợp lệ về miền |
| Độ chính xác số | Kiểm tra miền rồi chuyển float32 trước grouping; overflow hữu hạn cách ly `float32_overflow`; thống nhất NaN và signed zero |

Không áp dụng SMOTE/ADASYN, clipping phân vị, log transform hoặc chọn feature theo điểm test. Missing/inf không đồng nghĩa phải bỏ toàn dòng: đây là khác biệt giữa policy hiện tại và cách drop mọi dòng không đầy đủ. Quy tắc giữ port có nguy cơ mô hình học dấu vết testbed; kết quả offline không tự chứng minh tổng quát hóa sang mọi mạng.

### 6.3. Chọn benchmark trước grouping

Pipeline quét toàn bộ CSV bằng chunk 10.000 dòng. Sau cleaning, mỗi dòng hợp lệ có priority SHA-256 từ seed 42 và row ID; mỗi lớp giữ tối đa K dòng có priority nhỏ nhất trên toàn bộ nguồn. Đây là lấy mẫu theo dòng, giới hạn theo lớp, không phải lấy đầu file. Lớp dưới K giữ toàn bộ dòng hợp lệ. Với cùng nguồn và seed, phép chọn ổn định; chỉ ứng viên được giữ trong SQLite, không tạo kho nhóm cho toàn bộ raw.

| Nội dung | CICIDS2017 | CICDDoS2019 |
|---|---:|---:|
| CSV đã quét | 8 | 11 |
| Dòng raw đã quét | 2.830.743 | 50.063.112 |
| Dòng qua cleaning theo policy | 2.830.628 | 50.063.112 |
| Dòng bị loại trước sampling | 115 | 0 |
| Cap mỗi lớp | 40.000 | 16.630 |
| Số lớp | 15 | 13 |
| Benchmark thực chọn | **199.616** | **199.999** |

115 dòng CICIDS2017 bị loại là BENIGN có duration âm. Không có dòng bị loại trong CICDDoS2019 theo policy hiện tại không có nghĩa raw không còn missing/inf hoặc mọi giá trị đều đã xác minh đúng miền: nhiều ô được giữ để impute và một số cột đã loại khỏi X. Trong benchmark sau sampling, cả hai run có `quarantine_rows=0`; cần phân biệt con số này với 115 dòng loại ở population trước chọn mẫu.

Nguồn số liệu: [sampling CICIDS2017](../data/processed/cicids2017/benchmark-20261109T052239Z-7fbf6e21/sampling_report.json), [lý do loại CICIDS2017](../data/processed/cicids2017/benchmark-20261109T052239Z-7fbf6e21/population_exclusions.csv), [sampling CICDDoS2019](../data/processed/cicddos2019/benchmark-20261109T161336Z-871e8e08/sampling_report.json).

Cache `benchmark-*` lưu dòng raw đã chọn, row ID, metadata nguồn, cấu hình, schema và artifact hashes; có thể tái sử dụng mà không quét raw lại. Báo cáo population lưu counts chất lượng/lý do loại, không phải full manifest ID của mọi dòng bị loại. Phân bố benchmark khác raw; các metric sau này phải diễn giải trên benchmark này.

### 6.4. Duplicate, nhóm nhiều nhãn và chia tập

Nhóm được định nghĩa bằng predictor sau cleaning float32, trước imputation/scaling, không gồm nhãn và metadata; Protocol dùng token categorical riêng. Hash được kiểm tra bằng equality. Kiểm tra diễn ra trong và giữa các CSV của benchmark.

Không xóa duplicate: cùng predictor/cùng nhãn vẫn giữ các dòng nhưng khóa nguyên nhóm trong một split. Cùng predictor/khác nhãn được đánh dấu `ambiguous_group`, giữ nguyên nhãn gốc, không majority-vote hoặc tự cách ly. Split dùng histogram nhãn thực của mỗi nhóm, ưu tiên lớp ít nhóm rồi nhóm lớn và giảm sai lệch so với mục tiêu 70/15/15. Đây là heuristic, không bảo đảm tỷ lệ chính xác. Cấu hình `rare-class-policy=error` không cho âm thầm bỏ coverage khi không đủ nhóm.

| Nội dung | CICIDS2017 | CICDDoS2019 |
|---|---:|---:|
| Nhóm predictor | 175.910 | 199.714 |
| Nhóm nhiều nhãn | 106 | 6 |
| Dòng thuộc nhóm nhiều nhãn | 6.881 | 12 |
| Train thực dùng | **144.205** | **140.040** |
| Validation | **27.709** | **29.984** |
| Test | **27.702** | **29.975** |
| Tỷ lệ thực tế, xấp xỉ (%) | 72,24 / 13,88 / 13,88 | 70,02 / 14,99 / 14,99 |

Sai lệch CICIDS2017 được chấp nhận để giữ nguyên nhóm. Counts duplicate ở EDA dùng phạm vi/schema khác nên không so sánh trực tiếp với số nhóm benchmark. Group isolation chỉ chứng minh cô lập theo predictor đã định nghĩa, không chứng minh host/session độc lập. Dòng ngoài benchmark không được grouping toàn diện.

Hai run dùng `--train-budget all`: toàn bộ train sau split được fit và xuất, không cắt thêm về 50.000 dòng. Việc chọn benchmark dùng nhãn để phân tầng và kiểm tra miền cố định trên phạm vi quét; mọi thống kê biến đổi học được ở bước sau chỉ lấy từ train.

### 6.5. Fit transformer và xuất dữ liệu

Trên toàn bộ train của mỗi dataset, pipeline bỏ cột numeric all-missing, fit median imputer, fit one-hot Protocol nếu có, bỏ cột hằng sau impute/encode và fit StandardScaler. Cả hai run còn **64 feature**, nhưng danh sách feature/transformer là riêng cho từng dataset. Category chưa thấy ở train được encode all-zero. Class weights tính từ nhãn train thực dùng, chưa đồng nghĩa mọi model sẽ sử dụng weighting.

Feature shard `.npy` lưu float32 đã impute/encode nhưng **chưa scale**; scaler lưu trong `preprocessing_artifacts.pkl` để áp dụng theo model. Validation/test chỉ transform, không fit lại. Các kiểm tra xác nhận fit lần lượt dùng đúng 144.205 và 140.040 dòng, counts xuất bằng counts split và feature hữu hạn. Kiểm tra sau learned transform không ghi nhận vector khớp giữa các split trong cả hai run; đây là diagnostic riêng, không phải bảo đảm loại mọi hình thức rò rỉ.

Script export đọc shard theo batch, tạo `train.csv`, `validate.csv`, `tests.csv` trong `data/processed/<dataset>/`, chứa feature và cột canonical `label`; không đưa row ID/metadata vào feature CSV. Chín chữ số có nghĩa được dùng để bảo toàn khả năng round-trip float32. CSV được đọc lại kiểm tra schema, hữu hạn, counts và nhãn trước khi thay file cũ; `export_manifest.json` ghi nguồn run, feature, counts và SHA-256. Manifest được ghi cuối; thay toàn bộ bộ file không phải một transaction nên nhóm không export trong lúc thành viên khác đang train.

| Artifact | Vai trò |
|---|---|
| `benchmark-*/` | Cache dòng gốc đã chọn, config, population/sampling support, hashes |
| `preprocess-*/split_manifest.sqlite` | Tham chiếu dòng, nhóm, split và trạng thái chọn train |
| `features/`, `labels_metadata/`, `shards.csv` | Feature shard, nhãn/metadata và thứ tự ghép |
| `preprocessing_artifacts.pkl`, `feature_schema.json` | Transformer train-only và schema |
| `preprocessing_report.json`, `split_support.csv` | Kết quả kiểm tra và support thực tế |
| Ba CSV và `export_manifest.json` | Bản cố định dùng chung cho baseline/nộp bài |

Kho vector tạm `preprocess_work.sqlite` đã được đóng/xóa sau thành công; manifest cuối và cache được giữ. Dữ liệu dưới `data/` được Git ignore, cần chia sẻ riêng cùng manifest cho các thành viên.

### 6.6. Run đã chốt và khả năng tái lập

Hai cấu hình thực thi:

```powershell
.\.venv\Scripts\python.exe src/preprocess.py --dataset cicids2017 --all-rows --max-rows-per-class 40000 --train-budget all --chunk 10000 --seed 42
.\.venv\Scripts\python.exe src/preprocess.py --dataset cicddos2019 --all-rows --max-rows-per-class 16630 --train-budget all --chunk 10000 --seed 42
```

| Dataset | Run nguồn đã chốt | Thời gian pipeline báo cáo |
|---|---|---:|
| CICIDS2017 | `preprocess-20261109T052239Z-9b59e86b` | 592,85 giây |
| CICDDoS2019 | `preprocess-20261109T161314Z-263346fa` | 3.851,90 giây |

Thời gian trên gồm pipeline preprocess/sampling, không gồm lần export CSV riêng và không phải cam kết cho máy khác. Các ID chứa thời gian UTC. Nguồn kết quả: [report CICIDS2017](../data/processed/cicids2017/preprocess-20261109T052239Z-9b59e86b/preprocessing_report.json), [report CICDDoS2019](../data/processed/cicddos2019/preprocess-20261109T161314Z-263346fa/preprocessing_report.json). Support đầy đủ và hash CSV ở [manifest CICIDS2017](../data/processed/cicids2017/export_manifest.json), [manifest CICDDoS2019](../data/processed/cicddos2019/export_manifest.json); các liên kết dữ liệu chỉ hoạt động khi có artifact cục bộ tương ứng.

Ngày 10/11/2026, kiểm tra chỉ đọc xác nhận hai run có `COMPLETED`/`passed=true`, hash CSV và source artifacts khớp export manifest, cache khớp artifact hashes, counts/nhãn/header hợp lệ, feature CSV không có NaN/inf và các shard được tham chiếu tồn tại. Không chạy lại preprocess hoặc thay CSV trong lần kiểm tra. Bộ kiểm thử tổng hợp gần nhất có 26 test đạt, gồm pipeline, sampling, chế độ toàn train và export.

### 6.7. Support lớp hiếm và giới hạn

| Dataset / lớp | Train | Validation | Test |
|---|---:|---:|---:|
| CICIDS2017 — Heartbleed | 8 | 2 | 1 |
| CICIDS2017 — Sql Injection | 15 | 3 | 3 |
| CICIDS2017 — Infiltration | 25 | 6 | 5 |
| CICDDoS2019 — WebDDoS | 307 | 66 | 66 |

Cả 15 lớp CICIDS2017 và 13 lớp CICDDoS2019 hiện diện ở ba tập. Tuy nhiên, một mẫu Heartbleed test không đủ cho kết luận recall ổn định; báo cáo model phải trình bày support và giới hạn thay vì chỉ nhìn Macro-F1 tổng. Nhiều dòng duplicate cũng không tương đương nhiều quan sát độc lập.

Benchmark này thích hợp cho so sánh flow-only với cùng dữ liệu, không đại diện tự động cho tần suất lưu lượng thực tế, đợt capture mới hoặc host mới. Chưa xác minh đầy đủ trục thời gian/session và chưa tạo cửa sổ TCN. Không dùng thứ tự row sampling hoặc thứ tự CSV export để ghép chuỗi giả. Khi triển khai TCN cần protocol temporal và target IDs phù hợp, có thể phải chuẩn bị lại dữ liệu riêng.

## 7. Mô hình baseline — CHƯA THỰC HIỆN

Dự kiến thử Decision Tree, Random Forest, XGBoost, SVM và KNN theo [kế hoạch baseline](04_mo_hinh_baseline.md). Ngân sách huấn luyện được thiết kế theo tài nguyên; mô hình dùng tập con phải ghi phạm vi và giữ cùng test cho phép so sánh tương ứng. Các baseline dạng bảng dùng feature flow cuối; với track temporal cần thêm baseline tổng hợp lịch sử để phân biệt lợi ích lịch sử với lợi ích kiến trúc.

Đầu ra dự kiến: cấu hình, model artifacts, dự đoán theo target_row_id, thời gian/RAM và bảng metric. Chưa có model hay metric nào được xác nhận trong báo cáo này.

## 8. TCN và mô hình mở rộng — CHƯA THỰC HIỆN

Dự kiến xây dựng TCN gốc với tích chập nhân quả, dilation và residual; lựa chọn thành phần mở rộng theo [kế hoạch TCN](05_tcn_mo_rong.md). Cần khảo sát cửa sổ, horizon, nhóm và coverage từng lớp; không tạo cửa sổ vượt split. Các cấu hình mở rộng chỉ được lựa chọn bằng train/validation, có ablation cho từng thành phần.

Chưa chốt kiến trúc cuối, chưa huấn luyện và chưa chứng minh cải thiện. Nếu không dựng được chuỗi hợp lệ cho dataset thứ hai, phải điều chỉnh dữ liệu/protocol và ghi rõ giới hạn trước thực nghiệm TCN.

## 9. Đánh giá và so sánh — CHƯA THỰC HIỆN

Metric chính dự kiến là Macro-F1 đa lớp; báo thêm Precision/Recall/F1 và support từng lớp, Accuracy, confusion matrix, recall tấn công, FPR trên BENIGN và chi phí tài nguyên. Các lớp không có support phải ghi không đánh giá được, không diễn giải bằng 0 như một kết quả có dữ liệu.

Các mô hình trong cùng bảng so sánh dùng cùng split và target IDs; validation chọn cấu hình, test chỉ đánh giá sau khi khóa. Thực hiện nhiều seed/độ bất định theo tài nguyên và [protocol đánh giá](06_danh_gia_va_bao_cao.md). Mục tiêu TCN vượt baseline phải được kiểm chứng; không có kết quả dự kiến thay cho số đo thực.

## 10. Các module mở rộng và triển khai — CHƯA THỰC HIỆN

| Nội dung | Hướng công việc | Trạng thái |
|---|---|---|
| PCAP → flow/host features | Kiểm tra extractor, schema và parity offline/online | Chưa thực hiện |
| Gaussian anomaly detection | Fit trên normal train; chọn ngưỡng bằng validation | Chưa thực hiện |
| Beaconing/đồ thị botnet | Xác định dữ liệu có host/time/C2 và ground truth thích hợp | Chưa thực hiện |
| Realtime Linux | Capture, feature pipeline, bundle model và cảnh báo | Chưa thực hiện |
| Kiểm thử lab | Kịch bản có ground truth, false alarm và latency | Chưa thực hiện |

Các mục này được phác thảo theo [ma trận phạm vi](00_doi_chieu_yeu_cau.md) và tài liệu 07–11, không khẳng định CICDDoS2019/CICIDS2017 hiện tại đủ chứng minh mọi hành vi botnet hoặc phù hợp mọi module. Phạm vi bắt buộc cuối cùng cần được xác nhận theo yêu cầu của thầy.

## 11. Kết luận giai đoạn và công việc tiếp theo

EDA đã cung cấp bằng chứng cụ thể về phân bố nhãn, chất lượng và khác biệt đặc trưng của hai dataset. Mẫu phân tầng cải thiện khả năng quan sát lớp hiếm, trong khi thống kê toàn tập giữ được tỷ lệ tự nhiên. Kết quả chưa đủ để kết luận hiệu quả mô hình hay tính phù hợp temporal của mọi CSV.

Preprocess track bảng đã hoàn tất và chốt hai benchmark cùng train/validation/test. Bước tiếp theo là triển khai loader/metrics và năm baseline trên toàn bộ train hiện có, chọn cấu hình bằng validation và giữ test cho đánh giá cuối. Các thành viên dùng cùng CSV/hash manifest, không chia lại dữ liệu theo model. Xác minh thời gian/session và dữ liệu chuỗi là công việc riêng trước TCN; chưa có kết quả model để kết luận hiệu quả phát hiện hoặc ưu thế kiến trúc.
