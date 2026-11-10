# Chạy preprocess từ CSV raw theo kết quả EDA

**Cập nhật:** 09/11/2026. Một pipeline chính cho track bảng của CICIDS2017 và CICDDoS2019, đọc trực tiếp CSV raw và chia phân tầng theo nhóm predictor.

## 1. Pipeline thực hiện

```text
Raw → chuẩn hóa nhãn/header → cleaning cố định theo EDA
    → benchmark giới hạn theo lớp → nhóm predictor float32
    → chia theo histogram nhãn ≈ 70/15/15
    → dùng toàn bộ train (--train-budget all) → fit → xuất shard và báo cáo
```

```text
src/preprocess.py                 # CLI
src/preprocessing/
  __init__.py                     # public API, chọn dataset
  pipeline.py                     # cleaning, nhóm, split, fit, xuất và loader
  splitting.py                    # chia nhóm theo histogram nhãn, chọn train subset
  benchmark.py                    # lấy mẫu có giới hạn theo lớp trước grouping và cache tái sử dụng
  common.py                       # schema contract, nhãn, ID và CSV reader
  cicddos2019.py                   # cấu hình CICDDoS2019
  cicids2017.py                    # cấu hình CICIDS2017
```

Kế hoạch: [preprocess.md](../private/plan/preprocess.md).

## 2. Chạy pilot trước

Từ thư mục gốc dự án, dùng Python 3.11+ với dependencies trong `requirements.txt`:

```powershell
.\.venv\Scripts\python.exe src/preprocess.py --dataset cicids2017 --nrows 10000 --chunk 1000 --train-budget 5000 --rare-class-policy train-only
.\.venv\Scripts\python.exe src/preprocess.py --dataset cicddos2019 --nrows 10000 --chunk 1000 --train-budget 5000 --rare-class-policy train-only
```

Đây là 10.000 dòng đầu **mỗi file**, chỉ dùng kiểm tra parser, tài nguyên và luồng xuất; không phải benchmark đại diện toàn bộ dữ liệu. Pilot thường thiếu lớp hoặc lớp có quá ít nhóm, nên chọn `train-only` tường minh cho mục đích smoke; không xem như đã đánh giá các lớp đó trên test.

Chọn một file bằng `--input`, hoặc thư mục khác bằng `--data-dir`. Không dùng đồng thời hai cờ này. Mặc định đọc mọi CSV trực tiếp trong `data/raw/<dataset>/`.

SHA-256 tính trên toàn từng file nguồn lúc kiểm kê và kiểm tra lại sau xuất, kể cả pilot giới hạn dòng. Không suy tốc độ xử lý mỗi dòng chỉ từ thời gian một pilot rất nhỏ có overhead hash.

## 3. Chọn phạm vi chính khi pilot đạt

```powershell
.\.venv\Scripts\python.exe src/preprocess.py --dataset cicids2017 --all-rows --chunk 10000 --train-budget 50000
```

Lệnh toàn tập phía trên là cấu hình cũ/tùy chọn. **Cấu hình chính mới cho cả hai dataset là benchmark tại mục 8, dùng toàn bộ train sau split.** Khi không bật benchmark, pipeline vẫn tạo nhóm/manifest toàn phạm vi raw. Khi bật benchmark, chỉ subset được chọn mới nhóm/chia/xuất; validation/test sau khi khóa không bị resample.

`--train-budget` là ngân sách mềm: chọn nguyên nhóm theo quota lớp, giữ các lớp ít dữ liệu trong train khi có thể; số dòng thực tế có thể vượt ngân sách khi nhóm lớn hoặc chứa nhiều lớp. Chọn một nhóm sẽ cộng counts thực tế của mọi nhãn trong nhóm, không gán nhãn đại diện. Phần train không được chọn vẫn thuộc train trong manifest, không phải dữ liệu lỗi và không được đưa vào fit. Không đưa validation/test vào train để đủ lớp.

Các tùy chọn chính:

