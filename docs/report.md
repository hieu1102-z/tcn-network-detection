# Báo cáo EDA và preprocess benchmark flow cho baseline và TCN mở rộng

**Cập nhật:** 13/11/2026 (Asia/Saigon).
**Phạm vi:** hai thực nghiệm độc lập CICIDS2017 và CICDDoS2019; dữ liệu CSV flow hiện có trong dự án.
**Trạng thái:** hai benchmark đã hoàn tất preprocess, đủ điều kiện train offline theo các data gate của pipeline. Chưa có kết quả huấn luyện, metrics hay bằng chứng TCN vượt baseline trong báo cáo này. Kiểm chứng extractor Linux còn hoãn.

## 1. Mục tiêu và hai run chuẩn

Mỗi dataset được thu gọn thành khoảng 200.000 flow tổng train + validation + test. Mỗi flow đã chọn là một target; baseline, TCN và các đối chứng có lịch sử sử dụng cùng target IDs, nhãn và split. Hai dataset không được trộn để chia ngẫu nhiên. TCN mở rộng dự kiến dùng attention pooling có mask kết hợp trạng thái cuối; đóng góp của attention phải được kiểm chứng khi huấn luyện.

| Dataset | Run chuẩn | Số lớp | Tổng flow | Marker |
| --- | --- | ---: | ---: | --- |
| CICIDS2017 | `20261112T220520-f58fea10` | 12 | 200.039 | OFFLINE_COMPLETED |
| CICDDoS2019 | `20261112T221858-5523ff88` | 13 | 200.049 | OFFLINE_COMPLETED |

Nguồn kết quả là các artifact đã lưu trong [run CICIDS2017](../data/processed/cicids2017/benchmark_200k/20261112T220520-f58fea10/) và [run CICDDoS2019](../data/processed/cicddos2019/benchmark_200k/20261112T221858-5523ff88/). Báo cáo này đọc và tổng hợp các artifact, không khẳng định đã tái tính độc lập mọi checksum hoặc chạy lại toàn bộ raw. Các benchmark tabular/flow-sequence cũ không phải dữ liệu chuẩn cho so sánh mô hình trong báo cáo này.

## 2. Dữ liệu nguồn và EDA

| Hạng mục EDA toàn CSV | CICIDS2017 | CICDDoS2019 |
| --- | ---: | ---: |
| File CSV | 8 | 11 |
| Record được đọc | 3.119.345 | 50.063.112 |
| Cột sau hợp nhất schema, gồm metadata/nhãn | 85 | 88 |
| Nhãn hợp lệ quan sát | 15 | 13 |
| Dòng thiếu nhãn theo EDA | 288.602 | 0 |
| Mẫu ngẫu nhiên tổng quan tối đa | 200.000 | 200.000 |

CICIDS2017 hiện dùng bản có Flow ID, IP, Timestamp và Flow Duration. Không tiếp tục áp dụng mô tả cũ rằng CICIDS2017 thiếu metadata dựng chuỗi. Số record EDA bao gồm các record rỗng; không đồng nhất với số flow đủ điều kiện.

EDA tổng hợp count, missing, Inf, mean/std/min/max và phân bố nhãn trên mọi dòng quét bằng chunk. Phân vị, biểu đồ, tương quan và ngoại lai dựa trên mẫu; không suy số ngoại lai mẫu thành số toàn dataset. Duplicate EDA dùng fingerprint biểu diễn chuỗi gốc, khác fingerprint predictor của preprocess; không lấy count duplicate EDA làm số flow phải xóa tự động.

Nguồn: [EDA CICIDS2017](../reports/cicids2017/eda/all/eda_report.md), [EDA CICDDoS2019](../reports/cicddos2019/eda/all/eda_report.md), các bảng `labels.csv`, `label_quality.csv`, `sample_support.csv` trong thư mục `tables` tương ứng. Đây là toàn bộ CSV cục bộ trong lần chạy, không khẳng định đủ mọi phần của bản phát hành gốc.

