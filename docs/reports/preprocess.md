# Báo cáo tiền xử lý dữ liệu CICIDS2017 và CICDDoS2019

**Ngày cập nhật:** 19/11/2026 (Asia/Saigon).  
**Phạm vi:** thiết kế quy trình, quá trình thực hiện và kết quả preprocess trên CSV flow cục bộ; CICIDS2017 subset 10 lớp và CICDDoS2019 subset 12 lớp, đều có BENIGN.  
**Nguồn số liệu:** code trong `src/preprocessing/`, cấu hình và artifact của hai benchmark `current/`. Đây là báo cáo về các run đã lưu; không thực hiện lại preprocess trên raw trong lần viết tài liệu này.

| Dataset | Source run của current | Số lớp | Target sau preprocess | Trạng thái |
| --- | --- | ---: | ---: | --- |
| CICIDS2017 | `20261118T171644-28c13510` | 10 | 200.061 | OFFLINE_COMPLETED |
| CICDDoS2019 | `20261117T200149-24f34b6d` | 12 | 200.047 | OFFLINE_COMPLETED |

## 1. Thiết kế quy trình preprocess

### 1.1. Mục tiêu và hợp đồng dữ liệu

Tiền xử lý chuyển CSV nguồn có nhãn thành hai benchmark độc lập, mỗi benchmark khoảng 200.000 flow duy nhất tính trên tổng train, validation và test. Mỗi flow được chọn vừa được lưu một lần, vừa là một target dự đoán. Baseline lấy feature của target; TCN lấy cửa sổ kết thúc tại cùng target đó. Các mô hình dùng chung target IDs, nhãn, mapping và split để kết quả có thể đối chiếu trên cùng mẫu.

Tỷ lệ chia mục tiêu là 70% train, 15% validation và 15% test. Tổng số target được phép lệch ±2% so với 200.000 nhằm bảo toàn nhóm. History chỉ lấy từ những flow đã chọn trong benchmark; target chưa đủ lịch sử vẫn được giữ. Hai dataset không được trộn thành một tập để chia ngẫu nhiên.

Thiết kế chọn **group split trong phạm vi capture**. Mục tiêu là cách ly block và những flow có predictor fingerprint giống nhau giữa các split, đồng thời giảm dữ liệu để huấn luyện trên tài nguyên hiện có. Thiết kế này không tạo test riêng cho ngày mới, host mới hoặc sự kiện chưa thấy; các giới hạn đó được giữ khi diễn giải kết quả.

### 1.2. Phạm vi nhãn và căn cứ lựa chọn

Theo [quyết định ngày 17/11/2026](../../private/plan/decision/20261117-label-scope-cicids2017-10-cicddos2019-12.md), benchmark chính giữ 10 lớp CICIDS2017 và 12 lớp CICDDoS2019. Bộ lọc nhãn đặt sau chuẩn hóa alias, trước cleaning feature, dựng block, sampling và split. Nhãn loại được đếm riêng, không đổi thành BENIGN hoặc OTHER; raw được giữ nguyên.

| Dataset | Nhãn canonical bị loại | Dòng EDA | Căn cứ lựa chọn |
| --- | --- | ---: | --- |
| CICIDS2017 | Heartbleed | 11 | Quá ít mẫu để đánh giá từng lớp trên ba split |
| CICIDS2017 | Web Attack - Sql Injection | 21 | Run cũ chỉ có hai component mang lớp, không phủ được ba split khi giữ nguyên nhóm |
| CICIDS2017 | Infiltration | 36 | Support validation/test của run cũ chỉ 6/5 |
| CICIDS2017 | Web Attack - XSS | 652 | Benchmark 12 lớp trước đó có 115/68 target validation/test, chỉ 2/2 component |
| CICIDS2017 | Web Attack - Brute Force | 1.507 | Benchmark 12 lớp trước đó có 210/213 target validation/test, chỉ 4/4 component |
| CICDDoS2019 | WebDDoS | 439 | Benchmark 13 lớp trước đó có 16/30 target validation/test, chỉ 1/2 component |

