# Gaussian anomaly detection

## 1. Phạm vi, input và output

Module R08 kế thừa dự kiến, chuẩn bị để đáp ứng quy trình CNN được dẫn chiếu. Đây là phát hiện bất thường normal-only, không phải Gaussian Naive Bayes phân loại có giám sát.

**Input:** feature flow/host-window đã định nghĩa, train BENIGN tin cậy; validation/test có nhãn phục vụ đánh giá. Với flow classifier theo kế hoạch 12/11/2026, dùng BENIGN train của cùng benchmark 200k và giữ group split/target IDs theo [03](03_tien_xu_ly_va_chia_tap.md); host-window/capture khác là track riêng, không âm thầm đổi split.

**Output:** `gaussian_model.npz`, preprocessing/schema, score/threshold config, predictions, PR/ROC, confusion matrix binary và phân tích lỗi. Phân biệt label dùng để fit normal với label chỉ dùng chọn ngưỡng/đánh giá.

## 2. Các bước thực hiện

1. Chọn feature trên train: flow rate, byte rate, duration/IAT hoặc host unique-port count; không dùng ID/nhãn. Tách track flow và host-window.
2. Fit imputer/scaler trên train normal; loại cột hằng, kiểm tra heavy tails. Log1p chỉ dùng với feature thích hợp, quyết định từ train.
3. Bản đầu diagonal Gaussian: ước lượng mean `mu_j`, variance `v_j` trên normal train. Regularize `v_j <- max(v_j, epsilon)` để tránh chia 0.
4. Tính anomaly score là negative log-likelihood: `s(x)=0.5 * sum_j[log(2*pi*v_j)+(x_j-mu_j)^2/v_j]`. Score càng lớn càng bất thường. Tính log-domain, không nhân nhiều mật độ gây underflow.
5. Nếu thử full covariance: regularization/shrinkage và kiểm tra khả nghịch; chọn trên validation. Không thay biến thể sau khi nhìn test.
6. Chọn threshold bằng validation Macro-F1 hoặc theo FPR mục tiêu đã khóa. Nếu validation không có attack, dùng quantile normal và ghi rõ không tối ưu F1 bằng nhãn attack.
7. Đánh giá trên toàn test đã khóa, không resample theo model; lưu scores liên tục và threshold. Benchmark 200k được lấy mẫu phân tầng nên phân bố test này khác raw/traffic tự nhiên; ghi rõ khi báo metrics.

## 3. Thang đo và đối chứng

- Binary Accuracy, Precision/Recall/F1, Macro-F1, AP, ROC-AUC, FPR và support; định nghĩa theo tài liệu 06.
- Báo recall theo loại tấn công gốc để biết Gaussian bỏ sót loại nào.
- Đối chứng tùy ngân sách: Isolation Forest/One-Class SVM; dùng cùng features, split và normal train. Không đưa Gaussian Naive Bayes thay cho anomaly detector mà không đổi tên nhiệm vụ.
- Không so trực tiếp Macro-F1 binary Gaussian với Macro-F1 đa lớp TCN để xếp hạng. Chỉ so binary nếu target IDs, features và đơn vị nhãn đã thống nhất.

## 4. Tích hợp và lưu ý

Khi Gaussian làm gate trước classifier, mọi mẫu bị gate loại vẫn phải được tính trong recall end-to-end. Đồng thời đánh giá classifier chạy trực tiếp để đo thiệt hại của gate. Trong giai đoạn đầu nên log score song song trước khi bật gate để tránh bỏ qua traffic khó mà không biết.

Mật độ Gaussian không phải xác suất mẫu là attack; không hiển thị `s(x)` dưới dạng “độ tin cậy 99%” nếu chưa có calibration. Feature tương quan, heavy tails và normal drift có thể làm báo động sai cao. Không tự cập nhật normal bằng toàn bộ live traffic chưa xác minh.

**Nghiệm thu:** chỉ fit normal train, có score/threshold cố định, đánh giá test, phân tích FP/FN và bộ model tái lập. Chưa đo thì ghi CHƯA ĐO; không kết luận Gaussian tốt hơn classifier nếu khác nhiệm vụ.