## 3. Quyết định phạm vi nhãn

### 3.1. CICIDS2017: loại ba nhãn, giữ 12 lớp

| Nhãn loại | Dòng EDA | Train / validation / test ở run cũ | Lý do |
| --- | ---: | --- | --- |
| Heartbleed | 11 | 4 / 4 / 3 | Quá ít mẫu đánh giá; mỗi split chỉ có một component mang lớp |
| Web Attack - Sql Injection | 21 | 15 / 6 / 0 | Chỉ có hai component trong run cũ, không thể phủ ba split mà giữ nguyên nhóm |
| Infiltration | 36 | 25 / 6 / 5 | Validation/test chỉ 6/5 mẫu, thiếu support cho đánh giá chính trong phạm vi dự án |

Run cũ dùng làm bằng chứng là `20261112T212625-6a0dffa8`, không đạt data gate do thiếu SQL Injection ở test. Component phụ thuộc feature contract và cách dựng block; không đồng nghĩa số sự kiện tấn công độc lập của toàn bộ dataset.

Tổng **68 flow** của ba nhãn đã được loại thực tế trong run mới. Đây là quyết định thu hẹp phạm vi do support đánh giá, không kết luận nhãn sai hoặc dữ liệu hỏng. Không chọn nhãn loại bằng kết quả dự đoán của model. Web Attack - XSS được giữ vì có 652 flow và đủ support thực tế.

Bộ lọc chạy sau chuẩn hóa/mapping nhãn, trước cleaning feature, dựng block, sampling và split. Raw bất biến; không đổi nhãn loại thành BENIGN hoặc OTHER. Nhãn Web Attack có dấu en dash được ánh xạ sang canonical dùng dấu `-`. `excluded_by_scope` được đếm riêng với quarantine và record rỗng.

Báo cáo kết quả cuối phải ghi **CICIDS2017 subset 12 lớp**; không tuyên bố đánh giá đủ 15 lớp gốc. Không so metrics 12 lớp với metrics 15 lớp như cùng một bài toán. Xem [quyết định chi tiết](../private/plan/decision/20261112-exclude-rare-cicids2017-labels.md).

### 3.2. CICDDoS2019: giữ 13 lớp, gồm WebDDoS

Không loại nhãn CICDDoS2019. WebDDoS có 439 flow sau cleaning; quota 149, thực chọn 155 do chọn nguyên block. Support là 109/16/30, số component mang lớp theo split là 12/1/2 (tổng 15).

WebDDoS đã qua gate đủ lớp nhưng support validation/test còn ít, đặc biệt validation chỉ có một component. Metrics lớp này sẽ có độ bất định cao; không diễn giải đủ coverage thành đánh giá ổn định. Không tuyên bố đã giữ toàn bộ nhãn hiếm: quota theo code hiện tại dùng căn bậc hai tần suất, có cap, nên không bảo đảm chọn mọi flow của lớp hiếm.

## 4. Quy trình preprocess đã thực hiện

### 4.1. Cấu hình và đọc dữ liệu

Pipeline: `src/preprocess.py --mode benchmark-200k`; method `within-capture-block-component-200k-v2`. Cấu hình được chụp trong `run_config.json` mỗi run, là nguồn tái lập ưu tiên khi config hiện hành thay đổi.

| Tham số thực dùng | Giá trị ở cả hai run |
| --- | --- |
| Nguồn đọc | Toàn bộ CSV (`all_rows=true`) |
| Chunk | 25.000 record |
| Mục tiêu tổng target | 200.000 |
| Seed | 42 |
| Tỷ lệ split mục tiêu | 70% / 15% / 15% |
| Block tối đa | 64 flow |
| Chuỗi tối đa L | 16 flow, gồm target cuối |
| Gap G | 120 giây |
| Horizon H | 600 giây |
| Feature shard tối đa | 25.000 dòng |
| Giới hạn ước tính fit | 4 GiB (`max_fit_gib`), không phải giới hạn cứng RSS toàn tiến trình |