Ba nhãn đầu CICIDS2017 đã được loại theo quyết định ngày 12/11; hai nhãn Web Attack còn lại được loại bổ sung ngày 17/11. Tổng ngoài phạm vi là 2.227 dòng CICIDS2017 và 439 dòng CICDDoS2019. Đây là count nguồn, không phải số target trừ trực tiếp khỏi benchmark cũ. DrDoS_NTP và UDP-lag tiếp tục được giữ. Danh sách đầy đủ các nhãn được giữ cùng support của từng split nằm ở mục 3.4.

Quyết định thu hẹp phạm vi phục vụ yêu cầu khoảng 10 nhãn và khả năng đánh giá theo số mẫu/nhóm, không kết luận các nhãn bị loại là sai hoặc không thể học. Quyết định được đưa ra sau khi đã xem các kết quả thí nghiệm cũ; vì vậy không dùng chênh lệch Macro-F1 giữa hai phạm vi để kết luận mô hình tiến bộ. Mọi so sánh mô hình trên phạm vi mới phải dùng chung benchmark mới và được huấn luyện, đánh giá lại.

### 1.3. Dữ liệu đầu vào và vai trò các trường

CICIDS2017 sử dụng 8 CSV có Flow ID, IP, Timestamp và Flow Duration; CICDDoS2019 sử dụng 11 CSV cục bộ. Số record nguồn lần lượt là 3.119.345 và 50.063.112. Schema hợp nhất gồm 85 và 88 cột, có cả metadata và nhãn; đây không phải số predictor đưa vào mô hình. Thống kê nguồn được đối chiếu với [EDA CICIDS2017](../../reports/cicids2017/eda/all/eda_report.md) và [EDA CICDDoS2019](../../reports/cicddos2019/eda/all/eda_report.md).

| Nhóm trường | Ví dụ | Vai trò |
| --- | --- | --- |
| Định danh nguồn | Source SHA-256, raw record index, row ID | Truy vết flow về bản ghi CSV ban đầu |
| Metadata mạng/thời gian | Source IP, Destination IP, Timestamp, capture ID | Kiểm tra tính hợp lệ, nhóm và sắp thứ tự |
| Metadata benchmark | Block, component, split, shard và offset | Chọn mẫu, cách ly nhóm, dựng history và đọc dữ liệu |
| Predictor | 13 feature số và Protocol | Đầu vào sau biến đổi học trên train |
| Nhãn | Label raw, canonical và multiclass ID | Đầu ra cần dự đoán; không tham gia vector predictor |

Mỗi dòng có định danh `row_id = source_sha256:raw_record_index`, với index từ 0 theo thứ tự record do CSV reader đọc trước mọi lọc/sort. IP, timestamp, Flow ID, tên file và chỉ số dòng không được đưa trực tiếp vào predictor.

Allowlist gồm 13 feature số:

| Nhóm | Feature |
| --- | --- |
| Thời gian flow | Flow Duration |
| Cổng | Source Port; Destination Port |
| Số packet | Total Fwd Packets; Total Backward Packets |
| Tổng byte theo ngữ nghĩa CSV | Total Length of Fwd Packets; Total Length of Bwd Packets |
| Độ dài packet trung bình | Fwd Packet Length Mean; Bwd Packet Length Mean |
| Khoảng cách giữa packet | Flow IAT Mean; Flow IAT Std |
| Tốc độ | Flow Bytes/s; Flow Packets/s |

Protocol được xử lý như biến phân loại. Hai run thực tế giữ ba chiều one-hot theo thứ tự `Protocol_value:0`, `Protocol_value:17`, `Protocol_value:6`, tạo tổng 16 predictor. SYN Flag Count, ACK Flag Count và các feature sentinel/header chưa rõ ngữ nghĩa nằm ngoài contract. Protocol 0 được giữ theo dữ liệu train; ngữ nghĩa và tính tương thích với extractor Linux còn cần kiểm chứng.

### 1.4. Luồng xử lý tổng thể

