# Notebook Linear SVM và KNN

Hai notebook `notebooks/baseline/04_svm.ipynb` và `05_knn.ipynb` dựa trên Decision Tree, giữ phần đọc/check CSV trực tiếp trong notebook, chỉ dùng hai helper `metrics.py` và `artifacts.py`. Không cần `PROJECT_ROOT` hoặc `data.py`. Không chạy Dummy hoặc lưu checkpoint trung gian.

## Chạy notebook

1. Chọn kernel **Python (TCN baseline)**.
2. Sửa `DATASET` và `DATA_DIR` cùng bộ: `cicids2017` hoặc `cicddos2019`. Mặc định là CICDDoS2019. Sửa `HELPER_DIR`, `ARTIFACTS_DIR`, `NOTEBOOK_OUTPUT_DIR` nếu cần. Đường dẫn tương đối tính từ thư mục làm việc của kernel; nếu không đúng thì dùng đường dẫn tuyệt đối `Path(r"D:\...")`.
3. Khóa danh sách `TRIAL_CONFIGS` trước khi chạy. Mặc định một trial; có thể bỏ comment trial thứ hai. Dùng toàn bộ train, không giảm riêng số mẫu cho model khó.
4. Giữ `RUN_TEST=False`, chạy **Restart Kernel → Run All**. Xem bảng trial, model được chọn, validation metrics và confusion matrix.
5. Sau khi chốt các baseline và TCN theo protocol chung, đặt `RUN_TEST=True` rồi chạy riêng cell đánh giá test với `RUN_DIR` hiện tại. Không chạy lại cell fit để mở test.
6. Save As bản đã execute vào đường dẫn được in ở cell cuối, một bản cho mỗi dataset/model.

## Cấu hình và khác biệt

| Tham số | Linear SVM | KNN |
| --- | --- | --- |
| Pipeline | StandardScaler + LinearSVC | StandardScaler + KNeighborsClassifier |
| Trial mặc định | C=1, class_weight=balanced | k=5, weights=distance, p=2 |
| Trial bổ sung | C=0.1, class_weight=balanced | k=11, weights=distance, p=2 |
| Tham số cố định | dual=auto, max_iter=10000, tol=1e-3, random_state=SEED | algorithm=brute, metric=minkowski; p=2 là Euclidean |
| Tiến trình | Bắt đầu/kết thúc fit, n_iter trong trials.csv; predict theo số mẫu | Fit/index dữ liệu, predict theo số mẫu |
| Luồng | N_JOBS giới hạn threadpool; LinearSVC không có n_jobs | N_JOBS giới hạn threadpool và worker estimator |

Scaler chỉ fit trên train trong mỗi trial. Validation/test gọi predict trên toàn bộ Pipeline; không fit scaler lần nữa. SVM class_weight được tính từ y_train; không đọc file class weight của preprocess. KNN distance weighting là trọng số khoảng cách láng giềng, không phải class weighting. KNN không dùng seed vì thuật toán này không lấy mẫu ngẫu nhiên.

LinearSVC chưa hội tụ sẽ ghi warning, n_iter, thời gian fit và trạng thái failed vào artifact rồi dừng; không lưu model chưa hội tụ hoặc gán score giả. Xem log, tăng SVM_MAX_ITER nếu cần rồi chạy run mới, trước khi chốt model. Không tự tăng iteration hoặc thay cấu hình theo test. Fit time gồm cả scaler và classifier; không có tiến độ phần trăm fit hoặc epoch giả.

Ngày 11/11/2026, run CICDDoS2019 `20261111T020126Z-78e354fc` với C=1, class_weight=balanced, max_iter=10000 và tol=1e-4 chạm giới hạn 10000 iteration nhưng chưa hội tụ, sau khoảng 52 phút 28 giây fit. Notebook được đổi sang `SVM_TOL = 1e-3` để nới điều kiện dừng; đây là tăng tolerance, không phải tăng độ chính xác tối ưu. Cấu hình mới có thể kết thúc sớm hơn và cho trọng số/metrics khác; chưa bảo đảm hội tụ hoặc cải thiện kết quả.

Chạy lại bằng run ID mới, giữ `RUN_TEST=False`, kiểm tra `converged`/`n_iter` trong `trials.csv` và kết quả validation trước khi chốt. Notebook tự lưu tolerance thực tế vào `config.json` của run mới. Giữ nguyên artifact run cũ để lưu lịch sử; không coi việc sửa cấu hình là bằng chứng model đã hội tụ.

KNN chủ yếu tốn thời gian lúc predict, model lưu có thể lớn vì giữ dữ liệu train đã scale. Batch mặc định 1024 mẫu giúp giới hạn bộ nhớ tạm khi predict; không làm giảm tập validation/test. Chưa đo peak RAM. Không so tốc độ giữa hai máy khác nhau như benchmark công bằng.

## Lưu kết quả

Chọn trial có **validation Macro-F1 trên đủ lớp mapping** cao nhất; bằng điểm giữ trial đầu. Sau khi mọi trial hoàn tất, lưu duy nhất toàn bộ Pipeline vào:

```text
ARTIFACTS_DIR/<dataset>/svm/<run_id>/best_model.joblib
ARTIFACTS_DIR/<dataset>/knn/<run_id>/best_model.joblib
```

Đi kèm best_metadata, config, environment, manifest/hash, schema/mapping, trial log, validation metrics/per-class/predictions, confusion matrices và figures. Kiểm tra dự đoán khớp trước/sau save-load; bước đánh giá nạp lại model từ đĩa. Test output chỉ có khi mở test. Không tạo feature importance kiểu cây cho SVM/KNN.

`RUN_ID=None` sinh run mới. `RUN_ID="FINAL"` tạo artifact riêng được phép commit/share nếu lưu trong `artifacts/baseline` của repo. Run đã tồn tại bị từ chối, không ghi đè. Kiểm tra kích thước model KNN trước khi đưa lên Git; file lớn có thể cần kênh chia sẻ khác. Không tự commit hoặc push artifact.

## Kiểm tra kỹ thuật bằng dữ liệu tổng hợp

Từ thư mục gốc repo:

```powershell
.\.venv\Scripts\python.exe scripts/smoke_decision_tree_notebook.py --model svm
.\.venv\Scripts\python.exe scripts/smoke_decision_tree_notebook.py --model knn
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_baseline.py -v
```

Script giữ tên cũ để lệnh kiểm tra Decision Tree trước đây vẫn dùng được. Mỗi model được execute bằng kernel mới trong ba tình huống: CICIDS2017 khóa test/một trial, CICIDS2017 mở test/hai trial, CICDDoS2019 khóa test/một trial. Các tình huống khóa test không có tests.csv trên đĩa. Kiểm tra scaler chỉ học train, chọn trial đúng, lưu một Pipeline, dự đoán khớp sau reload và kết quả CSV. SVM có thêm tình huống max_iter=1 để kiểm tra xử lý chưa hội tụ. Chỉ dùng fixture tổng hợp cô lập trong reports/baseline/smoke; đây không phải kết quả benchmark thật.
