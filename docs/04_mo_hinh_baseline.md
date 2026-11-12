# Giai đoạn 4 — Năm baseline flow-only và hai đối chứng history

Cập nhật 12/11/2026 theo [kế hoạch 200k](../private/plan/master-plan-200k-tcn-linux.md) và [hợp đồng dữ liệu](03_tien_xu_ly_va_chia_tap.md). Đây là thiết kế thực nghiệm cần triển khai, không xác nhận các model đã chạy trên benchmark mới.

## 1. Phạm vi và công bằng dữ liệu

Mỗi dataset có đúng một benchmark khoảng 200.000 flow, train/validation/test mục tiêu 140.000/30.000/30.000. **Mọi classifier fit toàn bộ cùng train target IDs**, chọn cấu hình trên cùng validation và đánh giá trên cùng test targets. Không model tự đọc raw/sampling lại; không dùng baseline từ benchmark cũ để so với TCN mới.

Bài toán chính đa lớp, mapping cố định có BENIGN. Dummy chỉ là mốc phụ. Năm baseline đề tài là DT, RF, XGBoost, SVM, KNN ở **flow-only track**. **RF-history và XGBoost-history là hai đối chứng bắt buộc thêm theo phương pháp dự án trên cả hai dataset**; không yêu cầu cả năm model có history trong phạm vi rút gọn, không diễn giải đây là yêu cầu mới của thầy.

Flow-only chỉ thấy target flow; history/TCN dùng cùng nguồn lịch sử đã khóa. Cùng IDs bảo đảm công bằng tập đích, chưa đồng nghĩa cùng lượng thông tin. Hai đối chứng history giúp đánh giá ảnh hưởng của khác biệt này; A1–A2 trong [05](05_tcn_mo_rong.md) kiểm tra phần attention.

## 2. Mô hình và ngân sách nhỏ

Khóa config/trials/timeout/threads trước thực nghiệm chính; không chạy toàn bộ grid lớn. Seed chính **42**; đủ thời gian mới bổ sung seed đã định trước cho finalists. Không chọn seed theo test.

| Model | Cấu hình khởi đầu | Tuning validation dự kiến |
| --- | --- | --- |
| Dummy | Most frequent; stratified có seed | Không thay năm baseline |
| DT | max_depth=20 | depth 12/20/None, leaf 1/5; class_weight policy từ train |
| RF | 200 trees, n_jobs theo RAM/CPU | depth None/24, leaf 1/2; tối đa 4 cấu hình |
| XGBoost | hist, depth=6, lr=0,1, tối đa 500 rounds | depth 4/6, lr 0,05/0,1; early stopping 30 |
| SVM | **LinearSVC**, C=1 | C=0,1/1/10; class_weight policy ghi rõ |
| KNN | k=5/15, distance/uniform | Cache validation neighbors một lần với k_max; dùng lại cho k/weights |

SVM được chọn là **LinearSVC/LinearSVM** để xử lý khoảng 140.000 train rows nhanh hơn. Không gọi là RBF-SVM. Nếu có yêu cầu riêng RBF, bổ sung như cấu hình riêng và đo chi phí; không đổi tên kết quả LinearSVC.

DT/RF/XGBoost dùng imputed/encoded features chưa scale; LinearSVC/KNN dùng scaler train-only từ benchmark. XGBoost đa lớp dùng objective như `multi:softprob`, K đúng mapping; sample weight nếu dùng chỉ tính từ train. `scale_pos_weight` là cấu hình binary, không thay weighting đa lớp. Log class/sample weight thực dùng, không nhân trùng cùng một correction.

## 3. Hợp đồng RF-history và XGBoost-history

1. Mỗi target dùng **chính flow IDs và mask của window TCN**, cùng L/G/H/block/segment/split. Không thêm raw history hoặc nhãn lịch sử làm input.
2. Từ F feature chưa scale, vector có thứ tự `last[F] + mean[F] + std[F] + min[F] + max[F] + span_seconds[1] + valid_count[1]`, tổng **5F+2** chiều. Chỉ aggregate token mask true; std ddof=0; singleton std=0, span=0, count=1.
3. RF/XGBoost-history dùng vector chưa scale. Cache chỉ là derived view cùng manifest, không phải benchmark mới. Nếu thêm model history cần scaler thì fit riêng history-train scaler, không dùng scaler F chiều.
4. Fit toàn bộ cùng train target IDs. Tune history riêng trên validation với ngân sách nhỏ tương đương bản flow-only của cùng thuật toán; không giả định hyperparameters flow-only tối ưu cho history.
5. Lưu history schema/thứ tự feature, target/split/window config hashes, model, trials, predictions và tài nguyên. Assertion IDs/y khớp tuyệt đối, mask/singleton/aggregates đúng, không vượt segment/split hay dùng future/label.
6. Chưa chạy/OOM/timeout ghi **CHƯA HOÀN TẤT đối chứng history**. Không điền điểm 0 hoặc bỏ đối thủ để kết luận TCN thắng; hoàn thành cả hai là gate phương pháp dự án.