```text
CSV nguồn + cấu hình phạm vi/feature/thời gian
  -> kiểm tra dung lượng, hash nguồn và gán record index
  -> bỏ record rỗng, chuẩn hóa/lọc nhãn, cleaning cố định
  -> index metadata gọn trên đĩa
  -> sort và dựng block liên tục cùng capture/host đích
  -> chọn nguyên block theo quota lớp
  -> đọc lại feature của flow đã chọn, tính fingerprint
  -> nối block thành component và chia train/validation/test
  -> dựng một window/target cho mỗi flow, kiểm tra coverage
  -> fit imputer/encoder/bộ lọc feature/scaler chỉ trên train
  -> xuất shard, manifest, schema, common targets và reports
  -> kiểm tra invariant và ghi marker hoàn tất ngoại tuyến
```

Index toàn nguồn chỉ lưu metadata gọn với ID số cho capture và host, không lưu vector feature/fingerprint của toàn bộ 50 triệu dòng. Feature và fingerprint chỉ được lưu/tính cho tập đã chọn trong lượt đọc sau. Cách tổ chức này giảm dung lượng trung gian; pipeline vẫn phải quét/hash raw và sort metadata toàn nguồn.

### 1.5. Chính sách làm sạch

Thiết kế phân biệt lỗi làm mất khả năng xác định flow với lỗi ở một ô numeric còn có thể điền thiếu.

| Tình huống | Cách xử lý |
| --- | --- |
| Record toàn rỗng | Bỏ và đếm riêng |
| Nhãn thuộc danh sách loại | Ghi `excluded_by_scope`, không coi là quarantine |
| Nhãn thiếu/lạ, IP sai hoặc timestamp không hợp lệ | Cách ly dòng theo reason |
| Protocol không nguyên hoặc ngoài 0–255 | Cách ly dòng |
| Duration thiếu, âm, không hữu hạn, không nguyên hoặc > `10^15` microsecond | Cách ly dòng |
| Duration bằng 0 | Giữ flow, ghi count |
| Numeric missing, lỗi parse, Inf hoặc overflow float32 | Chuyển thành missing, điền bằng phép biến đổi fit trên train |
| Cổng không nguyên hoặc ngoài 0–65.535 | Chuyển ô cổng thành missing |
| Giá trị âm hữu hạn ở feature khác | Ghi thống kê; không tự abs hoặc xóa hàng loạt khi chưa rõ ngữ nghĩa |

Alias nhãn Web Attack có dấu en dash được ánh xạ về tên canonical dùng dấu `-`. Nhãn thiếu không được mặc định đổi thành ATTACK. Thống kê lỗi ô áp dụng sau lọc phạm vi và trước row quarantine; nhiều lỗi ô có thể thuộc cùng một dòng, nên không cộng cell counts để suy số dòng bị loại.

### 1.6. Chuẩn hóa thời gian và dựng block

CICIDS2017 dùng rule `cicids-daytime-v1`: parse ngày/tháng/năm trong khoảng 03–07/07/2017, hỗ trợ timestamp có hoặc không có giây; giờ 1–5 được giả định chuyển thành 13–17, giờ 8–12 giữ nguyên, giờ 6–7 và các giờ ngoài rule bị loại. CICDDoS2019 dùng `cicddos-local-20181201-v1`: giữ ngày ISO 2018-12-01 ghi trong CSV, không suy ngày từ tên archive.

Capture ID lấy từ ngày timestamp đã parse, không mặc định một file là một capture. Trong cùng capture và host đích, flow được sắp theo thời điểm kết thúc ước tính `Timestamp + Flow Duration`, tie-break bằng source hash và record index. Timezone là `capture-local-naive`, chất lượng thứ tự `accepted_approximate`, không phải thứ tự packet chính xác hoặc UTC đã kiểm chứng.

Block mới bắt đầu khi đổi capture/host đích, gap giữa hai flow liên tiếp vượt G=120 giây, span từ flow đầu vượt H=600 giây hoặc block đã có đủ 64 flow. Nhãn không dùng để cắt block. Một block có thể gồm nhiều kết nối đến cùng host; dữ liệu chuỗi ở đây là chuỗi flow, không phải packet.

### 1.7. Chọn mẫu và chia tập theo component

