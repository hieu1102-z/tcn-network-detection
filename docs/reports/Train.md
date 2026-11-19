# Báo cáo huấn luyện và đánh giá mô hình phát hiện tấn công mạng

**Ngày cập nhật:** 19/11/2026 (Asia/Saigon).  
**Phạm vi:** các run `FINAL` trong `artifacts/baseline/` và `artifacts/tcn/`, đối chiếu với 12 notebook trong `notebooks/`.  
**Bài toán:** phân loại đa lớp trên benchmark CICIDS2017 gồm 10 lớp và CICDDoS2019 gồm 12 lớp, có lớp BENIGN. Báo cáo tổng hợp các lần chạy đã lưu; không huấn luyện hoặc đánh giá test lại trong quá trình viết tài liệu.

Kết quả chính: **XGBoost đạt Macro-F1 test cao nhất trên CICIDS2017: 0.9941**, còn **TCN A2 với attention đạt cao nhất trên CICDDoS2019: 0.8308**. Tăng trọng số lớp không tự động cải thiện kết quả; lợi ích của attention phụ thuộc bộ dữ liệu. Các kết luận này chỉ áp dụng cho phạm vi nhãn và cách chia benchmark hiện tại.

## 1. Nguồn dữ liệu và thiết kế thí nghiệm

### 1.1. Benchmark được sử dụng

| Thuộc tính | CICIDS2017 | CICDDoS2019 |
| --- | --- | --- |
| Source run preprocess | `20261118T171644-28c13510` | `20261117T200149-24f34b6d` |
| Tổng target | 200.061 | 200.047 |
| Train | 140.152 | 139.976 |
| Validation | 30.022 | 30.098 |
| Test | 29.887 | 29.973 |
| Số lớp | 10 | 12 |
| Số predictor sau impute/encode | 16 | 16 |
| Representation lưu trên đĩa | `float32`, đã impute/encode, chưa scale | `float32`, đã impute/encode, chưa scale |
| Seed baseline | 42 | 42 |
| Seed TCN A0/A1/A2 | 30 | 42 |

Số dòng và nguồn được lấy từ `data_reference.json` của các run baseline; cấu hình TCN lấy từ `config.json` của run cha. Đã đối chiếu `source_run`, hash manifest, hash common targets và hash feature schema: năm baseline và TCN của từng dataset cùng tham chiếu một benchmark. Vì vậy, các mô hình dự đoán cùng target IDs và cùng nhãn; baseline dùng flow đích, TCN được sử dụng thêm lịch sử hợp lệ của flow đó.

Benchmark dùng **group split trong phạm vi capture**, với tỷ lệ mục tiêu khoảng 70%/15%/15%. Việc chia tập đã thực hiện ở preprocess; notebook train không chia lại hoặc lấy một tập train nhỏ riêng cho từng thuật toán. Đây không phải phép thử giữ riêng ngày mới, host mới hoặc sự kiện tấn công chưa thấy. Chi tiết quy trình dữ liệu nằm trong [báo cáo preprocess](preprocess.md).

### 1.2. Phạm vi nhãn

- **CICIDS2017:** BENIGN, Bot, DDoS, DoS GoldenEye, DoS Hulk, DoS Slowhttptest, DoS slowloris, FTP-Patator, PortScan và SSH-Patator.
- **CICDDoS2019:** BENIGN, DrDoS_DNS, DrDoS_LDAP, DrDoS_MSSQL, DrDoS_NetBIOS, DrDoS_NTP, DrDoS_SNMP, DrDoS_SSDP, DrDoS_UDP, Syn, TFTP và UDP-lag.

CICIDS2017 đã loại Heartbleed, Web Attack - Sql Injection, Infiltration, Web Attack - XSS và Web Attack - Brute Force; CICDDoS2019 đã loại WebDDoS. Lý do theo metadata là hạn chế số mẫu hoặc số nhóm độc lập để đánh giá. Kết quả trong báo cáo không chứng minh khả năng phát hiện các nhãn đã loại và không đại diện cho toàn bộ tập nhãn gốc.

Quyết định phạm vi nhãn được đưa ra sau khi đã xem các thí nghiệm cũ, như đã công bố trong báo cáo preprocess. Vì vậy, không so Macro-F1 của benchmark này với phạm vi nhãn cũ để kết luận mô hình đã cải tiến.

### 1.3. Feature và đầu vào mô hình

Vector đầu vào gồm 13 feature số: Flow Duration, Source Port, Destination Port, Total Fwd Packets, Total Backward Packets, Total Length of Fwd Packets, Total Length of Bwd Packets, Fwd Packet Length Mean, Bwd Packet Length Mean, Flow IAT Mean, Flow IAT Std, Flow Bytes/s và Flow Packets/s. Ba chiều còn lại là one-hot Protocol theo thứ tự `0`, `17`, `6`.

IP, timestamp, Flow ID, tên file và chỉ số dòng không được đưa trực tiếp vào vector predictor. Metadata thời gian/host được dùng để dựng lịch sử và kiểm tra hợp đồng dữ liệu.

| Nhóm mô hình | Đầu vào | Chuẩn hóa bổ sung khi train |
| --- | --- | --- |
| Decision Tree, Random Forest, XGBoost | Một vector 16 feature của target | Không scale |
| SVM, KNN | Một vector 16 feature của target | StandardScaler fit trên toàn bộ train |
| TCN A0/A1/A2 | Cửa sổ tối đa 16 flow, mỗi flow 16 feature | StandardScaler fit trên từng train flow duy nhất, trước khi dựng cửa sổ |

Scaler không fit trên validation/test, history lặp hoặc padding. Với TCN, cửa sổ thiếu lịch sử được đệm trái bằng 0 **sau scaling**, đi kèm mask để phân biệt token thật và token đệm. Các mô hình dùng cùng số target nhưng khác lượng ngữ cảnh đầu vào; chênh lệch baseline–TCN không thể quy hoàn toàn cho kiến trúc.

### 1.4. Chỉ số và nguyên tắc chọn mô hình

Chỉ số chọn trial/checkpoint là **validation Macro-F1 trên toàn bộ lớp trong mapping**; nếu bằng điểm thì giữ lựa chọn xuất hiện trước. Test chỉ đánh giá mô hình đã chốt, không refit trên train + validation.