| Cờ | Mặc định / ý nghĩa |
|---|---|
| `--seed` | 42, cho tie-break và chọn nhóm train |
| `--train-budget` | Mặc định `50000` để tương thích; truyền **`all`** trong cấu hình chính mới để fit/xuất toàn bộ split train, không cắt thêm |
| `--ratios` | `0.70 0.15 0.15`, mục tiêu gần đúng theo lớp |
| `--rare-class-policy` | `error`: lớp hiện diện có dưới ba nhóm hợp lệ làm dừng. `train-only` đưa toàn lớp đó vào train, ghi không có heldout support |
| `--nrows` | 100.000 dòng đầu/file khi không có `--all-rows` |
| `--chunk` | 25.000, giới hạn batch đọc, không giới hạn tổng disk |
| `--output-dir` | `data/processed`, có thể chuyển sang ổ khác |
| `--min-free-gib` | 1 GiB, kiểm tra dự phòng ổ output trước batch; không phải capacity forecast hoặc đặt chỗ trước |
| `--max-fit-gib` | 1 GiB, giới hạn ước tính matrix trước fit; tăng có chủ ý nếu nhóm lớn làm subset vượt budget |
| `--max-rows-per-class` | Không bật mặc định; chọn tối đa số dòng hợp lệ/lớp trước grouping, phải kèm `--all-rows` |
| `--benchmark-dir` | Tái sử dụng cache benchmark hoàn tất, không đọc raw lại; không kết hợp raw input flags hoặc `--max-rows-per-class` |

Ví dụ chuyển output sang ổ khác (thay E bằng ổ thực tế):

```powershell
.\.venv\Scripts\python.exe src/preprocess.py --dataset cicddos2019 --all-rows --chunk 10000 --train-budget 50000 --output-dir E:/tcn-processed --min-free-gib 5
```

Pipeline luôn fit trên toàn training subset, không dùng phần train ngoài budget. Chia theo nhóm là phương pháp duy nhất của CLI, không có cờ chọn một luồng khác.

## 4. Quy tắc đã khóa

- Mapping nhãn theo dataset, không theo tên file. Nhãn thiếu/lạ làm fail để sửa mapping; raw label vẫn giữ trong metadata.
- X không gồm IP/time/Flow ID, index, tên file hoặc nhãn. **Giữ Source Port và Destination Port nếu hiện diện**. Bỏ Inbound, SimillarHTTP và sáu cột Init_Win_bytes_forward/backward, min_seg_size_forward, Fwd Header Length, Fwd Header Length.1, Bwd Header Length.
- Parse số để kiểm tra miền rồi chuẩn hóa **float32 trước khi tạo nhóm**. Grouping và feature xuất dùng cùng độ chính xác; fit thống kê có thể tính bằng float64 trên các giá trị đã chuẩn hóa float32, không học thêm độ chính xác từ raw.
- Lỗi parse → quarantine `numeric_parse_failure`; Flow Duration âm → `negative_duration`. ±inf trong feature thường → NaN, missing được impute. Giá trị hữu hạn không biểu diễn hữu hạn được bằng float32 → quarantine `float32_overflow`, không âm thầm coi là missing.
- Port quan sát không missing phải hữu hạn, nguyên, trong 0–65535; kiểm tra trước làm tròn float32. Sai miền → quarantine `invalid_port`; port missing được impute theo train. Port có thể giúp phân loại nhưng cũng mang dấu vết testbed; kết quả track bảng không chứng minh khái quát sang dịch vụ/mạng mới.
- Số âm hữu hạn trong feature còn lại được giữ và đếm, không abs/clip hay tuyên bố đã hợp lệ theo miền. Không SMOTE, clipping, log transform hoặc indicator bổ sung.
- Nhóm theo vector float32 sau cleaning và Protocol categorical, không gồm label/metadata. NaN và signed zero được chuẩn hóa. Hai giá trị raw khác nhau nhưng có cùng biểu diễn float32 thuộc cùng nhóm ngay trước split.
- Cặp hash SHA-256/BLAKE2b tìm nhóm, vẫn so payload để xác minh equality. Cùng feature khác nhãn → **giữ mọi dòng/nhãn gốc, đánh dấu `ambiguous_group`, toàn nhóm vào một split**. Không quarantine hoặc lấy majority label chỉ vì predictor giống nhau. Invalid rows vẫn được cách ly và truy vết riêng.
- Chia tập dựa trên histogram nhãn của từng nhóm: ưu tiên lớp ít nhóm trước, sau đó nhóm lớn, tie-break hash seed; giảm sai lệch tỷ lệ dòng/nhóm theo từng lớp. Đây là greedy heuristic, không phải bảo đảm giải được mọi ràng buộc nhóm nhiều nhãn. Không phá nhóm để đạt tỷ lệ và không tuyên bố temporal/session holdout.
- Nếu chọn `train-only` cho lớp ít nhóm, cả nhóm chung với lớp khác cũng phải vào train. Nếu các ràng buộc chung làm không thể giữ coverage cho lớp khác theo thuật toán, chương trình dừng trước train với thông báo rõ; không đổi nhãn hoặc tự chia nhóm. Số nhóm mỗi lớp là điều kiện cần, chưa đủ chứng minh một phép chia khả thi.
- Loại all-missing và constant dựa trên training subset; fit median, one-hot Protocol với unknown all-zero và StandardScaler bằng chính subset đó. Không dùng EDA toàn tập để fit transformer hoặc tự loại đúng 12/8 cột.
- Sau imputation/bỏ cột/encoding, các nhóm raw khác nhau vẫn có thể cho cùng đầu vào model. Ghi nhận riêng trong `transformed_collisions.json` với nguyên nhân có thể là imputation, feature removal hoặc category encoding; **không tự quarantine, đổi split hoặc dừng chỉ vì phép chiếu đã học làm chúng giống nhau**. Lỗi hash không khớp equality, nhóm raw giao cắt split, sai counts hoặc feature không hữu hạn vẫn làm dừng.