Quota BENIGN khởi đầu tối đa một phần tư mục tiêu, tức 50.000 target. Phần ngân sách còn lại phân bổ theo căn bậc hai tần suất lớp, giới hạn bởi số flow sẵn có. Pipeline ưu tiên lớp ít flow, chọn nguyên block theo thứ tự có seed, rồi bổ sung block nếu chưa đủ tổng ngân sách. Quota mềm cho phép số thực chọn lệch từng lớp; không cắt các dòng cuối block để ép đúng 200.000.

Sau sampling, numeric predictor được chuẩn hóa missing, float32 và signed zero rồi kết hợp Protocol để tạo fingerprint trước imputation/scaling. Các block chứa cùng fingerprint được nối bắc cầu thành component, kể cả khi nhãn khác nhau. Flow có predictor giống nhau vẫn được giữ; grouping phục vụ cách ly split, không thay cho kết luận duplicate thu thập hoặc nhãn sai.

Thuật toán greedy chia nguyên component theo histogram nhãn để tiến gần 70/15/15 và duy trì coverage. Không chia ngẫu nhiên từng window chồng lấn. Sampling/split có dùng nhãn để thiết kế benchmark nhưng không dùng điểm dự đoán model. Phân bố benchmark do đó khác phân bố raw và traffic tự nhiên.

### 1.8. Biến đổi train-only và cửa sổ lịch sử

Sau khi khóa split, bộ xử lý loại cột số toàn missing trên train, fit median imputer, fit Protocol one-hot với `handle_unknown='ignore'`, loại feature hằng theo train và fit StandardScaler trên biểu diễn train đã impute/encode. Mỗi flow train đóng góp một lần; không fit scaler bằng token history lặp hoặc padding. Validation và test chỉ được transform.

Feature xuất ra là `float32` đã impute/encode nhưng chưa scale, giúp các mô hình đọc cùng một nguồn. Mỗi target có một cửa sổ gồm tối đa 15 flow trước và chính target, cùng block/split và đáp ứng G/H; nhãn là nhãn flow cuối. Không thêm raw history ngoài benchmark hay nối các block độc lập.

Với m flow thật, cửa sổ được left-pad L−m vị trí với L=16; token thật được scale trước khi pad zero. Mask boolean xác định vị trí hợp lệ, không suy mask từ việc feature bằng zero. Singleton vẫn là target hợp lệ, không bỏ warm-up để thay tập đánh giá.

| Biểu diễn | Kích thước và cách tính |
| --- | --- |
| Flow-only | `[B,16]`, lấy feature của target cuối |
| Sequence cho TCN | `[B,16,16]` theo batch × feature × timestep; mask `[B,16]` |
| History thống kê | `[B,82]`, gồm last + mean + std + min + max + span_seconds + valid_count |

History thống kê chỉ dùng token thật của feature chưa scale, std `ddof=0`; singleton có std=0, span=0 và count=1. Hỗ trợ representation trong schema/loader không đồng nghĩa đã có kết quả huấn luyện RF-history hoặc XGBoost-history.

## 2. Quá trình thực hiện

### 2.1. Hiện thực trong mã nguồn

Pipeline sử dụng method `within-capture-block-component-200k-v2`. Các thành phần được dùng trong quá trình tạo dữ liệu gồm:

| Thành phần | Công việc thực hiện |
| --- | --- |
| [src/preprocess.py](../../src/preprocess.py) | Parse CLI, kiểm tra tham số, chuyển đến mode benchmark-200k |
| [benchmark_200k.py](../../src/preprocessing/benchmark_200k.py) | Kiểm tra contract, cleaning/time rules, sampling, component split, windows, xuất dữ liệu và gate |
| [compact_index.py](../../src/preprocessing/compact_index.py) | Scratch SQLite gọn, dựng block, copy metadata đã chọn, ước tính dung lượng và dọn scratch |
| [flow_sequence.py](../../src/preprocessing/flow_sequence.py) | Tái dùng `frames` để đọc chunk/giữ record index và `fit_processor` để fit transformer |
| [pipeline.py](../../src/preprocessing/pipeline.py) | Tái dùng Preprocessor, biểu diễn fingerprint và kiểm tra dung lượng |
| [cicids2017.py](../../src/preprocessing/cicids2017.py), [cicddos2019.py](../../src/preprocessing/cicddos2019.py) | Tập nhãn canonical, alias và đặc tả dataset |

