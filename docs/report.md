# Báo cáo thực nghiệm: EDA, preprocess, baseline và TCN mở rộng

**Cập nhật:** 13/11/2026 (Asia/Saigon).
**Phạm vi:** hai thực nghiệm độc lập CICIDS2017 và CICDDoS2019; dữ liệu CSV flow hiện có trong dự án.
**Trạng thái:** đã hoàn tất huấn luyện và đánh giá offline các run `FINAL`: 5 baseline và 3 cấu hình TCN trên mỗi dataset. Các kết quả dưới đây lấy từ artifact và output notebook đã lưu ngày 13/11/2026. Kiểm chứng extractor Linux chưa hoàn tất.

## 1. Mục tiêu và hai run chuẩn

Mỗi dataset được thu gọn thành khoảng 200.000 flow tổng train + validation + test. Mỗi flow đã chọn là một target; baseline và TCN sử dụng cùng target IDs, nhãn và split. Hai dataset không được trộn để chia ngẫu nhiên. TCN mở rộng dùng attention pooling có mask kết hợp trạng thái cuối; ba cấu hình A0/A1/A2 được dùng để phân tích ảnh hưởng của class weighting và readout attention.

| Dataset | Run chuẩn | Số lớp | Tổng flow | Marker |
| --- | --- | ---: | ---: | --- |
| CICIDS2017 | `20261112T220520-f58fea10` | 12 | 200.039 | OFFLINE_COMPLETED |
| CICDDoS2019 | `20261112T221858-5523ff88` | 13 | 200.049 | OFFLINE_COMPLETED |

Nguồn kết quả là các artifact đã lưu trong [run CICIDS2017](../data/processed/cicids2017/current/) và [run CICDDoS2019](../data/processed/cicddos2019/current/). Báo cáo này đọc và tổng hợp các artifact, không khẳng định đã tái tính độc lập mọi checksum hoặc chạy lại toàn bộ raw. Các benchmark tabular/flow-sequence cũ không phải dữ liệu chuẩn cho so sánh mô hình trong báo cáo này.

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

Feature lưu một bản `float32`, đã impute/encode nhưng **chưa scale**, trong `.npy` shards. Notebook TCN scale token thật bằng scaler train-only rồi pad bằng zero; model áp mask sau projection, trong residual block và khi pooling. Các mô hình trả cùng y và target IDs:

| Model / biểu diễn | Input |
| --- | --- |
| Flow-only baseline | `[B,16]`, feature target cuối |
| TCN | `[B,16,16]` = batch × feature × timestep; kèm mask `[B,16]` |

Trong các notebook FINAL, DT/RF/XGBoost dùng flow chưa scale; SVM/KNN fit StandardScaler trong pipeline chỉ trên train, TCN fit StandardScaler trên mỗi train flow duy nhất một lần và lưu scaler cùng model. Cả hai run có 13 numeric feature và ba cột Protocol one-hot (0, 17, 6), tổng **16 feature**. Protocol 0 hiện có trong schema, chưa tự loại vì kết quả smoke extractor; cần đối chiếu semantics trước deploy.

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

Các notebook baseline FINAL dùng [benchmark_data.py](../src/baseline/benchmark_data.py) để đọc feature của target; notebook TCN đọc `.npy` và history trong SQLite để dựng chuỗi. Cả hai đối chiếu `common_targets.csv`, schema, mapping và checksum của `current/`. Chỉ shuffle thứ tự train targets, giữ thứ tự timestep; không fit scaler bằng validation/test. Các baseline dùng benchmark khác không được đưa vào so sánh này.

## 8. Phạm vi và nguồn kết quả FINAL

Báo cáo tổng hợp **16 mô hình đã huấn luyện**: Decision Tree, Random Forest, XGBoost, Linear SVM, KNN và A0/A1/A2 trên từng dataset. Mỗi mô hình phân loại đa lớp cho flow target cuối. Các thư mục có timestamp khác không được trộn vào bảng kết quả FINAL.

Nguồn chính là `artifacts/baseline/<dataset>/<model>/FINAL/` và `artifacts/tcn/<dataset>/tcn_comparison/FINAL/`. Cả 10 run baseline và 2 run TCN tổng hợp đều có `run_status.json` với `status=completed`, `test_completed=true`. Mười hai notebook tương ứng có execution count ở tất cả code cell và không có error output đã lưu.

Đã đối chiếu trực tiếp file dự đoán với `common_targets.csv` của từng dataset: cả 8 mô hình có cùng target IDs, thứ tự và nhãn ở validation/test. Accuracy, Macro-Precision, Macro-Recall, Macro-F1, Weighted-F1 và BENIGN FPR tính lại từ dự đoán khớp JSON trong sai số 1e-12. Đây là kiểm tra tính nhất quán của kết quả đã lưu; không huấn luyện lại mô hình.