Pipeline kiểm tra dung lượng trước chạy, hash nguồn, đọc chunk và tạo row ID `source_sha256:raw_record_index` trước lọc. Index tạm chỉ lưu metadata gọn với host/capture ID; không lưu toàn bộ vector 50 triệu flow. Sau chọn block, đọc lại CSV để lấy feature và tính fingerprint **chỉ cho flow đã chọn**; kiểm tra hash nguồn giữa các lượt.

### 4.2. Cleaning

1. Bỏ record rỗng và ghi count. Mapping nhãn bằng bảng alias; lọc nhãn ngoài phạm vi riêng. Nhãn thiếu/lạ không tự chuyển thành ATTACK.
2. Nhãn không hợp lệ, IP sai, timestamp không parse/ngoài rule, protocol không hợp lệ, duration thiếu/âm/không hữu hạn/không nguyên hoặc vượt miền metadata bị cách ly theo reason.
3. Duration 0 được giữ. Numeric missing, parse failure, Inf, overflow float32 và invalid port chuyển thành missing phù hợp policy, có thống kê; không xóa toàn bộ flow chỉ vì rate vô cực.
4. Giá trị âm hữu hạn ngoài duration không tự lấy trị tuyệt đối hoặc loại hàng loạt. Các feature sentinel/header chưa rõ semantics đã ở ngoài allowlist; kiểm tra này không chứng nhận toàn bộ cột raw hợp lệ.
5. Median imputation, Protocol encoder và StandardScaler chỉ fit trên các target thuộc train đã khóa split. Không fit lại bằng validation/test.

Cell counts trong `cleaning_summary.csv` áp dụng trước row quarantine nhưng sau lọc nhãn ngoài phạm vi; nhiều ô lỗi có thể nằm trên một dòng. Không cộng số ô lỗi để suy số dòng bị loại.

### 4.3. Thời gian và dựng block

CICIDS2017 dùng rule `cicids-daytime-v1`: parse D/M/Y, chấp nhận ngày 03–07/07/2017; giờ 1–5 được giả định chuyển thành 13–17, giờ 8–12 giữ nguyên. CICDDoS2019 dùng `cicddos-local-20181201-v1`, giữ ngày ISO 2018-12-01 theo CSV, không tự đổi ngày theo tên archive.

Cả hai có `time_validation=accepted_approximate`, timezone `capture-local-naive`, `exact_packet_order=false`. Thứ tự chính: capture, destination host, thời điểm kết thúc ước tính (`Timestamp + Flow Duration` microsecond), source hash, record index. Timestamp CICIDS2017 có độ phân giải hạn chế; duration và tie-break không tái tạo chính xác thứ tự packet hoặc chứng minh strict event-time causality.

Dựng block cùng capture và destination host, tách khi gap vượt G, span vượt H hoặc đủ 64 flow. Không dùng nhãn để cắt block. Đây là **chuỗi flow**, không phải chuỗi packet; một chuỗi có thể gồm nhiều kết nối đến cùng host.

### 4.4. Sampling và split theo component

Ngân sách BENIGN khởi đầu tối đa một phần tư target (50.000). Phần còn lại phân bổ theo trọng số căn bậc hai số flow từng lớp có cap số flow sẵn có. Chọn nguyên block, ưu tiên lớp ít flow trước và thứ tự có seed; không cắt dòng cuối block để ép đúng 200.000.

Trên tập đã chọn, các block chứa predictor fingerprint giống nhau được nối thành component, kể cả khi nhãn khác nhau. Chia nguyên component gần tỷ lệ 70/15/15; không để cùng fingerprint predictor hoặc component giao split. Fingerprint tính trên numeric predictor đã chuẩn hóa missing/float32 và Protocol, trước fit transformer; không chứng minh các flow khác fingerprint là độc lập về host, sự kiện hoặc ngữ cảnh.

Đây là group benchmark **trong capture**, không phải temporal holdout hay unseen-host/unseen-event evaluation. Quota có dùng nhãn để thiết kế benchmark; dữ liệu thu gọn không giữ phân bố tự nhiên của mạng vận hành.

