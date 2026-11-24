# Báo cáo thực nghiệm: EDA, preprocess, baseline và TCN mở rộng

**Cập nhật preprocess:** 19/11/2026 (Asia/Saigon).
**Phạm vi hiện hành:** hai benchmark độc lập, CICIDS2017 subset 10 lớp và CICDDoS2019 subset 12 lớp, từ các CSV flow cục bộ.
**Trạng thái:** phần dữ liệu và preprocess (mục 1–7, 15.2) đã đối chiếu với code và dữ liệu `current/`. Mục 8–14 còn giữ bản tổng hợp huấn luyện ngày 13/11/2026 trên benchmark 12/13 lớp cũ, chưa đồng bộ với các artifact `FINAL` hiện tại. Các bảng metrics cũ không phải kết quả của benchmark mới. Kiểm chứng extractor Linux chưa hoàn tất.

## 1. Mục tiêu và hai run preprocess hiện hành

Mỗi dataset được thu gọn thành khoảng 200.000 flow tổng train + validation + test. Mỗi flow đã chọn là một target; baseline và TCN sử dụng cùng target IDs, nhãn và split. Hai dataset không được trộn để chia ngẫu nhiên. TCN mở rộng dùng attention pooling có mask kết hợp trạng thái cuối; ba cấu hình A0/A1/A2 được dùng để phân tích ảnh hưởng của class weighting và readout attention.

| Dataset | Source run của current | Số lớp | Tổng target | Seed sampling/split | Marker |
| --- | --- | ---: | ---: | ---: | --- |
| CICIDS2017 | `20261118T171644-28c13510` | 10 | 200.061 | 30 | OFFLINE_COMPLETED |
| CICDDoS2019 | `20261117T200149-24f34b6d` | 12 | 200.047 | 42 | OFFLINE_COMPLETED |

Nguồn preprocess là [current CICIDS2017](../data/processed/cicids2017/current/) và [current CICDDoS2019](../data/processed/cicddos2019/current/); run ID và checksum gốc nằm trong `CURRENT_SOURCE.json`. Mục 3–7 mô tả dữ liệu hiện hành theo quyết định nhãn ngày 17/11. Đã kiểm tra checksum artifact và một số invariant trực tiếp từ manifest; không chạy lại preprocess trên raw trong lần cập nhật báo cáo này.

Hai benchmark cũ `20261112T220520-f58fea10` (CICIDS2017, 12 lớp, 200.039 target) và `20261112T221858-5523ff88` (CICDDoS2019, 13 lớp, 200.049 target) vẫn được giữ để truy vết. Chúng là phạm vi của số liệu huấn luyện lưu ở mục 8–14; không thay bằng cách lọc lớp trong bảng metrics rồi coi là kết quả benchmark mới.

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

Phạm vi hiện hành được chốt ngày **17/11/2026**: **CICIDS2017 subset 10 lớp** và **CICDDoS2019 subset 12 lớp**, đều tính cả BENIGN. [Quyết định phạm vi nhãn](../private/plan/decision/20261117-label-scope-cicids2017-10-cicddos2019-12.md) thay thế phạm vi 12/13 lớp trước đây. Tại thời điểm lập quyết định, code/config và dữ liệu chưa cập nhật; các run trong `current/` được kiểm tra ở đây đã triển khai bộ lọc mới.

### 3.1. CICIDS2017: loại năm nhãn, giữ 10 lớp

| Nhãn canonical bị loại | Dòng EDA / dòng loại thực tế | Căn cứ quyết định |
| --- | ---: | --- |
| Heartbleed | 11 | Quá ít mẫu để đánh giá từng lớp trên ba split |
| Web Attack - Sql Injection | 21 | Run trước quyết định loại ba nhãn chỉ có hai component mang lớp; không phủ đủ ba split khi giữ nguyên nhóm |
| Infiltration | 36 | Run trước quyết định loại ba nhãn có support validation/test chỉ 6/5 |
| Web Attack - XSS | 652 | Bổ sung theo quyết định 17/11; benchmark 12 lớp có support validation/test 115/68, chỉ 2/2 component |
| Web Attack - Brute Force | 1.507 | Bổ sung theo quyết định 17/11; benchmark 12 lớp có support validation/test 210/213, chỉ 4/4 component |
| **Tổng** | **2.227** | **Năm nhãn ngoài phạm vi benchmark mới** |

Các bằng chứng support/component trên thuộc các run cũ, không phải số liệu của `current/`. Run `20261112T212625-6a0dffa8` là căn cứ của quyết định loại ba nhãn đầu; run `20261112T220520-f58fea10` là căn cứ khi loại thêm hai nhãn Web Attack. Trong run hiện hành, `reports/excluded_labels.csv` xác nhận đã loại đủ 2.227 dòng trước cleaning feature, tăng 2.159 dòng so với phạm vi 12 lớp.

Mười nhãn giữ lại là BENIGN, Bot, DDoS, DoS GoldenEye, DoS Hulk, DoS Slowhttptest, DoS slowloris, FTP-Patator, PortScan và SSH-Patator. Phạm vi này không đánh giá khả năng phân loại Web Attack, Infiltration hoặc Heartbleed đã loại.

### 3.2. CICDDoS2019: loại WebDDoS, giữ 12 lớp

WebDDoS có **439 dòng EDA**, được loại đủ 439 dòng trong run hiện hành. Benchmark 13 lớp cũ `20261112T221858-5523ff88` có 109/16/30 target train/validation/test, với 12/1/2 component mang lớp. Validation chỉ có 16 target trong một component là bằng chứng hạn chế về đánh giá từng lớp.

