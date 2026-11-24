# Đề xuất lưu model và kết quả baseline để so sánh với TCN

## 1. Mục đích

Decision Tree, Random Forest, XGBoost, Linear SVM và KNN là các model tham chiếu để so sánh với TCN. TCN là mô hình chính cần phát triển. Vì vậy, cơ chế lưu của baseline nên đơn giản, đủ để kiểm tra kết quả và đánh giá lại mà không phải huấn luyện lại.

Chính sách này đã được áp dụng cho notebook Decision Tree, Linear SVM và KNN: không chạy Dummy, chỉ lưu một model sau khi tất cả trial hoàn tất. SVM/KNN lưu toàn bộ Pipeline có scaler fit trên train; xem [hướng dẫn](svm-knn-notebooks.md). Các notebook model khác cần áp dụng khi triển khai. Helper checkpoint cũ vẫn được giữ để đọc các run cũ và phục vụ kiểm tra tương thích; ba notebook mới không dùng cơ chế đó nữa.

## 2. Chính sách đề xuất cho baseline

- Không cần lưu nhiều checkpoint trung gian hoặc trạng thái để tiếp tục huấn luyện.
- Mỗi run chỉ giữ một model được chọn bằng validation, kèm metadata và kết quả đánh giá.
- Nếu thử nhiều cấu hình đã định trước, lưu log của mọi trial; chỉ thay model được lưu khi validation Macro-F1 cải thiện. Nếu bằng điểm, giữ model được chọn trước.
- Mỗi lần chạy thí nghiệm mới dùng thư mục run mới để tránh ghi đè kết quả cũ.
- Giữ cách ghi file an toàn: ghi file tạm, hoàn tất rồi thay file đích. Bỏ nhiều snapshot không có nghĩa là bỏ kiểm tra tính toàn vẹn khi lưu.

Nếu chỉ có một cấu hình, model được lưu chính là model sau khi train xong. Không cần gọi việc lưu này là checkpoint theo epoch.

Không lưu model vẫn có thể dùng cho một lần so sánh nếu đã xuất đủ kết quả, nhưng sẽ phải train lại khi cần dự đoán hoặc kiểm tra thêm. Vì vậy, khuyến nghị vẫn lưu một bản model cho mỗi run được giữ lại.

## 3. Áp dụng cho từng model

| Model | Cách lưu đề xuất |
| --- | --- |
| Decision Tree | Fit một lần cho mỗi trial; giữ cây có validation Macro-F1 cao nhất. Không có checkpoint theo epoch. |
| Random Forest | Giữ forest được chọn theo validation. Nếu tăng số cây bằng warm start, không cần giữ mọi forest trung gian; bản đã lưu phải là snapshot độc lập với estimator tiếp tục thay đổi trong bộ nhớ. |
| XGBoost | Nếu dùng early stopping, giữ đúng booster hoặc phạm vi iteration được chọn; ghi best iteration và tiêu chí chọn. Không cần lưu booster ở mọi round. |
| Linear SVM | Lưu toàn bộ Pipeline gồm StandardScaler đã fit trên train và classifier được chọn. Không cần lưu trạng thái solver để tiếp tục train. |
| KNN | Lưu toàn bộ Pipeline gồm StandardScaler đã fit trên train và estimator được chọn. Model có thể lớn vì giữ dữ liệu train phục vụ dự đoán. |

Với XGBoost, nếu early stopping dùng validation logloss còn chọn trial dùng validation Macro-F1, phải ghi rõ hai tiêu chí. Không gọi đó là checkpoint có Macro-F1 tốt nhất qua tất cả round nếu không thực sự đánh giá và chọn theo cách đó. Kiểm tra dự đoán trước và sau save/load để bảo đảm dùng đúng iteration.

## 4. Kết quả cần giữ để so sánh

Cho mỗi model và mỗi dataset, cần giữ:

- Cấu hình, seed, run ID, danh sách trial và quy tắc chọn model.
- Thông tin dữ liệu: manifest/hash, split, thứ tự feature và mapping nhãn.
- Phiên bản Python/thư viện và thông tin máy phục vụ việc tái lập, diễn giải thời gian chạy.
- Metrics validation của model được chọn; metrics test khi đã mở đánh giá cuối cùng.
- Metrics theo lớp, confusion matrix và predictions có thông tin split/vị trí dòng để đối chiếu.
- Thời gian fit của model được chọn, thời gian predict và kích thước model. Nếu chưa đo peak RAM thì ghi rõ chưa đo.
- Log trial và trạng thái lỗi/thành công; không biến trial lỗi thành điểm 0.