### 4.5. Tạo history và biểu diễn dùng chung

Mỗi flow được chọn có đúng một cửa sổ kết thúc tại chính nó, tối đa 15 flow trước + target, trong cùng block/split, không vượt G/H. Giữ target có history ngắn, left-padding và mask tường minh; không lấy thêm raw history ngoài benchmark.

Feature lưu một bản `float32`, đã impute/encode nhưng **chưa scale**, trong `.npy` shards. Loader scale token thật bằng scaler train-only rồi pad bằng zero cho TCN; model phải áp mask đúng. Mọi representation trả cùng y và target IDs:

| Model / biểu diễn | Input |
| --- | --- |
| Flow-only baseline | `[B,16]`, feature target cuối |
| TCN | `[B,16,16]` = batch × feature × timestep; kèm mask `[B,16]` |
| History baseline | `[B,82]` = last/mean/std/min/max × 16 feature + span + valid count; aggregate bỏ padding, std ddof=0 |

DT/RF/XGBoost dùng flow chưa scale; SVM/KNN và TCN dùng scaler đã lưu. History cần scaler train-only riêng nếu model yêu cầu, không áp trực tiếp scaler 16 chiều. Cả hai run có 13 numeric feature và ba cột Protocol one-hot (0, 17, 6), tổng **16 feature**. Protocol 0 hiện có trong schema, chưa tự loại vì kết quả smoke extractor; cần đối chiếu semantics trước deploy.

Numeric allowlist: Flow Duration; Source Port; Destination Port; Total Fwd Packets; Total Backward Packets; Total Length of Fwd Packets; Total Length of Bwd Packets; Fwd Packet Length Mean; Bwd Packet Length Mean; Flow IAT Mean; Flow IAT Std; Flow Bytes/s; Flow Packets/s. IP, Flow ID, Timestamp và Label phục vụ truy vết/grouping, không làm predictor. SYN Flag Count và ACK Flag Count đã bị loại khỏi contract.

## 5. Kết quả cleaning và thu gọn

| Hạng mục | CICIDS2017 | CICDDoS2019 |
| --- | ---: | ---: |
| Record nguồn | 3.119.345 | 50.063.112 |
| Record rỗng bị bỏ | 288.602 | 0 |
| Ngoài phạm vi nhãn | 68 | 0 |
| Quarantine invalid_duration | 115 | 0 |
| Flow đủ điều kiện vào index | 2.830.560 | 50.063.112 |
| Block raw | 193.962 | 785.692 |
| Block được chọn | 6.022 | 6.145 |
| Flow được chọn / fingerprint thực tính | 200.039 | 200.049 |

Đối soát CICIDS2017: 288.602 + 68 + 115 + 2.830.560 = 3.119.345. Các record rỗng giải thích count thiếu nhãn EDA; không diễn giải 288.602 thành số flow hợp lệ bị xóa. CICDDoS2019 không quarantine dòng theo metadata rule hiện tại, nhưng vẫn có ô numeric cần xử lý.

| Cell issue trước quarantine, sau lọc nhãn | CICIDS2017 | CICDDoS2019 |
| --- | ---: | ---: |
| Flow Bytes/s: missing | 1.358 | 249.024 |
| Flow Bytes/s: Inf | 1.509 | 1.114.212 |
| Flow Packets/s: Inf | 2.867 | 1.363.236 |
| Flow Duration: zero | 2.867 | 1.363.236 |
| Flow Duration: metadata_invalid | 115 | 0 |

Các giá trị trên là thống kê nguồn trong phạm vi, không phải số ô đã impute trong benchmark 200k. Theo policy, Inf/missing không mặc định khiến cả dòng bị loại.

### 5.1. Tổng và tỷ lệ split