Giữ BENIGN, DrDoS_DNS, DrDoS_LDAP, DrDoS_MSSQL, DrDoS_NetBIOS, DrDoS_NTP, DrDoS_SNMP, DrDoS_SSDP, DrDoS_UDP, Syn, TFTP và UDP-lag. DrDoS_NTP và UDP-lag được giữ theo quyết định; không loại thêm để ép đúng 10 lớp. Benchmark mới không đánh giá WebDDoS.

### 3.3. Cách áp dụng và giới hạn của quyết định

Pipeline chuẩn hóa alias nhãn rồi mới lọc phạm vi, trước cleaning feature, dựng block, sampling và split. Các nhãn Web Attack dùng dấu en dash được ánh xạ sang tên canonical có dấu `-`. Nhãn ngoài phạm vi không được đổi thành BENIGN/OTHER; nhãn thiếu hoặc không hợp lệ được xử lý riêng. Raw được giữ nguyên; `excluded_by_scope` tách khỏi record rỗng và quarantine.

Quyết định thu hẹp phạm vi dựa trên số mẫu/nhóm đánh giá và yêu cầu khoảng 10 nhãn, không kết luận các nhãn bị loại là sai hoặc không thể học. Component do pipeline dựng không tương đương số sự kiện mạng độc lập. Quyết định được đưa ra **sau khi đã xem kết quả thí nghiệm cũ**; vì vậy phải công khai thời điểm thay đổi và không so Macro-F1 giữa hai phạm vi để kết luận mô hình tiến bộ. So sánh baseline–TCN mới cần cùng benchmark, mapping, split và target IDs, huấn luyện/đánh giá lại; không chỉ xóa các lớp khỏi bảng metric cũ.

## 4. Quy trình preprocess đã thực hiện

### 4.1. Cấu hình và đọc dữ liệu

Điểm vào là [src/preprocess.py](../src/preprocess.py), chế độ `--mode benchmark-200k`; logic chính nằm trong [benchmark_200k.py](../src/preprocessing/benchmark_200k.py) và [compact_index.py](../src/preprocessing/compact_index.py), method `within-capture-block-component-200k-v2`. Các mode tabular/flow-sequence là track khác. Cấu hình thực dùng lấy từ `run_config.json` của từng run, thay vì suy từ giá trị mặc định CLI hoặc tài liệu thiết kế.

| Tham số thực dùng | CICIDS2017 current | CICDDoS2019 current |
| --- | --- | --- |
| Nguồn đọc | 8 CSV, toàn bộ record | 11 CSV, toàn bộ record |
| Encoding | cp1252 | utf-8-sig |
| Chunk | 25.000 record | 25.000 record |
| Mục tiêu tổng target | 200.000 | 200.000 |
| Seed sampling/split | **30** | **42** |
| Tỷ lệ split mục tiêu | 70% / 15% / 15% | 70% / 15% / 15% |
| Block tối đa | 64 flow | 64 flow |
| Chuỗi tối đa L, gồm target cuối | 16 flow | 16 flow |
| Gap G / horizon H | 120 / 600 giây | 120 / 600 giây |
| Feature shard tối đa | 25.000 dòng | 25.000 dòng |
| Giới hạn ước tính fit | 4 GiB | 4 GiB |

Cả hai run có `all_rows=true`, `pilot=false`; trường `nrows=100000` trong snapshot không giới hạn dữ liệu khi bật `all_rows`. `max_fit_gib` kiểm tra ước tính cấp phát khi fit, không giới hạn cứng RSS toàn tiến trình. Seed trên điều khiển chọn block/chia component, cần phân biệt với seed huấn luyện model; không mặc định hai dataset đều chia bằng seed 42. Snapshot cho biết seed thực dùng, không tự chứng minh quá trình lựa chọn seed.

Sau kiểm tra dung lượng, pipeline hash từng nguồn và cấp chỉ số record CSV gốc từ 0, trước khi bỏ record rỗng/lọc nhãn. Định danh ổn định là `source_sha256:raw_record_index`. Lượt đầu làm sạch và lưu metadata gọn trên đĩa với ID số cho capture/host; không lưu toàn bộ vector feature hoặc fingerprint của 50 triệu dòng vào SQLite. Sau chọn block, pipeline đọc lại CSV để lấy feature/fingerprint **chỉ cho flow đã chọn**, đối chiếu metadata và hash nguồn giữa các lượt. CSV vẫn được quét lại; đây không phải thao tác đọc ngẫu nhiên riêng 200.000 dòng.

### 4.2. Cleaning và biến đổi train-only

1. Bỏ record toàn rỗng, chuẩn hóa nhãn và lọc nhãn ngoài phạm vi. Nhãn thiếu/lạ không tự chuyển thành ATTACK.
2. Cách ly dòng có nhãn không hợp lệ, IP không hợp lệ, timestamp không parse/ngoài rule, Protocol không nguyên hoặc ngoài 0–255; duration thiếu/âm/không hữu hạn/không nguyên hoặc lớn hơn `10^15` microsecond cũng bị cách ly. Reason kết hợp được ghi để đối soát dòng.
3. Duration 0 được giữ. Numeric missing, lỗi parse, Inf và overflow float32 chuyển thành missing; cổng không nguyên hoặc ngoài 0–65.535 cũng chuyển missing. Không xóa cả flow chỉ vì rate vô cực.
4. Giá trị âm hữu hạn ngoài các miền kiểm tra trên không tự lấy trị tuyệt đối hoặc loại hàng loạt. Các feature sentinel/header chưa rõ ngữ nghĩa nằm ngoài allowlist. Đây không phải chứng nhận mọi cột raw đều hợp lệ.
5. Sau khi khóa split, loại cột số toàn missing trên train, fit median imputer và Protocol one-hot `handle_unknown='ignore'`, rồi loại feature hằng theo train. Fit StandardScaler trên biểu diễn train đã impute/encode. Mọi bước học từ dữ liệu chỉ dùng **toàn bộ train targets**, mỗi flow một lần; validation/test chỉ transform.

