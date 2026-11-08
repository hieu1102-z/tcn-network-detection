# Giai đoạn 4 — Huấn luyện và đánh giá baseline

## 1. Mục tiêu, input và output

**Mục tiêu:** xây baseline đủ mạnh và có thể tái lập để xác định TCN có mang lại cải thiện thực tế hay không.

**Input:** train/validation/test đã khóa, flow-only features, history features, target IDs, mapping nhãn và preprocessing của giai đoạn 3.

**Output cho mỗi run:** cấu hình, seed, phiên bản thư viện, model, tuning log, validation metrics, test predictions và tài nguyên. Chỉ xuất test metrics sau khi khóa lựa chọn theo tài liệu 06.

## 2. Danh sách mô hình

| Model | Mục đích | Preprocessing và mất cân bằng |
| --- | --- | --- |
| DummyClassifier | Mốc đo độ khó và mất cân bằng | `most_frequent` và/hoặc `stratified`; không thay năm baseline chính |
| Decision Tree — DT | Quy tắc đơn giản, dễ phân tích | Imputation; thử `class_weight=None/balanced` |
| Random Forest — RF | Ensemble phi tuyến mạnh | Imputation; `balanced`/`balanced_subsample` hoặc không weight |
| XGBoost | Boosted trees cho feature bảng | Imputation; tuning `scale_pos_weight` cho nhị phân |
| SVM | Đối chứng margin-based | Imputation, scaling; `class_weight` |
| KNN | Đối chứng khoảng cách | Imputation, scaling; `weights=uniform/distance` |

Triển khai cả flow-only và history track cho năm model để so với TCN. Không loại RF/XGBoost vì điểm cao khiến TCN khó vượt.

## 3. Không gian tuning khởi đầu

Phạm vi huấn luyện chính là đa lớp gồm BENIGN và các loại tấn công; chạy binary như đối chứng khởi đầu. DT/RF/KNN dùng trực tiếp y đa lớp; SVM ghi rõ one-vs-rest/one-vs-one và API score; XGBoost dùng objective đa lớp như `multi:softprob`, `num_class=K`, sample weight theo lớp train. `scale_pos_weight` ở phần dưới chỉ dành cho binary, không thay class weighting đa lớp. Nếu thử LightGBM/CNN 1D/MLP, ghi là baseline bổ sung, không thay năm mô hình trong mục 2.9.

| Model | Các tham số đề xuất |
| --- | --- |
| DT | max_depth ∈ {5, 10, 20, None}; min_samples_leaf ∈ {1, 5, 20, 100}; criterion ∈ {gini, entropy} |
| RF | n_estimators ∈ {200, 500}; max_depth ∈ {10, 20, None}; min_samples_leaf ∈ {1, 5, 20}; max_features ∈ {sqrt, 0.5} |
| XGBoost | n_estimators tối đa 2000 có early stopping; max_depth ∈ {3, 6, 10}; learning_rate ∈ {0.02, 0.05, 0.1}; subsample/colsample_bytree ∈ {0.7, 1.0}; min_child_weight ∈ {1, 5, 20}; reg_lambda ∈ {1, 5, 10} |
| SVM-RBF | C ∈ {0.1, 1, 10, 100}; gamma ∈ {scale, 0.001, 0.01, 0.1}; class_weight ∈ {None, balanced} |
| KNN | n_neighbors ∈ {3, 5, 11, 21, 51}; weights ∈ {uniform, distance}; p ∈ {1, 2} |

Đây là miền khảo sát, không phải yêu cầu chạy toàn bộ tích Descartes. Mốc **30 cấu hình/model/track/dataset**, **4 giờ** và **5 seed** là khuyến nghị nghiên cứu, không phải yêu cầu thầy quy định. Chốt ngân sách thực tế sau smoke run, trước thực nghiệm chính; ghi trials hoàn thành, thời gian và phần cứng. Áp dụng nhất quán giữa các đối thủ.

Với binary XGBoost, thử `scale_pos_weight` quanh 1 và `n_negative/n_positive` trên train. ATTACK có thể là lớp đa số nên tỷ lệ này nhỏ hơn 1 là hợp lệ. Không mặc nhiên giả định positive luôn là lớp thiểu số, không nhân thêm sample weight cùng ý nghĩa mà không kiểm tra.

## 4. Quy trình thực hiện