Mode tabular và flow-sequence được giữ cho các track khác. Việc tái dùng helper từ các module này không làm benchmark hiện tại trở thành kết quả của mode cũ.

### 2.2. Cấu hình của hai run thực tế

Cấu hình thực dùng được lấy từ `run_config.json` trong mỗi run. Các file config hiện hành là [cicids2017-200k.json](../../configs/preprocessing/cicids2017-200k.json) và [cicddos2019-200k.json](../../configs/preprocessing/cicddos2019-200k.json); khi tái lập cần đối chiếu snapshot cùng source hashes, không chỉ dùng config đang có sau các lần chỉnh sửa.

| Tham số | CICIDS2017 | CICDDoS2019 |
| --- | --- | --- |
| Source run | `20261118T171644-28c13510` | `20261117T200149-24f34b6d` |
| Nguồn đọc | 8 CSV, toàn bộ record | 11 CSV, toàn bộ record |
| Encoding | cp1252 | utf-8-sig |
| Chunk | 25.000 record | 25.000 record |
| Mục tiêu tổng target | 200.000 | 200.000 |
| Seed sampling/split | **30** | **42** |
| Tỷ lệ train/validation/test | 70% / 15% / 15% | 70% / 15% / 15% |
| Block tối đa / độ dài L | 64 / 16 flow | 64 / 16 flow |
| Gap G / horizon H | 120 / 600 giây | 120 / 600 giây |
| Shard tối đa | 25.000 dòng | 25.000 dòng |
| `max_fit_gib` / `min_free_gib` | 4 / 1 GiB | 4 / 1 GiB |
| Chế độ | `all_rows=true`, `pilot=false` | `all_rows=true`, `pilot=false` |

`nrows=100000` trong snapshot bị bỏ qua khi `all_rows=true`. `max_fit_gib` giới hạn ước tính cấp phát khi fit, không phải mức RSS cứng. Trường `train_budget=50000` là tham số CLI dùng cho track khác; code benchmark-200k fit toàn bộ train targets, không lấy train subset 50.000 dòng lần hai. Seed sampling/split cần phân biệt với seed huấn luyện mô hình; snapshot xác định seed thực dùng, không tự ghi lại căn cứ chọn seed.

Các lệnh dưới là lệnh tương đương những tham số chính trong snapshot, chạy từ thư mục gốc với môi trường Python đã cài dependencies. Chúng minh họa cách tái lập cấu hình; không phải bản ghi nguyên văn lệnh lịch sử và không được chạy lại trong lần viết báo cáo này.

```powershell
python src/preprocess.py --mode benchmark-200k --dataset cicids2017 --config configs/preprocessing/cicids2017-200k.json --all-rows --total-samples 200000 --chunk 25000 --seed 30 --max-fit-gib 4

python src/preprocess.py --mode benchmark-200k --dataset cicddos2019 --config configs/preprocessing/cicddos2019-200k.json --all-rows --total-samples 200000 --chunk 25000 --seed 42 --max-fit-gib 4
```

### 2.3. Các bước đã thực hiện trong mỗi run