Trong hai run hiện tại, cả 13 feature số và ba cột one-hot Protocol đều được giữ, tổng **16 feature**. Cell counts trong `cleaning_summary.csv` áp dụng sau lọc nhãn ngoài phạm vi nhưng trước row quarantine; nhiều ô lỗi có thể thuộc cùng dòng. Không cộng số ô lỗi để suy số dòng bị loại hoặc số ô đã impute trong benchmark.

### 4.3. Thời gian và dựng block

CICIDS2017 dùng `cicids-daytime-v1`: parse D/M/Y, chấp nhận ngày 03–07/07/2017; giờ 1–5 được giả định chuyển thành 13–17, giờ 8–12 giữ nguyên, giờ 6–7 và các giờ ngoài rule bị loại. Parser hỗ trợ timestamp có hoặc không có giây. CICDDoS2019 dùng `cicddos-local-20181201-v1`, giữ ngày ISO 2018-12-01 theo CSV, không tự đổi ngày theo tên archive.

Capture ID trong implementation được lấy từ ngày timestamp đã parse; không mặc định mỗi CSV là một capture riêng. Thứ tự chính là capture, destination host, thời điểm kết thúc ước tính (`Timestamp + Flow Duration` microsecond), source hash và record index. Cả hai run có `time_validation=accepted_approximate`, timezone `capture-local-naive` và `exact_packet_order=false`. Độ phân giải timestamp cùng tie-break chỉ tạo thứ tự tái lập, không khôi phục chính xác thứ tự packet hoặc chứng minh strict event-time causality.

Block gồm các flow cùng capture và host đích; bắt đầu block mới khi gap giữa hai flow liên tiếp vượt G, span từ flow đầu vượt H hoặc block đã đủ 64 flow. Nhãn chỉ phục vụ histogram và sampling, không dùng để cắt block. Đây là **chuỗi flow**, có thể gồm nhiều kết nối đến cùng host; không phải chuỗi packet.

### 4.4. Sampling và split theo component

Ngân sách BENIGN khởi đầu tối đa một phần tư mục tiêu, tức 50.000. Phần còn lại phân bổ theo trọng số căn bậc hai tần suất lớp, có cap bằng số flow sẵn có. Chọn nguyên block, ưu tiên lớp ít flow trước và thứ tự có seed, rồi bổ sung block nếu chưa đủ ngân sách. Không cắt block để ép đúng 200.000; quota từng lớp là mục tiêu mềm, nên BENIGN có thể thấp hoặc cao hơn 50.000 và một số lớp chưa đạt quota khi tổng ngân sách đã đầy.

Trên các flow đã chọn, fingerprint được tính từ numeric predictor trước imputation/scaling, chuẩn hóa missing/float32/signed zero, kết hợp Protocol. Các block chứa cùng fingerprint được nối bắc cầu thành component, kể cả khi nhãn khác nhau. Flow trùng predictor được giữ và chia cùng nhóm; pipeline không xóa hàng loạt duplicate.

Chia nguyên component bằng thuật toán greedy dựa trên histogram nhãn để tiến gần 70/15/15 và duy trì coverage lớp; không chia ngẫu nhiên từng dòng hoặc window chồng lấn. Không để cùng fingerprint predictor hoặc component giao split. Kiểm tra này không chứng minh flow khác fingerprint độc lập về host, sự kiện hay ngữ cảnh.

Đây là **group benchmark trong capture**, không phải temporal holdout hay unseen-host/unseen-event evaluation. Sampling/split có dùng nhãn để thiết kế benchmark nhưng không dùng điểm model. Quota làm thay đổi phân bố so với raw; metrics trên benchmark không trực tiếp ước lượng hiệu năng ở phân bố traffic tự nhiên.

### 4.5. History, feature và biểu diễn dùng chung

Mỗi flow được chọn có đúng một cửa sổ kết thúc tại chính nó, tối đa 15 flow trước + target, cùng block/split và đáp ứng G/H. History chỉ lấy từ benchmark đã chọn, không lấy thêm raw ngoài benchmark, không nối hai block độc lập. Nhãn là nhãn target cuối; không dùng nhãn của các flow lịch sử làm predictor.

Feature lưu một bản `float32` đã impute/encode nhưng **chưa scale** trong các `.npy` shard. Loader dựng history theo manifest. Khi scale chuỗi, chỉ scale token thật, sau đó left-pad bằng zero trong không gian model; mask boolean phân biệt padding với flow có giá trị zero. Giữ cả target đầu block và history ngắn, không bỏ warm-up để thay đổi tập test.

| Biểu diễn do loader hỗ trợ | Input với F=16, L=16 |
| --- | --- |
| Flow-only | `[B,16]`, feature của target cuối |
| Sequence cho TCN | `[B,16,16]` = batch × feature × timestep, mask `[B,16]` |
| History thống kê | `[B,82]` = last + mean + std + min + max + span_seconds + valid_count |