| Dataset | Train | Validation | Test | Tổng | Dư so với mục tiêu |
| --- | ---: | ---: | ---: | ---: | ---: |
| CICIDS2017 | 140.010 | 30.103 | 29.926 | 200.039 | 39 (0,0195%) |
| CICDDoS2019 | 139.934 | 30.026 | 30.089 | 200.049 | 49 (0,0245%) |

Sai lệch nằm trong tolerance ±2%; chấp nhận để bảo toàn block/component. Cả hai run có `missing_class_support=[]` và không có split rỗng.

### 5.2. Support theo lớp

Các bảng dưới lấy trực tiếp từ `reports/split_support.csv`. Component tổng là số component mang lớp trong tập được chọn; không cộng các count này giữa lớp để suy số component toàn benchmark.

**CICIDS2017**

| Nhãn | Train | Validation | Test | Tổng | Component tổng |
| --- | ---: | ---: | ---: | ---: | ---: |
| BENIGN | 34892 | 7477 | 7477 | 49846 | 3947 |
| Bot | 1372 | 288 | 306 | 1966 | 86 |
| DDoS | 22610 | 4864 | 4864 | 32338 | 506 |
| DoS GoldenEye | 6453 | 1408 | 1344 | 9205 | 145 |
| DoS Hulk | 30355 | 6528 | 6528 | 43411 | 549 |
| DoS Slowhttptest | 3842 | 827 | 830 | 5499 | 90 |
| DoS slowloris | 4030 | 875 | 891 | 5796 | 79 |
| FTP-Patator | 5614 | 1154 | 1170 | 7938 | 134 |
| PortScan | 25168 | 5440 | 5376 | 35984 | 564 |
| SSH-Patator | 4121 | 917 | 859 | 5897 | 104 |
| Web Attack - Brute Force | 1084 | 210 | 213 | 1507 | 29 |
| Web Attack - XSS | 469 | 115 | 68 | 652 | 14 |

**CICDDoS2019**

| Nhãn | Train | Validation | Test | Tổng | Component tổng |
| --- | ---: | ---: | ---: | ---: | ---: |
| BENIGN | 35000 | 7500 | 7500 | 50000 | 3748 |
| DrDoS_DNS | 11261 | 2432 | 2432 | 16125 | 244 |
| DrDoS_LDAP | 7358 | 1600 | 1600 | 10558 | 163 |
| DrDoS_MSSQL | 10623 | 2304 | 2304 | 15231 | 238 |
| DrDoS_NetBIOS | 10107 | 2176 | 2176 | 14459 | 223 |
| DrDoS_NTP | 5484 | 1152 | 1213 | 7849 | 123 |
| DrDoS_SNMP | 11392 | 2432 | 2432 | 16256 | 241 |
| DrDoS_SSDP | 8122 | 1728 | 1728 | 11578 | 180 |
| DrDoS_UDP | 8828 | 1920 | 1920 | 12668 | 198 |
| Syn | 6336 | 1344 | 1344 | 9024 | 141 |
| TFTP | 22223 | 4800 | 4736 | 31759 | 489 |
| UDP-lag | 3091 | 622 | 674 | 4387 | 70 |
| WebDDoS | 109 | 16 | 30 | 155 | 15 |

### 5.3. Coverage history thực tế

| Dataset | Split | Target có đủ 16 flow | Tỷ lệ | Target chỉ có 1 flow |
| --- | --- | ---: | ---: | ---: |
| CICIDS2017 | Train | 104.350 | 74,53% | 3.159 |
| CICIDS2017 | Validation | 20.319 | 67,50% | 1.434 |
| CICIDS2017 | Test | 20.176 | 67,42% | 1.429 |
| CICDDoS2019 | Train | 102.974 | 73,59% | 3.209 |
| CICDDoS2019 | Validation | 19.102 | 63,62% | 1.462 |
| CICDDoS2019 | Test | 19.094 | 63,46% | 1.474 |

Nguồn: `reports/history_coverage.csv` mỗi run. Các target còn lại có 2–15 flow thật và padding. Có đủ chiều tensor không đồng nghĩa mọi target đều có 16 flow thật. Khi đánh giá TCN, nên báo thêm kết quả theo valid length; không bỏ các target thiếu history để làm thay đổi test set so với baseline.