1. **Khóa nguồn và kiểm tra tài nguyên.** Pipeline tạo run ID mới, lưu config/mapping/phạm vi nhãn; ước tính dung lượng output, scratch và SQLite temp, sau đó hash CSV. Trong lúc xử lý tiếp tục kiểm tra dung lượng trống theo mức dự phòng.
2. **Quét raw và lập index metadata.** Reader đọc theo chunk 25.000 record, giữ raw record index, bỏ record toàn rỗng, chuẩn hóa/lọc nhãn và áp cleaning. Count record, quarantine, scope exclusion và lỗi ô được xuất theo file/nhãn/cột; metadata hợp lệ được đưa vào scratch SQLite với ID số cho capture và host.
3. **Dựng và chọn block.** Metadata được sort toàn cục theo capture, host đích, end estimate, source hash và record index. Pipeline dựng block theo G/H/64 flow, tính histogram/quota, chọn nguyên block và chép membership đã chọn sang manifest cuối. Scratch được dọn sau khi chép xong vì hai run đều có `keep_scratch=false`.
4. **Đọc lại feature đã chọn.** CSV được quét lại để lấy các record đã khóa; numeric feature đưa vào mảng làm việc float32 trên đĩa, metadata được đối chiếu và fingerprint chỉ tính cho selected flows. Sau mỗi file, pipeline kiểm tra source hash không đổi giữa các lượt.
5. **Chia component và dựng target.** Các block có chung fingerprint được nối thành component, chia nguyên nhóm, rồi tạo một window cho mỗi flow. Pipeline xuất support/component và history coverage, kiểm tra không có split rỗng, thiếu lớp hoặc tổng target vượt tolerance.
6. **Fit và xuất benchmark.** Imputer, encoder, bộ lọc feature và scaler fit trên toàn bộ train flows. Feature đã impute/encode nhưng chưa scale được xuất thành shard; metadata, common targets, schema và checksum được lưu cùng manifest. Mảng numeric làm việc được xóa sau xuất thành công.
7. **Nghiệm thu run.** Pipeline kiểm tra một target/flow, cách ly fingerprint/component, số dòng fit, vị trí shard và ràng buộc history. Run đạt được ghi `OFFLINE_COMPLETED` cùng `readiness.json`; lỗi không được ghi marker hoàn tất mà lưu `FAILED.json`.

### 2.4. Đưa benchmark vào current và đối soát

Nguồn gốc của bản dữ liệu notebook đang dùng được ghi trong `CURRENT_SOURCE.json`. Theo `copied_at_utc` đổi sang Asia/Saigon, CICDDoS2019 được chép vào `current/` ngày 18/11/2026 lúc 14:51; CICIDS2017 lúc 17:26 cùng ngày. Các source run tương ứng nằm trong bảng mở đầu. Tên `current/` là đường dẫn ổn định, còn run ID và hash mới là định danh phiên bản dữ liệu.

Trong lần tổng hợp ngày 19/11, đã đọc các artifact hiện có để đối soát tổng dòng, quota, support, history, schema và provenance. Checksum của 45 file trên mỗi dataset khớp danh sách lưu; manifest được mở chỉ đọc để kiểm tra số flow/target và giao split. Phạm vi kiểm tra này không tương đương tái chạy toàn raw hoặc xác nhận extractor Linux đã tương thích.

## 3. Kết quả preprocess

### 3.1. Số lượng dòng và kết quả cleaning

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

### 3.2. Phân bố trước/sau thu gọn và quota

Các bảng lấy từ `reports/sampling_summary.csv`. Flow sau cleaning đã loại nhãn ngoài phạm vi và quarantine; count EDA của các nhãn bị loại được trình bày ở mục 1.2. Quota tổng bằng 200.000 nhưng thực chọn có thể lệch do bảo toàn block.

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

### 3.3. Tổng và tỷ lệ split

| Dataset | Train | Validation | Test | Tổng | Dư so với mục tiêu |
| --- | ---: | ---: | ---: | ---: | ---: |
| CICIDS2017 | 140.152 | 30.022 | 29.887 | 200.061 | 61 (0,0305%) |
| CICDDoS2019 | 139.976 | 30.098 | 29.973 | 200.047 | 47 (0,0235%) |

Tỷ lệ thực train/validation/test là 70,05% / 15,01% / 14,94% ở CICIDS2017 và 69,97% / 15,05% / 14,98% ở CICDDoS2019. Gate tổng số target chấp nhận sai lệch ±2%; không có split rỗng và cả hai có `missing_class_support=[]`. Đủ coverage xác nhận lớp hiện diện, không chứng minh đánh giá ổn định qua nhiều sự kiện.

### 3.4. Support theo lớp và component ở từng split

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

### 3.5. Coverage history thực tế

| Dataset | Split | Target có đủ 16 flow | Tỷ lệ | Target chỉ có 1 flow |
| --- | --- | ---: | ---: | ---: |
| CICIDS2017 | train | 104.262 | 74,39% | 3.202 |
| CICIDS2017 | validation | 20.094 | 66,93% | 1.460 |
| CICIDS2017 | test | 19.987 | 66,88% | 1.461 |
| CICDDoS2019 | train | 103.041 | 73,61% | 3.202 |
| CICDDoS2019 | validation | 19.165 | 63,68% | 1.457 |
| CICDDoS2019 | test | 19.047 | 63,55% | 1.471 |