Các `data_reference.json` cùng dataset cũng khớp source run, manifest hash, common-target hash và feature-schema hash. Nhờ vậy so sánh không bị lệch tập đánh giá. Tuy nhiên baseline nhận feature một flow, TCN nhận thêm lịch sử tối đa 15 flow: mức thông tin đầu vào và ngân sách tối ưu khác nhau; chênh lệch giữa hai họ mô hình chưa tách riêng được đóng góp của kiến trúc với thông tin lịch sử.

## 9. Thiết kế và quá trình huấn luyện baseline

### 9.1. Giao thức chung

Mỗi baseline dùng toàn bộ train targets, input 16 feature/flow, seed 42. Chọn trial có **validation Macro-F1 cao nhất**; hòa điểm giữ trial đầu. Sau validation thành công, notebook tải checkpoint tốt nhất để đánh giá test. Không gộp validation vào train để fit lại trước test. Các bảng kết quả là checkpoint được chọn bằng validation, không phải cấu hình được chọn vì điểm test tốt hơn.

DT/RF/XGBoost dùng feature đã impute/encode, chưa scale. Linear SVM và KNN dùng pipeline StandardScaler fit trên train rồi transform validation/test. Class/sample weights được xác định từ train; không dùng nhãn test để fit. Metric chung do [metrics.py](../src/baseline/metrics.py) tính.

### 9.2. Không gian cấu hình đã chạy

| Mô hình | Cấu hình thử trong FINAL | Quy tắc và xử lý mất cân bằng |
| --- | --- | --- |
| Decision Tree | max_depth ∈ {20, 11}; min_samples_leaf=5 | class_weight=balanced; không scale |
| Random Forest | 200 cây; max_depth ∈ {20, 10}; min_samples_leaf=5; max_features=sqrt | class_weight=balanced_subsample; bootstrap=true; 4 worker |
| XGBoost | tối đa 1.000 boosting round; max_depth ∈ {6, 3}; learning_rate=0,05; subsample=colsample_bytree=0,7; min_child_weight=5; reg_lambda=5 | hist trên CPU, multi:softprob; sample_weight balanced từ train; 4 thread |
| Linear SVM | một trial: C=0,1; dual=auto; max_iter=20.000; tol=0,001 | LinearSVC, class_weight=balanced; lỗi hội tụ làm run thất bại |
| KNN | k ∈ {5, 11}; weights=distance; p=2; algorithm=brute | StandardScaler train-only; 2 worker |

XGBoost dùng early stopping theo **validation mlogloss không trọng số**, patience 50 round, lưu booster tốt nhất. Sau đó so sánh các trial bằng validation Macro-F1. Hai tiêu chí này khác nhau: không diễn giải booster được lưu là round có Macro-F1 cao nhất. SVM là mô hình tuyến tính, kết quả không đại diện cho mọi lựa chọn kernel SVM.

### 9.3. Trial được chọn

| Dataset | Mô hình | Trial chọn / tổng trial | Cấu hình phân biệt | Validation Macro-F1 (%) |
| --- | --- | --- | --- | --- |
| CICIDS2017 | Decision Tree | 1 / 2 | max_depth=20 | 88.746 |
| CICIDS2017 | Random Forest | 1 / 2 | max_depth=20 | 93.297 |
| CICIDS2017 | XGBoost | 1 / 2 | max_depth=6; 513 round được giữ | 90.761 |
| CICIDS2017 | Linear SVM | 1 / 1 | C=0,1 | 60.752 |
| CICIDS2017 | KNN | 1 / 2 | k=5 | 84.677 |
| CICDDoS2019 | Decision Tree | 1 / 2 | max_depth=20 | 67.631 |
| CICDDoS2019 | Random Forest | 1 / 2 | max_depth=20 | 71.506 |
| CICDDoS2019 | XGBoost | 1 / 2 | max_depth=6; 206 round được giữ | 71.672 |
| CICDDoS2019 | Linear SVM | 1 / 1 | C=0,1 | 52.199 |
| CICDDoS2019 | KNN | 2 / 2 | k=11 | 65.812 |

Cả hai SVM ghi nhận hội tụ (2017: 299 iteration; 2019: 26 iteration). Với XGBoost trial được chọn, CICIDS2017 đã đánh giá 563 round và giữ 513 round; CICDDoS2019 đã đánh giá 256 round và giữ 206 round. Không gian tìm kiếm nhỏ và khác nhau giữa các họ mô hình, do đó kết luận chỉ áp dụng cho các cấu hình đã chạy.

## 10. Thiết kế và quá trình huấn luyện TCN

### 10.1. Chuỗi đầu vào và backbone

Input `X[B,16,16]` là batch × feature × timestep; mask boolean `[B,16]` phân biệt flow thật với left-padding. Mỗi chuỗi kết thúc bằng target, cùng capture/destination host/block/split; gap tối đa 120 giây, horizon 600 giây. Chuỗi ngắn vẫn được giữ để mọi target baseline đều có dự đoán TCN.

