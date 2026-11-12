# Giai đoạn 6 — Thang đo, kiểm chứng cải thiện và báo cáo

Cập nhật 12/11/2026 theo [kế hoạch 200k](../private/plan/master-plan-200k-tcn-linux.md). Protocol chính là benchmark phân tầng/group split trong phạm vi capture, có padding/mask và common targets; không phải temporal holdout. Các quy định dưới đây là phương pháp đánh giá, chưa xác nhận đã có kết quả mới.

## 1. Mục tiêu, input và output

**Input:** cấu hình đã khóa của năm baseline flow-only, RF-history/XGBoost-history và TCN A0/A1/A2; paired predictions trên cùng target IDs; nhãn thật, group/block metadata và logs tài nguyên.

**Output:** `metrics_by_seed.csv`, `metrics_summary.csv`, `paired_comparison.csv`, confusion matrices, PR/ROC curves, `error_analysis.md`, `final_report.md` riêng cho hai dataset.

Mọi bảng chưa đo phải để `CHƯA ĐO`, không điền số giả định hoặc ghi mục tiêu như kết quả. Độ tốt của mô hình được đánh giá trên test giữ kín sau khi hoàn tất lựa chọn bằng validation.

## 2. Thang đo thống nhất

### 2.1. Đa lớp — kết quả chính

Khóa K lớp gồm BENIGN và từng loại tấn công. Với mỗi lớp c, dùng one-vs-rest để định nghĩa TP_c/FP_c/FN_c, Precision_c, Recall_c và F1_c. `Macro-F1 = sum(F1_c)/K`; weighted-F1 dùng support làm trọng số; balanced accuracy đa lớp là mean recall các lớp. Báo Accuracy, bảng Precision/Recall/F1/support từng lớp và confusion matrix K×K có hàng thật, cột dự đoán, thứ tự theo mapping cố định.

Dự đoán bằng argmax score lớp. SVM decision scores có thể dùng argmax nếu API trả score phù hợp từng lớp; không đưa pairwise one-vs-one scores trực tiếp vào argmax lớp. Nếu báo ROC-AUC đa lớp, dùng xác suất hợp lệ và ghi OvR/OvO, macro/weighted; AP từng lớp dùng OvR score và nhãn nhị phân tương ứng. Các metric này là bổ sung.

Tính FPR_BENIGN trên benchmark bằng số benign bị dự đoán thành bất kỳ attack / số benign. Có thể gộp mọi attack để tính Recall_ATTACK và AP tổng, nhưng phải giữ bảng đa lớp. Giữ K và thứ tự lớp đã khóa khi tính macro; zero_division=0 theo quy tắc công bố, đồng thời đánh dấu lớp support=0 là không đánh giá được và ghi phạm vi macro không đầy đủ. Không âm thầm bỏ lớp để nâng điểm. Train thiếu một lớp test thì không đủ điều kiện closed-set cho phạm vi đó; báo open-set riêng.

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

## 4. Khóa lựa chọn và mở test

1. Xác minh hai benchmark theo [03](03_tien_xu_ly_va_chia_tap.md): khoảng 200.000 unique flow/dataset, mọi row là target, không history ngoài benchmark, đúng group/split/mask và train-only transforms.
2. Hoàn thành tuning trên train/validation: năm flow-only (DT/RF/XGBoost/LinearSVC/KNN), RF-history, XGBoost-history và A0/A1/A2. Hai history models bắt buộc theo phương pháp dự án, không phải yêu cầu mới của thầy.
3. Chọn riêng tham chiếu tốt nhất trong năm flow-only và tham chiếu tốt nhất khi tính cả hai history, **bằng validation**. Chọn cấu hình/checkpoint từng model theo Macro-F1 và quy tắc hòa trong [04](04_mo_hinh_baseline.md). A2 phải được báo riêng dù A0/A1 tốt hơn.
4. Khóa benchmark/split/targets/features/window/mapping hashes, siêu tham số, seed set, checkpoint/threshold rule, metric chính và ngân sách. Biên cải thiện/CI nếu dùng phải đăng ký trước test.
5. Seed chính 42 cho lượt đầu; nếu đủ thời gian, thêm hai seed cố định như 13/2026 cho finalists. Báo rõ model nào được lặp; không chọn seed tốt nhất. Một seed không có std huấn luyện hoặc bằng chứng ổn định nhiều seed.
6. Sau khi khóa toàn bộ lựa chọn, tạo test predictions trên cùng toàn bộ target IDs; join một-một, y/mapping/score columns khớp. Không mở test để chọn k, lr, class weight hoặc cấu hình sampling.
7. Không refit train+validation trong protocol chính. Nếu sửa lỗi triển khai sau test, lưu lý do/ảnh hưởng và chạy lại model liên quan; tối ưu tiếp theo test là exploratory hoặc cần test mới độc lập.

