# Đối chiếu yêu cầu của thầy và phạm vi triển khai

## 1. Nguồn và cách diễn giải

Cập nhật 08/11/2026 từ bản yêu cầu người dùng cung cấp, mục 2.8 “CNN mở rộng” và mục 2.9 “TCN mở rộng”. Mục 2.9 nêu bốn bước trực tiếp và yêu cầu kết quả cao hơn baseline, đồng thời dẫn chiếu quy trình 2.8. Bản gốc có đánh số giai đoạn không liên tục; tài liệu này đánh số lại cho dễ thực hiện, không coi phần thiếu số là được miễn công việc.

Ba mức phạm vi:

- **Trực tiếp:** ghi rõ trong 2.9, cần làm cho đề tài TCN.
- **Kế thừa dự kiến:** xuất hiện trong 2.8 được 2.9 dẫn chiếu; lập kế hoạch thực hiện, cần xác nhận mức bắt buộc cuối cùng với thầy. Chưa có xác nhận miễn thì không đánh dấu hoàn thành hoặc tự bỏ.
- **Khuyến nghị:** lựa chọn phương pháp của dự án, có thể điều chỉnh trước test. Không phải lời yêu cầu của thầy.

## 2. Ma trận truy vết

| ID | Yêu cầu | Mức | Tài liệu | Bằng chứng cần nộp |
| --- | --- | --- | --- | --- |
| R01 | Ít nhất hai dataset, CICDDoS2019 và kiểm tra version | Trực tiếp | 01 | Dataset cards, nguồn, hash, version audit |
| R02 | EDA và xử lý dữ liệu | Trực tiếp | 02–03 | Báo cáo từng file/tổng hợp, chất lượng, split |
| R03 | RF, DT, XGBoost, SVM, KNN và đánh giá | Trực tiếp | 04, 06 | Model/config, predictions, bảng cùng test |
| R04 | Phân tích lựa chọn TCN mở rộng | Trực tiếp | 05 | Kiến trúc, lý do, ablation và checkpoints |
| R05 | Metrics cao hơn baseline trên cùng dữ liệu | Trực tiếp | 06 | Chênh lệch từng dataset/task, kết luận trung thực |
| R06 | PCAP → flow/host có cấu trúc | Kế thừa dự kiến | 07 | Extractor, schema, feature audit, labels |
| R07 | Phân loại đa lớp, metrics từng lớp | Kế thừa, đưa vào kế hoạch chính | 01, 03–06 | K lớp, confusion matrix, report từng lớp |
| R08 | Gaussian anomaly detection | Kế thừa dự kiến | 08 | Normal-only fit, score/threshold, metrics |
| R09 | Beaconing, graph botnet centralized/P2P | Kế thừa dự kiến | 09 | Graph/window labels, các đối chứng và kết quả |
| R10 | Giám sát Python trên Linux | Kế thừa dự kiến | 10 | Model bundle, capture/extractor, cảnh báo |
| R11 | 2–3 kịch bản lab và số liệu thực tế | Kế thừa dự kiến | 11 | Ground truth, logs/ảnh, latency và false alarm |
| R12 | Mã nguồn, notebook, hướng dẫn và báo cáo | Kế thừa dự kiến | 11 | Hướng dẫn tái lập và chỉ mục artifacts |
| R13 | Dashboard, tự động chặn bằng firewall | Tùy chọn nâng cao trong 2.8 | 10–11 | Chỉ làm sau pipeline phát hiện; không chặn mặc định |

## 3. Các điểm cần xác nhận nhưng không cản trở việc chuẩn bị

1. Gaussian và graph botnet có bắt buộc trong đề tài TCN hay chỉ là quy trình tham khảo?
2. Realtime cần flow hoàn tất/timeout hay cần phát hiện giữa flow bằng snapshot?
3. Metric ưu tiên và mức cải thiện mong muốn là gì? Tài liệu đề xuất Macro-F1 đa lớp; không hứa mọi metric tăng đồng thời.
4. “Version mới” chỉ bản sửa của CICDDoS2019 hay được phép thay bằng dataset khác? Trong lúc chờ, giữ hai bộ đã chọn và lập version audit.

Không cần dừng EDA, kiểm tra nhãn, baseline và TCN vì các câu hỏi này. Khi có phản hồi, ghi ngày, quyết định và cập nhật ma trận; không tự suy diễn phản hồi chưa có.

## 3.1. Quyết định phương pháp ngày 12/11/2026

Theo [kế hoạch hiện hành](../private/plan/master-plan-200k-tcn-linux.md): mỗi dataset một benchmark khoảng 200.000 unique flow, group split trong capture, một target/window có padding+mask cho mỗi flow; năm flow-only baseline và TCN dùng chung IDs/y. **RF-history và XGBoost-history bắt buộc theo phương pháp dự án trên cả hai dataset**, không thêm vào lời yêu cầu của thầy. Chỉ mở rộng TCN bằng masked attention pooling + last state; Linux phát hiện khi flow hoàn tất. Chi tiết ở 03–06/10, không đổi phân loại R-ID trong ma trận trên.

Protocol này không chứng minh temporal/unseen-event generalization; biên tăng/CI/multi-seed vẫn là khuyến nghị. Chưa có số liệu thì không đánh dấu đạt R05 hoặc hoàn tất detector.

## 4. Thứ tự triển khai và nghiệm thu

1. Khóa dữ liệu, phiên bản và nhãn; làm EDA toàn bộ bằng chunk.
2. Thiết kế split đa lớp, xử lý và tạo chuỗi; kiểm tra leakage.
3. Binary smoke run → đa lớp baseline/TCN → so sánh offline.
4. Chuẩn bị PCAP extractor, parity và dữ liệu cho anomaly/botnet; có thể làm sớm song song về mặt quy trình.
5. Triển khai Linux, replay và live lab; tổng hợp báo cáo từng module và end-to-end.

Khuyến nghị 5 seed, 30 trial, 4 giờ, biên Macro-F1 0,005 và CI không phải ngưỡng nghiệm thu thầy đã chốt. Không đánh dấu đạt R05 trước khi có số liệu thật. Tài liệu mô tả kế hoạch; không xác nhận code hoặc thí nghiệm đã hoàn thành.