Nguồn: `reports/history_coverage.csv` mỗi run. Các target còn lại có 2–15 flow thật và padding. Tensor đủ 16 timestep không có nghĩa mọi target có 16 flow thật. Không bỏ target thiếu history để làm thay đổi tập test so với baseline; khi đánh giá TCN cần báo thêm metric theo valid length.

### 3.6. Lưu trữ và tài nguyên đã quan sát

| Artifact / mốc | CICIDS2017 | CICDDoS2019 |
| --- | ---: | ---: |
| Scratch index sau copy selected metadata (byte) | 202.612.736 | 3.227.996.160 |
| Manifest cuối (byte) | 70.156.288 | 69.398.528 |
| Feature shards | 10 | 10 |
| Scratch tự dọn sau thành công | Có | Có |

Kích thước trên là snapshot trong `reports/storage_report.json`, không phải peak disk/RAM đo liên tục và không bao gồm toàn bộ shard, metadata CSV hoặc journal/temp đồng thời. Chỉ tính fingerprint cho 200.061/200.047 flow đã chọn giúp giảm index; pipeline vẫn đọc/hash raw và sort metadata toàn nguồn. Không suy thời gian chạy/RSS chính xác từ tên run hoặc các snapshot dung lượng.

### 3.7. Kiểm tra hoàn tất và chống leakage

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

### 3.8. Dữ liệu đầu ra và cấu trúc artifact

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

`.npy` chứa feature flow; metadata CSV chứa nhãn và khóa truy vết; SQLite giữ membership/history, nhãn và split; `shards.csv` ánh xạ vị trí và checksum. Không lưu thêm tensor history chồng lấn `[N,F,L]`; loader dựng cửa sổ theo batch từ cùng feature nguồn. [benchmark_data.py](../../src/baseline/benchmark_data.py) đọc flow-only; `iter_benchmark_batches` trong `benchmark_200k.py` hỗ trợ flow/history/sequence. Chỉ shuffle train targets, giữ nguyên timestep và tập validation/test.

### 3.9. Đánh giá kết quả và giới hạn

Hai benchmark đạt yêu cầu preprocess ngoại tuyến trong phạm vi đã chọn: tổng target gần 200.000, đầy đủ lớp trong ba split, một target cho mỗi flow, feature dùng chung cho flow-only/sequence và các kiểm tra cách ly nhóm được ghi nhận đạt. Transformer dùng 140.152 train flows CICIDS2017 và 139.976 train flows CICDDoS2019, không fit bằng validation/test.

Kết quả này áp dụng cho **CICIDS2017 subset 10 lớp** và **CICDDoS2019 subset 12 lớp**. Các lớp bị loại không thuộc phạm vi đánh giá; đủ support theo gate không đồng nghĩa mọi lớp có nhiều sự kiện độc lập. Quota làm thay đổi tỷ lệ nhãn, component chưa cách ly toàn bộ host/ngày/sự kiện, và thứ tự thời gian chỉ xấp xỉ. History có ranh giới do sampling/block; tỷ lệ target đủ 16 flow trên test chỉ 66,88% và 63,55%, nên cần giữ mask và các target thiếu lịch sử trong thực nghiệm tiếp theo.

Cả hai run có `feature_validation_status=provisional`, `time_validation_status=accepted_approximate`, `offline_training_ready=true` và `deployment_ready=false`. Hoàn tất preprocess không chứng nhận tương thích feature với extractor Linux hoặc khả năng phát hiện sớm khi flow đang diễn ra. Byte/length semantics, extractor parity và kiểm chứng replay/live là các bước riêng theo [hợp đồng PCAP](../07_pcap_va_trich_xuat_dac_trung.md) và [thiết kế Linux](../10_trien_khai_realtime_linux.md).

### 3.10. Bằng chứng và tái lập

Các số liệu được truy vết bằng source run ở bảng mở đầu, checksum common targets ở mục 3.7 và những artifact dưới đây. `current/` có thể thay đổi sau này; khi tái lập phải dùng đúng run, raw/source hashes, config snapshot, schema, mapping và window contract tương ứng.