### 5.4. Lưu trữ và tài nguyên đã quan sát

| Artifact / mốc | CICIDS2017 | CICDDoS2019 |
| --- | ---: | ---: |
| Scratch index sau copy selected metadata (byte) | 202.760.192 | 3.228.028.928 |
| Manifest cuối (byte) | 70.189.056 | 69.472.256 |
| Scratch tự dọn sau thành công | Có | Có |

Đây là size snapshot trong `reports/storage_report.json`, không phải peak disk/RAM đo liên tục và không bao gồm toàn bộ `.npy`, metadata CSV, journal/temp phát sinh đồng thời. Fingerprint chỉ tính trên 200.039/200.049 flow đã chọn giúp giảm index; pipeline vẫn phải đọc/hash raw và sort metadata toàn nguồn. Không suy thời gian chạy chính xác từ tên run; chưa có số đo wall time/RSS đầy đủ trong các artifact tổng hợp ở đây.

## 6. Kiểm tra hoàn tất và chống leakage

Hai run đều có `OFFLINE_COMPLETED`, `offline_training_ready=true`, `deployment_ready=false`. Các check sau đều `true` trong `reports/leakage_checks.json`:

| Check | Ý nghĩa trong phạm vi pipeline |
| --- | --- |
| one_target_per_stored_flow | Mỗi flow lưu có đúng một target |
| no_predictor_cross_split | Fingerprint predictor theo định nghĩa hiện tại không xuất hiện ở nhiều split |
| no_component_cross_split | Component không bị chia qua các split |
| train_fit_count | Số dòng fit transformer khớp số target train |
| all_exported | Mọi flow đã chọn có vị trí shard xuất |
| history_block_split_order_gap_span | History cùng block/split, thứ tự, gap và span đạt invariant |

Transformer fit trên 140.010 dòng CICIDS2017 và 139.934 dòng CICDDoS2019. Checks không chứng minh hoàn toàn không có tương quan host/capture hoặc mọi dạng leakage khác. Quy trình không giữ riêng host/ngày/sự kiện chỉ cho test; đây là giới hạn phương pháp cần công bố.

Common targets được khóa bằng SHA-256 do pipeline ghi:

| Dataset | common_targets.csv SHA-256 |
| --- | --- |
| CICIDS2017 | `925ba9be126bb08adb6fe11c07235e0b61fe7dd305a4c5f779fc5a58d0bb0c33` |
| CICDDoS2019 | `fb13756c3b4389de4b1fb9bb36e92cba52dacd8a92e1bccdc2107fa175539fb4` |

Hash schema/source manifest/window contract và config cũng có trong `leakage_checks.json`. Không cập nhật hoặc đổi marker run cũ để hợp thức hóa kết quả; nếu đổi feature/scope/cleaning/split thì tạo run mới và huấn luyện lại các model cần so sánh.

## 7. Cấu trúc artifact và cách sử dụng cho mô hình

```text
<dataset>/benchmark_200k/<run_id>/
  OFFLINE_COMPLETED
  run_config.json
  source_manifest.json
  label_scope.json
  label_mapping.json
  feature_schema.json
  history_schema.json
  window_config.json
  preprocessor.pkl
  manifest.sqlite
  common_targets.csv
  shards.csv
  flow_shards/
    features_*.npy
    metadata_*.csv
  reports/
    data_gate.json
    readiness.json
    row_cleaning.json
    cleaning_summary.csv
    row_quality_by_label.csv
    excluded_labels.csv
    sampling_summary.csv
    split_support.csv
    history_coverage.csv
    leakage_checks.json
    disk_preflight.json
    storage_report.json
    preprocessing_report.md
```

`.npy` chứa feature matrix của flow; metadata CSV chứa nhãn/khóa truy vết. SQLite giữ membership/history, nhãn và split; `shards.csv` ánh xạ vị trí và checksum. Pipeline không nhân bản toàn bộ feature thành một tensor `[N,F,L]` lưu sẵn: loader dựng cửa sổ theo manifest, giúp các representation dùng chung nguồn. Không có thêm dataset target riêng cho TCN.