StandardScaler fit trên 140.010 train flow duy nhất của CICIDS2017 hoặc 139.934 train flow của CICDDoS2019. Một flow xuất hiện trong nhiều history không được tính lặp khi fit scaler. Validation/test chỉ transform; padding được thêm sau scaling và luôn bị mask.

Backbone dùng projection Conv1d 1×1 từ 16 lên 32 channel, tiếp theo là 3 residual block với dilation 1/2/4. Mỗi block gồm hai causal Conv1d kernel 3, ReLU và dropout 0,2, cộng residual. Padding chỉ ở bên trái; giá trị tại timestep không phụ thuộc timestep phía sau trong chuỗi. Mask được áp sau projection và từng convolution/residual để bias không làm padding thành tín hiệu giả. Receptive field lý thuyết là `1 + 2 × (3−1) × (1+2+4) = 29`, đủ phủ cửa sổ 16 flow.

### 10.2. Ba cấu hình

| Mã | Readout | Loss | Ý nghĩa đối chiếu |
| --- | --- | --- | --- |
| A0 | Last state 32 chiều → Linear(K) | Cross-Entropy (CE) | TCN chuẩn trong thực nghiệm này |
| A1 | Last state 32 chiều → Linear(K) | Weighted CE | So với A0 để xem ảnh hưởng class weighting |
| A2 | Masked attention pooling 32 chiều nối last state 32 chiều → Linear(K) | Weighted CE như A1 | So với A1 để xem thay đổi attention pooling và head nối |

A2 tính điểm attention bằng Conv1d 1×1 → Tanh → Conv1d 1×1; gán điểm padding thành âm vô cực trước softmax theo thời gian. Vector pooled là tổng hidden state có trọng số, rồi nối với last state để vừa dùng ngữ cảnh vừa giữ biểu diễn target. Đây là attention pooling, không dùng self-attention Transformer. A2 có thêm tham số và head đầu vào 64 chiều nên A2−A1 phản ánh cả pooling lẫn thay đổi head.

Với A1/A2, trọng số lớp là `w_c = min((1/sqrt(n_c)) / mean_j(1/sqrt(n_j)), 10)`, chỉ dùng số target train của lớp c. Trong batch, weighted loss chia tổng loss có trọng số cho tổng trọng số nhãn thực tế. A0 chia tổng CE cho số mẫu. Không so trực tiếp trị số loss giữa CE và weighted CE để chọn mô hình.

### 10.3. Optimizer, checkpoint và early stopping

Cả ba cấu hình dùng AdamW, learning rate 0,001, weight decay 0,0001, batch 256, gradient clipping norm 1,0, tối đa 20 epoch, patience 6, num_workers=0 và 2 CPU thread. Mỗi variant được reset seed 42; train targets được shuffle, thứ tự flow trong chuỗi được giữ. Sau mỗi epoch tính validation Macro-F1, lưu checkpoint khi điểm tăng; không tăng trong 6 epoch liên tiếp thì dừng và nạp lại checkpoint tốt nhất.

Test chỉ được tải sau khi cả ba cấu hình hoàn tất validation. Mỗi variant đánh giá test bằng checkpoint của chính nó. Không chọn lại epoch bằng test. `train_online_accuracy` trong log tích lũy dự đoán khi trọng số đang thay đổi theo batch ở chế độ train/dropout; không đồng nghĩa accuracy của checkpoint cuối trên toàn train ở chế độ eval.

| Dataset | Cấu hình | Số tham số | Epoch thực chạy | Epoch chọn | Validation Macro-F1 (%) | Train + validation (s) |
| --- | --- | --- | --- | --- | --- | --- |
| CICIDS2017 | A0 — TCN + CE | 19564 | 20 | 19 | 91.558 | 304.673 |
| CICIDS2017 | A1 — TCN + weighted CE | 19564 | 20 | 14 | 91.818 | 300.194 |
| CICIDS2017 | A2 — TCN attention + last | 21037 | 16 | 10 | 91.878 | 274.245 |
| CICDDoS2019 | A0 — TCN + CE | 19597 | 20 | 18 | 78.766 | 315.610 |
| CICDDoS2019 | A1 — TCN + weighted CE | 19597 | 19 | 13 | 79.402 | 313.723 |
| CICDDoS2019 | A2 — TCN attention + last | 21102 | 12 | 6 | 80.389 | 213.789 |

CICIDS2017: A0 chạy hết 20 epoch; A1 kết thúc ở epoch 20, đồng thời đạt patience 6 kể từ best epoch 14; A2 dừng ở epoch 16 sau best epoch 10. CICDDoS2019: A0 chạy hết 20 epoch, A1/A2 dừng sớm ở epoch 19/12. Vì dùng early stopping chung nên thời gian train và số epoch thực tế khác nhau.

### 10.4. Môi trường thực nghiệm