| Bằng chứng | CICIDS2017 current | CICDDoS2019 current |
| --- | --- | --- |
| CURRENT_SOURCE.json | [xem](../../data/processed/cicids2017/current/CURRENT_SOURCE.json) | [xem](../../data/processed/cicddos2019/current/CURRENT_SOURCE.json) |
| run_config.json | [xem](../../data/processed/cicids2017/current/run_config.json) | [xem](../../data/processed/cicddos2019/current/run_config.json) |
| source_manifest.json | [xem](../../data/processed/cicids2017/current/source_manifest.json) | [xem](../../data/processed/cicddos2019/current/source_manifest.json) |
| label_scope.json | [xem](../../data/processed/cicids2017/current/label_scope.json) | [xem](../../data/processed/cicddos2019/current/label_scope.json) |
| label_mapping.json | [xem](../../data/processed/cicids2017/current/label_mapping.json) | [xem](../../data/processed/cicddos2019/current/label_mapping.json) |
| feature_schema.json | [xem](../../data/processed/cicids2017/current/feature_schema.json) | [xem](../../data/processed/cicddos2019/current/feature_schema.json) |
| history_schema.json | [xem](../../data/processed/cicids2017/current/history_schema.json) | [xem](../../data/processed/cicddos2019/current/history_schema.json) |
| window_config.json | [xem](../../data/processed/cicids2017/current/window_config.json) | [xem](../../data/processed/cicddos2019/current/window_config.json) |
| reports/row_cleaning.json | [xem](../../data/processed/cicids2017/current/reports/row_cleaning.json) | [xem](../../data/processed/cicddos2019/current/reports/row_cleaning.json) |
| reports/excluded_labels.csv | [xem](../../data/processed/cicids2017/current/reports/excluded_labels.csv) | [xem](../../data/processed/cicddos2019/current/reports/excluded_labels.csv) |
| reports/cleaning_summary.csv | [xem](../../data/processed/cicids2017/current/reports/cleaning_summary.csv) | [xem](../../data/processed/cicddos2019/current/reports/cleaning_summary.csv) |
| reports/sampling_summary.csv | [xem](../../data/processed/cicids2017/current/reports/sampling_summary.csv) | [xem](../../data/processed/cicddos2019/current/reports/sampling_summary.csv) |
| reports/split_support.csv | [xem](../../data/processed/cicids2017/current/reports/split_support.csv) | [xem](../../data/processed/cicddos2019/current/reports/split_support.csv) |
| reports/history_coverage.csv | [xem](../../data/processed/cicids2017/current/reports/history_coverage.csv) | [xem](../../data/processed/cicddos2019/current/reports/history_coverage.csv) |
| reports/leakage_checks.json | [xem](../../data/processed/cicids2017/current/reports/leakage_checks.json) | [xem](../../data/processed/cicddos2019/current/reports/leakage_checks.json) |
| reports/data_gate.json | [xem](../../data/processed/cicids2017/current/reports/data_gate.json) | [xem](../../data/processed/cicddos2019/current/reports/data_gate.json) |
| reports/storage_report.json | [xem](../../data/processed/cicids2017/current/reports/storage_report.json) | [xem](../../data/processed/cicddos2019/current/reports/storage_report.json) |
| reports/readiness.json | [xem](../../data/processed/cicids2017/current/reports/readiness.json) | [xem](../../data/processed/cicddos2019/current/reports/readiness.json) |

Tài liệu phương pháp liên quan: [thiết kế preprocess và chia tập](../03_tien_xu_ly_va_chia_tap.md), [baseline](../04_mo_hinh_baseline.md), [TCN và mask](../05_tcn_mo_rong.md), [giao thức đánh giá](../06_danh_gia_va_bao_cao.md) và [quyết định phạm vi nhãn 17/11](../../private/plan/decision/20261117-label-scope-cicids2017-10-cicddos2019-12.md). Khi tài liệu thiết kế cũ khác số lớp hoặc seed thực chạy, các giá trị trong báo cáo này lấy theo quyết định mới và snapshot của hai run hiện hành.