## 5. Output và dung lượng

Mỗi run tạo `data/processed/<dataset>/preprocess-<timestamp>-<id>/` mới, không ghi đè run trước:

| File/thư mục | Nội dung |
|---|---|
| `features/shard_*.npy` | Một bản feature float32 đã impute/one-hot, **chưa scale**, train subset + validation/test |
| `labels_metadata/shard_*.csv` | ID, nhóm, `ambiguous_group`, label/ID/binary, split, chỉ số bản ghi và IP/time/port metadata nếu có; cùng thứ tự với feature shard. Raw label giữ trong SQLite manifest |
| `shards.csv` | Ghép đường dẫn feature/metadata, split/counts và nguồn/hash một lần mỗi shard, tránh lặp full path từng dòng |
| `split_manifest.sqlite` | Nguồn, raw/canonical labels, nhóm và tham chiếu mọi dòng trong phạm vi raw; không lưu toàn feature vector |
| `preprocessing_artifacts.pkl` | Preprocessor có imputer, one-hot encoder, feature order và scaler fit train-only |
| `source_manifest.json`, `run_config.json` | Nguồn hash/header/counts, scope/config và phương pháp stratified predictor groups |
| `feature_schema.json`, `label_mapping.json` | Quy tắc, cột loại/giữ, categories train và nhãn |
| `split_support.csv`, `quarantine_support.csv` | Dòng/nhóm từng lớp mỗi split, counts thực xuất và lý do quarantine |
| `ambiguous_groups.csv` | Một dòng cho mỗi cặp nhóm nhiều nhãn/nhãn: ID nhóm, split, tổng dòng, số nhãn và counts từng nhãn |
| `transformed_collisions.json` | Chẩn đoán trùng sau phép biến đổi đã học; counts so với một đại diện/vector và tối đa 100 ví dụ, không phải tổng mọi cặp dòng |
| `class_weights.json` | Counts/trọng số từ subset thực dùng; chưa áp dụng cho model |
| `quality_summary.csv` | Counts ô missing/inf/parse failure/âm trước fit |
| `preprocessing_report.json`, `.md` | Đối soát, coverage/policy, budget thực, giới hạn và thời gian |
| `COMPLETED` | Chỉ tạo khi kiểm tra đạt cho đúng phạm vi ghi nhận |