Artifact ghi Windows 11 x64, CPU Intel64 Family 6 Model 154, 12 logical CPU, RAM khoảng 15,65 GiB, Python 3.13.14; NumPy 2.5.4, pandas 3.0.6, scikit-learn 1.9.1, XGBoost 3.4.1. TCN chạy NVIDIA GeForce RTX 2050 với PyTorch 2.11.0+cu128, CUDA runtime 12.8; baseline chạy CPU. Đây là phiên bản môi trường ghi trong run, không phải yêu cầu mọi máy phải dùng chính xác phần cứng đó.

## 11. Metric và kết quả tổng hợp

Macro-F1 là trung bình F1 của mọi lớp trong mapping, mỗi lớp có trọng số bằng nhau; đây là metric chính để chọn trial/checkpoint. Weighted-F1 lấy trung bình theo support; Accuracy tính tỷ lệ đúng toàn bộ flow. Macro-Precision/Macro-Recall lấy trung bình từng lớp, không lấy F1 từ cặp precision/recall đã trung bình. BENIGN FPR = số BENIGN bị dự đoán thành bất kỳ attack / tổng BENIGN; càng thấp càng tốt. Balanced Accuracy bằng Macro-Recall ở các split này vì tất cả lớp đều có support. Các trường hợp chia 0 dùng zero_division=0.

Tất cả số trong bảng dưới là **%**, làm tròn 3 chữ số thập phân; chênh lệch được tính từ số gốc. Validation Macro-F1 để theo dõi lựa chọn; các cột còn lại là kết quả test.

### 11.1. CICIDS2017

| Mô hình | Val Macro-F1 | Test Accuracy | Macro-P | Macro-R / BA | Test Macro-F1 | Weighted-F1 | BENIGN FPR ↓ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Decision Tree | 88.746 | 98.333 | 86.639 | 90.248 | 88.035 | 98.470 | 4.494 |
| Random Forest | 93.297 | 99.215 | 89.478 | 92.060 | 90.430 | 99.209 | 1.859 |
| XGBoost | 90.761 | 99.138 | 88.893 | 91.769 | 89.946 | 99.154 | 2.033 |
| Linear SVM | 60.752 | 78.019 | 60.528 | 64.117 | 60.364 | 80.090 | 43.935 |
| KNN | 84.677 | 95.967 | 84.513 | 86.471 | 85.415 | 95.938 | 11.061 |
| A0 — TCN + CE | 91.558 | 97.678 | 86.295 | 86.588 | 86.031 | 97.557 | 4.146 |
| A1 — TCN + weighted CE | 91.818 | 96.879 | 87.912 | 91.557 | 89.464 | 96.890 | 8.118 |
| A2 — TCN attention + last | 91.878 | 96.725 | 87.954 | 92.837 | 90.090 | 96.740 | 9.014 |

### 11.2. CICDDoS2019

| Mô hình | Val Macro-F1 | Test Accuracy | Macro-P | Macro-R / BA | Test Macro-F1 | Weighted-F1 | BENIGN FPR ↓ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Decision Tree | 67.631 | 83.133 | 71.763 | 71.398 | 70.216 | 82.152 | 0.720 |
| Random Forest | 71.506 | 84.007 | 75.285 | 72.686 | 73.194 | 83.644 | 0.173 |
| XGBoost | 71.672 | 83.379 | 71.558 | 74.244 | 71.975 | 83.148 | 0.920 |
| Linear SVM | 52.199 | 64.841 | 53.671 | 56.312 | 51.297 | 64.465 | 20.480 |
| KNN | 65.812 | 80.754 | 74.372 | 66.921 | 67.752 | 80.123 | 0.440 |
| A0 — TCN + CE | 78.766 | 89.641 | 85.420 | 82.163 | 82.225 | 88.730 | 0.733 |
| A1 — TCN + weighted CE | 79.402 | 89.165 | 85.047 | 84.587 | 83.741 | 88.884 | 0.707 |
| A2 — TCN attention + last | 80.389 | 88.315 | 83.949 | 83.083 | 82.795 | 88.327 | 0.840 |

### 11.3. Đối chiếu TCN mở rộng với baseline

| Baseline | Δ Test Macro-F1: A2 − baseline, CICIDS2017 (điểm %) | Δ Test Macro-F1: A2 − baseline, CICDDoS2019 (điểm %) |
| --- | --- | --- |
| Decision Tree | +2.055 | +12.580 |
| Random Forest | -0.340 | +9.602 |
| XGBoost | +0.144 | +10.820 |
| Linear SVM | +29.726 | +31.498 |
| KNN | +4.675 | +15.043 |