Không cần lưu mọi estimator đã thử hoặc các bản model trùng lặp. Không cần lưu optimizer/epoch cho các baseline này.

## 5. Cấu trúc thư mục đề xuất

`ARTIFACTS_DIR` do người chạy cấu hình trực tiếp. Mỗi run có thể lưu như sau:

```text
ARTIFACTS_DIR/<dataset>/<model>/<run_id>/
  best_model.joblib
  best_metadata.json
  config.json
  environment.json
  data_reference.json
  feature_schema.json
  label_mapping.json
  trials.csv
  run_status.json
  validation_metrics.json
  validation_per_class.csv
  validation_predictions.csv
  validation_confusion_counts.csv
  validation_confusion_normalized.csv
  figures/
```

XGBoost có thể dùng định dạng model native cùng metadata thay cho joblib. Với SVM/KNN, model lưu phải bao gồm scaler để dự đoán đúng sau khi nạp lại.

Các file test chỉ được tạo sau khi mở đánh giá test. Theo đề xuất này, không cần thư mục `checkpoints/` chứa nhiều snapshot. Tên `best_model` thể hiện model được chọn bằng validation, không phải bằng test.

## 6. Quy trình so sánh với TCN

1. Dùng đúng split và toàn bộ train đã thống nhất; scaler chỉ fit trên train nếu model cần scaling.
2. Thử danh sách cấu hình baseline đã khóa trước, chọn model bằng validation Macro-F1 trên đủ lớp mapping; bằng điểm giữ lựa chọn đầu tiên.
3. Lưu một model được chọn và kết quả validation cho mỗi run.
4. Chỉ định rõ run nào của mỗi model được đưa vào bảng so sánh. Không tự lấy run mới nhất hoặc run có test tốt nhất.
5. Sau khi chốt các lựa chọn baseline và TCN cần đánh giá theo protocol chung, nạp model đã lưu và chạy test. Không refit train+validation hoặc điều chỉnh cấu hình theo test.
6. Notebook so sánh chỉ đọc artifact; lập bảng riêng cho từng dataset và từng split.

Baseline và TCN phải dùng định nghĩa metrics, mapping nhãn và dữ liệu đánh giá tương thích. Nếu TCN dùng cửa sổ chuỗi, cần xác định rõ target và các mẫu thực sự được đánh giá; không mặc định predictions flow-only có thể ghép trực tiếp với predictions theo cửa sổ. Không kết luận model nhanh hơn chỉ từ thời gian chạy trên hai máy khác nhau.

## 7. Chính sách checkpoint cho TCN

TCN cần cơ chế lưu phục vụ cả lựa chọn mô hình và tiếp tục huấn luyện:

- Bản model tốt nhất theo tiêu chí validation đã thống nhất, dùng cho inference và đánh giá cuối cùng.
- Checkpoint gần nhất để resume, nếu cần, gồm trọng số model, optimizer, epoch/global step và best score. Lưu thêm scheduler, AMP scaler, trạng thái ngẫu nhiên và cấu hình/dữ liệu liên quan nếu quá trình train có sử dụng.

Không bắt buộc lưu tất cả epoch. Có thể chỉ giữ bản tốt nhất và bản gần nhất, tùy nhu cầu phục hồi khi chạy dài.

## 8. Những việc cần sửa nếu áp dụng

- Đơn giản hóa phần lưu baseline để chỉ giữ một model được chọn và metadata, thay cơ chế nhiều snapshot hiện tại.
- Giữ nguyên kiểm tra save/load, schema, mapping và quy tắc chọn bằng validation.
- Cập nhật helper nạp model tương ứng; không chỉ xóa thư mục checkpoint vì metadata hiện tại có thể đang tham chiếu tới snapshot trong đó.
- Điều chỉnh notebook, smoke test và tài liệu cho thống nhất.
- Không tự xóa artifact của các run cũ; chúng vẫn cần cách nạp tương thích nếu còn dùng trong báo cáo.

Artifact của các run cũ được giữ nguyên. Khi chạy Decision Tree theo cấu trúc mới, dùng run ID mới và không dùng lại output cũ như kết quả của lần chạy mới.