Chưa có đầy đủ đối thủ/OOM/timeout phải ghi thiếu kết quả; không điền metric 0 hoặc bỏ dòng để tuyên bố đã thắng. Các baseline cũ khác benchmark không được đưa vào bảng chính.

## 5. Diễn giải yêu cầu “TCN cao hơn baseline”

**Yêu cầu trực tiếp của thầy:** metrics TCN mở rộng cao hơn baseline trên cùng dataset. Thầy chưa quy định metric ưu tiên, biên tăng, số seed hoặc ý nghĩa thống kê. Dự án chọn trước **Macro-F1 đa lớp** để cụ thể hóa; vẫn báo đầy đủ các metric và đánh đổi, riêng từng dataset.

Báo `Delta Macro-F1 = MacroF1_A2 - MacroF1_reference`. Nếu có cùng bộ seed, báo mean các chênh lệch theo seed; nếu chỉ một seed, đây là chênh lệch quan sát của run đó. Nếu phạm vi lặp seed khác giữa đối thủ, ghi rõ và không mô tả là so ghép cặp cùng seed.

| So sánh | Vai trò | Giới hạn kết luận |
| --- | --- | --- |
| A2 với từng model trong năm flow-only | Đối chiếu R05 với năm baseline đề tài | Cùng targets nhưng TCN có thêm history |
| A2 với RF-history/XGBoost-history | Đối chứng bắt buộc của dự án về khai thác cùng history | Thống kê history không giữ toàn bộ thứ tự; không bao phủ mọi kiến trúc |
| A1 với A0 | Ảnh hưởng weighted loss | Không phải tác dụng attention |
| A2 với A1 | Phần mở rộng attention pooling + last-state head | Cùng backbone/loss/weights/budget; parameter count khác |

Nêu riêng baseline flow-only chọn bằng validation và baseline chọn từ cả bảy đối thủ. Công bố điểm test mọi model đã khóa, không đổi đối thủ sau khi nhìn test. Nếu một đối thủ có test Macro-F1 cao hơn A2 thì không tuyên bố vượt tất cả. Nếu A2 chỉ thắng flow-only nhưng thua history, kết luận cải thiện so với flow-only trên benchmark này, chưa vượt các đối chứng dùng lịch sử. Nếu A2 không hơn A1, chưa có bằng chứng phần mở rộng giúp cải thiện.

**Khuyến nghị kiểm chứng mạnh hơn, không phải gate thầy đã chốt hoặc điều kiện bắt buộc lượt nhanh:** Delta ≥0,005 (0,5 điểm phần trăm), CI 95% có cận dưới >0; Delta FPR không tăng quá 0,001, Recall_ATTACK/Recall_BENIGN không giảm quá 0,005. Chỉ dùng như tiêu chí đăng ký trước test; nếu chưa chạy CI thì ghi CHƯA ĐO. Tăng nhỏ hơn biên là “cao hơn về số học, chưa đạt biên khuyến nghị”, không biến thành một ngưỡng thầy đã giao.

Yêu cầu không có nghĩa mọi metric tăng đồng thời: FPR/latency càng thấp càng tốt, có đánh đổi giữa recall và false alarms. Kết luận riêng từng dataset, metric và tập đối thủ; không lấy trung bình hai dataset để che kết quả chưa đạt. Không bảo đảm thiết kế attention sẽ thắng baseline.