History thống kê tính trên token thật của feature chưa scale, std có `ddof=0`; singleton có std=0, span=0, count=1. `history_schema.json` và loader có hỗ trợ representation này, không tự xác nhận RF-history/XGBoost-history đã được huấn luyện. DT/RF/XGBoost có thể dùng feature chưa scale; SVM/KNN và TCN cần scaler train-only. Pipeline đã lưu scaler trong `preprocessor.pkl`; notebook có thể fit/lưu scaler trong pipeline model trên cùng train flows duy nhất, không fit trên token lịch sử lặp hoặc padding.

Numeric allowlist: Flow Duration; Source Port; Destination Port; Total Fwd Packets; Total Backward Packets; Total Length of Fwd Packets; Total Length of Bwd Packets; Fwd Packet Length Mean; Bwd Packet Length Mean; Flow IAT Mean; Flow IAT Std; Flow Bytes/s; Flow Packets/s. Ba cột Protocol có thứ tự `Protocol_value:0`, `Protocol_value:17`, `Protocol_value:6`. IP, Flow ID, Timestamp, source/row IDs và Label không vào predictor. SYN Flag Count và ACK Flag Count đã bị loại khỏi contract; Protocol 0 được giữ theo schema thực tế, còn ngữ nghĩa với extractor cần kiểm chứng trước deploy.

## 5. Kết quả cleaning và thu gọn hiện tại

| Hạng mục | CICIDS2017 | CICDDoS2019 |
| --- | ---: | ---: |
| Record nguồn | 3.119.345 | 50.063.112 |
| Record rỗng bị bỏ | 288.602 | 0 |
| Ngoài phạm vi nhãn | 2.227 | 439 |
| Quarantine invalid_duration | 115 | 0 |
| Flow đủ điều kiện vào index | 2.828.401 | 50.062.673 |
| Host đích khác nhau trong index | 19.112 | 598 |
| Block trước sampling | 193.931 | 785.685 |
| Block được chọn | 6.123 | 6.130 |
| Component được chọn, đếm trực tiếp manifest | 5.911 | 5.989 |
| Flow được chọn / fingerprint thực tính | 200.061 | 200.047 |

Đối soát CICIDS2017: **288.602 + 2.227 + 115 + 2.828.401 = 3.119.345**. CICDDoS2019: **439 + 50.062.673 = 50.063.112**. 115 dòng duration không hợp lệ của CICIDS2017 thuộc BENIGN; EDA có 2.273.097 BENIGN, còn 2.272.982 sau cleaning. Các record rỗng không phải flow giao tiếp hợp lệ bị xóa. CICDDoS2019 không có dòng quarantine theo rule hiện hành, nhưng vẫn có ô numeric cần xử lý.

| Cell issue trước quarantine, sau lọc phạm vi | CICIDS2017 | CICDDoS2019 |
| --- | ---: | ---: |
| Flow Bytes/s: missing | 1.358 | 249.024 |
| Flow Bytes/s: Inf | 1.509 | 1.114.212 |
| Flow Packets/s: Inf | 2.867 | 1.363.236 |
| Flow Duration: zero | 2.867 | 1.363.236 |
| Flow Duration: metadata_invalid | 115 | 0 |

Các count trên tổng hợp từ `cleaning_summary.csv` trên nguồn trong phạm vi, không phải số ô được impute trong benchmark 200k. Theo policy, Inf/missing không mặc định khiến cả dòng bị loại.

### 5.1. Phân bố trước/sau thu gọn và quota

Các bảng lấy từ `reports/sampling_summary.csv`. Flow sau cleaning đã loại nhãn ngoài phạm vi và quarantine; count EDA của các nhãn bị loại được trình bày ở mục 3. Quota tổng bằng 200.000 nhưng thực chọn có thể lệch do bảo toàn block.

**CICIDS2017**

| Nhãn | Flow sau cleaning | Quota | Target thực chọn |
| --- | ---: | ---: | ---: |
| BENIGN | 2.272.982 | 50.000 | 49.901 |
| Bot | 1.966 | 1.966 | 1.966 |
| DDoS | 128.027 | 32.853 | 32.912 |
| DoS GoldenEye | 10.293 | 9.314 | 9.341 |
| DoS Hulk | 231.073 | 44.135 | 44.172 |
| DoS Slowhttptest | 5.499 | 5.499 | 5.499 |
| DoS slowloris | 5.796 | 5.796 | 5.796 |
| FTP-Patator | 7.938 | 7.938 | 7.938 |
| PortScan | 158.930 | 36.602 | 36.639 |
| SSH-Patator | 5.897 | 5.897 | 5.897 |

**CICDDoS2019**

| Nhãn | Flow sau cleaning | Quota | Target thực chọn |
| --- | ---: | ---: | ---: |
| BENIGN | 56.863 | 50.000 | 50.059 |
| DrDoS_DNS | 5.071.011 | 16.103 | 16.125 |
| DrDoS_LDAP | 2.179.930 | 10.558 | 10.558 |
| DrDoS_MSSQL | 4.522.492 | 15.207 | 15.231 |
| DrDoS_NetBIOS | 4.093.279 | 14.468 | 14.523 |
| DrDoS_NTP | 1.202.642 | 7.842 | 7.849 |
| DrDoS_SNMP | 5.159.870 | 16.243 | 16.256 |
| DrDoS_SSDP | 2.610.611 | 11.553 | 11.578 |
| DrDoS_UDP | 3.134.645 | 12.660 | 12.668 |
| Syn | 1.582.289 | 8.994 | 9.024 |
| TFTP | 20.082.580 | 32.044 | 31.824 |
| UDP-lag | 366.461 | 4.328 | 4.352 |

