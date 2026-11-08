# Giai đoạn 6 — Thang đo, kiểm chứng cải thiện và báo cáo

## 1. Mục tiêu, input và output

**Input:** cấu hình đã khóa của năm baseline, TCN gốc và TCN mở rộng; paired predictions trên cùng target IDs; nhãn thật, group/block metadata và logs tài nguyên.

**Output:** `metrics_by_seed.csv`, `metrics_summary.csv`, `paired_comparison.csv`, confusion matrices, PR/ROC curves, `error_analysis.md`, `final_report.md` riêng cho hai dataset.

Mọi bảng chưa đo phải để `CHƯA ĐO`, không điền số giả định hoặc ghi mục tiêu như kết quả. Độ tốt của mô hình được đánh giá trên test giữ kín sau khi hoàn tất lựa chọn bằng validation.

## 2. Thang đo thống nhất

### 2.1. Đa lớp — kết quả chính

Khóa K lớp gồm BENIGN và từng loại tấn công. Với mỗi lớp c, dùng one-vs-rest để định nghĩa TP_c/FP_c/FN_c, Precision_c, Recall_c và F1_c. `Macro-F1 = sum(F1_c)/K`; weighted-F1 dùng support làm trọng số; balanced accuracy đa lớp là mean recall các lớp. Báo Accuracy, bảng Precision/Recall/F1/support từng lớp và confusion matrix K×K có hàng thật, cột dự đoán, thứ tự theo mapping cố định.

Dự đoán bằng argmax score lớp. SVM decision scores có thể dùng argmax nếu API trả score phù hợp từng lớp; không đưa pairwise one-vs-one scores trực tiếp vào argmax lớp. Nếu báo ROC-AUC đa lớp, dùng xác suất hợp lệ và ghi OvR/OvO, macro/weighted; AP từng lớp dùng OvR score và nhãn nhị phân tương ứng. Các metric này là bổ sung.

Tính FPR vận hành trên BENIGN bằng số benign bị dự đoán thành bất kỳ attack / số benign. Có thể gộp mọi attack để tính Recall_ATTACK và AP tổng, nhưng phải giữ bảng đa lớp. Lớp không có support phải ghi rõ; không bỏ lớp khỏi macro một cách âm thầm. Train thiếu một lớp test cần báo open-set riêng.

### 2.2. Nhị phân — bước khởi đầu và anomaly detection

Quy ước binary: positive = ATTACK (1), negative = BENIGN (0). TP: attack đúng; TN: benign đúng; FP: benign bị báo attack; FN: attack bị bỏ sót. Confusion matrix có hàng là nhãn thật, cột là dự đoán, thứ tự `[BENIGN, ATTACK]`.

| Metric | Công thức/định nghĩa | Miền, hướng tốt | Vai trò |
| --- | --- | --- | --- |
| Accuracy | `(TP+TN)/(TP+TN+FP+FN)` | [0,1], cao | Bổ sung, dễ bị mất cân bằng chi phối |
| Precision_ATTACK | `TP/(TP+FP)` | [0,1], cao | Độ tin cậy cảnh báo |
| Recall_ATTACK / TPR | `TP/(TP+FN)` | [0,1], cao | Khả năng phát hiện attack |
| F1_ATTACK | `2TP/(2TP+FP+FN)` | [0,1], cao | Cân bằng precision/recall attack |
| Recall_BENIGN / specificity | `TN/(TN+FP)` | [0,1], cao | Nhận diện traffic bình thường |
| Precision_BENIGN | `TN/(TN+FN)` | [0,1], cao | Độ tin cậy dự đoán benign |
| F1_BENIGN | `2TN/(2TN+FP+FN)` | [0,1], cao | Phát hiện suy giảm lớp benign |
| Macro-F1 | `(F1_BENIGN + F1_ATTACK)/2` | [0,1], cao | **Metric chính** |
| Weighted-F1 | Tổng F1 từng lớp nhân tỷ trọng support | [0,1], cao | Bổ sung; có thể che lớp hiếm |
| Balanced accuracy | `(Recall_ATTACK + Recall_BENIGN)/2` | [0,1], cao | Hai lớp có trọng số bằng nhau |
| FPR | `FP/(FP+TN)` | [0,1], thấp | Tỷ lệ báo động sai trên benign |
| FNR | `FN/(FN+TP)` | [0,1], thấp | Tỷ lệ bỏ sót attack |
| AP_ATTACK | Average precision từ score attack và y binary | [0,1], cao | Chất lượng ranking theo PR |
| AP_BENIGN | Average precision khi BENIGN là positive | [0,1], cao | Quan trọng khi benign hiếm |
| ROC-AUC | Diện tích ROC từ score liên tục | [0,1], cao | Bổ sung, không thay FPR ở ngưỡng triển khai |