Kho tạm `preprocess_work.sqlite` lưu vector đại diện nén để xác minh trùng, fit và kiểm tra va chạm sau transform. Kho này được tạo trực tiếp từ raw; đóng/xóa sau run thành công. Nếu cleanup lỗi, report ghi rõ. Run lỗi giữ output một phần và work store, không có marker, chưa có resume.

Cần tính cả work store, manifest, index, journal, feature/metadata và biên dự phòng. Index SQLite có thể dùng ổ temp hệ thống; `--min-free-gib` chỉ kiểm tra ổ output. Không hứa chỉ tốn dung lượng của 50.000 train rows. Không VACUUM hoặc sao database lớn trong lúc gần hết chỗ. Script không xóa raw hoặc dữ liệu hiện có.

Thư mục `preprocess-*` và SQLite tạm được Git ignore, kể cả output tùy chỉnh trong repository.

## 6. Kiểm tra và đọc dữ liệu cho baseline

Chỉ dùng run có `COMPLETED`. Marker pilot không chứng nhận đủ 13/15 lớp hoặc đủ dữ liệu đánh giá; xem `scope`, `all_expected_classes_in_train`, `missing_test_classes` và `split_support.csv`.

```powershell
$processedRun = 'data/processed/cicids2017/<preprocess-run-id>'
Get-Content -LiteralPath "$processedRun/preprocessing_report.json"
Import-Csv -LiteralPath "$processedRun/split_support.csv" | Format-Table
Import-Csv -LiteralPath "$processedRun/quarantine_support.csv" | Format-Table
Get-Content -LiteralPath "$processedRun/ambiguous_groups.csv" -TotalCount 11
Get-Content -LiteralPath "$processedRun/transformed_collisions.json"
```

Manifest SQLite có các view:

```sql
SELECT * FROM row_assignments LIMIT 10;
SELECT * FROM training_subset LIMIT 10;
SELECT * FROM quarantine_manifest LIMIT 10;
```

Fit IDs chính là view `training_subset`. Không cần xuất thêm CSV toàn bộ cấp dòng. Dữ liệu train ngoài budget có `split='train'` nhưng `training_selected=0`. Nhóm nhiều nhãn có `ambiguous_group=1`; mỗi dòng giữ nhãn canonical tương ứng raw label, không có y đại diện của nhóm. Counts nhóm trong `split_support.csv` không cộng qua lớp để ra tổng nhóm toàn cục vì nhóm nhiều nhãn đóng góp vào nhiều lớp; xem `predictor_groups`, `ambiguous_groups`, `ambiguous_rows` trong report.

Loader Python đọc theo batch, chạy từ gốc dự án; thay run path thực tế:

```python
from src.preprocessing import iter_processed_batches

run_dir = 'data/processed/cicids2017/<preprocess-run-id>'
for X, metadata in iter_processed_batches(run_dir, 'train', batch_size=4096, scaled=False):
    y = metadata['label_id'].to_numpy()
    # Cây dùng X imputed; SVM/KNN dùng scaled=True.
```

Loader không tự train model. Khi thuật toán cần toàn ma trận train có thể ghép các batch của subset trong giới hạn RAM; validation/test nên suy luận batch. Xem shard bằng CLI:

```powershell
.\.venv\Scripts\python.exe src/show_processed.py --data-dir data/processed/cicids2017/<preprocess-run-id> --split train --head 5 --limit 10000
```

`--scaled` hiển thị dữ liệu sau scaler, mặc định là feature imputed chưa scale. Sau lần chuẩn hóa tên module/class này, tạo lại processed run để dùng transformer với mã hiện tại; không tái sử dụng pickle đã tạo trước đó. Raw không thay đổi.

