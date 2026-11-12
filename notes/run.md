# Hướng dẫn chạy dự án

Chạy PowerShell tại thư mục gốc dự án. Nếu máy bạn đặt dự án ở nơi khác, đổi đường dẫn ở lệnh đầu tiên.

## 1. Chuẩn bị

```powershell
Set-Location "D:\_Code\ATTT\tcn-network-detection"
```

Cài Python 3.11 trở lên. Nếu chưa có môi trường `.venv`, tạo và cài dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Đặt CSV raw trực tiếp trong hai thư mục, không đặt trong thư mục con và không trộn CSV đã preprocess:

```text
data\raw\cicids2017\     # 8 CSV, 2.830.743 dòng trong bản dữ liệu của nhóm
data\raw\cicddos2019\    # 11 CSV, 50.063.112 dòng trong bản dữ liệu của nhóm
```

Dùng cùng phiên bản mã nguồn và cùng các file raw để tái lập dữ liệu. Các lệnh gọi Python trong `.venv`, không cần activate. Chạy lần lượt hai dataset; chuẩn bị dung lượng cho SQLite EDA, cache, shard và CSV xuất thêm. Không cần chạy audit độc lập.

Thứ tự: **chuẩn bị → EDA → preprocess → kiểm tra → export CSV → huấn luyện baseline → TCN → đánh giá/báo cáo**. Các bước đã có script được hướng dẫn dưới đây; phần huấn luyện và đánh giá sẽ bổ sung lệnh khi triển khai.

## 2. Chạy EDA

Chạy từ thư mục gốc dự án sau khi chuẩn bị raw và môi trường ở mục 1:

```powershell
.\.venv\Scripts\python.exe src/eda-cicddos2019.py --row 0 --chunk 100000 --sample-size 200000 --plot-sample 10000 --label-sample-size 2000 --seed 42 --all

.\.venv\Scripts\python.exe src\eda-cicids2017.py --row 0 --chunk 50000 --sample-size 200000 --plot-sample 10000 --label-sample-size 2000 --seed 42 --all --encoding cp1252
```

| Tham số | Ý nghĩa |
| --- | --- |
| `--row 0` | Quét toàn bộ dòng mỗi CSV |
| `--chunk 100000` | Đọc 100.000 dòng mỗi batch |
| `--sample-size 200000` | Mẫu tổng quan tối đa 200.000 dòng xuyên các file, không phải benchmark để train |
| `--plot-sample 10000` | Giới hạn mẫu dùng vẽ scatter/pairplot |
| `--label-sample-size 2000` | Mẫu phân tầng tối đa 2.000 dòng mỗi nhãn |
| `--seed 42` | Seed mẫu tổng quan; mẫu phân tầng dùng seed 43 |
| `--all` | Tạo báo cáo tổng hợp dataset, kiểm tra duplicate liên file |
| `--encoding utf-8-sig` | Encoding cho CICIDS2017; không sửa ký tự nhãn đã hỏng trong raw |

Lần chạy thành công kết thúc bằng thông báo đã ghi `eda_report.md`. Với bản raw của nhóm, đối chiếu 11 CSV/50.063.112 dòng CICDDoS2019 và 8 CSV/2.830.743 dòng CICIDS2017. Nếu khác, kiểm tra phiên bản/phạm vi dữ liệu trước khi tiếp tục.

Đọc kết quả:

- `reports/cicddos2019/eda/all/eda_report.md`.
- `reports/cicids2017/eda/all/eda_report.md`.
- Mỗi thư mục có `quality_decisions.md`, `tables/` và `figures/`; giữ cùng nhau để liên kết hoạt động.
- `docs/report.md` là báo cáo tổng hợp của dự án.

Counts, missing/inf, mean/std/min/max hữu hạn và kiểm tra duplicate được tính trên phạm vi quét. Median/phân vị, tương quan và hình dùng mẫu; xem `tables/sample_support.csv` để biết support lớp hiếm. Mẫu EDA không phải dữ liệu train/validation/test.