Metric công bố dạng số thực 0–1, tối thiểu 4 chữ số thập phân; nếu đổi sang phần trăm ghi rõ. Chênh lệch 0,005 tương ứng 0,5 **điểm phần trăm**, không phải tăng tương đối 0,5%.

Áp dụng `zero_division=0` cho precision/F1 không xác định do không có dự đoán lớp đó, kèm cảnh báo. Split thiếu lớp thật làm một số metric không xác định: ghi NA và coi không đủ điều kiện cho đánh giá nhị phân chính, không thay bằng 0 hoặc 1 tùy ý.

Tham khảo định nghĩa trong [scikit-learn — Metrics and scoring](https://scikit-learn.org/stable/modules/model_evaluation.html). Dùng **AP** theo [`average_precision_score`](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html); nếu tính PR-AUC bằng tích phân hình thang thì ghi là metric khác, không dùng hai tên thay nhau.

## 3. Score và threshold

Phần threshold dưới đây dành cho **binary/anomaly**. Bài toán chính đa lớp dùng argmax; không áp threshold 0,5 độc lập cho từng lớp để thay dự đoán single-label.

- Xác suất attack: dùng score `p(y=1)`. AP_BENIGN dùng `1-p(y=1)` và nhãn đảo.
- SVM decision score: kiểm tra chiều `classes_` và dấu score; score lớn phải tương ứng ATTACK. AP_BENIGN dùng âm score, không dùng `1-score` như xác suất.
- KNN/RF/XGBoost dùng score liên tục khi API hỗ trợ; AP/AUC không tính từ nhãn hard predictions.
- Quy tắc threshold đề xuất: trên validation chọn ngưỡng tối đa Macro-F1. Với probability dùng grid cố định 0,01–0,99 bước 0,01, thêm ngưỡng 0 và 1; với decision score dùng các quantile validation 0–100% bước 1% và hai ngưỡng ngoài min/max để bao phủ dự đoán một lớp. Ghi toàn bộ grid và quy tắc `score >= threshold`.
- Nếu hòa, chọn threshold có FPR thấp hơn, sau đó Recall_ATTACK cao hơn. Khóa threshold riêng từng run bằng validation rồi giữ nguyên trên test.
- Có thể thêm bảng Recall_ATTACK tại FPR mục tiêu, ví dụ 1%, nhưng ngưỡng phải chọn trên validation và phải báo FPR **thực tế trên test**, vì có thể khác mục tiêu.

Không áp ngưỡng probability 0,5 cho decision_function chưa calibration. Không tối ưu mỗi metric bằng một threshold riêng rồi ghép thành một dòng model duy nhất.

## 4. Chọn mô hình và mở test

1. Hoàn thành tuning tất cả baseline và TCN trên train/validation.
2. Chọn cấu hình mỗi model và baseline mạnh nhất theo validation, gồm cả history track. Chọn biến thể TCN bằng cùng tiêu chí và quy tắc hòa đã công bố.
3. Khóa dataset/split/window/features hash, siêu tham số, seeds, checkpoint rule, threshold rule, metric chính, biên cải thiện và phương pháp CI.
4. Khóa số seed theo ngân sách; khuyến nghị 5 seed trên cùng split. Chọn threshold bằng validation cho binary, argmax cho đa lớp. Không chọn seed tốt nhất.
5. Tạo test predictions cho mọi model trong cùng một giai đoạn đánh giá cuối. Kiểm tra join target IDs một-một trước tính metrics.
6. Chỉ sửa lỗi triển khai nếu phát hiện sai; khi sửa phải ghi lý do, ảnh hưởng và chạy lại các model liên quan. Không coi nhiều vòng tối ưu theo test là một phép thử giữ kín.

Nếu tiếp tục nghiên cứu sau khi đã xem test, cần test mới độc lập hoặc mô tả rõ kết quả đó là exploratory, không dùng lại để xác nhận giả thuyết ban đầu.

## 5. Định nghĩa yêu cầu “TCN cao hơn baseline”

**Mục tiêu chính được đề xuất cho từng dataset:**

`Delta = mean_seed(MacroF1_TCN_ext - MacroF1_baseline_selected)`.

**Yêu cầu trực tiếp của thầy:** TCN mở rộng có metrics cao hơn baseline trên cùng dataset. Thầy chưa quy định metric ưu tiên, biên tăng, số seed hoặc mức ý nghĩa thống kê. Đề tài chọn trước Macro-F1 đa lớp làm metric ưu tiên để cụ thể hóa yêu cầu, đồng thời công bố đầy đủ các metric thầy yêu cầu và các đánh đổi. So sánh riêng cả hai dataset, không lấy trung bình che kết quả.

**Khuyến nghị kiểm chứng mạnh hơn, không phải điều kiện thầy đã quy định:**

1. Delta ≥ **0,005** so với baseline mạnh nhất chọn bằng validation; CI 95% của Delta có cận dưới > 0.
2. So với baseline đó, FPR trung bình không tăng quá **0,001** (0,1 điểm phần trăm), Recall_ATTACK và Recall_BENIGN không giảm quá **0,005**. Đây là biên đề xuất phải khóa trước test; báo riêng độ bất định của các chênh lệch.
3. Không vi phạm split, leakage, target alignment hoặc công bằng dữ liệu/ngân sách.

Đây là yêu cầu cải thiện **metric chính kèm chỉ số bảo vệ**, không có nghĩa mọi metric đồng thời cao hơn: FPR/latency càng thấp càng tốt, các metric có thể đánh đổi nhau.

Để tuyên bố **“vượt tất cả baseline”**, kiểm tra Macro-F1 test với từng baseline và history track, không chỉ đối thủ chọn bằng validation. Nếu đối thủ khác có test Macro-F1 cao hơn TCN, không tuyên bố vượt tất cả. Biên 0,005 là mục tiêu nghiên cứu bổ sung; nếu chỉ tăng nhỏ hơn, báo “cao hơn về số học, chưa đạt biên khuyến nghị”, không đánh đồng với chưa đáp ứng một ngưỡng thầy đã giao.

Kết luận riêng cho từng dataset: mức cải thiện quan sát được, so với những model nào, metric nào giảm và có đủ bằng chứng thống kê hay chưa. Muốn tuyên bố vượt baseline trên cả hai dataset phải có kết quả tương ứng ở cả hai. Không diễn giải “trên cùng 1 bộ dữ liệu” thành được so model ở hai dataset khác nhau.

## 6. Độ ổn định và kiểm định chênh lệch

### 6.1. Biến thiên do huấn luyện

Năm seed, 2.000 bootstrap replicate và CI 95% là khuyến nghị tăng độ tin cậy. Có thể điều chỉnh theo tài nguyên trước test và công bố lý do; không coi đây là yêu cầu nguyên văn của thầy.

Báo mean ± sample standard deviation theo 5 seed cho mỗi metric. Đây là biến thiên do huấn luyện trên cùng dữ liệu, không đại diện đầy đủ cho bất định lấy mẫu của test. Không chọn seed tốt nhất và không gộp 5 bản sao cùng test thành số mẫu gấp 5 lần.

### 6.2. Paired cluster/block bootstrap

Cửa sổ chồng lấn không độc lập; không bootstrap từng dòng như dữ liệu IID.

1. Chọn đơn vị resampling là capture/session độc lập hoặc các block thời gian đủ dài để bao phủ phụ thuộc do cửa sổ và sự kiện. Ghi cách chọn độ dài từ train và phân tích nhạy cảm nếu cần.
2. Trên test, lấy mẫu các block có hoàn lại; cùng danh sách block cho TCN và baseline để giữ cặp dự đoán. Giữ toàn bộ flow đích trong block.
3. Với mỗi bootstrap replicate, tính Macro-F1 cho mỗi seed/model rồi lấy trung bình chênh lệch theo seed. Không tính F1 từ confusion matrix đã cộng 5 seed nếu mục tiêu là mean-seed F1.
4. Chạy đề xuất 2.000 replicate với bootstrap seed cố định; CI percentile 95% dùng p2,5 và p97,5 của Delta.
5. Replicate thiếu lớp không đủ điều kiện: thống kê số lượng và áp quy tắc xử lý đã khóa. Nếu xuất hiện nhiều hoặc quá ít cluster độc lập, báo CI không đáng tin cậy; không tiếp tục resample đến khi có CI đẹp.
6. CI này phản ánh biến thiên block test có điều kiện trên các run đã train; muốn suy luận đồng thời về seed có thể dùng hierarchical bootstrap và công bố rõ phương pháp.

Nếu chỉ có một đợt attack và một đợt benign, hàng triệu flow vẫn không tạo hàng triệu quan sát độc lập. Không dùng CI hẹp theo row để tuyên bố cải thiện chắc chắn.

Với tuyên bố thắng nhiều baseline, cần xử lý multiple comparisons: có thể báo simultaneous bootstrap intervals hoặc dùng Bonferroni với M phép so sánh đã đăng ký (mức mỗi CI là `1 - 0,05/M`). M bao gồm cả hai dataset nếu tuyên bố đồng thời trên cả hai; không chỉ chọn các đối thủ thuận lợi sau test. Giữ CI 95% của đối thủ validation-selected làm kiểm chứng chính và ghi các phép so sánh khác đúng vai trò.

## 7. Mẫu bảng kết quả

Bảng binary bên dưới là bảng phụ. Bảng chính đa lớp phải có một dòng/model/track với Accuracy, Macro-Precision, Macro-Recall, Macro-F1, weighted-F1, FPR_BENIGN và thời gian suy luận; đính kèm bảng từng lớp và confusion matrix K×K. Với báo cáo đa seed, ghi mean/std cùng số seed thực tế.

Mỗi dataset/protocol có bảng riêng, cùng định nghĩa target flow và cùng train budget. Mọi ô dưới đây là placeholder.

| Model/track | Macro-F1 (mean ± std) | Recall_ATTACK | Recall_BENIGN | FPR | AP_ATTACK | AP_BENIGN |
| --- | --- | --- | --- | --- | --- | --- |
| DT / flow-only, history — mỗi track một dòng khi đo | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO |
| RF / flow-only, history | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO |
| XGBoost / flow-only, history | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO |
| SVM / flow-only, history | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO |
| KNN / flow-only, history | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO |
| TCN gốc | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO |
| TCN mở rộng | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO |

Bảng phụ phải có Accuracy, Precision/F1 từng lớp, balanced accuracy, ROC-AUC, support, FP/FN tuyệt đối. Đính kèm confusion matrix counts và normalized theo hàng; hình normalized không thay được counts.

| So sánh | Delta Macro-F1 | CI | Delta FPR | Biên đạt? | Kết luận |
| --- | --- | --- | --- | --- | --- |
| TCN mở rộng − baseline chọn bằng validation | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐÁNH GIÁ |
| TCN mở rộng − TCN gốc | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐÁNH GIÁ |

Thêm từng baseline vào bảng so sánh nếu tuyên bố vượt tất cả. Bảng ablation A0–A4 dùng cùng thang đo, kèm parameter count.

## 8. Tài nguyên và thời gian suy luận

Đo CPU/GPU model, RAM/VRAM, số threads, batch size, dtype và phiên bản thư viện. Ghi train time (giây), peak memory (MB, ghi cách quy đổi), model size (MB), inference throughput (flow đích/giây), latency median/p95 (ms).

- Đo batch = 1 cho latency và batch cố định cho throughput; warm-up trước, đồng bộ GPU khi đo thời gian.
- Tách thời gian preprocessing/windowing và model inference; nếu báo end-to-end phải tính cả hai.
- TCN cần L flow lịch sử: báo thời gian chờ tích lũy lịch sử và coverage riêng, không đồng nhất latency kernel với độ trễ phát hiện.
- Nếu model dùng GPU còn baseline CPU, công bố rõ; đo thêm CPU cho TCN nếu muốn so chi phí triển khai cùng nền tảng.
- Không gọi đây là phát hiện sớm giữa flow khi input gồm thống kê toàn flow.

## 9. Phân tích lỗi và xử lý khi chưa đạt

Phân tích FN/FP theo loại tấn công gốc, protocol, port, khoảng thời gian, nhóm, độ dài cửa sổ và mức thiếu dữ liệu. Không dùng các lát cắt này để thay test chính bằng lát cắt dễ hơn.

Nếu TCN chưa vượt baseline:

1. Kiểm tra lỗi triển khai: mapping nhãn, chiều score, target alignment, padding, loss và khả năng tối ưu.
2. Dùng validation để phân tích lịch sử có bổ sung thông tin không; xem history baseline và ablation.
3. Đối chiếu tính gần trần, mất cân bằng, domain shift và số cluster độc lập.
4. Các cải tiến tiếp theo cần ngân sách/giao thức mới; nếu đã xem test, dùng test mới cho xác nhận.
5. Kết luận **chưa đạt yêu cầu cải thiện**, trình bày điểm thật, giới hạn và hướng tiếp theo. Không giảm baseline, làm cân bằng test, xóa mẫu khó hoặc báo kết quả fabricated.

## 10. Bố cục báo cáo cuối

1. Câu hỏi nghiên cứu, hai dataset, nguồn và phạm vi thực dùng.
2. EDA, chất lượng, schema, nhãn và leakage audit.
3. Split, thời điểm thông tin khả dụng, nhóm/window và support/coverage.
4. Baseline, TCN, giả thuyết mở rộng, tuning budget và môi trường.
5. Kết quả từng dataset, mean/std, paired Delta/CI, chỉ số bảo vệ.
6. Ablation, phân tích lỗi, chi phí và giới hạn tổng quát hóa.
7. Kết luận đạt/chưa đạt từng dataset và từng điều kiện; đường dẫn artifacts để tái lập.

Chỉ kết luận sau khi có bằng chứng thực nghiệm. Bộ tài liệu hiện tại hoàn thiện quy trình và tiêu chí, chưa chứng minh TCN đạt metrics cao hơn baseline.

## 11. So sánh các module và toàn pipeline

Gaussian cho nhãn bất thường, classifier cho loại tấn công, graph/beaconing cho host/window botnet: không xếp điểm của các đơn vị khác nhau chung một bảng rồi kết luận model tốt nhất. Báo bảng riêng mỗi nhiệm vụ. Khi so cùng nhiệm vụ binary, phải quy đổi về cùng target IDs/window, ground truth và phạm vi coverage.

Nếu Gaussian làm tầng lọc, đánh giá classifier độc lập trên toàn test và cả cascade end-to-end. Mẫu attack bị Gaussian bỏ qua vẫn là FN của pipeline, không loại khỏi mẫu số. Log tỷ lệ chuyển tầng, recall qua mỗi tầng, latency toàn pipeline và số cảnh báo sau gộp. Module graph chạy song song nếu cần đánh giá botnet không phụ thuộc gate.

Realtime báo riêng detection rate theo sự kiện, FP trên benign windows, false alerts/giờ benign, time-to-first-alert và packet drop. So offline với replay/live chỉ khi cùng extractor, schema, timing policy và đơn vị nhãn; xem tài liệu 11.