## 7. Kiểm thử

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_preprocess_pipeline.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_preprocessing.py
```

Kiểm thử dùng CSV tổng hợp tạm: nhiều file/nhãn, cùng giá trị float32 từ hai chuỗi số khác nhau, port phân biệt nhóm và miền port, nhóm nhiều nhãn giữ nguyên labels, counts/weights của subset, đổi chunk, raw bất biến, inf/missing, duration âm, overflow float32, train-only và ràng buộc nhóm chung, guard bộ nhớ, lỗi ghi, chẩn đoán sau transform và tương thích CLI/loader/inspection.

Các run lỗi không resume và không được dùng làm processed input. Mỗi lần chạy tạo thư mục riêng, không sửa/xóa raw hoặc output cũ. Chỉ chuyển giai đoạn sau khi kiểm tra support, quarantine, ambiguity, dung lượng và `COMPLETED` của run mới.

## 8. Benchmark subset chính cho cả hai dataset

**Cấu hình mới đã bổ sung mã, chưa chạy preprocess/export dữ liệu thật theo cấu hình mới. Người dùng chạy thủ công.** Các run cũ vẫn được giữ. Dựa trên counts EDA: CICIDS2017 có 5 lớp trên 10.000 dòng và 10 lớp nhỏ hơn, cap 10.000 cho tổng dự kiến tối đa **79.323 dòng**; CICDDoS2019 có 12 lớp trên 8.000 và WebDDoS 439, cap 8.000 cho tối đa **96.439 dòng**. Counts sau cleaning có thể giảm. Đây là lựa chọn tài nguyên, chưa chứng minh tối ưu mô hình.

| Dataset | Cap/lớp | Tổng dự kiến tối đa | Train/validation/test xấp xỉ |
|---|---:|---:|---|
| CICIDS2017 | 10.000 | 79.323 | 55.526 / 11.898 / 11.899 |
| CICDDoS2019 | 8.000 | 96.439 | 67.507 / 14.466 / 14.466 |

Các split chỉ là ước lượng tổng, không phải số cam kết; grouping và lớp hiếm có thể làm lệch. Giữ toàn bộ dòng hợp lệ của lớp dưới cap. Không nhân bản hoặc phá nhóm để đủ support. Mặc định rare-class-policy là error nếu không thể chia đủ lớp theo ràng buộc hiện tại.

```powershell
.\.venv\Scripts\python.exe src/preprocess.py --dataset cicids2017 --all-rows --max-rows-per-class 10000 --train-budget all --chunk 10000 --seed 42
.\.venv\Scripts\python.exe src/preprocess.py --dataset cicddos2019 --all-rows --max-rows-per-class 8000 --train-budget all --chunk 10000 --seed 42
```

`--all-rows` trong lệnh này nghĩa **quét toàn bộ CSV raw đã chọn để lấy mẫu**, không phải lưu manifest/grouping toàn bộ 50 triệu dòng. Cleaning và mapping nhãn chạy trước sampling. Bộ chọn dùng top-k hash nhỏ nhất theo từng lớp từ `seed + row_id` (bottom-k sampling), ổn định khi đổi chunk/thứ tự đọc file với cùng bytes nguồn và seed. Chỉ serialize các ứng viên có thể vào mẫu; SQLite giữ tối đa quota/lớp sau mỗi batch, có thể tạm vượt thêm một chunk trong transaction. Không dùng head/file, không sinh mẫu.

Quét raw vẫn tốn thời gian; dung lượng được giảm vì chỉ ứng viên subset được lưu, không tạo group store/row manifest cho mọi dòng raw. Raw labels, giá trị gốc, source hash và chỉ số bản ghi của các dòng được chọn được giữ trong cache; grouping/fit vẫn dùng float32 theo policy chính. Duplicates trong phạm vi subset được giữ nguyên nhóm; không tuyên bố đã nhóm hết duplicate/conflict của các dòng ngoài benchmark.

### Cache và báo cáo lấy mẫu

Log in đường dẫn `data/processed/cicddos2019/benchmark-<timestamp>-<id>/` riêng với processed run:

| File cache | Nội dung |
|---|---|
| `benchmark.sqlite` | Chỉ các dòng raw hợp lệ được chọn: source ID, original record index/row ID, canonical label, priority và raw row JSON |
| `source_manifest.json` | Hash/header nguồn, `scanned_records` và `selected_records` theo file |
| `sampling_config.json` | Dataset, sampling seed, cap/lớp, phương pháp và phạm vi |
| `sampling_support.csv` | Counts hợp lệ toàn phạm vi quét, được chọn và hợp lệ không được chọn theo lớp |
| `population_exclusions.csv`, `population_quality.csv` | Counts lỗi trước sampling; không phải quarantine manifest cấp dòng cho toàn bộ raw |
| `sampling_report.json` | Tổng raw quét/hợp lệ/loại/subset, phân bố và giới hạn |
| `feature_schema.json`, `label_mapping.json` | Cleaning policy/mapping để kiểm tra cache có tương thích khi tái sử dụng |
| `artifact_hashes.json`, `COMPLETED` | Hash các input cache đã đóng và marker chọn mẫu hoàn tất |

Với benchmark, `input_rows` trong processed report là **số dòng subset**, không phải tổng raw quét. Lỗi raw bị loại trước sampling được ghi riêng ở population report; dòng hợp lệ không được chọn là ngoài phạm vi benchmark, không phải dữ liệu lỗi. Trong subset vẫn có manifest/split/subset/weights và kiểm tra như luồng chính. `benchmark_reference.json` nối processed run với cache/config/hashes; `scope=benchmark_subset` và phân bố class-capped được ghi rõ.

### Tái sử dụng để đổi train budget

Thay đường dẫn cache thực tế được in trong log, không dùng đường dẫn `preprocess-*`:

```powershell
.\.venv\Scripts\python.exe src/preprocess.py --dataset cicddos2019 --benchmark-dir data/processed/cicddos2019/benchmark-<timestamp>-<id> --train-budget all --chunk 10000 --seed 42
```

Không truyền `--all-rows`, `--input`, `--data-dir`, hoặc `--max-rows-per-class` khi reuse. Cache đủ dữ liệu để không mở CSV raw nữa. Dataset, schema/cleaning và label mapping phải khớp; artifact bị sửa hoặc cache chưa có marker sẽ bị từ chối. Không chỉnh cache bằng tay. Nếu cần thay schema/cap/sampling seed, chọn cache mới rõ ràng.

Giữ cùng cache, split seed và tỷ lệ để validation/test IDs không đổi khi thay train budget; fit transformer/weights lại trên đúng training subset của run mới. Đổi split seed hoặc tỷ lệ tạo protocol khác, không dùng để chọn test dễ. Nếu cache đã chọn xong nhưng bước grouping/fit bị lỗi, có thể reuse cache hoàn tất để chạy lại; đây không phải resume output dở dang.

Chỉ reuse cache có đúng cap của cấu hình đã chốt; cache CICDDoS2019 cũ cap 20.000 không tự chuyển thành cap 8.000. Chạy mới từ raw để tạo đúng cache. Không cần thử nhiều train budget cho bảng chính. Cache theo lớp thay đổi phân bố so với dữ liệu gốc; mọi bảng model dùng cùng benchmark và công bố counts. Row sampling này phục vụ track bảng, không ghép thành cửa sổ TCN giả.

Đầu ra subset thường nhỏ hơn nhiều so với full raw, nhưng vẫn phải đo thực tế cache + work store + manifest + shard + index/journal. Thư mục `benchmark-*` được Git ignore. Không tự xóa cache hoặc kết quả cũ. Chi tiết thiết kế: [đề xuất benchmark](de-xuat-benchmark-subset-cicddos2019.md).

Kiểm thử bộ chọn (chỉ dữ liệu tổng hợp):

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_benchmark_subset.py
```