**CICIDS2017:** Random Forest đứng đầu trong các cấu hình đã đánh giá, Test Macro-F1 **90,430%**, so với A2 **90,090%**. A2 thấp hơn RF **0,340 điểm %**, cao hơn XGBoost **0,144 điểm %**; chưa có kiểm định để xem các chênh lệch nhỏ này ổn định hay không. A2 có Macro-Recall cao hơn RF (92,837% so với 92,060%), nhưng Accuracy thấp hơn (96,725% so với 99,215%) và BENIGN FPR cao hơn rõ rệt (9,014% so với 1,859%). Vì vậy chưa đạt yêu cầu TCN mở rộng vượt mọi baseline trên dataset này.

**CICDDoS2019:** A2 đạt Test Macro-F1 **82,795%**, cao hơn baseline có test Macro-F1 cao nhất là RF (**73,194%**) **9,602 điểm %**. So với XGBoost — baseline có validation Macro-F1 cao nhất — A2 tăng **10,820 điểm %**. A2 cũng cao hơn cả 5 baseline về Accuracy và Weighted-F1 trong run này. Tuy vậy BENIGN FPR của A2 là 0,840%, cao hơn RF 0,173% và KNN 0,440%; cải thiện không đồng nghĩa tốt hơn ở mọi metric.

Nếu chọn họ mô hình chỉ theo validation: CICIDS2017 chọn RF, CICDDoS2019 chọn A2. Trên test CICDDoS2019, A1 có Macro-F1 cao hơn A2; đây là quan sát đánh giá sau khi chốt cấu hình, không dùng để thay đổi tiêu chí chọn model đã công bố.

### 11.4. Ảnh hưởng weighted loss và attention

| So sánh | CICIDS2017: Δ Val / Δ Test Macro-F1 (điểm %) | CICDDoS2019: Δ Val / Δ Test Macro-F1 (điểm %) |
| --- | --- | --- |
| A1 − A0: class weighting | +0.260 / +3.433 | +0.636 / +1.516 |
| A2 − A1: attention pooling + head | +0.061 / +0.626 | +0.986 / -0.946 |
| A2 − A0: tổng thay đổi | +0.320 / +4.059 | +1.623 / +0.570 |

Class weighting cải thiện test Macro-F1 của A1 trên cả hai dataset. Trên CICIDS2017, A2 cải thiện thêm **0,626 điểm %** so với A1. Trên CICDDoS2019, A2 có validation tốt hơn A1 nhưng test thấp hơn **0,946 điểm %** (82,795% so với 83,741%). Do đó kết quả hiện tại chưa chứng minh attention cải thiện nhất quán trên cả hai dataset.

A0 có Test Accuracy cao nhất trong ba TCN ở cả hai dataset. Tăng Macro-F1 bằng weighting/attention đi kèm đánh đổi precision/recall và một phần accuracy; cần chọn metric theo mục tiêu phát hiện, không gộp mọi metric thành tuyên bố chung rằng mô hình “tốt hơn”.

## 12. Kết quả từng lớp và giới hạn lịch sử

### 12.1. F1 từng lớp trên test

Bảng sau ghi F1 (%) cùng support thực của test. Đưa các baseline cây và cả ba TCN vào bảng để thấy lớp nào tạo ra cải thiện hoặc suy giảm; per-class precision/recall của mọi model có trong artifact nguồn.

**CICIDS2017**

| Lớp | Test support | RF F1 | XGBoost F1 | A0 F1 | A1 F1 | A2 F1 |
| --- | --- | --- | --- | --- | --- | --- |
| BENIGN | 7477 | 98.995 | 98.906 | 96.812 | 95.192 | 94.763 |
| Bot | 306 | 100.000 | 99.010 | 77.992 | 87.179 | 87.171 |
| DDoS | 4864 | 99.959 | 99.979 | 99.959 | 99.703 | 99.784 |
| DoS GoldenEye | 1344 | 99.445 | 99.556 | 99.482 | 98.570 | 99.371 |
| DoS Hulk | 6528 | 99.480 | 99.449 | 98.477 | 98.123 | 98.687 |
| DoS Slowhttptest | 830 | 99.163 | 99.580 | 96.616 | 92.454 | 92.018 |
| DoS slowloris | 891 | 99.553 | 99.497 | 91.187 | 88.442 | 88.671 |
| FTP-Patator | 1170 | 100.000 | 100.000 | 97.904 | 96.652 | 96.007 |
| PortScan | 5376 | 100.000 | 99.954 | 99.348 | 99.196 | 98.252 |
| SSH-Patator | 859 | 99.767 | 99.768 | 95.549 | 94.543 | 92.725 |
| Web Attack - Brute Force | 213 | 79.626 | 76.757 | 79.042 | 80.159 | 82.966 |
| Web Attack - XSS | 68 | 9.174 | 6.897 | 0.000 | 43.357 | 50.667 |

**CICDDoS2019**

