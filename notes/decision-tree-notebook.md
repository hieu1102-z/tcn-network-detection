# Notebook Decision Tree mẫu

Nguồn: `notebooks/baseline/01_decision_tree.ipynb`. Notebook có 22 cell, không chạy Dummy. Phần đọc manifest, tạo mapping nhãn, load/check CSV, EDA, khai báo estimator, fit mỗi trial và chọn best nằm trực tiếp trong notebook. Chỉ dùng `metrics.py` để tính điểm/vẽ confusion matrix/predict theo batch và `artifacts.py` để lưu/nạp kết quả. Không import `src.baseline.data`.

Trong mục 2, ba cell lần lượt kiểm tra manifest, định nghĩa các hàm đọc/check CSV và tải train/validation để hiển thị. `data` là nhóm metadata trong notebook; `data.data_reference` cung cấp metadata cho helper lưu artifact. Không đọc thư mục preprocess, không tự scale/impute/chia lại dữ liệu. Test chỉ được đọc khi mở khóa ở cell đánh giá test.

## Chạy trên dữ liệu đã export

Từ thư mục gốc repo, với môi trường đã chuẩn bị theo [baseline helpers](baseline-helpers.md):

```powershell
.\.venv\Scripts\python.exe -m jupyter notebook notebooks/baseline/01_decision_tree.ipynb
```

1. Chọn kernel **Python (TCN baseline)**.
2. Chỉnh `DATASET` thành `cicids2017` hoặc `cicddos2019` và đặt `DATA_DIR` trỏ trực tiếp tới thư mục chứa CSV và `export_manifest.json` của dataset tương ứng. Đặt `HELPER_DIR` tới thư mục chứa `metrics.py` và `artifacts.py`; có thể chép riêng hai file này ra ngoài repo. `ARTIFACTS_DIR` là nơi lưu kết quả theo `<dataset>/<model>/<run_id>/`; `NOTEBOOK_OUTPUT_DIR` là nơi gợi ý lưu notebook đã execute theo `<dataset>/notebooks/`. Dùng đường dẫn tuyệt đối để notebook chạy từ bất kỳ vị trí nào. Không còn `PROJECT_ROOT` hay bước tìm thư mục dự án.
3. Giữ `SEED=42`, `RUN_TEST=False`, `RUN_ID=None`. Mặc định một trial `max_depth=20`, `min_samples_leaf=5`, `class_weight=balanced`. Nếu đã thống nhất trước khi chạy, bỏ comment cấu hình thứ hai `max_depth=10`; tối đa hai trial.
4. Chọn **Restart Kernel → Run All**. Đây là thao tác huấn luyện thật trên toàn bộ train, không phải smoke. Không chạy các model/dataset khác cùng lúc nếu thiếu CPU/RAM. DT không hỗ trợ `n_jobs`; notebook ghi rõ estimator một luồng, `N_JOBS` chỉ giới hạn threadpool hỗ trợ.
5. Kiểm tra output và đường dẫn artifact cuối notebook. Lưu notebook đã execute bằng **Save As** vào `reports/baseline/<dataset>/notebooks/01_decision_tree.ipynb` (tạo thư mục nếu chưa có). Giữ bản nguồn gọn, không commit model hoặc output lớn.

Mỗi Run All tạo run mới dưới `ARTIFACTS_DIR/<dataset>/decision_tree/<run_id>/`. Nếu dùng ID thủ công đã tồn tại, notebook dừng thay vì ghi đè. Re-run riêng cell fit trong cùng run không được xem là một run mới; để thí nghiệm lại, dùng Restart Kernel → Run All với ID mới.

## Nội dung và artifact

- Nguồn dữ liệu, hash manifest, Python/thư viện, CPU/RAM tổng; check NaN/inf, duplicate header, thứ tự feature, dtype, 5 dòng train và describe một nhóm feature.
- Counts/tỷ lệ nhãn train/validation, biểu đồ support, bảng lớp hiếm. Bảng dtype/describe đầy đủ lưu CSV.
- Mapping từ manifest train dùng chung cho train/validation/test của dataset đó. Dữ liệu DT chưa scale; không tự impute/resplit.
- Mỗi trial DT fit một lần độc lập; log đầu/cuối, cấu hình, số dòng, thời gian, warning, Macro-F1 và Accuracy validation. Failed/timeout/interrupted được ghi rồi dừng, không gán score=0.
- Best chọn bằng validation Macro-F1 đủ lớp; bằng điểm giữ trial đầu. Giữ cây được chọn trong bộ nhớ, chỉ lưu một `best_model.joblib` sau khi tất cả trial hoàn tất. Ghi `best_metadata.json` theo định dạng `single_model_v1`, kiểm tra save/load rồi đánh giá validation lại. Không tạo thư mục `checkpoints/`. Nếu bị ngắt trước khi kết thúc vòng trial, cần chạy lại với run ID mới.
- Artifact theo kế hoạch: model/bundle, config/environment, data reference, mapping/schema, trial log, best metadata, metrics/per-class/predictions và hình confusion matrix counts/normalized. Có thêm trial curve, feature importance, bảng EDA và `run_status.json`.

Predict time gồm predict theo batch và ghép kết quả, không gồm load model/CSV/metrics. Fit time là của trial được chọn; model size là kích thước snapshot nén. Peak RAM ghi rõ chưa đo. CSV index là vị trí dòng từ 0, không phải raw row ID.

