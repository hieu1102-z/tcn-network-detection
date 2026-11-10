# Notebook Decision Tree mẫu

Nguồn: `notebooks/baseline/01_decision_tree.ipynb`. Notebook có 22 cell, dùng ba helper trong `src/baseline/`; phần khai báo estimator, fit mỗi trial, chọn best và đánh giá nằm trực tiếp trong notebook. Bản nguồn không kèm output.

## Chạy trên dữ liệu đã export

Từ thư mục gốc repo, với môi trường đã chuẩn bị theo [baseline helpers](baseline-helpers.md):

```powershell
.\.venv\Scripts\python.exe -m jupyter notebook notebooks/baseline/01_decision_tree.ipynb
```

1. Chọn kernel **Python (TCN baseline)**.
2. Chỉnh `DATASET` thành `cicids2017` hoặc `cicddos2019`; mỗi lần chạy chỉ dùng một dataset. `PROJECT_ROOT=None` tự tìm thư mục cha có `src/` và `data/`; nếu cần, đặt đường dẫn theo máy của bạn.
3. Giữ `SEED=42`, `RUN_TEST=False`, `RUN_ID=None`. Mặc định một trial `max_depth=20`, `min_samples_leaf=5`, `class_weight=balanced`. Nếu đã thống nhất trước khi chạy, bỏ comment cấu hình thứ hai `max_depth=10`; tối đa hai trial.
4. Chọn **Restart Kernel → Run All**. Đây là thao tác huấn luyện thật trên toàn bộ train, không phải smoke. Không chạy các model/dataset khác cùng lúc nếu thiếu CPU/RAM. DT không hỗ trợ `n_jobs`; notebook ghi rõ estimator một luồng, `N_JOBS` chỉ giới hạn threadpool hỗ trợ.
5. Kiểm tra output và đường dẫn artifact cuối notebook. Lưu notebook đã execute bằng **Save As** vào `reports/baseline/<dataset>/notebooks/01_decision_tree.ipynb` (tạo thư mục nếu chưa có). Giữ bản nguồn gọn, không commit model hoặc output lớn.

Mỗi Run All tạo run mới dưới `artifacts/baseline/<dataset>/decision_tree/<run_id>/`. Nếu dùng ID thủ công đã tồn tại, notebook dừng thay vì ghi đè. Re-run riêng cell fit trong cùng run không được xem là một run mới; để thí nghiệm lại, dùng Restart Kernel → Run All với ID mới.

## Nội dung và artifact

- Nguồn dữ liệu, hash manifest, Python/thư viện, CPU/RAM tổng; check NaN/inf, duplicate header, thứ tự feature, dtype, 5 dòng train và describe một nhóm feature.
- Counts/tỷ lệ nhãn train/validation, biểu đồ support, bảng lớp hiếm. Bảng dtype/describe đầy đủ lưu CSV.
- Mapping từ manifest train dùng chung cho train/validation/test của dataset đó. Dữ liệu DT chưa scale; không tự impute/resplit.
- Dummy most_frequent được lưu một lần cho mỗi dataset/manifest tại `artifacts/baseline/<dataset>/dummy/manifest-<sha256>/`. Chạy sau dùng lại cache có `completed.json`; cache dở dang báo lỗi để kiểm tra riêng. Thời gian cache thuộc môi trường của lần tạo, không phải đo lại ở máy hiện tại.
- Mỗi trial DT fit một lần độc lập; log đầu/cuối, cấu hình, số dòng, thời gian, warning, Macro-F1 và Accuracy validation. Failed/timeout/interrupted được ghi rồi dừng, không gán score=0.
- Best chọn bằng validation Macro-F1 đủ lớp; bằng điểm giữ trial đầu. Snapshot lưu trên đĩa và kiểm tra prediction sau nạp lại. Cuối vòng trial, nạp best từ metadata rồi đánh giá validation lại.
- Artifact theo kế hoạch: model/bundle, config/environment, data reference, mapping/schema, trial log, best metadata, metrics/per-class/predictions và hình confusion matrix counts/normalized. Có thêm trial curve, feature importance, bảng EDA và `run_status.json`.

Predict time gồm predict theo batch và ghép kết quả, không gồm load model/CSV/metrics. Fit time là của trial được chọn; model size là kích thước snapshot nén. Peak RAM ghi rõ chưa đo. CSV index là vị trí dòng từ 0, không phải raw row ID.

## Mở test sau khi khóa lựa chọn chung

Giữ nguyên `RUN_TEST=False` trong khi phát triển/chọn cấu hình. Khi tất cả model/TCN dự định so sánh đã chốt theo validation, với `RUN_DIR` hiện tại còn trong kernel:

1. Chạy một cell riêng `RUN_TEST = True`.
2. Chạy riêng cell trong mục **Test riêng**. Không chạy lại cell train và không refit trên train+validation.

Cell kiểm tra manifest/schema/mapping, nạp best checkpoint và chỉ predict. Kết quả có metrics/per-class/predictions, confusion matrix và `test_protocol.json` ghi lúc mở test/checkpoint đã dùng. `config.json` giữ cấu hình lúc bắt đầu run. Không chỉnh model sau khi xem test; nếu mở sớm phải ghi phạm vi trong báo cáo.

## Smoke test bằng fixture nhỏ

```powershell
.\.venv\Scripts\python.exe scripts/smoke_decision_tree_notebook.py
```

Script chạy **chính notebook** bằng kernel mới trên fixture cô lập, không đọc CSV thật. `nbformat`, `nbclient` và `threadpoolctl` đã được khai báo trực tiếp trong requirements; chúng có sẵn trong môi trường đã khóa ở bước 1.

Ba tình huống:

1. CICIDS2017 synthetic, một trial, `RUN_TEST=False`, cố ý không có file `tests.csv`.
2. Cùng fixture, hai trial và mở test synthetic; xác nhận dùng lại Dummy, chọn best đúng tie-break, nạp lại khớp và không refit trong cell test.
3. CICDDoS2019 synthetic, một trial, test vẫn thiếu; kiểm tra đổi `DATASET`.

Script đối chiếu best metadata với trial log, prediction với bundle nạp lại, metric và các artifact/hình bắt buộc. Notebook đã execute và fixture/artifact được giữ dưới `reports/baseline/smoke/dt-<id>/`; đây là **kết quả kỹ thuật tổng hợp, không dùng làm kết quả baseline**. Thư mục này đã được ignore và tách khỏi artifact benchmark thật.

Chưa chạy Decision Tree trên CSV thật. Template này là cơ sở để hai thành viên xem và thống nhất trước khi tạo RF, XGBoost, SVM, KNN và compare.