Ở CICIDS2017, các lớp Bot, DoS Slowhttptest, DoS slowloris, FTP-Patator và SSH-Patator được giữ toàn bộ flow sau cleaning trong run này. Không suy rộng thành quy tắc luôn giữ mọi lớp hiếm. BENIGN chiếm 24,94% benchmark CICIDS2017 và 25,02% benchmark CICDDoS2019; tỷ trọng BENIGN trong các record EDA tương ứng khoảng 72,87% và 0,1136%. Tỷ lệ EDA CICIDS2017 dùng mẫu số gồm record rỗng; tỷ lệ benchmark chỉ tính target hợp lệ.

### 5.2. Tổng và tỷ lệ split

| Dataset | Train | Validation | Test | Tổng | Dư so với mục tiêu |
| --- | ---: | ---: | ---: | ---: | ---: |
| CICIDS2017 | 140.152 | 30.022 | 29.887 | 200.061 | 61 (0,0305%) |
| CICDDoS2019 | 139.976 | 30.098 | 29.973 | 200.047 | 47 (0,0235%) |

Tỷ lệ thực train/validation/test là 70,05% / 15,01% / 14,94% ở CICIDS2017 và 69,97% / 15,05% / 14,98% ở CICDDoS2019. Gate tổng số target chấp nhận sai lệch ±2%; không có split rỗng và cả hai có `missing_class_support=[]`. Đủ coverage xác nhận lớp hiện diện, không chứng minh đánh giá ổn định qua nhiều sự kiện.

### 5.3. Support theo lớp và component ở từng split

Các bảng lấy từ `reports/split_support.csv`. Cột component là số component mang lớp ở train/validation/test. Một component có thể mang nhiều nhãn, nên không cộng count giữa các lớp để suy tổng component toàn benchmark.

**CICIDS2017 subset 10 lớp**

| Nhãn | Train | Validation | Test | Tổng | Component train / val / test |
| --- | ---: | ---: | ---: | ---: | --- |
| BENIGN | 34.931 | 7.485 | 7.485 | 49.901 | 1.743 / 1.139 / 1.141 |
| Bot | 1.374 | 300 | 292 | 1.966 | 72 / 7 / 8 |
| DDoS | 23.056 | 4.928 | 4.928 | 32.912 | 362 / 77 / 77 |
| DoS GoldenEye | 6.525 | 1.408 | 1.408 | 9.341 | 103 / 22 / 22 |
| DoS Hulk | 30.924 | 6.656 | 6.592 | 44.172 | 349 / 104 / 103 |
| DoS Slowhttptest | 3.850 | 820 | 829 | 5.499 | 64 / 13 / 13 |
| DoS slowloris | 4.021 | 891 | 884 | 5.796 | 51 / 14 / 14 |
| FTP-Patator | 5.617 | 1.163 | 1.158 | 7.938 | 96 / 19 / 19 |
| PortScan | 25.695 | 5.504 | 5.440 | 36.639 | 403 / 86 / 85 |
| SSH-Patator | 4.159 | 867 | 871 | 5.897 | 74 / 15 / 15 |

**CICDDoS2019 subset 12 lớp**

| Nhãn | Train | Validation | Test | Tổng | Component train / val / test |
| --- | ---: | ---: | ---: | ---: | --- |
| BENIGN | 35.041 | 7.509 | 7.509 | 50.059 | 1.541 / 1.096 / 1.094 |
| DrDoS_DNS | 11.261 | 2.432 | 2.432 | 16.125 | 168 / 38 / 38 |
| DrDoS_LDAP | 7.358 | 1.600 | 1.600 | 10.558 | 110 / 25 / 25 |
| DrDoS_MSSQL | 10.623 | 2.304 | 2.304 | 15.231 | 166 / 36 / 36 |
| DrDoS_NetBIOS | 10.171 | 2.176 | 2.176 | 14.523 | 156 / 34 / 34 |
| DrDoS_NTP | 5.484 | 1.213 | 1.152 | 7.849 | 86 / 19 / 18 |
| DrDoS_SNMP | 11.392 | 2.432 | 2.432 | 16.256 | 165 / 38 / 38 |
| DrDoS_SSDP | 8.122 | 1.728 | 1.728 | 11.578 | 126 / 27 / 27 |
| DrDoS_UDP | 8.828 | 1.920 | 1.920 | 12.668 | 138 / 30 / 30 |
| Syn | 6.336 | 1.344 | 1.344 | 9.024 | 99 / 21 / 21 |
| TFTP | 22.288 | 4.800 | 4.736 | 31.824 | 342 / 75 / 74 |
| UDP-lag | 3.072 | 640 | 640 | 4.352 | 48 / 10 / 10 |

Bot vẫn là lớp ít nhóm đánh giá nhất ở CICIDS2017: validation/test chỉ có 7/8 component với 300/292 target. UDP-lag có 10/10 component và 640/640 target validation/test ở CICDDoS2019. Các giới hạn support này cần được giữ khi diễn giải metric từng lớp của thực nghiệm mới.

### 5.4. Coverage history thực tế

| Dataset | Split | Target có đủ 16 flow | Tỷ lệ | Target chỉ có 1 flow |
| --- | --- | ---: | ---: | ---: |
| CICIDS2017 | train | 104.262 | 74,39% | 3.202 |
| CICIDS2017 | validation | 20.094 | 66,93% | 1.460 |
| CICIDS2017 | test | 19.987 | 66,88% | 1.461 |
| CICDDoS2019 | train | 103.041 | 73,61% | 3.202 |
| CICDDoS2019 | validation | 19.165 | 63,68% | 1.457 |
| CICDDoS2019 | test | 19.047 | 63,55% | 1.471 |