- **Accuracy:** tỷ lệ dự đoán đúng trên mọi target.
- **Macro-Precision, Macro-Recall, Macro-F1:** trung bình không trọng số theo lớp; Macro-F1 là trung bình F1 từng lớp, không phải F1 tính lại từ hai giá trị macro còn lại.
- **Weighted-F1:** trung bình F1 có trọng số support, dễ chịu ảnh hưởng của lớp nhiều mẫu.
- **Balanced accuracy:** bằng Macro-Recall trong bài toán đa lớp này, nên không lặp cột riêng trong bảng kết quả.
- **FPR BENIGN:** số target BENIGN bị dự đoán thành bất kỳ lớp tấn công nào chia cho tổng target BENIGN; càng thấp càng tốt.

Metric tổng thể được lưu với `zero_division=0`; cả 16 kết quả test đều không thiếu support của lớp trong mapping. Các bảng chính dùng thang 0–1 và làm tròn bốn chữ số; FPR được đổi sang %. Chênh lệch viết bằng **điểm phần trăm (đpt)** là hiệu metric nhân 100, không phải phần trăm tăng tương đối.

## 2. Quá trình huấn luyện baseline

### 2.1. Quy trình thực hiện

Mỗi dataset có năm notebook độc lập trong [notebooks/baseline](../../notebooks/baseline/), lần lượt cho Decision Tree, Random Forest, XGBoost, SVM và KNN. Quy trình chung:

1. Đọc cấu hình benchmark, schema, mapping và danh sách common targets; kiểm tra marker `OFFLINE_COMPLETED`, checksum và các gate về dữ liệu/rò rỉ.
2. Tải train và validation theo đúng thứ tự target; kiểm tra shape, số lớp, feature hữu hạn và thứ tự cột. Các `data_checks.csv` ghi nhận NaN = 0, Inf = 0, không trùng cột và đúng schema ở hai tập này.
3. Với từng trial, khởi tạo estimator mới và fit toàn bộ train. SVM/KNN fit scaler chỉ trên train; XGBoost tính sample weight chỉ từ nhãn train.
4. Đánh giá toàn bộ validation, chọn trial bằng Macro-F1 và lưu duy nhất `best_model.joblib` cùng metadata. Nạp lại mô hình để kiểm tra khả năng tái sử dụng và điểm validation.
5. Sau khi các trial và bước kiểm tra validation thành công, notebook tự mở test một lần với mô hình đã chốt. `test_protocol.json` ghi `refit=false`.
6. Lưu trials, metrics, per-class report, confusion matrices, predictions có `target_row_id`, thông tin môi trường và nguồn dữ liệu.

Cả 10 run baseline `FINAL` đều có `status=completed`, `test_completed=true`. Các notebook hiện có cell đã thực thi và không có output lỗi được lưu. Đây là bằng chứng trạng thái các run hiện có, không phải kết luận rằng chưa từng có thử nghiệm thất bại trước đó.

### 2.2. Cấu hình thử nghiệm

| Mô hình | Cấu hình được thử | Cách xử lý mất cân bằng và chi tiết |
| --- | --- | --- |
| Decision Tree | `max_depth` = 20 hoặc 11; `min_samples_leaf=5` | `class_weight=balanced`; 1 luồng |
| Random Forest | 200 cây; depth 10/5 ở CICIDS2017, 20/10 ở CICDDoS2019; leaf = 5 | `max_features=sqrt`, `balanced_subsample`, bootstrap; 4 luồng |
| XGBoost | Tối đa 1.000 boosting rounds; depth 6 hoặc 3; learning rate 0.05 | `subsample=0.7`, `colsample_bytree=0.7`, `min_child_weight=5`, `reg_lambda=5`; balanced sample weight; CPU hist, 4 luồng |
| SVM | **LinearSVC**, `C=0.1`, `max_iter=20000`, `tol=0.001`, `dual=auto` | StandardScaler train-only, `class_weight=balanced`; 1 luồng |
| KNN | `n_neighbors` = 5 hoặc 11; `weights=distance`, `p=2` | StandardScaler train-only, tìm kiếm `brute`; 2 luồng |

Mỗi dataset có 9 trial đã lưu: hai trial cho mỗi mô hình trừ SVM chỉ có một trial. Phạm vi này là tìm kiếm cấu hình nhỏ, chưa phải tối ưu siêu tham số toàn diện. Các trial baseline không phải epoch.

Riêng XGBoost có hai mức lựa chọn: **round tốt nhất trong một trial theo validation logloss không weight**, với early stopping patience 50; **trial tốt nhất theo validation Macro-F1**. Không được đồng nhất hai tiêu chí này. Mô hình đa lớp dùng `multi:softprob` và dự đoán bằng argmax.

### 2.3. Kết quả lựa chọn bằng validation

| Dataset | Mô hình | Macro-F1 trial 1 | Macro-F1 trial 2 | Trial được chọn và tham số chính |
| --- | --- | ---: | ---: | --- |
| CICIDS2017 | Decision Tree | 0.9805 | 0.9073 | Trial 1, depth 20 |
| CICIDS2017 | Random Forest | 0.9928 | 0.8550 | Trial 1, depth 10, 200 cây |
| CICIDS2017 | XGBoost | 0.9955 | 0.9961 | Trial 2, depth 3, 996 rounds được giữ |
| CICIDS2017 | LinearSVC | 0.7744 | — | Trial 1, C = 0.1 |
| CICIDS2017 | KNN | 0.9748 | 0.9711 | Trial 1, k = 5 |
| CICDDoS2019 | Decision Tree | 0.7223 | 0.7075 | Trial 1, depth 20 |
| CICDDoS2019 | Random Forest | 0.7334 | 0.7191 | Trial 1, depth 20, 200 cây |
| CICDDoS2019 | XGBoost | 0.7251 | 0.7261 | Trial 2, depth 3, 360 rounds được giữ |
| CICDDoS2019 | LinearSVC | 0.5692 | — | Trial 1, C = 0.1 |
| CICDDoS2019 | KNN | 0.6965 | 0.6996 | Trial 2, k = 11 |

Trên CICIDS2017, giới hạn cây quá nông làm giảm đáng kể Macro-F1: Decision Tree depth 11 đạt 0.9073 và Random Forest depth 5 đạt 0.8550. Với XGBoost, depth 3 lại nhỉnh hơn depth 6 trong hai trial hiện có. Điều này cho thấy ảnh hưởng của độ sâu phụ thuộc thuật toán; không có quy tắc chung rằng cây càng sâu càng tốt.