| Lớp | Test support | RF F1 | XGBoost F1 | A0 F1 | A1 F1 | A2 F1 |
| --- | --- | --- | --- | --- | --- | --- |
| BENIGN | 7500 | 99.853 | 99.511 | 99.585 | 99.619 | 99.492 |
| DrDoS_DNS | 2432 | 61.290 | 60.159 | 84.957 | 80.621 | 80.259 |
| DrDoS_LDAP | 1600 | 49.114 | 49.389 | 77.478 | 74.782 | 75.875 |
| DrDoS_MSSQL | 2304 | 96.742 | 96.685 | 98.152 | 97.633 | 97.514 |
| DrDoS_NetBIOS | 2176 | 96.606 | 96.480 | 96.475 | 96.475 | 96.177 |
| DrDoS_NTP | 1213 | 96.835 | 97.103 | 97.573 | 97.713 | 95.218 |
| DrDoS_SNMP | 2432 | 79.175 | 78.879 | 93.045 | 92.594 | 92.548 |
| DrDoS_SSDP | 1728 | 39.128 | 38.880 | 21.821 | 37.103 | 50.574 |
| DrDoS_UDP | 1920 | 56.274 | 56.803 | 65.072 | 62.838 | 45.390 |
| Syn | 1344 | 85.607 | 80.271 | 93.273 | 93.148 | 92.676 |
| TFTP | 4736 | 99.736 | 99.852 | 99.600 | 99.516 | 99.431 |
| UDP-lag | 674 | 48.609 | 44.046 | 73.973 | 73.013 | 71.190 |
| WebDDoS | 30 | 42.553 | 37.624 | 67.925 | 83.582 | 80.000 |

CICIDS2017: A2 đạt F1 cao ở DDoS, DoS GoldenEye, DoS Hulk và PortScan, nhưng Web Attack - XSS chỉ **50,667%** trên 68 mẫu test. Lớp BENIGN có recall **90,986%**, tương ứng 674/7.477 BENIGN bị cảnh báo thành attack; RF chỉ có 139 trường hợp. Đây là đánh đổi vận hành đáng kể dù tổng Macro-F1 của A2 gần RF. Riêng Web Attack - XSS, F1 tăng từ 0% ở A0 và 9,174% ở RF lên 50,667% ở A2; đồng thời A2 giảm F1 ở BENIGN và nhiều lớp vốn được RF phân loại rất tốt. Kết quả này giải thích vì sao cải thiện lớp hiếm chưa đủ đưa tổng Macro-F1 vượt RF.

CICDDoS2019: các lớp khó của A2 gồm DrDoS_UDP (F1 **45,390%**) và DrDoS_SSDP (**50,574%**), thấp hơn rõ rệt so với nhiều lớp còn lại. So với RF, A2 cải thiện DNS, LDAP, SNMP và UDP-lag, nhưng giảm F1 của DrDoS_UDP. WebDDoS của A2 đạt precision **74,286%**, recall **86,667%**, F1 **80,000%**; test chỉ 30 mẫu, validation 16 mẫu nên chưa thể xem đây là bằng chứng ổn định cho lớp hiếm.

### 12.2. Độ dài lịch sử và cold start

| Dataset | Test có đủ 16 flow | Tỷ lệ đủ lịch sử (%) | A2: Accuracy với L=1 (%) | A2: Accuracy với L=16 (%) |
| --- | --- | --- | --- | --- |
| CICIDS2017 | 20176 | 67.420 | 82.645 | 98.280 |
| CICDDoS2019 | 19094 | 63.458 | 90.638 | 86.446 |

Các nhóm độ dài chứa các lớp và ngữ cảnh khác nhau, nên không suy ra quan hệ nhân quả rằng tăng lịch sử luôn làm model tốt hơn. Ở CICDDoS2019, nhiều nhóm L=4…15 không có WebDDoS; Macro-F1 theo valid_length vẫn tính trên toàn bộ mapping và ghi missing_support_labels. Không so các nhóm này như các bài toán có phân bố nhãn giống nhau. Bảng này cho thấy cần đánh giá riêng giai đoạn host vừa xuất hiện và giai đoạn đủ lịch sử khi triển khai.

## 13. Thời gian và kích thước mô hình

Các thời gian sau là phép đo của run đã lưu. Với baseline, cột train là `fit_seconds` của **trial được chọn**, không gồm các trial khác. Với TCN, đó là `fit_and_validation_seconds`, gồm train, validation theo epoch và các thao tác trong trainer. Thời gian test baseline đo batch predict và overhead thu thập/hiển thị; TCN đo dựng window + chuyển thiết bị + inference + loss, không gồm tải split và tính metric. Vì phạm vi đo, thiết bị và số thread khác nhau, bảng không phải benchmark tốc độ đồng nhất hoặc độ trễ hệ thống Linux.

**CICIDS2017**