Nguồn: `reports/history_coverage.csv` mỗi run. Các target còn lại có 2–15 flow thật và padding. Tensor đủ 16 timestep không có nghĩa mọi target có 16 flow thật. Không bỏ target thiếu history để làm thay đổi tập test so với baseline; khi đánh giá TCN cần báo thêm metric theo valid length.

### 5.5. Lưu trữ và tài nguyên đã quan sát

| Artifact / mốc | CICIDS2017 | CICDDoS2019 |
| --- | ---: | ---: |
| Scratch index sau copy selected metadata (byte) | 202.612.736 | 3.227.996.160 |
| Manifest cuối (byte) | 70.156.288 | 69.398.528 |
| Feature shards | 10 | 10 |
| Scratch tự dọn sau thành công | Có | Có |

Kích thước trên là snapshot trong `reports/storage_report.json`, không phải peak disk/RAM đo liên tục và không bao gồm toàn bộ shard, metadata CSV hoặc journal/temp đồng thời. Chỉ tính fingerprint cho 200.061/200.047 flow đã chọn giúp giảm index; pipeline vẫn đọc/hash raw và sort metadata toàn nguồn. Không suy thời gian chạy/RSS chính xác từ tên run hoặc các snapshot dung lượng.

## 6. Kiểm tra hoàn tất và chống leakage

Hai run có `OFFLINE_COMPLETED`, `offline_training_ready=true`, `deployment_ready=false`. Các check sau đều `true` trong `reports/leakage_checks.json`:

| Check | Ý nghĩa trong phạm vi pipeline |
| --- | --- |
| one_target_per_stored_flow | Mỗi flow lưu có đúng một target |
| no_predictor_cross_split | Fingerprint predictor không xuất hiện ở nhiều split |
| no_component_cross_split | Component không bị chia qua các split |
| train_fit_count | Số dòng fit transformer khớp số target train |
| all_exported | Mọi flow đã chọn có vị trí shard xuất |
| history_block_split_order_gap_span | History cùng block/split, đúng thứ tự, gap và span |

Transformer fit trên **140.152** dòng CICIDS2017 và **139.976** dòng CICDDoS2019, khớp `feature_schema.fit_rows`. Checks không chứng minh không còn mọi dạng tương quan host/capture hoặc leakage; không có holdout host/ngày/sự kiện riêng.

Common targets hiện tại được khóa bằng SHA-256:

| Dataset | common_targets.csv SHA-256 |
| --- | --- |
| CICIDS2017 | `30e3943f1498c31693b744e1c483503d3af6a90a107ce30718d19aaf150596eb` |
| CICDDoS2019 | `576075b135b34766f05d52498e9b020c1f31511c44dc755751ee83a049c86b66` |

Trong lần cập nhật báo cáo ngày 19/11/2026, đã tính lại checksum của **45 file/dataset** được liệt kê trong `CURRENT_SOURCE.json`, tất cả khớp. Đã mở manifest ở chế độ chỉ đọc để đối chiếu số flow/target và split: đúng 200.061/200.047 target duy nhất, mỗi stored flow là một target; số fingerprint và component giao split đều bằng 0. Đây là kiểm tra artifact hiện có, không phải chạy lại preprocess trên toàn raw hoặc kiểm định lại mọi invariant của pipeline.

Hash schema/source manifest/window contract/config có trong `leakage_checks.json`; checksum file và source run gốc có trong `CURRENT_SOURCE.json`. Đổi feature, scope, cleaning hoặc split phải tạo run mới và huấn luyện/đánh giá lại các model cần so sánh; không sửa marker/hash run cũ để hợp thức hóa kết quả.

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

`current/` là bản benchmark được chọn cho notebook, có thêm `CURRENT_SOURCE.json` để ghi source run ID và checksum lúc đưa dữ liệu vào sử dụng. Ngày sao chép theo giờ Asia/Saigon là 18/11/2026, lúc 17:26 với CICIDS2017 và 14:51 với CICDDoS2019. Không dùng tên thư mục `current/` làm định danh thay cho run/hash.

`.npy` chứa feature flow; metadata CSV chứa nhãn và khóa truy vết; SQLite giữ membership/history, nhãn và split; `shards.csv` ánh xạ vị trí và checksum. Không lưu thêm tensor history chồng lấn `[N,F,L]`; loader dựng cửa sổ theo batch từ cùng feature nguồn. [benchmark_data.py](../src/baseline/benchmark_data.py) đọc flow-only; `iter_benchmark_batches` trong `benchmark_200k.py` hỗ trợ flow/history/sequence. Chỉ shuffle train targets, giữ nguyên timestep và tập validation/test.

`data_reference.json` của 10 baseline FINAL và hai run TCN tổng hợp hiện tại đều tham chiếu đúng source run và common-target hash mới của dataset tương ứng. Liên kết provenance này không thay bước đối soát dự đoán/metrics khi cập nhật kết quả huấn luyện. **Mục 8–14 dưới đây còn giữ nội dung tổng hợp ngày 13/11/2026 trên benchmark 12/13 lớp cũ; không dùng những số liệu đó làm kết quả của preprocess 10/12 lớp hiện tại.**

## 8. Phạm vi và nguồn kết quả FINAL — bản tổng hợp 13/11/2026