Thắng hai model thống kê này không chứng minh TCN vượt mọi mô hình sử dụng lịch sử. Nếu TCN chỉ thắng flow-only nhưng thua history, nêu đúng kết quả đó.

## 4. Quy trình huấn luyện và chọn cấu hình

1. Xác minh benchmark `COMPLETED`, source/config/schema/mapping/split hashes, target alignment và support lớp; không coi pilot là benchmark cuối.
2. Smoke Dummy/DT và vài batch loader, đo RAM và thời gian. Smoke dùng train/validation, không mở test.
3. Fit từng cấu hình trên toàn train. Validation chọn cấu hình/checkpoint; XGBoost early stopping chỉ dùng validation, lưu best_iteration và API/version.
4. Metric chính là Macro-F1 đa lớp theo toàn mapping cố định. Quy tắc hòa khóa trước: chênh Macro-F1 ≤0,001 ưu tiên FPR_BENIGN thấp hơn, rồi inference time thấp hơn.
5. Chọn riêng tham chiếu mạnh nhất trong **năm flow-only** và tham chiếu mạnh nhất trong **năm flow-only + hai history**, đều bằng validation. Giữ kết quả từng model, không chọn đối thủ thuận lợi sau khi xem test.
6. Đa lớp dùng argmax score đúng thứ tự lớp. LinearSVC có decision_function, không coi là xác suất; không bắt buộc calibration. Binary/anomaly threshold nếu có chỉ chọn bằng validation theo [06](06_danh_gia_va_bao_cao.md).
7. Giữ train/validation riêng, không refit train+validation trong protocol chính này. Khóa tất cả lựa chọn cùng TCN trước giai đoạn test; lưu dự đoán có IDs để so ghép cặp.

Không cần baseline hoàn thành mới thiết kế/train thử TCN sau khi data contract đã khóa; kết luận cuối cần đủ các đối thủ cùng benchmark.

## 5. Kiểm soát chi phí và thất bại

- KNN tính neighbors theo batch, dùng cache validation top-k đúng schema/IDs; sau khóa k/weights chỉ cần một lượt truy vấn test. Cache không cho phép tái dùng khoảng cách giữa schema khác nhau.
- RF/XGBoost giới hạn threads theo RAM; ghi peak memory, fit/predict time và timeout. Không tăng search riêng cho TCN sau xem test.
- Không giảm riêng train SVM/KNN trong khi TCN dùng toàn train. Track budgeted bổ sung nếu cần phải dùng cùng train subset/IDs cho mọi model, giữ lịch sử hợp lệ và không thay benchmark chính.
- OOM/timeout là thiếu kết quả, không phải metric 0. Chưa có đầy đủ năm baseline thì không tuyên bố đã vượt đủ năm.
- Nếu chạy nhiều seed, dùng danh sách cố định chung trong phạm vi model được lặp; model deterministic ghi đúng trạng thái. Không giả lập std từ các bản chạy giống nhau.

## 6. Artifacts và nghiệm thu

Mỗi run lưu `run_config.json`, environment/versions/threads, `tuning_trials.csv`, model, validation metrics, resource usage và hashes benchmark. Sau khóa lựa chọn lưu test predictions/metrics; CSV/NumPy hoặc Parquet nếu đã có dependency đều được, phải ghi schema và checksum.

Prediction có target_row_id, y_true, y_pred, K score columns đúng mapping, score_type, seed/run/model ID. Lưu per-class precision/recall/F1/support, confusion matrix counts, Accuracy, Macro-F1, weighted-F1, balanced accuracy, FPR_BENIGN và Recall_ATTACK. Score SVM không gán probability.

**Nghiệm thu:** đủ năm flow-only và hai history trên cả hai dataset; cùng toàn bộ target IDs; train-only preprocessing; tuning/weighting/budget công bố; models và paired predictions tái lập. CLI/notebook cũ chỉ tái dùng sau sửa đường dẫn/loader/config; không đưa tên script train dự kiến thành lệnh đã chạy được. Môi trường huấn luyện phải kiểm tra và pin scikit-learn/XGBoost thực tế, tách dependency Linux khi triển khai.