## Mở test sau khi khóa lựa chọn chung

Giữ nguyên `RUN_TEST=False` trong khi phát triển/chọn cấu hình. Khi tất cả model/TCN dự định so sánh đã chốt theo validation, với `RUN_DIR` hiện tại còn trong kernel:

1. Chạy một cell riêng `RUN_TEST = True`.
2. Chạy riêng cell trong mục **Test riêng**. Không chạy lại cell train và không refit trên train+validation.

Cell kiểm tra manifest/schema/mapping, nạp model duy nhất qua `load_selected_model` trong notebook và chỉ predict. Kết quả có metrics/per-class/predictions, confusion matrix và `test_protocol.json` ghi lúc mở test/model đã dùng qua trường `selected_model`. `config.json` giữ cấu hình lúc bắt đầu run. Không chỉnh model sau khi xem test; nếu mở sớm phải ghi phạm vi trong báo cáo.

## Smoke test bằng fixture nhỏ

```powershell
.\.venv\Scripts\python.exe scripts/smoke_decision_tree_notebook.py
```

Script chạy **chính notebook** bằng kernel mới trên fixture cô lập, không đọc CSV thật. Hai helper được chép sang thư mục riêng không có package `src.baseline` hoặc `data.py`; kernel chạy từ thư mục làm việc khác, kết quả lưu ở đường dẫn riêng. Điều này kiểm tra notebook không phụ thuộc cấu trúc repo. Script xóa output chỉ trên bản sao smoke trong bộ nhớ, giữ nguyên cấu hình và output của notebook nguồn. `nbformat`, `nbclient` và `threadpoolctl` có trong requirements.

Ba tình huống:

1. CICIDS2017 synthetic, một trial, `RUN_TEST=False`, cố ý không có file `tests.csv`.
2. Cùng fixture, hai trial và mở test synthetic; xác nhận chỉ lưu một model, không tạo Dummy/checkpoints, chọn best đúng tie-break, nạp lại khớp và không refit trong cell test.
3. CICDDoS2019 synthetic, một trial, test vẫn thiếu; kiểm tra đổi `DATASET`.

Script đối chiếu best metadata với trial log, prediction với bundle nạp lại, metric và các artifact/hình bắt buộc. Notebook đã execute và fixture/artifact được giữ dưới `reports/baseline/smoke/dt-<id>/`; đây là **kết quả kỹ thuật tổng hợp, không dùng làm kết quả baseline**. Thư mục này đã được ignore và tách khỏi artifact benchmark thật.

Kiểm tra thay đổi cấu trúc notebook dùng dữ liệu synthetic; kết quả này không thay thế benchmark thật. Template này là cơ sở để hai thành viên thống nhất trước khi tạo RF, XGBoost, SVM, KNN và compare.

## Artifact cũ và helper dữ liệu

### Chia sẻ kết quả cuối với team

Đặt `RUN_ID = "FINAL"` (chuỗi có dấu ngoặc kép) trước khi chạy. Artifact được lưu riêng tại `ARTIFACTS_DIR/<dataset>/decision_tree/FINAL/`, gồm model, metadata, metrics, predictions và hình như run thường. Với `ARTIFACTS_DIR` mặc định trong repo là `artifacts/baseline`, Git bỏ qua các run thử nghiệm nhưng cho phép commit toàn bộ thư mục `FINAL`. Nếu dùng đường dẫn ngoài repo, cần chép kết quả vào đường dẫn FINAL trong repo để chia sẻ bằng Git.

`FINAL` là tên run đã chốt, không tự bật test và không tự commit/push. Nếu thư mục đã tồn tại, notebook dừng để tránh ghi đè; giữ hoặc chuyển bản cũ ra nơi lưu trữ trước khi tạo FINAL mới. Chỉ đưa kết quả của run hoàn tất vào commit; kiểm tra `run_status.json` và các metrics cần dùng. Khi đã chốt lựa chọn chung, có thể bật test và chạy riêng cell test với run FINAL hiện tại.

Ví dụ sau khi chạy hoàn tất từ thư mục gốc repo:

```powershell
git add -- artifacts/baseline/cicddos2019/decision_tree/FINAL
git diff --cached --stat
git commit -m "results(baseline): add final CICDDoS2019 Decision Tree results"
git push origin model
```

Không cần xóa artifact cũ để chạy notebook mới. Giữ `RUN_ID=None` hoặc đặt ID mới, rồi Restart Kernel → Run All. Có thể giữ run cũ để đối chiếu; notebook mới không dùng lại cache Dummy. Chỉ dọn các run không cần sau khi đã lưu kết quả muốn giữ. Không xóa thư mục dữ liệu processed để chạy lại model.

Run mới dùng `single_model_v1`; metadata run cũ tham chiếu snapshot vẫn được nạp bằng helper `load_best_checkpoint` cũ. Không áp dụng `load_selected_model` của notebook mới cho run cũ. Các hàm checkpoint cũ trong helper được giữ để tương thích, nhưng notebook Decision Tree không gọi chúng nữa.

`src/baseline/data.py` đã được xóa khỏi repo. `tests/test_baseline.py` kiểm tra chính các cell đọc manifest/CSV của notebook trên dữ liệu giả lập, không sao chép loader sang file khác. Script smoke dùng pandas đọc CSV fixture độc lập và mapping đã biết để đối chiếu predictions/metrics. Notebook vẫn chỉ cần hai helper `metrics.py` và `artifacts.py`.