## 9. Xuất CSV cố định để train và nộp bài

Script `src/export_processed_csv.py` nhận một run có `COMPLETED` và report `passed=true`. Script đọc shard theo batch, xuất feature đã impute/encode **chưa scale** và một cột nhãn canonical `label`. Không xuất row ID, group ID, source file, IP/time hoặc metadata làm feature. Với `--train-budget all`, train CSV gồm toàn bộ split train; với ngân sách số, chỉ gồm subset đã chọn. Không cần đọc raw hoặc cache benchmark để export.

Chạy tại thư mục gốc dự án, sau khi dừng các tiến trình đang đọc CSV đích. **Hai đường dẫn dưới là run cũ**; sau khi chạy cấu hình benchmark mới, thay bằng đường dẫn `Saved preprocessing run` mới tương ứng trước khi export:

```powershell
.\.venv\Scripts\python.exe src/export_processed_csv.py --run-dir "D:\_Code\ATTT\tcn-network-detection\data\processed\cicddos2019\preprocess-20261109T033329Z-3b631e99"

.\.venv\Scripts\python.exe src/export_processed_csv.py --run-dir "D:\_Code\ATTT\tcn-network-detection\data\processed\cicids2017\preprocess-20261109T020900Z-e7c66fb9"
```

Mặc định ghi vào thư mục cha của run, tức `data/processed/<dataset>/`. Có thể đổi bằng `--output-dir "đường-dẫn"`; `--batch-size 4096` giới hạn số dòng đọc/ghi mỗi batch, không giới hạn tổng dòng.