LinearSVC đã hội tụ trong hai run: `n_iter=139` ở CICIDS2017 và `211` ở CICDDoS2019, không có warning được ghi trong trial. Điểm thấp của cấu hình được lưu vì vậy không phải do run này dừng trước hội tụ. Notebook có ghi chú C = 1 không hội tụ, nhưng cấu hình đó không phải trial kết quả `FINAL` và không được đưa vào bảng số liệu.

**Lựa chọn baseline theo validation:** XGBoost cho CICIDS2017; Random Forest cho CICDDoS2019. Việc XGBoost đạt Macro-F1 test cao hơn Random Forest trên CICDDoS2019 là kết quả quan sát sau đánh giá, không phải căn cứ đổi lựa chọn validation.

Nguồn: `config.json`, `trials.csv` và `best_metadata.json` trong [baseline CICIDS2017](../../artifacts/baseline/cicids2017/) và [baseline CICDDoS2019](../../artifacts/baseline/cicddos2019/).

## 3. Quá trình huấn luyện TCN và phần mở rộng attention

### 3.1. Dựng chuỗi và kiến trúc

Hai notebook [TCN-cicids2017.ipynb](../../notebooks/TCN/TCN-cicids2017.ipynb) và [TCN-cicddos2019.ipynb](../../notebooks/TCN/TCN-cicddos2019.ipynb) dùng cửa sổ kết thúc tại target, dài tối đa 16 flow. History phải thuộc cùng block, capture, host đích và split, theo đúng thứ tự thời gian kết thúc flow. Cấu hình block tối đa 64 flow, khoảng cách phiên 120 giây và độ trải cửa sổ tối đa 600 giây. Không loại target chỉ vì chưa đủ 16 timestep.

Dataset giữ ma trận feature duy nhất của từng split và index lịch sử, dựng tensor `[16 feature, 16 timestep]` khi lấy mẫu. Cách này tránh lưu toàn bộ các cửa sổ chồng lặp thành một tensor lớn. Train chỉ shuffle thứ tự target, không đảo thứ tự timestep; batch cuối được giữ.

Backbone gồm projection Conv1D kernel 1, sau đó ba residual block với dilation `[1, 2, 4]`. Mỗi block có hai causal Conv1D kernel 3, ReLU và dropout; padding chỉ về bên trái. Mask được áp vào input, projection và sau từng convolution/residual để giá trị từ token đệm không lan vào token thật. Receptive field lý thuyết là `1 + 2 × (3−1) × (1+2+4) = 29` timestep, đủ phủ cửa sổ tối đa 16.

| Biến thể | Readout và head | Loss | Ý nghĩa đối chiếu |
| --- | --- | --- | --- |
| A0 — `A0_tcn_last_ce` | Hidden state ở timestep cuối → linear classifier | CrossEntropy không class weight | Mốc TCN cơ sở |
| A1 — `A1_tcn_last` | Giống A0 | Weighted CrossEntropy | A1−A0 khảo sát class weighting |
| A2 — `A2_tcn_attention` | Masked attention pooling nối với hidden state cuối → linear classifier | Cùng Weighted CrossEntropy với A1 | A2−A1 khảo sát attention pooling kèm head nối |

Attention A2 tính score qua Conv1D 1×1 → Tanh → Conv1D 1×1, mask vị trí đệm trước softmax rồi lấy tổng hidden state có trọng số. So sánh A2−A1 bao gồm cả pooling và head có đầu vào lớn hơn, không tách riêng tác dụng attention khỏi thay đổi số tham số. A2−A0 thay đổi cả loss lẫn readout.

### 3.2. Thiết lập tối ưu

| Tham số | CICIDS2017 | CICDDoS2019 |
| --- | --- | --- |
| Channels | 64 | 32 |
| Dropout | 0.25 | 0.40 |
| Optimizer | AdamW | AdamW |
| Learning rate ban đầu | 0.001 | 0.0005 |
| Weight decay | 0.0001 | 0.01 |
| Batch size | 256 | 256 |
| Số epoch tối đa | 60 | 60 |
| Early stopping patience | 20 | 10 |
| Gradient clipping norm | 1.0 | 1.0 |
| Scheduler | Tắt | ReduceLROnPlateau theo validation Macro-F1 |
| Scheduler factor/patience | Không áp dụng | 0.5 / 4; threshold tuyệt đối 0.0001; min LR 0.00001 |
| Thiết bị thực tế | CUDA, NVIDIA GeForce RTX 2050 | CUDA, NVIDIA GeForce RTX 2050 |

Trong từng dataset, ba biến thể dùng chung seed, backbone, scaler, target IDs và ngân sách tối đa. Seed được reset trước mỗi model và sau khởi tạo để kiểm soát RNG của quá trình train. Hai dataset có cấu hình khác nhau; không so điểm giữa chúng như cùng một bài toán.

Trọng số lớp A1/A2 được tính từ số target train của lớp `c`:

```text
u_c = 1 / sqrt(n_c)
w_c = min(u_c / mean(u), 10)
```

Trọng số thực tế dao động khoảng 0.4317–2.1764 ở CICIDS2017 và 0.5010–1.6920 ở CICDDoS2019; không lớp nào chạm cap 10. Ví dụ, Bot có 1.374 target train và weight 2.1764, trong khi BENIGN có 34.931 target và weight 0.4317. UDP-lag có 3.072 target train và weight 1.6920.

Loss A0 chia tổng CE cho số target; A1/A2 chia tổng weighted CE cho tổng weight của target trong batch. Epoch loss cộng numerator/denominator tương ứng. **Không so trực tiếp độ lớn CE và weighted CE để xếp hạng mô hình.** Train accuracy trong log là accuracy online khi trọng số mô hình đang thay đổi; validation đánh giá mô hình cuối epoch, nên hai giá trị không hoàn toàn tương đương về thời điểm đo.

### 3.3. Diễn biến huấn luyện và checkpoint

| Dataset | Biến thể | Val Macro-F1 epoch 1 | Epoch tốt nhất / đã chạy | Val Macro-F1 tốt nhất | Val Macro-F1 epoch cuối | Kết thúc |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| CICIDS2017 | A0 | 0.8738 | 47 / 60 | 0.9888 | 0.9884 | Đạt giới hạn 60 epoch |
| CICIDS2017 | A1 | 0.9051 | 34 / 54 | 0.9864 | 0.9860 | Early stopping |
| CICIDS2017 | A2 | 0.9193 | 57 / 60 | 0.9876 | 0.9864 | Đạt giới hạn 60 epoch |
| CICDDoS2019 | A0 | 0.6628 | 28 / 38 | 0.8113 | 0.8057 | Early stopping |
| CICDDoS2019 | A1 | 0.7127 | 9 / 19 | 0.8088 | 0.7980 | Early stopping |
| CICDDoS2019 | A2 | 0.7152 | 28 / 38 | 0.8243 | 0.8121 | Early stopping |