Hai lệnh ghi đè báo cáo cùng tên; thử cấu hình khác thì dùng `--output-dir` riêng. Chunk giới hạn RAM nhưng SQLite kiểm tra duplicate vẫn tốn đĩa. Chạy lần lượt, kiểm tra dung lượng; không đưa SQLite hoặc `eda-chunks-*` vào Git. Nếu đã có EDA đúng bản raw, có thể chuyển thẳng sang preprocess, không bắt buộc chạy lại.

## 3. Chạy preprocess

Cấu hình đã chốt: benchmark khoảng **200.000 dòng mỗi dataset**, chia theo nhóm khoảng **70% train / 15% validation / 15% test**, dùng toàn bộ train. Lớp dưới ngưỡng giữ toàn bộ dòng hợp lệ.

| Dataset | Giới hạn dòng hợp lệ/lớp | Tổng dự kiến tối đa theo EDA |
| --- | ---: | ---: |
| CICIDS2017 | 40.000 | 199.616 |
| CICDDoS2019 | 16.630 | 199.999 |

### CICIDS2017

```powershell
.\.venv\Scripts\python.exe src/preprocess.py --dataset cicids2017 --all-rows --max-rows-per-class 40000 --train-budget all --chunk 10000 --seed 42
```

### CICDDoS2019

```powershell
.\.venv\Scripts\python.exe src/preprocess.py --dataset cicddos2019 --all-rows --max-rows-per-class 16630 --train-budget all --chunk 10000 --seed 42
```

Không bỏ `--train-budget all`: nếu bỏ, mặc định chỉ chọn khoảng 50.000 dòng train. `--all-rows` vẫn quét toàn raw để chọn mẫu; `--chunk` chỉ giới hạn batch đọc. Tổng dòng sau cleaning và tỷ lệ split có thể lệch vì giữ nguyên nhóm predictor. Mỗi dataset dự kiến khoảng 140.000 train, 30.000 validation và 30.000 test; dùng counts trong report làm số chính thức.

## 4. Xác nhận run preprocess hoàn tất

Lệnh thành công in:

```text
Saved preprocessing run: data\processed\<dataset>\preprocess-<timestamp>-<id>
```

Ghi lại **đúng đường dẫn mới in trong log** cho từng dataset. Trong thư mục đó kiểm tra:

- Có `COMPLETED` và `preprocessing_report.json` có `passed: true`.
- `training_scope` là `all_train`; `fit_rows` bằng `split_rows.train`.
- `exported_rows` bằng `split_rows` cho cả ba tập.
- `split_support.csv` có support từng lớp trong train, validation và test. Không tự chuyển sang `--rare-class-policy train-only` để bỏ qua lỗi coverage.

Nếu lệnh lỗi hoặc không có `COMPLETED`, chưa dùng run đó để train/export. Giữ run cũ đến khi bản mới được kiểm tra xong.

## 5. Xuất ba CSV ở đường dẫn cố định

Chờ preprocess hoàn tất. Thay hai đường dẫn ví dụ dưới đây bằng **run mới của bạn**; không dùng nguyên phần `<timestamp>-<id>`:

```powershell
$cicidsRun = "D:\_Code\ATTT\tcn-network-detection\data\processed\cicids2017\preprocess-<timestamp>-<id>"
$cicddosRun = "D:\_Code\ATTT\tcn-network-detection\data\processed\cicddos2019\preprocess-<timestamp>-<id>"

.\.venv\Scripts\python.exe src/export_processed_csv.py --run-dir "$cicidsRun"
.\.venv\Scripts\python.exe src/export_processed_csv.py --run-dir "$cicddosRun"
```

Đợi mỗi lệnh in `Verified` cho cả ba CSV và kết thúc bằng `Saved CSV export`. Script kiểm tra file tạm trước khi thay CSV cũ. Không export khi đồng đội đang đọc CSV; nếu export thất bại, chưa bắt đầu train, xử lý lỗi rồi chạy lại để hoàn tất cả bộ.