Dùng `iter_benchmark_batches` trong [benchmark_200k.py](../src/preprocessing/benchmark_200k.py) để đọc `flow`, `sequence` hoặc `history`. Loader trả `(X, mask, y, target_row_ids)`; dùng đúng label_mapping/feature_schema và transformer của từng run. Chỉ shuffle thứ tự train targets, không shuffle timestep; không fit scaler lại trên validation/test. Các baseline cũ train bằng benchmark khác không được dùng làm đối chứng chính của hai run này.

## 8. Giới hạn và công việc tiếp theo

### 8.1. Train offline và deploy Linux

`OFFLINE_COMPLETED` xác nhận data gate offline; **không xác nhận tương thích extractor Linux**. Cả hai run vẫn `feature_validation=provisional`, thời gian `accepted_approximate` và `deployment_ready=false`.

CICIDS2017 còn sai khác byte/length giữa CSV nguồn và extractor Linux. Diagnostic nhỏ hỗ trợ giả thuyết captured payload/tail khác IP payload, nhưng chưa phải kiểm chứng toàn bộ lớp/capture; không cộng hằng số byte để sửa model. CICDDoS2019 chưa hoàn tất parity extractor trên PCAP. Xem [công việc extractor đang hoãn](../private/note/deferred-extractor-parity-before-linux-20261112.md).

Nếu sửa extractor để tái lập đúng contract CSV đã khóa, có thể kiểm tra lại khả năng dùng model hiện tại. Nếu phải đổi feature semantics/allowlist, cleaning hoặc targets thì cần benchmark mới và train/evaluate lại mọi model bị ảnh hưởng. Không thay feature không tái lập được bằng zero lúc deploy. Model hiện dự đoán sau khi flow hoàn tất; chưa chứng minh khả năng phát hiện sớm khi flow còn diễn ra.

### 8.2. Giới hạn diễn giải kết quả

- Quota tăng tỷ trọng BENIGN và điều chỉnh tỷ trọng attack so với raw; không xem accuracy benchmark là accuracy trên phân bố vận hành tự nhiên.
- Split theo component trong capture không chứng minh khả năng tổng quát sang ngày/host/sự kiện chưa thấy.
- CICIDS2017 chỉ đánh giá 12 lớp; không tuyên bố phát hiện ba nhãn bị loại.
- WebDDoS có support validation/test thấp, một/hai component; cần báo per-class support cùng metrics và độ bất định khi phù hợp.
- History ngắn, độ phân giải CSV và estimated completion có thể ảnh hưởng lợi ích TCN; không coi mọi thứ tự cửa sổ là packet chronology chính xác.
- Các check hiện tại dựa trên định nghĩa fingerprint và feature đã chọn, không phải bằng chứng độc lập về mọi loại trùng/sự kiện.

### 8.3. Bước thực hiện tiếp theo

1. Đóng băng hai run ở mục 1 và dùng làm nguồn duy nhất cho so sánh chính; không cần preprocess lại khi chỉ đổi model/hyperparameter.
2. Huấn luyện năm flow-only baseline theo kế hoạch và RF-history/XGBoost-history, cùng targets và splits; chọn tham số bằng validation.
3. Huấn luyện TCN gốc và TCN attention theo thiết kế/đối chứng trong master plan; áp mask cho history ngắn và giữ budget so sánh được công bố.
4. Khóa mô hình/cấu hình trước đánh giá test. Báo Macro-F1 chính, Accuracy, weighted-F1, balanced accuracy, per-class precision/recall/F1/support, confusion matrix và BENIGN FPR; binary metrics là phụ trợ trong phạm vi nhãn đã chọn.
5. Đối chiếu TCN với baseline trên cùng dataset, target IDs và test set; không bảo đảm TCN sẽ thắng. Chưa có metrics nên chưa kết luận đạt yêu cầu cải thiện của đề tài.
6. Hoàn tất extractor parity và bundle/inference contract trước replay/live Linux, báo rõ phạm vi và giới hạn vận hành.

