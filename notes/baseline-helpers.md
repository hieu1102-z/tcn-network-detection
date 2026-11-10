# Chuẩn bị môi trường và helper baseline

Đã thực hiện bước 1 của `private/plan/baseline-notebooks.md`. Bước 2 đã có notebook Decision Tree mẫu; xem [hướng dẫn notebook](decision-tree-notebook.md). Chưa huấn luyện benchmark thật. Kiểm thử API dùng dữ liệu tổng hợp, không đọc CSV dataset.

## Môi trường đã kiểm tra

- Windows, Python 3.13.14 trong `.venv`.
- scikit-learn 1.9.1, XGBoost 3.4.1, pandas 3.0.6, NumPy 2.5.4.
- ipykernel 7.4.0, tqdm 4.70.1, joblib 1.6.0.
- `requirements.txt` khai báo dependencies trực tiếp; `requirements-baseline.lock.txt` là bản `pip freeze` sau smoke thành công, bao gồm dependencies gián tiếp của môi trường Windows/Python 3.13 này. Không coi đây là lock đa nền tảng.

Từ thư mục gốc repo, tạo môi trường trên máy mới rồi cài phiên bản đã khóa:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-baseline.lock.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m ipykernel install --prefix .venv --name tcn-baseline --display-name "Python (TCN baseline)"
.\.venv\Scripts\python.exe -m jupyter notebook
```

Chọn kernel **Python (TCN baseline)**. Kernel được đăng ký bên trong `.venv`, không sửa kernel toàn máy. Trên máy hiện tại môi trường và kernel đã được chuẩn bị; không cần tạo lại. Không pip install hoặc nâng cấp thư viện giữa các cell train.

Kiểm tra lại bằng dữ liệu tổng hợp:

```powershell
.\.venv\Scripts\python.exe scripts/check_baseline_environment.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_baseline.py -v
```

Script smoke kiểm tra fit/predict/save/load cho DT, RF, LinearSVC, KNN và XGBoost. Đây chỉ là kiểm tra kỹ thuật, không phải kết quả baseline để nộp.

## `src/baseline/data.py`

- `find_project_root(start=None)`: tìm thư mục cha có `src/` và `data/`.
- `BaselineData(root, dataset)`: đọc manifest; yêu cầu đúng dataset, target `label`, export chưa scale và `training_scope=all_train`.
- `load_split("train" | "validation")`: đối chiếu kích thước/SHA-256, header gốc, tên/thứ tự feature, dtype số, NaN/inf, số dòng và support từng lớp. Có lỗi thì dừng, không tự sửa dữ liệu.
- `load_split("test", run_test=True)`: chỉ dùng sau khi khóa lựa chọn bằng validation. Mặc định bị chặn trước khi mở file test.
- `support_table(split_data)`: counts/tỷ lệ theo thứ tự mapping. Notebook vẫn cần `display(frame.head())`, thống kê và vẽ biểu đồ.
- `data_reference()`: nguồn export và hash để lưu hồ sơ; không đọc nội dung CSV test.

Mapping là tên nhãn canonical trong manifest train sắp xếp theo tên rồi gán ID từ 0. Train/validation/test dùng cùng mapping **trong mỗi dataset**; hai dataset có hệ lớp riêng. Không chuẩn hóa lại tên nhãn hoặc tự trộn mapping giữa hai bộ.

Ví dụ sau khi thêm PROJECT_ROOT vào `sys.path` trong notebook:

```python
from src.baseline.data import BaselineData