> Mục 8–14 giữ nội dung của benchmark cũ: CICIDS2017 12 lớp và CICDDoS2019 13 lớp. Các đường dẫn `FINAL` hiện đã tham chiếu benchmark mới 10/12 lớp; số liệu và các xác nhận đối soát trong phần cũ này chưa được cập nhật lại từ những artifact đó. Không dùng chúng để kết luận chất lượng mô hình trên `current/` hiện tại.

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

## 11. Metric và kết quả tổng hợp — benchmark cũ 12/13 lớp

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

## 14. Kết luận thực nghiệm và phạm vi triển khai — benchmark cũ

Các kết luận về điểm model dưới đây thuộc bản tổng hợp 13/11/2026, chưa áp dụng cho benchmark 10/12 lớp hiện hành.

1. Hai benchmark thu gọn dùng chung targets/splits/feature schema cho baseline và TCN; kết quả FINAL có thể đối chiếu ở mức cùng bài toán và tập đánh giá.
2. CICIDS2017 subset 12 lớp: RF dẫn đầu về test Macro-F1; A2 chưa vượt RF, dù cải thiện so với A0/A1 và các baseline còn lại. Không kết luận đề tài đã đạt mục tiêu vượt toàn bộ baseline trên cả hai dataset.
3. CICDDoS2019 13 lớp: A2 vượt cả 5 baseline về test Macro-F1; A1 có test Macro-F1 cao hơn A2. Attention chưa cho cải thiện nhất quán, trong khi weighting có lợi ở cả hai run.
4. Tất cả là kết quả một seed (42), một split benchmark và không gian cấu hình nhỏ; chưa có trung bình/độ lệch chuẩn nhiều seed hoặc kiểm định ý nghĩa thống kê. Chênh lệch nhỏ không đủ để khẳng định ưu thế ổn định.
5. Quota thay đổi phân bố so với raw; split component trong capture chưa chứng minh tổng quát sang ngày/host/sự kiện chưa thấy. History có thời gian xấp xỉ, không phải chronology packet chính xác.
6. TCN hiện phân loại sau khi flow hoàn tất; chưa có bằng chứng phát hiện sớm khi flow đang diễn ra hoặc kết quả replay/live Linux.

Cả hai dataset vẫn `feature_validation=provisional`, thời gian `accepted_approximate`, `deployment_ready=false`. CICIDS2017 còn sai khác byte/length giữa CSV nguồn và extractor Linux; CICDDoS2019 chưa hoàn tất parity extractor trên PCAP. Xem [ghi chú extractor](../private/note/deferred-extractor-parity-before-linux-20261112.md). Kết quả offline không chứng nhận tương thích feature khi deploy.

Bước triển khai tiếp theo là kiểm chứng extractor/feature contract, khóa phiên bản và timeout, rồi đóng gói model + scaler + schema + label mapping + window rules để replay Linux. Nếu feature semantics/allowlist hoặc targets thay đổi thì cần dữ liệu và thực nghiệm mới tương ứng; không thay feature chưa tái lập được bằng zero để dùng checkpoint cũ.

## 15. Bằng chứng và cách truy vết

### 15.1. Notebook và artifact FINAL hiện tại

Các liên kết dưới trỏ đến notebook và artifact hiện tại. `data_reference.json` của chúng đã ghi benchmark mới ở mục 1; vì vậy chúng không còn là nguồn để kiểm chứng nguyên trạng các bảng 12/13 lớp lưu từ ngày 13/11 ở mục 8–14. Khi cập nhật phần huấn luyện, cần tổng hợp lại metrics/predictions và nội dung đối soát từ đúng artifact, không chỉ thay run ID hoặc số lớp trong tiêu đề.

| Mô hình | Notebook CICIDS2017 | Notebook CICDDoS2019 | Artifact FINAL |
| --- | --- | --- | --- |
| Decision Tree | [notebook](../notebooks/baseline/01_decision_tree_cicids2017.ipynb) | [notebook](../notebooks/baseline/01_decision_tree_cicddos2019.ipynb) | [2017](../artifacts/baseline/cicids2017/decision_tree/FINAL/) / [2019](../artifacts/baseline/cicddos2019/decision_tree/FINAL/) |
| Random Forest | [notebook](../notebooks/baseline/02_random_forest_cicids2017.ipynb) | [notebook](../notebooks/baseline/02_random_forest_cicddos2019.ipynb) | [2017](../artifacts/baseline/cicids2017/random_forest/FINAL/) / [2019](../artifacts/baseline/cicddos2019/random_forest/FINAL/) |
| XGBoost | [notebook](../notebooks/baseline/03_xgboost_cicids2017.ipynb) | [notebook](../notebooks/baseline/03_xgboost_cicddos2019.ipynb) | [2017](../artifacts/baseline/cicids2017/xgboost/FINAL/) / [2019](../artifacts/baseline/cicddos2019/xgboost/FINAL/) |
| Linear SVM | [notebook](../notebooks/baseline/04_svm_cicids2017.ipynb) | [notebook](../notebooks/baseline/04_svm_cicddos2019.ipynb) | [2017](../artifacts/baseline/cicids2017/svm/FINAL/) / [2019](../artifacts/baseline/cicddos2019/svm/FINAL/) |
| KNN | [notebook](../notebooks/baseline/05_knn_cicids2017.ipynb) | [notebook](../notebooks/baseline/05_knn_cicddos2019.ipynb) | [2017](../artifacts/baseline/cicids2017/knn/FINAL/) / [2019](../artifacts/baseline/cicddos2019/knn/FINAL/) |
| TCN A0/A1/A2 | [notebook](../notebooks/TCN/TCN-cicids2017.ipynb) | [notebook](../notebooks/TCN/TCN-cicddos2019.ipynb) | [2017](../artifacts/tcn/cicids2017/tcn_comparison/FINAL/) / [2019](../artifacts/tcn/cicddos2019/tcn_comparison/FINAL/) |