| Mô hình | Train theo phạm vi trên (s) | Test theo phạm vi trên (s) | Test target/s | Checkpoint (KiB) |
| --- | --- | --- | --- | --- |
| Decision Tree | 1.240 | 0.016 | 1857823 | 42.014 |
| Random Forest | 14.957 | 0.533 | 56174 | 9038.539 |
| XGBoost | 161.694 | 1.715 | 17451 | 2730.433 |
| Linear SVM | 30.015 | 0.043 | 690782 | 3.861 |
| KNN | 0.129 | 11.930 | 2509 | 2351.055 |
| A0 — TCN + CE | 304.673 | 1.296 | 23090 | 88.888 |
| A1 — TCN + weighted CE | 300.194 | 1.391 | 21515 | 88.888 |
| A2 — TCN attention + last | 274.245 | 1.381 | 21674 | 95.841 |

**CICDDoS2019**

| Mô hình | Train theo phạm vi trên (s) | Test theo phạm vi trên (s) | Test target/s | Checkpoint (KiB) |
| --- | --- | --- | --- | --- |
| Decision Tree | 1.308 | 0.020 | 1498986 | 244.527 |
| Random Forest | 16.231 | 0.549 | 54782 | 37764.829 |
| XGBoost | 34.743 | 1.150 | 26156 | 1947.354 |
| Linear SVM | 11.887 | 0.026 | 1151124 | 3.962 |
| KNN | 0.052 | 12.408 | 2425 | 2201.170 |
| A0 — TCN + CE | 315.610 | 1.723 | 17466 | 88.638 |
| A1 — TCN + weighted CE | 313.723 | 1.602 | 18777 | 88.700 |
| A2 — TCN attention + last | 213.789 | 1.628 | 18477 | 95.716 |

Checkpoint A2 khoảng 96 KiB, nhỏ hơn RF/XGBoost trong các run này; đây chỉ là file model, không gồm scaler, metadata, runtime PyTorch và bộ đệm lịch sử. Peak CUDA allocated của TCN khoảng 205,6–205,7 MiB, không đại diện toàn bộ VRAM tiến trình/driver. Peak CPU RAM chưa đo; không suy số 0 từ trường null. KNN fit nhanh do giữ mẫu train, nhưng batch prediction test tốn khoảng 12 giây.

## 14. Kết luận thực nghiệm và phạm vi triển khai

1. Hai benchmark thu gọn dùng chung targets/splits/feature schema cho baseline và TCN; kết quả FINAL có thể đối chiếu ở mức cùng bài toán và tập đánh giá.
2. CICIDS2017 subset 12 lớp: RF dẫn đầu về test Macro-F1; A2 chưa vượt RF, dù cải thiện so với A0/A1 và các baseline còn lại. Không kết luận đề tài đã đạt mục tiêu vượt toàn bộ baseline trên cả hai dataset.
3. CICDDoS2019 13 lớp: A2 vượt cả 5 baseline về test Macro-F1; A1 có test Macro-F1 cao hơn A2. Attention chưa cho cải thiện nhất quán, trong khi weighting có lợi ở cả hai run.
4. Tất cả là kết quả một seed (42), một split benchmark và không gian cấu hình nhỏ; chưa có trung bình/độ lệch chuẩn nhiều seed hoặc kiểm định ý nghĩa thống kê. Chênh lệch nhỏ không đủ để khẳng định ưu thế ổn định.
5. Quota thay đổi phân bố so với raw; split component trong capture chưa chứng minh tổng quát sang ngày/host/sự kiện chưa thấy. History có thời gian xấp xỉ, không phải chronology packet chính xác.
6. TCN hiện phân loại sau khi flow hoàn tất; chưa có bằng chứng phát hiện sớm khi flow đang diễn ra hoặc kết quả replay/live Linux.

Cả hai dataset vẫn `feature_validation=provisional`, thời gian `accepted_approximate`, `deployment_ready=false`. CICIDS2017 còn sai khác byte/length giữa CSV nguồn và extractor Linux; CICDDoS2019 chưa hoàn tất parity extractor trên PCAP. Xem [ghi chú extractor](../private/note/deferred-extractor-parity-before-linux-20261112.md). Kết quả offline không chứng nhận tương thích feature khi deploy.

Bước triển khai tiếp theo là kiểm chứng extractor/feature contract, khóa phiên bản và timeout, rồi đóng gói model + scaler + schema + label mapping + window rules để replay Linux. Nếu feature semantics/allowlist hoặc targets thay đổi thì cần dữ liệu và thực nghiệm mới tương ứng; không thay feature chưa tái lập được bằng zero để dùng checkpoint cũ.

## 15. Bằng chứng và cách truy vết

### 15.1. Notebook và artifact FINAL