data = BaselineData(PROJECT_ROOT, DATASET)
train = data.load_split("train")
validation = data.load_split("validation")
display(train.frame.head())
display(data.support_table(train))
# train.X và train.y được truyền trực tiếp cho estimator/Pipeline trong notebook.
```

Không có thao tác scale trong loader. SVM/KNN phải dùng Pipeline chứa StandardScaler fit chỉ trên train. Số feature/lớp lấy từ manifest; helper không hardcode 64 feature để có thể kiểm thử fixture nhỏ.

## `src/baseline/metrics.py`

- `evaluate_predictions(y_true, y_pred, label_mapping)`: nhận ID, trả `summary`, `per_class`, `confusion_counts`, `confusion_normalized`.
- Macro-Precision/Recall/F1 luôn lấy đủ các lớp mapping với `zero_division=0`; lớp thiếu support được liệt kê. Balanced accuracy là recall trung bình trên lớp có support, theo định nghĩa sklearn; khi thiếu lớp có thể khác Macro-Recall.
- FPR_BENIGN là số BENIGN bị dự đoán attack chia tổng BENIGN thật; trả `None` khi không có BENIGN.
- `predict_batches(...)`: dự đoán theo batch, trả predictions và thời gian/throughput; `show_progress=True` bật tqdm. Thời gian này gồm gọi predict và ghép kết quả, không gồm load model, đọc CSV hoặc tính metrics.
- `plot_confusion_matrix(...)`: vẽ matrix counts hoặc normalized, trả axes để notebook hiển thị/lưu hình.

Thời gian fit do notebook đo quanh `fit`. `environment_info(n_jobs=...)` ghi CPU/RAM tổng và số luồng cấu hình; peak RAM được ghi rõ chưa đo. Chưa có helper đo peak RAM.

## `src/baseline/artifacts.py`

- `create_run_directory(...)`: tạo run mới, không ghi đè run đã tồn tại; tên model/run chỉ dùng chữ, số, `_`, `-`.
- `initialize_run(...)`: ghi config, environment, data reference, label mapping và feature schema.
- `save_best_checkpoint(...)`: notebook truyền validation Macro-F1; chỉ lưu khi cải thiện, giữ checkpoint đầu nếu bằng điểm. Lưu snapshot riêng, nạp lại và so predictions trên batch cố định trước khi công bố best metadata. RF tiếp tục warm_start không làm thay đổi snapshot cũ.
- `load_best_checkpoint(run_dir)`: nạp snapshot theo `best_metadata.json` và đối chiếu metadata. Dùng hàm này khi đánh giá checkpoint đã chọn; `best_model.joblib` là bản sao tiện xuất/chia sẻ.
- `save_bundle/load_bundle/predict_bundle/verify_reload`: bundle chứa estimator hoặc Pipeline hoàn chỉnh, feature order, mapping và phiên bản môi trường. `predict_bundle` kiểm tra tên/thứ tự cột. Chỉ nạp joblib từ nguồn nhóm tin cậy.
- `append_trial(...)`: ghi trial log; timeout/failed để thiếu score, không gán score giả bằng 0. Một tiến trình ghi mỗi run.
- `save_evaluation(...)`: lưu metrics, per-class, hai confusion matrix dạng CSV và predictions. Notebook tự lưu hình dưới `figures/`. Test output cũng yêu cầu `run_test=True`.
- `write_json/write_csv`: ghi file tạm rồi atomic replace. Từng file được replace riêng; cả thư mục run không phải một transaction.

`csv_row_index` là vị trí dòng dữ liệu tính từ 0 trong CSV gốc, không phải raw row ID. Khi dự đoán một phần dữ liệu, phải truyền `csv_row_indices` đúng vị trí trong CSV. Chưa liên kết metadata shard để tạo original row ID hoặc target manifest cho TCN.

Với SVM/KNN, truyền **toàn bộ Pipeline đã fit** vào checkpoint. Bundle là model để inference; không cam kết resume epoch/solver. Không lưu thủ công CSV train trong bundle; KNN tự giữ dữ liệu theo cơ chế estimator.

## XGBoost API đã smoke trên phiên bản thực tế

Trong XGBoost 3.4.1, đặt `callbacks`/`eval_metric` trong constructor; `eval_set` nằm ở `fit`. Script smoke dùng:

```python
callbacks=[EarlyStopping(
    rounds=3, metric_name="mlogloss", data_name="validation_0",
    maximize=False, save_best=True,
)]
```

Tạo callback mới cho mỗi trial. `save_best=True` giữ booster ở round logloss tốt nhất; smoke đã kiểm tra số round bằng `best_iteration + 1`, dự đoán đúng iteration và khớp sau save/load. Notebook thật có thể dùng patience 30 theo kế hoạch.

Đây là **early stopping theo validation logloss**. Khi chọn trial bằng validation Macro-F1, ghi rõ hai tiêu chí khác nhau; không gọi đó là checkpoint có Macro-F1 tốt nhất qua mọi round. Truyền `best_iteration` thực tế vào checkpoint metadata. Helper không tự lựa chọn round hoặc cắt booster thay notebook.

## Phạm vi còn lại

Đã có notebook Decision Tree mẫu, chưa tạo bốn notebook model còn lại hoặc notebook compare. Chưa chạy train thật, chưa mở nội dung test thật và chưa sinh artifact benchmark. Smoke notebook chỉ dùng fixture cô lập trong `reports/baseline/smoke/`. Các thư mục `artifacts/baseline/`, `reports/baseline/` và `.venv/` đã được ignore; vẫn dùng `git check-ignore` khi chọn đường dẫn output mới.