Baseline: `config.json`, `trials.csv`, `best_metadata.json`, `data_reference.json`, `environment.json`, `run_status.json` ghi cấu hình, lựa chọn và trạng thái. TCN: thêm `comparison.csv`, `validation_comparison.csv`, `class_weights.csv`, `window_config.json`, `ablation_deltas.json`; mỗi variant có `epochs.csv`, `resources.json`, `best_metadata.json` và `best_model.pt`.

Metrics được lấy từ `validation_metrics.json` / `test_metrics.json`; từng lớp từ `*_per_class.csv`; đối chiếu target từ `*_predictions.csv`; confusion matrix từ `*_confusion_counts.csv` và `*_confusion_normalized.csv`. TCN còn có `*_by_valid_length.csv` và hình learning curve/confusion matrix. Các file này là nguồn để cập nhật và đối soát phần kết quả trên benchmark mới mà không cần train lại chỉ để viết báo cáo.

### 15.2. Bằng chứng preprocess đang sử dụng

| Nội dung | CICIDS2017 current | CICDDoS2019 current |
| --- | --- | --- |
| CURRENT_SOURCE.json | [CURRENT_SOURCE.json](../data/processed/cicids2017/current/CURRENT_SOURCE.json) | [CURRENT_SOURCE.json](../data/processed/cicddos2019/current/CURRENT_SOURCE.json) |
| run_config.json | [run_config.json](../data/processed/cicids2017/current/run_config.json) | [run_config.json](../data/processed/cicddos2019/current/run_config.json) |
| label_scope.json | [label_scope.json](../data/processed/cicids2017/current/label_scope.json) | [label_scope.json](../data/processed/cicddos2019/current/label_scope.json) |
| label_mapping.json | [label_mapping.json](../data/processed/cicids2017/current/label_mapping.json) | [label_mapping.json](../data/processed/cicddos2019/current/label_mapping.json) |
| feature_schema.json | [feature_schema.json](../data/processed/cicids2017/current/feature_schema.json) | [feature_schema.json](../data/processed/cicddos2019/current/feature_schema.json) |
| window_config.json | [window_config.json](../data/processed/cicids2017/current/window_config.json) | [window_config.json](../data/processed/cicddos2019/current/window_config.json) |
| common_targets.csv | [common_targets.csv](../data/processed/cicids2017/current/common_targets.csv) | [common_targets.csv](../data/processed/cicddos2019/current/common_targets.csv) |
| data_gate.json | [data_gate.json](../data/processed/cicids2017/current/reports/data_gate.json) | [data_gate.json](../data/processed/cicddos2019/current/reports/data_gate.json) |
| row_cleaning.json | [row_cleaning.json](../data/processed/cicids2017/current/reports/row_cleaning.json) | [row_cleaning.json](../data/processed/cicddos2019/current/reports/row_cleaning.json) |
| excluded_labels.csv | [excluded_labels.csv](../data/processed/cicids2017/current/reports/excluded_labels.csv) | [excluded_labels.csv](../data/processed/cicddos2019/current/reports/excluded_labels.csv) |
| split_support.csv | [split_support.csv](../data/processed/cicids2017/current/reports/split_support.csv) | [split_support.csv](../data/processed/cicddos2019/current/reports/split_support.csv) |
| sampling_summary.csv | [sampling_summary.csv](../data/processed/cicids2017/current/reports/sampling_summary.csv) | [sampling_summary.csv](../data/processed/cicddos2019/current/reports/sampling_summary.csv) |
| history_coverage.csv | [history_coverage.csv](../data/processed/cicids2017/current/reports/history_coverage.csv) | [history_coverage.csv](../data/processed/cicddos2019/current/reports/history_coverage.csv) |
| leakage_checks.json | [leakage_checks.json](../data/processed/cicids2017/current/reports/leakage_checks.json) | [leakage_checks.json](../data/processed/cicddos2019/current/reports/leakage_checks.json) |
| readiness.json | [readiness.json](../data/processed/cicids2017/current/reports/readiness.json) | [readiness.json](../data/processed/cicddos2019/current/reports/readiness.json) |

Source run IDs và hash common targets ở mục 1/6 là định danh benchmark hiện hành; thư mục `current/` giúp đường dẫn notebook ổn định. Các báo cáo bổ sung gồm `row_quality_by_label.csv`, `cleaning_summary.csv` và `storage_report.json`. Muốn tái lập cần giữ raw/source hashes, cấu hình chụp trong run, toàn bộ benchmark và artifact model tương ứng. Tên `FINAL` là nhãn thư mục kết quả, không thay cho checksum hoặc bằng chứng nhiều lần chạy độc lập.

Căn cứ phương pháp: [thiết kế preprocess/chia tập](03_tien_xu_ly_va_chia_tap.md), [baseline và history](04_mo_hinh_baseline.md), [TCN/mask](05_tcn_mo_rong.md), [đánh giá và giới hạn benchmark](06_danh_gia_va_bao_cao.md), [feature contract PCAP](07_pcap_va_trich_xuat_dac_trung.md) và [triển khai Linux](10_trien_khai_realtime_linux.md). Các tài liệu thiết kế có nội dung từ ngày 12/11; khi mô tả số lớp, seed và dữ liệu thực chạy, báo cáo này dùng quyết định nhãn ngày 17/11 cùng code và snapshot của hai run hiện hành.