## 9. Tái lập và bằng chứng

Lệnh đã dùng cho mỗi dataset, chạy từ thư mục gốc dự án:

```powershell
.\.venv\Scripts\python.exe src\preprocess.py --mode benchmark-200k --dataset cicids2017 --config configs\preprocessing\cicids2017-200k.json --all-rows --total-samples 200000 --chunk 25000 --max-fit-gib 4

.\.venv\Scripts\python.exe src\preprocess.py --mode benchmark-200k --dataset cicddos2019 --config configs\preprocessing\cicddos2019-200k.json --all-rows --total-samples 200000 --chunk 25000 --max-fit-gib 4
```

Đây là lệnh tái lập, không yêu cầu chạy lại hai run đã hoàn tất. Config chụp trong run và source hashes cần được giữ cùng kết quả. Khi đọc báo cáo, ưu tiên artifact của đúng run thay vì file cấu hình đang chỉnh sửa.

| Nội dung | CICIDS2017 | CICDDoS2019 |
| --- | --- | --- |
| Tổng mẫu/data gate | [data_gate](../data/processed/cicids2017/benchmark_200k/20261112T220520-f58fea10/reports/data_gate.json) | [data_gate](../data/processed/cicddos2019/benchmark_200k/20261112T221858-5523ff88/reports/data_gate.json) |
| Cleaning | [row_cleaning](../data/processed/cicids2017/benchmark_200k/20261112T220520-f58fea10/reports/row_cleaning.json) | [row_cleaning](../data/processed/cicddos2019/benchmark_200k/20261112T221858-5523ff88/reports/row_cleaning.json) |
| Nhãn loại | [excluded_labels](../data/processed/cicids2017/benchmark_200k/20261112T220520-f58fea10/reports/excluded_labels.csv) | [excluded_labels](../data/processed/cicddos2019/benchmark_200k/20261112T221858-5523ff88/reports/excluded_labels.csv) |
| Support từng lớp | [split_support](../data/processed/cicids2017/benchmark_200k/20261112T220520-f58fea10/reports/split_support.csv) | [split_support](../data/processed/cicddos2019/benchmark_200k/20261112T221858-5523ff88/reports/split_support.csv) |
| Sampling/quota | [sampling_summary](../data/processed/cicids2017/benchmark_200k/20261112T220520-f58fea10/reports/sampling_summary.csv) | [sampling_summary](../data/processed/cicddos2019/benchmark_200k/20261112T221858-5523ff88/reports/sampling_summary.csv) |
| History | [history_coverage](../data/processed/cicids2017/benchmark_200k/20261112T220520-f58fea10/reports/history_coverage.csv) | [history_coverage](../data/processed/cicddos2019/benchmark_200k/20261112T221858-5523ff88/reports/history_coverage.csv) |
| Leakage checks | [leakage_checks](../data/processed/cicids2017/benchmark_200k/20261112T220520-f58fea10/reports/leakage_checks.json) | [leakage_checks](../data/processed/cicddos2019/benchmark_200k/20261112T221858-5523ff88/reports/leakage_checks.json) |
| Readiness | [readiness](../data/processed/cicids2017/benchmark_200k/20261112T220520-f58fea10/reports/readiness.json) | [readiness](../data/processed/cicddos2019/benchmark_200k/20261112T221858-5523ff88/reports/readiness.json) |

Thiết kế tiếp theo: [master plan](../private/plan/master-plan-200k-tcn-linux.md), [hướng dẫn preprocess](../private/plan/preprocess-200k-manual.md), [yêu cầu đề tài](00_doi_chieu_yeu_cau.md), [TCN mở rộng](05_tcn_mo_rong.md), [đánh giá](06_danh_gia_va_bao_cao.md), [Linux](10_trien_khai_realtime_linux.md).