1. Khóa file IDs, features và metric chính; kiểm tra cùng target IDs giữa flow-only/history/TCN.
2. Chạy DummyClassifier và một cấu hình nhanh của mỗi model để kiểm tra pipeline. Không dùng điểm smoke run trên test.
3. Tuning trên train/validation. Khi cần CV, dùng các fold temporal/group bên trong train, không StratifiedKFold theo row cho chuỗi tương quan. Fit imputer/scaler lại trong từng fold bằng Pipeline.
4. Early stopping XGBoost dùng validation; ghi `best_iteration` và API/version thực tế. Không early stopping bằng test.
5. SVM có thể xuất `decision_function` để tính AP/ROC-AUC; không bắt buộc probability calibration. Nếu cần xác suất chuẩn, calibration chỉ dùng fold train, giữ validation cho chọn ngưỡng/mô hình.
6. Đa lớp dự đoán bằng argmax theo mapping score columns; không tuning một binary threshold thay cho phân loại đa lớp. Binary chọn threshold bằng validation theo tài liệu 06; ghi score type, SVM score không mặc định ngưỡng 0,5.
7. Chọn cấu hình mỗi model/track bằng validation Macro-F1. Khi điểm hòa trong 0,001, ưu tiên FPR thấp hơn, sau đó thời gian suy luận thấp hơn; quy tắc khóa trước.
8. Chọn baseline mạnh nhất **bằng validation** trong tất cả model/track. Đồng thời vẫn công bố kết quả từng baseline để người đọc kiểm tra.
9. Huấn luyện lại với 5 seed cố định `{13, 42, 2026, 3407, 9999}` trên cùng split; không chọn seed có test tốt nhất. KNN/SVM có thể không thay đổi theo seed; ghi đúng tính xác định thay vì tạo biến thiên giả.
10. Sau khi khóa toàn bộ nghiên cứu, chạy test và lưu dự đoán để so sánh ghép cặp.

## 5. Quy mô lớn: SVM và KNN

SVM-RBF và KNN có thể tốn bộ nhớ/thời gian ở quy mô flow rất lớn. Đo chi phí trên mẫu train trước; không đợi hết RAM mới thay protocol.

- Nếu dùng LinearSVC vì RBF quá đắt, ghi model là **LinearSVC**, không gọi chung là kết quả RBF-SVM.
- Nếu cần giới hạn train để chạy đủ model: tạo track budgeted riêng với cùng train subset/row IDs cho **mọi baseline và TCN**, và giữ test chính cố định. Lấy mẫu theo các segment train liên tục để bảo toàn lịch sử, kiểm tra coverage và mất cân bằng.
- Full-data track giữ RF/XGBoost/TCN nếu khả thi; model không chạy được ghi OOM/timeout và thông số, không điền điểm 0 hoặc so như đã hoàn thành.
- Không tuyên bố thắng đủ năm baseline trên full-data nếu SVM/KNN chỉ dùng train subset còn TCN dùng toàn train.

## 6. File dự đoán và log

```text
run_config.json            # dataset/split/features hash, model, track, params, seed
environment.txt            # Python, thư viện, CPU/GPU/RAM, threads
tuning_trials.csv          # params, validation metrics, thời gian, trạng thái lỗi
model.pkl hoặc model.json  # Định dạng tùy mô hình
validation_metrics.json
test_predictions.parquet   # target_row_id, y_true, score_attack, y_pred, seed, run_id
test_metrics.json
resource_usage.json        # fit time, inference time, RAM/VRAM, model bytes
```

Metadata nhóm/block phục vụ bootstrap có thể lưu trong manifest và join bằng target_row_id. Hash model/config phải gắn với dự đoán; không chỉ giữ ảnh confusion matrix.

Với đa lớp, thay `score_attack` bằng K score columns có tên/thứ tự lớp rõ ràng, kèm `task=multiclass`, mapping hash. Lưu Precision/Recall/F1/support từng lớp và confusion matrix K×K. Có thể suy ra attack-vs-benign từ đa lớp để đo FPR vận hành, nhưng không dùng bảng nhị phân đó thay bảng đa lớp.

## 7. Thang đo và nghiệm thu

- Bắt buộc: Macro-F1, F1/Precision/Recall từng lớp, balanced accuracy, FPR, confusion matrix và support.
- Bổ sung: Accuracy, weighted-F1, AP_ATTACK, AP_BENIGN, ROC-AUC, latency, throughput và train time.
- Có đủ năm model hoặc lý do thất bại cùng track budgeted công bằng để so sánh đầy đủ.
- Cùng split và flow đích; mọi trial có log, không cherry-pick seed.
- Baseline mạnh nhất được chọn bằng validation và có history features; không dùng kết quả mặc định chưa tuning làm đối thủ duy nhất.

## 8. Công cụ cần bổ sung

`requirements.txt` hiện đã có scikit-learn nhưng chưa có xgboost. Bước triển khai cần pin phiên bản môi trường sau khi kiểm tra tương thích; tài liệu không tự sửa dependencies hoặc giả định có script train. Không đưa một lệnh `train_baseline.py` chưa tồn tại làm lệnh chạy được.