## 6. Bất định và phạm vi suy luận

### 6.1. Seed và CI theo nguồn lực

Một seed chính là ngân sách lượt đầu. Nếu lặp thêm seed, báo mean ± sample std với số seed thực tế của từng model, không chọn seed theo test, không nhân số target vì chạy nhiều lần. Std seed chỉ đo biến thiên huấn luyện trên cùng split, không đo đầy đủ bất định dữ liệu/sự kiện. Model deterministic không cần tạo biến thiên giả.

CI là phân tích bổ sung nếu đủ nguồn lực; không coi 5 seed/2.000 bootstrap là yêu cầu bắt buộc của kế hoạch nhanh. Nếu làm paired bootstrap:

1. Lấy mẫu theo **component hoặc nhóm lớn hơn bao phủ phụ thuộc** với cùng các nhóm được rút cho A2 và đối thủ; giữ toàn bộ targets trong nhóm. Không bootstrap từng window chồng lấn như IID.
2. Khóa seed/replicates trước test, ví dụ 2.000 replicate và percentile CI 95%. Tính metric rồi Delta trong mỗi replicate; nếu nhiều seed, lấy mean chênh lệch seed theo mục tiêu đã đăng ký.
3. Thống kê replicate thiếu lớp và quy tắc xử lý trước; không lấy mẫu lại đến khi CI đẹp. Ít cluster độc lập hoặc lớp chỉ một sự kiện thì báo CI không đáng tin cậy.
4. Bootstrap component vẫn có thể bỏ sót phụ thuộc giữa các block của cùng sự kiện/capture. CI có điều kiện theo benchmark này, không chứng minh unseen-event generalization. Nếu không có đủ nhóm độc lập thì không đưa kết luận ý nghĩa thống kê mạnh.
5. Tuyên bố đồng thời thắng nhiều đối thủ/hai dataset cần công bố family so sánh và điều chỉnh multiple comparisons; CI của một đối thủ validation-selected không tự xác nhận mọi phép so sánh.

### 6.2. Giới hạn benchmark phải ghi trong báo cáo

- Sampling phân tầng lớp khác tỷ lệ raw; validation/test giữ nguyên phân bố **benchmark đã khóa**, không resample theo model. Accuracy/precision/FPR không chuyển trực tiếp thành số false alerts trên mạng thật.
- Split theo block/component trong capture; không temporal holdout, không bảo đảm cách ly toàn sự kiện, có thể còn tương quan giữa các split. Predictor fingerprint không thay event ground truth.
- History chỉ từ block đã chọn, không stream raw đầy đủ; một phần target chỉ có một token thật. Báo valid_length/span theo split/lớp và metrics phụ theo valid length.
- Timestamp precision và completion estimate giới hạn thứ tự; causal Conv1d không chứng minh strict event-time causality.
- Linux dùng extractor/live stream khác nguồn có thể có domain shift; parity và lab trong [10](10_trien_khai_realtime_linux.md) là bằng chứng riêng.

## 7. Mẫu bảng kết quả

Mỗi dataset có bảng đa lớp riêng; mỗi model một dòng. Lưu đủ per-class precision/recall/F1/support, K×K confusion matrix counts và normalized theo hàng. Không để bảng binary thay bảng chính. Mọi ô chưa đo ghi CHƯA ĐO.

| Model/track | Accuracy | Macro-F1 | Weighted-F1 | Balanced accuracy | FPR_BENIGN | Predict time |
| --- | --- | --- | --- | --- | --- | --- |
| Dummy / phụ | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO |
| DT / flow-only | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO |
| RF / flow-only | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO |
| XGBoost / flow-only | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO |
| LinearSVC / flow-only | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO |
| KNN / flow-only | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO |
| RF-history / bắt buộc dự án | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO |
| XGBoost-history / bắt buộc dự án | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO |
| A0 / TCN + CE | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO |
| A1 / TCN + weighted CE | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO |
| A2 / TCN attention + weighted CE | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO |

Đính kèm Macro-Precision/Recall, Recall_ATTACK/Recall_BENIGN, support, FP/FN tuyệt đối và bảng tài nguyên. AP/ROC-AUC bổ sung chỉ tính khi có score hợp lệ cho định nghĩa tương ứng; không ép LinearSVC decision score thành probability. Đa seed ghi mean/std/n thực, một seed ghi run/seed ID.

| So sánh | Delta Macro-F1 | CI nếu đã chạy | Delta FPR | Kết luận |
| --- | --- | --- | --- | --- |
| A2 − flow-only reference chọn bằng validation | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐÁNH GIÁ |
| A2 − reference trong cả bảy đối thủ chọn bằng validation | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐÁNH GIÁ |
| A2 − A1: phần mở rộng | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐÁNH GIÁ |
| A1 − A0: weighting | CHƯA ĐO | CHƯA ĐO | CHƯA ĐO | CHƯA ĐÁNH GIÁ |

Thêm Delta với từng đối thủ nếu tuyên bố vượt tất cả; báo parameter count và chi phí A0/A1/A2, không dùng ablation A0–A4 từ thiết kế cũ.

## 8. Tài nguyên và thời gian suy luận

Đo CPU/GPU model, RAM/VRAM, số threads, batch size, dtype và phiên bản thư viện. Ghi train time (giây), peak memory (MB, ghi cách quy đổi), model size (MB), inference throughput (flow đích/giây), latency median/p95 (ms).

- Đo batch = 1 cho latency và batch cố định cho throughput; warm-up trước, đồng bộ GPU khi đo thời gian.
- Tách thời gian preprocessing/windowing và model inference; nếu báo end-to-end phải tính cả hai.
- TCN dùng tối đa L flow với padding/mask: không bắt buộc chờ đủ L; báo valid length, reset/coverage và thời gian chờ flow hoàn tất. Không đồng nhất latency kernel với độ trễ phát hiện.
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
3. Sampling raw → benchmark khoảng 200k, group/component split, thời điểm thông tin khả dụng, padding/mask và support/valid-length coverage.
4. Năm flow-only, RF/XGBoost-history, TCN A0/A1/A2, giả thuyết mở rộng, tuning budget và môi trường.
5. Kết quả từng dataset, số seed thực, paired Delta, CI nếu đã chạy và đánh đổi metrics.
6. Ablation, phân tích lỗi, chi phí, phân bố benchmark khác raw, giới hạn within-capture/timestamp/short history và live domain shift.
7. Kết luận đạt/chưa đạt từng dataset và từng điều kiện; đường dẫn artifacts để tái lập.

Chỉ kết luận sau khi có bằng chứng thực nghiệm. Bộ tài liệu hiện tại hoàn thiện quy trình và tiêu chí, chưa chứng minh TCN đạt metrics cao hơn baseline.

## 11. So sánh các module và toàn pipeline

Gaussian cho nhãn bất thường, classifier cho loại tấn công, graph/beaconing cho host/window botnet: không xếp điểm của các đơn vị khác nhau chung một bảng rồi kết luận model tốt nhất. Báo bảng riêng mỗi nhiệm vụ. Khi so cùng nhiệm vụ binary, phải quy đổi về cùng target IDs/window, ground truth và phạm vi coverage.

Nếu Gaussian làm tầng lọc, đánh giá classifier độc lập trên toàn test và cả cascade end-to-end. Mẫu attack bị Gaussian bỏ qua vẫn là FN của pipeline, không loại khỏi mẫu số. Log tỷ lệ chuyển tầng, recall qua mỗi tầng, latency toàn pipeline và số cảnh báo sau gộp. Module graph chạy song song nếu cần đánh giá botnet không phụ thuộc gate.

Realtime báo riêng detection rate theo sự kiện, FP trên benign windows, false alerts/giờ benign, time-to-first-alert và packet drop. So offline với replay/live chỉ khi cùng extractor, schema, timing policy và đơn vị nhãn; xem tài liệu 11.