| Mô hình | Notebook CICIDS2017 | Notebook CICDDoS2019 | Artifact FINAL |
| --- | --- | --- | --- |
| Decision Tree | [notebook](../notebooks/baseline/01_decision_tree_cicids2017.ipynb) | [notebook](../notebooks/baseline/01_decision_tree_cicddos2019.ipynb) | [2017](../artifacts/baseline/cicids2017/decision_tree/FINAL/) / [2019](../artifacts/baseline/cicddos2019/decision_tree/FINAL/) |
| Random Forest | [notebook](../notebooks/baseline/02_random_forest_cicids2017.ipynb) | [notebook](../notebooks/baseline/02_random_forest_cicddos2019.ipynb) | [2017](../artifacts/baseline/cicids2017/random_forest/FINAL/) / [2019](../artifacts/baseline/cicddos2019/random_forest/FINAL/) |
| XGBoost | [notebook](../notebooks/baseline/03_xgboost_cicids2017.ipynb) | [notebook](../notebooks/baseline/03_xgboost_cicddos2019.ipynb) | [2017](../artifacts/baseline/cicids2017/xgboost/FINAL/) / [2019](../artifacts/baseline/cicddos2019/xgboost/FINAL/) |
| Linear SVM | [notebook](../notebooks/baseline/04_svm_cicids2017.ipynb) | [notebook](../notebooks/baseline/04_svm_cicddos2019.ipynb) | [2017](../artifacts/baseline/cicids2017/svm/FINAL/) / [2019](../artifacts/baseline/cicddos2019/svm/FINAL/) |
| KNN | [notebook](../notebooks/baseline/05_knn_cicids2017.ipynb) | [notebook](../notebooks/baseline/05_knn_cicddos2019.ipynb) | [2017](../artifacts/baseline/cicids2017/knn/FINAL/) / [2019](../artifacts/baseline/cicddos2019/knn/FINAL/) |
| TCN A0/A1/A2 | [notebook](../notebooks/TCN/TCN-cicids2017.ipynb) | [notebook](../notebooks/TCN/TCN-cicddos2019.ipynb) | [2017](../artifacts/tcn/cicids2017/tcn_comparison/FINAL/) / [2019](../artifacts/tcn/cicddos2019/tcn_comparison/FINAL/) |

Baseline: `config.json`, `trials.csv`, `best_metadata.json`, `data_reference.json`, `environment.json`, `run_status.json` ghi cấu hình, lựa chọn và trạng thái. TCN: thêm `comparison.csv`, `validation_comparison.csv`, `class_weights.csv`, `window_config.json`, `ablation_deltas.json`; mỗi variant có `epochs.csv`, `resources.json`, `best_metadata.json` và `best_model.pt`.

Metrics được lấy từ `validation_metrics.json` / `test_metrics.json`; từng lớp từ `*_per_class.csv`; đối chiếu target từ `*_predictions.csv`; confusion matrix từ `*_confusion_counts.csv` và `*_confusion_normalized.csv`. TCN còn có `*_by_valid_length.csv` và hình learning curve/confusion matrix. Các file này cho phép kiểm tra số liệu báo cáo mà không train lại.

### 15.2. Bằng chứng preprocess đang sử dụng

| Nội dung | CICIDS2017 current | CICDDoS2019 current |
| --- | --- | --- |
| data_gate.json | [data_gate.json](../data/processed/cicids2017/current/reports/data_gate.json) | [data_gate.json](../data/processed/cicddos2019/current/reports/data_gate.json) |
| row_cleaning.json | [row_cleaning.json](../data/processed/cicids2017/current/reports/row_cleaning.json) | [row_cleaning.json](../data/processed/cicddos2019/current/reports/row_cleaning.json) |
| excluded_labels.csv | [excluded_labels.csv](../data/processed/cicids2017/current/reports/excluded_labels.csv) | [excluded_labels.csv](../data/processed/cicddos2019/current/reports/excluded_labels.csv) |
| split_support.csv | [split_support.csv](../data/processed/cicids2017/current/reports/split_support.csv) | [split_support.csv](../data/processed/cicddos2019/current/reports/split_support.csv) |
| sampling_summary.csv | [sampling_summary.csv](../data/processed/cicids2017/current/reports/sampling_summary.csv) | [sampling_summary.csv](../data/processed/cicddos2019/current/reports/sampling_summary.csv) |
| history_coverage.csv | [history_coverage.csv](../data/processed/cicids2017/current/reports/history_coverage.csv) | [history_coverage.csv](../data/processed/cicddos2019/current/reports/history_coverage.csv) |
| leakage_checks.json | [leakage_checks.json](../data/processed/cicids2017/current/reports/leakage_checks.json) | [leakage_checks.json](../data/processed/cicddos2019/current/reports/leakage_checks.json) |
| readiness.json | [readiness.json](../data/processed/cicids2017/current/reports/readiness.json) | [readiness.json](../data/processed/cicddos2019/current/reports/readiness.json) |

Source run IDs và hash common targets ở mục 1/6 vẫn là định danh benchmark; thư mục `current/` giúp đường dẫn notebook ổn định. Muốn tái lập cần giữ raw/source hashes, cấu hình chụp trong run, toàn bộ dataset current và artifact model. Tên `FINAL` là nhãn thư mục kết quả, không thay cho checksum hoặc bằng chứng nhiều lần chạy độc lập.