Đầu ra để sử dụng và nộp bài:

```text
data\processed\
├── cicids2017\
│   ├── train.csv
│   ├── validate.csv
│   ├── tests.csv
│   └── export_manifest.json
└── cicddos2019\
    ├── train.csv
    ├── validate.csv
    ├── tests.csv
    └── export_manifest.json
```

Các thư mục `preprocess-*` và `benchmark-*` vẫn được giữ để truy vết/tái sử dụng. CSV có các cột feature và cột cuối `label`, không có cột index. Feature đã impute/encode nhưng **chưa scale**.

## 6. Dùng chung dữ liệu trong nhóm

- Chốt export một lần rồi chia sẻ cùng ba CSV và `export_manifest.json`; đối chiếu SHA-256 trong manifest để xác nhận cùng bản dữ liệu. Các file dưới `data/` không được Git đồng bộ.
- Đọc `train.csv` để học, `validate.csv` để chọn cấu hình, `tests.csv` để đánh giá cuối sau khi khóa cấu hình. Tách `label` làm y; các cột còn lại làm X.
- SVM/KNN cần scaler: dùng transformer của đúng run nguồn hoặc fit scaler chỉ trên train rồi transform validation/test. Không fit trên validation/test.
- Không ghi đè CSV khi hai thành viên đang train. Các mô hình trong cùng dataset phải dùng cùng dữ liệu.
- Khi báo cáo, ghi rõ benchmark giới hạn theo lớp, khác phân bố raw; không xem đây là temporal holdout hoặc dùng thứ tự CSV để tạo chuỗi TCN.

## 7. Huấn luyện, đánh giá và báo cáo

Đã chuẩn bị môi trường, helper baseline trong `src/baseline/` và notebook Decision Tree mẫu. Hướng dẫn kernel, phiên bản đã khóa và API helper: [baseline helpers](baseline-helpers.md). Cách chạy notebook và smoke test: [Decision Tree](decision-tree-notebook.md). Chưa chạy baseline trên dữ liệu thật.

Mở notebook từ thư mục gốc repo:

```powershell
.\.venv\Scripts\python.exe -m jupyter notebook notebooks/baseline/01_decision_tree.ipynb
```

Chọn kernel **Python (TCN baseline)**, chỉnh `DATASET`, giữ `RUN_TEST=False` rồi **Restart Kernel → Run All** khi thực sự muốn huấn luyện dataset đó. CSV phải có sẵn ở `data/processed/<dataset>/`; notebook dùng toàn bộ train/validation và tạo run mới dưới `artifacts/baseline/<dataset>/decision_tree/`.

Kiểm tra notebook bằng fixture tổng hợp trước khi train thật:

```powershell
.\.venv\Scripts\python.exe scripts/smoke_decision_tree_notebook.py
```

Chưa có notebook RF/XGBoost/SVM/KNN/compare hoặc script train/evaluate TCN. Các bước còn lại:

1. Train DT, RF, XGBoost, SVM và KNN trên cùng train IDs; chọn cấu hình bằng validation.
2. Xác minh metadata và tạo chuỗi hợp lệ trước khi train TCN; không ghép flow từ thứ tự CSV benchmark ngẫu nhiên.
3. Khóa cấu hình rồi đánh giá test; lưu metrics từng lớp, macro-F1, confusion matrix và thời gian/tài nguyên. Lập bảng riêng cho mỗi dataset.

Kế hoạch chi tiết: [baseline](../private/plan/baseline.md), [TCN](../private/plan/tcn.md), [đánh giá](../private/plan/evaluation.md).

## 8. Kiểm thử mã nguồn (tùy chọn)

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

Kiểm thử dùng dữ liệu tổng hợp, không thay thế việc kiểm tra report của run thật. Riêng kiểm thử EDA theo nhãn có thể chạy bằng:

```powershell
.\.venv\Scripts\python.exe tests/test_eda_labels.py
```