| File | CICDDoS2019 | CICIDS2017 |
|---|---:|---:|
| `train.csv` | 50.000 | 55.530 |
| `validate.csv` | 36.042 | 384.842 |
| `tests.csv` | 36.037 | 384.836 |

Bảng counts trên thuộc hai run cũ trong ví dụ, không áp dụng cho cấu hình mới. Với run mới, số CSV bằng `split_rows` của report khi `training_scope=all_train`, `fit_rows` bằng số train, và `train_budget_delta=null` vì không có ngân sách số. `export_manifest.json` ghi rõ training scope và counts thực tế. Chỉ xóa run/CSV cũ sau khi bản mới hoàn tất và kiểm tra đủ support từng lớp.

Mỗi CSV có header theo thứ tự feature của run, sau cùng là `label`. Số được ghi với 9 chữ số có nghĩa để giữ khả năng khôi phục float32; không thêm cột index. Đường dẫn đọc train cố định, ví dụ `data/processed/cicddos2019/train.csv`. Khi train: tách `label` làm y; những cột còn lại là X. Với SVM/KNN, dùng scaler của run nguồn hoặc fit scaler chỉ trên train; tuyệt đối không fit lại trên validation/test.

Script tạo đủ ba file trong thư mục tạm `.csv-export-*`, đọc lại để kiểm tra header, giá trị hữu hạn, tổng dòng và support nhãn với báo cáo nguồn. Sau khi mọi kiểm tra đạt mới thay thế CSV đích; CSV cũ không bị xóa từ đầu. Ghi đè là hành vi mặc định. `export_manifest.json` được ghi cuối, chứa run nguồn, danh sách feature, counts và SHA-256 của ba CSV. Hai thành viên dùng cùng hash để xác nhận cùng dữ liệu.

Việc thay từng file là atomic trên cùng ổ đĩa, nhưng thay cả ba CSV và manifest không phải một transaction. **Chỉ bắt đầu train sau khi script báo `Saved CSV export` thành công; không export khi đồng đội đang đọc dữ liệu.** Nếu lỗi lúc thay file, dừng việc đọc và chạy lại export để đồng bộ cả bộ. Lock `.export_csv.lock` chặn hai exporter cùng output; nếu tiến trình bị kill làm sót lock, chỉ xóa lock sau khi xác nhận không còn exporter chạy.

CSV tốn thêm dung lượng; trong lúc export lại cần chỗ cho cả bộ cũ và bộ mới. Run/shard/cache gốc không bị sửa hoặc xóa. Các file dưới `data/` đã được Git ignore. Script mới chỉ kiểm thử trên dữ liệu tổng hợp, chưa export hai dataset thật trong lần triển khai này.

Kiểm thử script bằng dữ liệu tổng hợp:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_export_processed_csv.py
```