Trên CICIDS2017, A0 tăng validation Macro-F1 từ 0.8738 lên 0.9888; tại checkpoint epoch 47, train loss = 0.0170 và validation loss = 0.0286. A2 đạt checkpoint muộn hơn, ở epoch 57; train loss còn giảm từ 0.0133 tại checkpoint xuống 0.0119 ở epoch 60 trong khi validation Macro-F1 giảm từ 0.9876 xuống 0.9864. Diễn biến này cho thấy tiếp tục giảm train loss không bảo đảm cải thiện khả năng tổng quát hóa.

Trên CICDDoS2019, A1 đạt điểm tốt nhất sớm ở epoch 9. Đến epoch 19, train loss giảm từ 0.3433 xuống 0.3101 và validation loss cũng giảm từ 0.4160 xuống 0.3927, nhưng validation Macro-F1 giảm từ 0.8088 xuống 0.7980. Vì vậy, dùng Macro-F1 để giữ checkpoint có ý nghĩa khác với chọn epoch có loss thấp nhất. A2 cũng giảm train loss sau epoch 28 nhưng không vượt checkpoint tốt nhất.

Scheduler CICDDoS2019 thực tế giảm LR sau các epoch 23/33/38 ở A0, 14/19 ở A1 và 22/33/38 ở A2. LR mới áp dụng từ epoch kế tiếp; lần giảm ở epoch kết thúc run không tạo thêm bước cập nhật. Chưa có run đối chứng cùng cấu hình nhưng tắt scheduler trong nhóm `FINAL`, nên không thể định lượng riêng lợi ích scheduler.

Sau khi train, notebook nạp lại **best checkpoint**, kiểm tra điểm validation và đầu ra sau save/load, rồi mới đánh giá test ở cell riêng. Sáu hash checkpoint TCN hiện tại khớp cả `best_metadata.json` và `test_protocol.json`; kết quả test gắn với checkpoint được chọn, không phải mặc định epoch cuối.

![Learning curves TCN A0 trên CICIDS2017](../../artifacts/tcn/cicids2017/tcn_comparison/FINAL/A0_tcn_last_ce/figures/learning_curves.png)

*Hình 1. Loss train/validation và validation Macro-F1 của TCN A0 trên CICIDS2017.*

![Learning curves TCN A2 trên CICDDoS2019](../../artifacts/tcn/cicddos2019/tcn_comparison/FINAL/A2_tcn_attention/figures/learning_curves.png)

*Hình 2. TCN A2 trên CICDDoS2019; checkpoint tốt nhất ở epoch 28, run dừng ở epoch 38.*

Nguồn: `epochs.csv`, `best_metadata.json`, `resources.json`, `class_weights.csv` và `config.json` trong [TCN CICIDS2017](../../artifacts/tcn/cicids2017/tcn_comparison/FINAL/) và [TCN CICDDoS2019](../../artifacts/tcn/cicddos2019/tcn_comparison/FINAL/).

## 4. Kết quả tổng thể trên validation và test

### 4.1. CICIDS2017 — 10 lớp

Toàn bộ mô hình đánh giá trên cùng 29.887 target test, gồm 7.485 BENIGN. P/R trong bảng là Macro-Precision/Macro-Recall; chỉ cột Val F1 lấy từ validation.

| Mô hình | Val Macro-F1 | Test Accuracy | Test P | Test R | Test Macro-F1 | Test Weighted-F1 | FPR BENIGN (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Decision Tree | 0.9805 | 0.9883 | 0.9735 | 0.9785 | 0.9758 | 0.9883 | 2.5651 |
| Random Forest | 0.9928 | 0.9957 | 0.9887 | 0.9957 | 0.9921 | 0.9957 | 1.2959 |
| **XGBoost** | **0.9961** | **0.9965** | **0.9905** | **0.9979** | **0.9941** | **0.9965** | **1.2024** |
| LinearSVC | 0.7744 | 0.8190 | 0.7463 | 0.8415 | 0.7646 | 0.8205 | 39.9198 |
| KNN | 0.9748 | 0.9760 | 0.9667 | 0.9837 | 0.9748 | 0.9758 | 7.8557 |
| TCN A0 | 0.9888 | 0.9924 | 0.9854 | 0.9875 | 0.9864 | 0.9924 | 1.8971 |
| TCN A1 | 0.9864 | 0.9905 | 0.9741 | 0.9877 | 0.9805 | 0.9905 | 2.7923 |
| TCN A2 | 0.9876 | 0.9895 | 0.9786 | 0.9847 | 0.9815 | 0.9895 | 3.2064 |

XGBoost dẫn đầu cả validation và test; Macro-F1 test cao hơn Random Forest **0.2002 đpt** và TCN A0 **0.7678 đpt**. TCN A0 là biến thể TCN tốt nhất trên cả hai tập. Trong cấu hình hiện tại, bổ sung attention và weighted loss chưa vượt được mốc TCN CE thông thường hoặc các ensemble cây tốt nhất.

FPR thấp nhất vẫn là XGBoost, nhưng 1.2024% tương ứng **90/7.485 flow BENIGN** bị báo thành tấn công. TCN A2 có 240 cảnh báo sai trên cùng số BENIGN. Accuracy tổng cao vì vậy vẫn cần đi kèm phân tích tải cảnh báo. LinearSVC có FPR tới 39.9198%, không phù hợp để lựa chọn từ nhóm cấu hình hiện có dù suy luận nhanh.

### 4.2. CICDDoS2019 — 12 lớp

Toàn bộ mô hình đánh giá trên cùng 29.973 target test, gồm 7.509 BENIGN.

| Mô hình | Val Macro-F1 | Test Accuracy | Test P | Test R | Test Macro-F1 | Test Weighted-F1 | FPR BENIGN (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Decision Tree | 0.7223 | 0.8304 | 0.7478 | 0.7499 | 0.7450 | 0.8297 | 0.4794 |
| Random Forest | 0.7334 | 0.8473 | 0.7718 | 0.7650 | 0.7626 | 0.8427 | **0.0533** |
| XGBoost | 0.7261 | 0.8470 | 0.7754 | 0.7758 | 0.7694 | 0.8424 | 0.3995 |
| LinearSVC | 0.5692 | 0.6669 | 0.5843 | 0.5952 | 0.5638 | 0.6557 | 19.3102 |
| KNN | 0.6996 | 0.8111 | 0.7367 | 0.7205 | 0.7222 | 0.8056 | 0.6259 |
| TCN A0 | 0.8113 | 0.8856 | 0.8451 | 0.8272 | 0.8234 | 0.8792 | 0.7990 |
| TCN A1 | 0.8088 | 0.8813 | 0.8327 | 0.8240 | 0.8201 | 0.8766 | 2.5436 |
| **TCN A2** | **0.8243** | **0.8857** | **0.8475** | **0.8317** | **0.8308** | **0.8839** | 0.8523 |

TCN A2 dẫn đầu validation và test. Macro-F1 test cao hơn XGBoost **6.1398 đpt** và Random Forest **6.8227 đpt**. Cả ba TCN đều vượt năm baseline về Macro-F1 test, cho thấy đầu vào chuỗi kết hợp TCN có lợi trong benchmark này. Tuy nhiên, chưa có đối chứng TCN với history bị loại hoặc đảo, nên chưa tách được tác dụng ngữ cảnh thời gian khỏi kiến trúc.

Random Forest có FPR thấp nhất: **4/7.509 BENIGN**, so với 30 ở XGBoost, 60 ở TCN A0 và 64 ở TCN A2. Do đó, A2 tốt nhất về phân loại đa lớp tổng thể, còn Random Forest có ưu điểm về giảm báo động giả BENIGN trong các run đang xét. Không có một mô hình thắng mọi tiêu chí.

Nguồn bảng 4.1–4.2: `validation_metrics.json`, `test_metrics.json` của từng model; số cảnh báo sai đối chiếu với `test_confusion_counts.csv`.

## 5. So sánh TCN cơ sở, class weighting và attention

### 5.1. Ablation theo Macro-F1

| Dataset | Đối chiếu | Δ validation (đpt) | Δ test (đpt) | Diễn giải |
| --- | --- | ---: | ---: | --- |
| CICIDS2017 | A1 − A0 | −0.2410 | −0.5902 | Weighted CE làm giảm Macro-F1 trong run này |
| CICIDS2017 | A2 − A1 | +0.1270 | +0.1018 | Attention/head nối cải thiện nhẹ so với A1 |
| CICIDS2017 | A2 − A0 | −0.1140 | −0.4884 | Phần mở rộng chưa vượt TCN CE cơ sở |
| CICDDoS2019 | A1 − A0 | −0.2463 | −0.3306 | Weighted CE riêng lẻ chưa cải thiện |
| CICDDoS2019 | A2 − A1 | +1.5515 | +1.0694 | Attention/head nối cải thiện so với cùng weighted loss |
| CICDDoS2019 | A2 − A0 | +1.3052 | +0.7388 | Cấu hình kết hợp tốt hơn mốc A0 |

Δ validation lấy từ `ablation_deltas.json`, Δ test tính từ các `test_metrics.json` tương ứng. Mỗi dataset chỉ có một seed TCN, nên các chênh lệch nhỏ chưa có khoảng tin cậy hoặc bằng chứng ý nghĩa thống kê.

Weighted CE giảm Macro-F1 ở cả hai dataset và làm FPR tăng: từ 1.8971% lên 2.7923% ở CICIDS2017, từ 0.7990% lên 2.5436% ở CICDDoS2019. Tăng ưu tiên lớp ít mẫu có thể đổi ranh giới dự đoán và đánh đổi precision, không bảo đảm nâng F1. Ví dụ, Bot trên CICIDS2017 có recall tăng nhẹ từ 0.9589 lên 0.9658 khi chuyển A0 → A1, nhưng precision giảm từ 0.9302 xuống 0.8571, kéo F1 giảm.

Attention cải thiện so với A1 trên cả hai bộ, rõ hơn ở CICDDoS2019. Tuy vậy, lợi ích không đồng đều theo lớp và A2 vẫn dùng weighted CE. Muốn kết luận đầy đủ về tương tác giữa loss và readout cần thêm biến thể **attention + CE không weight**, đồng thời lặp nhiều seed.

### 5.2. Chất lượng từng lớp trên CICIDS2017

Bảng dưới là **F1 test theo lớp**, không phải recall.

| Lớp | Support test | XGBoost | TCN A0 | TCN A1 | TCN A2 |
| --- | ---: | ---: | ---: | ---: | ---: |
| BENIGN | 7.485 | 0.9935 | 0.9858 | 0.9821 | 0.9800 |
| Bot | 292 | 0.9733 | 0.9444 | 0.9082 | 0.9158 |
| DDoS | 4.928 | 0.9996 | 0.9993 | 0.9998 | 0.9995 |
| DoS GoldenEye | 1.408 | 0.9863 | 0.9968 | 0.9950 | 0.9922 |
| DoS Hulk | 6.592 | 0.9970 | 0.9961 | 0.9973 | 0.9959 |
| DoS Slowhttptest | 829 | 0.9958 | 0.9928 | 0.9904 | 0.9922 |
| DoS slowloris | 884 | 0.9966 | 0.9706 | 0.9678 | 0.9747 |
| FTP-Patator | 1.158 | 1.0000 | 0.9914 | 0.9881 | 0.9872 |
| PortScan | 5.440 | 0.9999 | 0.9962 | 0.9945 | 0.9919 |
| SSH-Patator | 871 | 0.9989 | 0.9908 | 0.9818 | 0.9858 |

Bot là lớp ít target nhất và là điểm yếu tương đối của cả bốn cấu hình, dù không có lớp nào thiếu support. XGBoost đạt recall Bot = 1.0000 nhưng precision = 0.9481; không thể diễn giải thành không có lỗi Bot. TCN A0 lại tốt hơn XGBoost ở F1 DoS GoldenEye, cho thấy kết quả tổng thể không đồng nghĩa thắng ở mọi lớp.

![Confusion matrix chuẩn hóa XGBoost trên CICIDS2017](../../artifacts/baseline/cicids2017/xgboost/FINAL/figures/test_confusion_normalized.png)

*Hình 3. Confusion matrix test chuẩn hóa theo hàng của XGBoost. Các tỷ lệ được đọc theo nhãn thật.*

### 5.3. Chất lượng từng lớp và nhầm lẫn trên CICDDoS2019

| Lớp | Support test | Random Forest F1 | XGBoost F1 | TCN A0 F1 | TCN A2 F1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| BENIGN | 7.509 | 0.9995 | 0.9979 | 0.9956 | 0.9955 |
| DrDoS_DNS | 2.432 | 0.6381 | 0.6174 | 0.7859 | 0.7614 |
| DrDoS_LDAP | 1.600 | 0.5406 | 0.5636 | 0.7156 | 0.7228 |
| DrDoS_MSSQL | 2.304 | 0.9679 | 0.9661 | 0.9786 | 0.9784 |
| DrDoS_NetBIOS | 2.176 | 0.9670 | 0.9646 | 0.9622 | 0.9624 |
| DrDoS_NTP | 1.152 | 0.9857 | 0.9811 | 0.9965 | 0.9905 |
| DrDoS_SNMP | 2.432 | 0.8149 | 0.8003 | 0.9295 | 0.9307 |
| DrDoS_SSDP | 1.728 | 0.3653 | 0.3376 | 0.2704 | 0.4055 |
| DrDoS_UDP | 1.920 | 0.5841 | 0.5982 | 0.6333 | 0.6050 |
| Syn | 1.344 | 0.8340 | 0.8410 | 0.9168 | 0.9159 |
| TFTP | 4.736 | 0.9960 | 0.9977 | 0.9919 | 0.9945 |
| UDP-lag | 640 | 0.4575 | 0.5672 | 0.7046 | 0.7068 |

A2 cải thiện nhiều so với baseline ở LDAP, SNMP và UDP-lag. So với A0, phần tăng nổi bật nằm ở SSDP: F1 từ 0.2704 lên 0.4055, nhưng F1 DNS và UDP lại giảm. Vì vậy, attention đang thay đổi cách phân bổ lỗi giữa các lớp, chưa giải quyết hoàn toàn các nhóm khó phân biệt.

Confusion matrix A2 chỉ ra các lỗi lớn:

| Nhãn thật → dự đoán | Số target sai | Tỷ lệ trong lớp thật |
| --- | ---: | ---: |
| DrDoS_SSDP → DrDoS_UDP | 1.140 / 1.728 | 65.9722% |
| DrDoS_UDP → DrDoS_SSDP | 567 / 1.920 | 29.5313% |
| DrDoS_DNS → DrDoS_LDAP | 695 / 2.432 | 28.5773% |
| UDP-lag → Syn | 209 / 640 | 32.6563% |

SSDP có recall chỉ 0.3397 dù A2 là mô hình tổng thể tốt nhất. Đây là lỗi cần ưu tiên nếu mục tiêu là xác định đúng loại tấn công. Với A2, recall phát hiện tấn công sau khi gộp mọi nhãn tấn công thành một nhóm đạt **0.9998**, nhưng Macro-F1 phân loại 12 lớp chỉ **0.8308**. Mô hình phát hiện được phần lớn flow tấn công song còn nhầm loại; hai mục tiêu phải được báo cáo riêng.

![Confusion matrix chuẩn hóa TCN A2 trên CICDDoS2019](../../artifacts/tcn/cicddos2019/tcn_comparison/FINAL/A2_tcn_attention/figures/test_confusion_normalized.png)

*Hình 4. Cặp SSDP–UDP và DNS–LDAP là các vùng nhầm lẫn đáng chú ý của TCN A2.*

Nguồn: `test_per_class.csv` và `test_confusion_counts.csv` của các mô hình tương ứng.

### 5.4. Ảnh hưởng độ dài lịch sử hợp lệ

| Dataset / mô hình | Target có history = 1 | Macro-F1 nhóm history = 1 | Target có history = 16 | Macro-F1 nhóm history = 16 |
| --- | ---: | ---: | ---: | ---: |
| CICIDS2017 / A0 | 1.461 | 0.8575 | 19.987 | 0.9920 |
| CICIDS2017 / A2 | 1.461 | 0.8409 | 19.987 | 0.9893 |
| CICDDoS2019 / A0 | 1.471 | 0.6621 | 19.047 | 0.8285 |
| CICDDoS2019 / A2 | 1.471 | 0.6546 | 19.047 | 0.8383 |

Các nhóm được trích từ `test_by_valid_length.csv`; chúng là hai đầu của dải 1–16, không bao gồm toàn bộ test trong bảng này. Nhóm đủ 16 timestep chiếm khoảng 66.9% test CICIDS2017 và 63.5% test CICDDoS2019. Các nhóm được nêu không thiếu lớp trong mapping.

Macro-F1 của nhóm chỉ có một flow thấp hơn nhóm đủ lịch sử, nhưng đây là phân tích các nhóm target khác nhau với phân bố khác nhau, chưa phải bằng chứng nhân quả rằng thêm history sẽ làm cùng một target tốt hơn. Không chọn model bằng các nhóm test này. Kết quả gợi ý cần kiểm tra riêng giai đoạn khởi động/thiếu history khi đưa vào hệ thống.

## 6. Thời gian, kích thước mô hình và tài nguyên

### 6.1. Môi trường thực nghiệm và phạm vi đo

| Nhóm run | Môi trường được lưu |
| --- | --- |
| Baseline CICIDS2017 | Windows 11; CPU AMD, 16 logical CPU; RAM khoảng 23.31 GiB; Python 3.14.4 |
| Baseline CICDDoS2019 | Windows 11; CPU Intel, 12 logical CPU; RAM khoảng 15.65 GiB; Python 3.13.14 |
| TCN cả hai dataset | Windows 11; CPU Intel, 12 logical CPU; RAM khoảng 15.65 GiB; Python 3.13.14; RTX 2050; PyTorch 2.11.0+cu128, CUDA runtime 12.8 |

Các environment ghi NumPy 2.5.4, pandas 3.0.6, scikit-learn 1.9.1 và XGBoost 3.4.1. **Baseline CICIDS2017 và TCN chạy trên máy/môi trường khác nhau**, nên không dùng thời gian hiện có để khẳng định thuật toán nào nhanh hơn một cách công bằng.

Ngay cả trên cùng máy, phạm vi đo cũng khác:

- Baseline `fit_seconds` là thời gian fit của **trial được chọn**, không phải tổng thời gian tìm kiếm mọi trial. Predict time gồm dự đoán theo batch và ghép kết quả, loại trừ đọc dữ liệu và tính metrics.
- TCN `fit_and_validation_seconds` bao gồm vòng train, validation từng epoch và các công việc lưu/kiểm tra trong khoảng đo của notebook. Thời gian evaluate test gồm dựng window, chuyển thiết bị, inference và tính loss, loại trừ tải split và tính các metrics sau đó.
- Batch suy luận baseline là 4.096, riêng KNN 1.024; TCN dùng 256. Throughput là số target/giây ngoại tuyến trong phạm vi đo trên, chưa phải tốc độ xử lý packet hoặc thông lượng toàn hệ thống realtime.

### 6.2. Chi phí baseline

Kích thước là file `best_model.joblib`, đơn vị KiB = 1.024 byte, gồm bundle được lưu theo notebook.

| Dataset | Mô hình | Fit trial chọn (giây) | Predict test (giây) | Target/giây | File (KiB) |
| --- | --- | ---: | ---: | ---: | ---: |
| CICIDS2017 | Decision Tree | 1.382 | 0.015 | 2.006.580 | 26.54 |
| CICIDS2017 | Random Forest | 13.211 | 0.771 | 38.754 | 3392.41 |
| CICIDS2017 | XGBoost | 84.399 | 1.177 | 25.383 | 1833.14 |
| CICIDS2017 | LinearSVC | 15.773 | 0.032 | 945.447 | 3.55 |
| CICIDS2017 | KNN | 0.145 | 11.926 | 2.506 | 2364.90 |
| CICDDoS2019 | Decision Tree | 1.242 | 0.017 | 1.733.094 | 240.20 |
| CICDDoS2019 | Random Forest | 17.743 | 1.223 | 24.516 | 35727.10 |
| CICDDoS2019 | XGBoost | 50.605 | 0.506 | 59.263 | 836.17 |
| CICDDoS2019 | LinearSVC | 59.041 | 0.036 | 826.495 | 3.83 |
| CICDDoS2019 | KNN | 0.110 | 12.997 | 2.306 | 2200.05 |

KNN có fit rất ngắn nhưng dự đoán chậm nhất trong nhóm baseline, phù hợp với việc giữ mẫu và tìm láng giềng bằng brute force. Fit nhanh không đồng nghĩa chi phí vận hành thấp. Decision Tree có thời gian dự đoán thấp và file nhỏ, nhưng chất lượng kém hơn các ensemble dẫn đầu. LinearSVC nhỏ và nhanh nhưng mất nhiều chất lượng/FPR trong cấu hình này.

XGBoost CICDDoS2019 có Macro-F1 test nhỉnh hơn Random Forest và file nhỏ hơn nhiều, trong khi Random Forest có FPR thấp hơn. Đây là đánh đổi cần cân nhắc theo yêu cầu thực tế, thay vì chọn chỉ từ Accuracy.

### 6.3. Chi phí TCN

| Dataset | Model | Số tham số | Checkpoint (KiB) | Train + val (giây) | Evaluate test (giây) | Target/giây | Peak CUDA allocated (MiB) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CICIDS2017 | A0 | 75.850 | 308.95 | 1465.14 | 1.528 | 19.559 | 88.66 |
| CICIDS2017 | A1 | 75.850 | 308.95 | 1117.18 | 1.397 | 21.399 | 88.66 |
| CICIDS2017 | A2 | 80.715 | 329.15 | 1499.64 | 2.041 | 14.643 | 91.08 |
| CICDDoS2019 | A0 | 19.564 | 88.64 | 765.12 | 1.280 | 23.412 | 205.64 |
| CICDDoS2019 | A1 | 19.564 | 88.64 | 385.82 | 1.282 | 23.376 | 205.64 |
| CICDDoS2019 | A2 | 21.037 | 95.59 | 799.73 | 1.368 | 21.908 | 205.66 |

A2 tăng 4.865 tham số so với A1 ở CICIDS2017, khoảng 6.4%; ở CICDDoS2019 tăng 1.473 tham số, khoảng 7.5%. A1 có tổng thời gian thấp hơn chủ yếu đi kèm việc dừng sớm hơn, không chứng minh weighted CE làm mỗi epoch nhanh hơn. Tổng train + validation của ba TCN khoảng 68.0 phút cho CICIDS2017 và 32.5 phút cho CICDDoS2019, theo tổng trường thời gian đã lưu.

Kích thước checkpoint TCN chưa gồm scaler/schema/mapping nằm ở run cha. `peak_cuda_allocated_bytes` là bộ nhớ do PyTorch ghi nhận trong phạm vi run, không phải toàn bộ VRAM của tiến trình hoặc máy. Peak CPU RAM của baseline và TCN đều chưa đo (`null`); không được diễn giải thành dùng 0 RAM. Khác biệt peak CUDA giữa hai dataset chưa đủ dữ liệu để quy nguyên nhân chỉ từ số tham số.

## 7. Nhận xét và giới hạn

### 7.1. Nhận xét rút ra từ các run hiện tại

1. **Ensemble cây là mốc so sánh mạnh trên CICIDS2017.** XGBoost và Random Forest vượt các TCN được thử cả về Macro-F1 và FPR. TCN phức tạp hơn chưa tạo lợi ích trên benchmark này; lựa chọn nghiên cứu hợp lý là giữ XGBoost làm mốc, A0 làm mốc TCN.
2. **TCN có lợi thế rõ hơn trên CICDDoS2019.** A2 dẫn đầu ở validation và test, nhất là ở nhiều lớp mà baseline còn yếu. Tuy nhiên, cặp SSDP–UDP vẫn gây nhiều lỗi; Accuracy 0.8857 không đồng nghĩa mọi lớp đạt chất lượng cao.
3. **Class weighting cần được kiểm chứng bằng metric mục tiêu.** A1 giảm Macro-F1 so với A0 ở cả hai dataset và tăng báo động giả BENIGN; lợi ích ở recall của một số lớp có thể đi kèm precision thấp hơn.
4. **Attention có cải thiện nhưng phụ thuộc dữ liệu.** A2 hơn A1 trên cả hai dataset, song chỉ vượt A0 ở CICDDoS2019. Không đủ căn cứ tuyên bố attention luôn tốt hơn TCN last state.
5. **Lựa chọn mô hình phụ thuộc mục tiêu.** Nếu chọn bằng validation Macro-F1, ứng viên là XGBoost cho CICIDS2017 và A2 cho CICDDoS2019. Nếu ưu tiên giảm báo động giả, Random Forest CICDDoS2019 là đối chứng đáng giữ. Các ứng viên này vẫn cần kiểm định vận hành trước khi triển khai.

Feature importance cung cấp thêm gợi ý về đặc trưng mô hình cây khai thác: XGBoost CICIDS2017 có gain importance cao nhất ở Protocol TCP/UDP, rồi Destination Port; Random Forest CICDDoS2019 nổi bật ở Fwd Packet Length Mean, Source Port và Total Length of Fwd Packets. Đây là độ quan trọng theo mô hình/phương pháp đang dùng, không phải quan hệ nhân quả; mức phụ thuộc protocol/port cũng cần được kiểm tra trên dữ liệu mới. Nguồn là `feature_importance.csv` của từng run.

### 7.2. Giới hạn khi diễn giải

- Chỉ đánh giá subset 10/12 lớp và benchmark khoảng 200.000 target mỗi dataset; phân bố đã qua lựa chọn mẫu, không đại diện trực tiếp tỷ lệ lưu lượng trong mạng vận hành.
- Group split trong capture chưa kiểm tra tổng quát hóa sang thời gian, host, capture hoặc sự kiện mới. Cách ly nhóm/fingerprint giảm các dạng rò rỉ được kiểm tra, nhưng không thay thế một phép thử ngoài phân phối.
- Baseline và TCN khác thông tin đầu vào; các thuật toán cũng có ngân sách tìm kiếm và regularization khác nhau. So sánh cho biết chất lượng các cấu hình đã chạy, chưa chứng minh ưu thế tuyệt đối của họ thuật toán.
- Mỗi cấu hình chốt chỉ có một seed; CICIDS2017 còn dùng seed khác giữa baseline và TCN. Chưa có trung bình nhiều lần chạy, độ lệch chuẩn hoặc khoảng tin cậy.
- Các chênh lệch validation–test có thể chịu ảnh hưởng phân bố lớp/nhóm giữa hai tập. Không chọn lại tham số hoặc báo cáo lựa chọn chính dựa vào thứ hạng test.
- Softmax TCN chưa calibration; attention weight không phải bằng chứng nhân quả hoặc lời giải thích bảo đảm đúng cho cảnh báo.
- Chưa có đo latency p95/p99, thông lượng end-to-end, bộ nhớ CPU cực đại hoặc đánh giá extractor realtime. Cấu hình TCN hiện ghi `deployment_ready=false`.

### 7.3. Hướng kiểm chứng tiếp theo

Ưu tiên lặp nhiều seed trên cùng benchmark và báo cáo trung bình/độ phân tán; bổ sung attention + CE, đối chứng không có history và các độ dài cửa sổ được khóa bằng validation. Với CICDDoS2019, cần tập trung phân tích feature và lỗi SSDP–UDP, DNS–LDAP, UDP-lag–Syn thay vì chỉ tăng Accuracy tổng.

Sau đó, đo các ứng viên trên cùng phần cứng và cùng phạm vi thời gian, gồm scaler/dựng window, cùng batch size phù hợp và latency khi ít mẫu. Để đánh giá triển khai, cần thêm holdout theo thời gian/sự kiện, dữ liệu mạng mới và đối chiếu feature từ extractor thực tế. Nếu tiếp tục thay đổi thiết kế sau khi đã đọc test hiện tại, phải công bố việc đó và dùng tập kiểm định mới cho kết luận cuối cùng.

## 8. Truy vết kết quả và trạng thái artifacts

| Nội dung cần kiểm tra | Nguồn trực tiếp |
| --- | --- |
| Quy trình, loader, kiến trúc và vòng train baseline | [notebooks/baseline](../../notebooks/baseline/) |
| Quy trình, kiến trúc và vòng train TCN | [notebooks/TCN](../../notebooks/TCN/) |
| Baseline CICIDS2017 | [artifacts/baseline/cicids2017](../../artifacts/baseline/cicids2017/) — `<model>/FINAL/` |
| Baseline CICDDoS2019 | [artifacts/baseline/cicddos2019](../../artifacts/baseline/cicddos2019/) — `<model>/FINAL/` |
| TCN CICIDS2017 | [artifacts/tcn/cicids2017/tcn_comparison/FINAL](../../artifacts/tcn/cicids2017/tcn_comparison/FINAL/) |
| TCN CICDDoS2019 | [artifacts/tcn/cicddos2019/tcn_comparison/FINAL](../../artifacts/tcn/cicddos2019/tcn_comparison/FINAL/) |
| Tham số, nguồn và môi trường | `config.json`, `data_reference.json`, `feature_schema.json`, `label_mapping.json`, `environment.json` |
| Lựa chọn baseline | `trials.csv`, `best_metadata.json`, `validation_metrics.json` |
| Diễn biến/lựa chọn TCN | `<model>/epochs.csv`, `<model>/best_metadata.json`, `validation_comparison.csv`, `ablation_deltas.json` |
| Kết quả chính và lỗi theo lớp | `test_metrics.json`, `test_per_class.csv`, `test_confusion_counts.csv`, `test_confusion_normalized.csv` trong thư mục model |
| Mẫu dự đoán và giao thức test | `test_predictions.csv`, `test_protocol.json`, `run_status.json` |
| Chi phí TCN và độ dài history | `<model>/resources.json`, `<model>/test_by_valid_length.csv` |

**Trạng thái bảng tổng hợp khi viết báo cáo:** cả hai `comparison.csv` còn ghi `test_status=not_evaluated` và chưa có cột metric test. Tuy nhiên, từng A0/A1/A2 đã có `test_metrics.json`, per-class report, predictions và `test_protocol.json`; `run_status.json` liệt kê đủ ba `tested_models` và `test_completed=true`. Trường `status` của run cha vẫn là `validation_completed`, do cell test chỉ bổ sung các trường test. Vì vậy, báo cáo dùng kết quả trực tiếp trong từng thư mục model và đối chiếu giao thức/checkpoint, không coi bảng tổng hợp chưa cập nhật là bằng chứng chưa test. Các artifact nguồn được giữ nguyên khi viết báo cáo.

Code hai notebook sau đó đã được sửa để tự tổng hợp sau test. Các run cũ có thể cập nhật riêng hai bảng dẫn xuất theo [hướng dẫn cập nhật artifacts TCN](update_tcn_artifacts.md), không cần train hoặc test lại.
