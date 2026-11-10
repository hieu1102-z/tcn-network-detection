# Giai đoạn 3 — Tiền xử lý, chia tập và tạo chuỗi

## 1. Mục tiêu, input và output

**Input:** raw đã khóa, manifest, mapping nhãn, quyết định EDA và metadata thời gian/nhóm.

**Output:** `split_manifest.parquet`, `feature_schema.json`, `label_mapping.json`, `preprocessor.pkl`, `windows_manifest.parquet`, các mảng feature/nhãn và `preprocessing_report.md` theo dataset/protocol. Parquet và deep learning cần bổ sung thư viện khi triển khai; không phải đầu ra hiện có.

Nguyên tắc: **xác định split trước → fit trên train → transform từng split → tạo cửa sổ trong từng split**. Mỗi bước có cấu hình và log số bản ghi trước/sau.

## 2. Bảng dữ liệu và định danh

Tách dữ liệu thành hai phần:

| Phần | Trường ví dụ | Có đưa vào X không? |
| --- | --- | --- |
| Metadata | row_id, source_hash, capture_id, timestamp, availability_time, group_id, split | Không |
| Định danh mạng | IP nguồn/đích, Flow ID | Dùng dựng nhóm và kiểm toán; không dùng trực tiếp |
| Feature | Duration, packet/byte statistics, IAT, flags, protocol, port | Theo schema được khóa trên train |
| Nhãn | label_raw, label_canonical, label_binary | Chỉ là y, không nằm trong feature |

`availability_time` là lúc flow hoàn tất, ước tính từ start time + duration chỉ sau khi xác minh ý nghĩa và đơn vị hai cột. Với pipeline phát hiện sau flow, sắp xếp theo lúc thông tin flow trở nên khả dụng. Sắp theo start time rồi dùng toàn bộ thống kê của flow có thể sử dụng thông tin chưa có tại thời điểm dự đoán.

## 3. Protocol chia tập chính

### 3.1. Temporal/group holdout trong từng dataset

1. Xác định capture độc lập và các phiên thời gian. Khóa nhóm cửa sổ đề xuất là `(capture_id, destination_host, session_id)`; session tách khi gián đoạn vượt G, với G được chọn từ train. Không dùng nhãn để chia session.
2. Chọn các block thời gian liên tiếp theo thứ tự: train sớm nhất, validation kế tiếp, test muộn nhất. Tỷ lệ 70/15/15 là mốc dự toán, không phải yêu cầu chính xác theo từng dòng.
3. Các block là đơn vị chia; không chia ngẫu nhiên flow trong cùng sự kiện ngắn. Một host có thể xuất hiện ở nhiều thời điểm: protocol này đo tổng quát hóa theo thời gian, không mặc nhiên đo tới host mới.
4. Có thể tách một chuỗi host tại biên split để tạo các `segment_id` riêng; không cửa sổ nào dùng flow ngoài segment của nó. Nếu tuyên bố session/group holdout, toàn session/group phải nằm trong đúng một split.
5. Purge các flow có khoảng tồn tại cắt qua mốc chia; thêm khoảng cách thời gian (embargo) tối thiểu bằng horizon lịch sử tối đa H giữa hai tập. Mọi cửa sổ phải có độ dài thời gian không quá H. Chọn và lưu H, G cùng đơn vị từ train trước tuning.
6. Kiểm tra support của từng lớp trong mỗi split và khả năng tạo cửa sổ. Nếu một lớp chỉ nằm ở một block, chưa đủ điều kiện closed-set đa lớp; sửa protocol trước huấn luyện hoặc báo riêng open-set. Không chuyển sang binary để thay thế kết quả đa lớp còn thiếu.
7. Nếu temporal split không đủ support, thiết kế **group holdout theo các phiên độc lập** có hỗ trợ lớp, công bố đó là protocol khác và giới hạn suy luận. Không chuyển sang random row split rồi giữ tên temporal.

Mọi mốc chia và file inclusion được khóa trước huấn luyện. Chỉ dùng thông tin nhãn tổng quan để xác minh protocol có thể đánh giá; không thử nhiều split rồi chọn split có TCN tốt nhất.

### 3.2. Protocol bổ sung

- **Official train/test:** với CICDDoS2019, chỉ dùng khi xác minh được file tương ứng từ nguồn tải; lấy validation từ phần train bằng block/group. Ghi nhận khác biệt nhãn và lớp chưa thấy.
- **Random row split:** chỉ là đối chứng với pipeline cũ. Không dùng cửa sổ lấy từ row ngẫu nhiên để chứng minh lợi ích thời gian.
- **Host/session unseen:** nếu đủ nhóm, giữ nguyên nhóm ở một split để đo khả năng khái quát khác với temporal holdout.

Các protocol có bảng kết quả riêng. Không so baseline của protocol A với TCN của protocol B.

## 4. Làm sạch và biến đổi

1. Chuẩn hóa schema, nhãn theo mapping tường minh; nhãn trống/lạ làm fail hoặc cách ly có lý do. Cùng predictor nhưng khác nhãn chưa chứng minh nhãn nguồn sai: giữ từng nhãn, đánh dấu nhóm nhiều nhãn và giữ nhóm cùng split. Chỉ sửa/cách ly mâu thuẫn nguồn khi có bằng chứng độc lập, không chọn majority label.
2. Nhận diện duplicate thu thập bằng metadata và dấu vết nguồn trước split; cố định quy tắc giữ bản xuất hiện sớm nhất hoặc cô lập cả nhóm duplicate. Kiểm tra giao cắt split sau chia. Không xóa flow hợp lệ chỉ vì feature giống nhau.
3. Loại label/ID khỏi X, inf → NaN; ép kiểu có log lỗi. Cột hằng, all-missing hoặc near-constant được quyết định trên train; giữ schema cố định ở validation/test.
4. Fit median imputer trên train. Nếu lấy mẫu train để fit do dữ liệu lớn, dùng reservoir/mẫu có seed và ghi kích thước, phân bố; không dùng mặc định các dòng đầu như đại diện toàn train.
5. Tùy chọn log1p cho feature không âm và đuôi dài; clipping quantile chỉ học trên train. Không clipping vô điều kiện khiến mất tín hiệu tấn công.
6. SVM/KNN/TCN dùng StandardScaler hoặc RobustScaler fit trên train. DT/RF/XGBoost có thể dùng feature đã impute chưa scale; báo khác biệt preprocessing cho từng model.
7. Protocol là biến phân loại, cân nhắc one-hot có xử lý unknown; port có thể giữ dạng số hoặc nhóm theo miền đã khai báo. Không dùng LabelEncoder tùy ý tạo thứ tự giả cho biến phân loại. Sau encoding phải có danh sách feature và thứ tự cố định.
8. Tính class weight từ train: `w_c = N_train / (K * n_c_train)`. Đây là giá trị khởi đầu, có thể gây trọng số rất lớn; kiểm tra và tuning chỉ trên validation.
9. Không resample validation/test. Với chuỗi, ưu tiên weighted loss hoặc sampling cửa sổ train, tránh SMOTE tạo flow tổng hợp rồi giả lập thứ tự thời gian.

Nguồn nguyên tắc tránh leakage: [scikit-learn — Common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html).

## 5. Tạo chuỗi TCN và các mẫu baseline tương ứng

### 5.1. Hợp đồng cửa sổ

- Bắt đầu với L = 32 flow; khảo sát L ∈ {16, 32, 64} trên train/validation.
- Sắp tăng theo `availability_time`, dùng row_id làm tie-break đã định nghĩa; ghi giới hạn nếu timestamp quá thô để xác định thứ tự.
- Cửa sổ `W_t = [x_(t-L+1), ..., x_t]` trong cùng segment và split, khoảng thời gian không vượt H.
- Nhãn `y_t` là nhãn **flow cuối**, không lấy majority label hay nhãn ở tương lai.
- Dùng stride = 1 làm khởi điểm; được phép chồng lấn trong cùng split, tuyệt đối không qua biên.
- Chính sách chính: bỏ các điểm chưa đủ lịch sử; lưu `excluded_reason` và tỷ lệ bị bỏ theo lớp. Padding có mask là ablation riêng nếu cần tăng coverage.
- Nếu tuning L, dùng tập flow đích đủ điều kiện cho **L_max = 64** và H/G đã khóa để mọi ứng viên dự đoán cùng row_id. Không để validation/test của model L=16 và L=64 khác nhau.

Tensor NumPy thường ở dạng `[N, L, F]`; với `Conv1d` PyTorch chuyển thành `[N, F, L]`. `y` dạng `[N]`; logits nhị phân `[N]` hoặc `[N, 1]` phải thống nhất trong loss.

Với bài toán chính đa lớp, `y` là integer ID trong `[0,K-1]`, logits `[N,K]`, không one-hot y khi dùng cross-entropy chuẩn. Cố định mapping gồm BENIGN và các loại tấn công, thứ tự score columns, K và hash mapping trong mọi model bundle. Không dùng quy tắc tên file thay nhãn gốc.

Với realtime, lưu thêm `feature_mode=completed_flow|timeout_flow|snapshot`, timeout, window duration, stride, hướng flow và extractor version. Track snapshot phải trích feature tại từng thời điểm có sẵn và có nhãn tương ứng; không tái sử dụng full-flow features làm dữ liệu phát hiện sớm. Chi tiết tại [tài liệu PCAP](07_pcap_va_trich_xuat_dac_trung.md).

### 5.2. Đối chứng công bằng

| Track | Input mô hình | y và test IDs |
| --- | --- | --- |
| Flow-only baseline | Feature `x_t` của flow cuối | Cùng y_t, cùng target_row_id với TCN |
| History baseline — bắt buộc để kết luận lợi ích kiến trúc | Feature flow cuối + mean/std/min/max của feature trong W_t + độ dài thời gian cửa sổ | Cùng W_t, cùng y_t và target_row_id |
| TCN gốc/mở rộng | Toàn bộ chuỗi W_t | Cùng W_t, cùng y_t và target_row_id |

History features chỉ tổng hợp thông tin có trong W_t; không gồm nhãn. Có thể thử flatten cửa sổ như đối chứng bổ sung nhưng cần dự toán RAM. Nếu TCN chỉ thắng flow-only và thua history baseline, kết luận là lợi ích của lịch sử, chưa chứng minh ưu thế kiến trúc.

Tập test đầy đủ flow có thể được đánh giá phụ cho flow-only baseline, nhưng không đưa điểm đó vào bảng so sánh chính với TCN trên tập đã lọc lịch sử.

## 6. Metadata và kiểm tra cần có

`windows_manifest` chứa `window_id`, `target_row_id`, `segment_id`, `split`, `start_time`, `end_time`, `history_row_ids` hoặc tham chiếu offset, `y`. `split_manifest` chứa toàn bộ row_id và lý do loại.

Các assertion cần triển khai trước train:

- Không có raw row_id dùng ở nhiều split, kể cả flow chỉ làm lịch sử.
- Không duplicate thu thập hoặc group bắt buộc cô lập giao cắt split.
- Mỗi cửa sổ cùng split/segment, đúng thứ tự và không chứa flow tương lai.
- Không label/ID trong X; feature hữu hạn sau transform, schema và thứ tự đồng nhất.
- Transformer fit bằng train IDs; class weight chỉ tính trên train labels.
- Mọi model có đúng cùng danh sách target_row_id cho bảng chính.
- Đối soát số dòng trước/sau và coverage từng lớp sau windowing.

## 7. Pipeline hiện có và phần temporal cần bổ sung

`src/preprocess.py` gọi pipeline chính trong `src/preprocessing/pipeline.py`: đọc CSV raw theo chunk, mapping nhãn có kiểm tra, cleaning theo EDA, chuẩn hóa float32 trước nhóm, giữ port có kiểm tra miền, chia nguyên nhóm theo histogram nhãn qua `splitting.py`, chọn training subset và fit transformer trên toàn subset. Metadata giữ riêng khỏi X. Nhóm nhiều nhãn được giữ nguyên và báo cáo; không quarantine mặc định. Trùng sau các phép chiếu train-only được ghi chẩn đoán riêng, không đồng nhất với raw duplicate.

Đầu ra là feature shard NumPy đã impute/encode chưa scale, metadata CSV, manifest SQLite và transformer dùng chung cho loader. Đây là track bảng theo nhóm predictor, chưa phải temporal/capture holdout. Các mục temporal/windowing phía trên là thiết kế cần bổ sung sau khi xác minh metadata, không phải tính năng đã triển khai.

Pilot track bảng từ thư mục gốc dự án:

```powershell
python src/preprocess.py --dataset cicddos2019 --nrows 10000 --chunk 1000 --train-budget 5000 --rare-class-policy train-only
```

Mỗi lần chạy tạo thư mục run mới, không ghi đè run trước. Pilot head/file không đại diện toàn dataset; `train-only` cho lớp ít nhóm phải được báo là thiếu heldout support. Hướng dẫn chạy/loader và cấu trúc thực tế tại [notes/preprocessing.md](../notes/preprocessing.md); phạm vi môn học tại [private/plan](../private/plan/README.md).

## 8. Điều kiện nghiệm thu

Có báo cáo tất cả assertion, hash split/windows/schema/transformers, counts mỗi lớp trước/sau tạo chuỗi và cấu hình H/G/L. Không dùng processed CSV cũ đã mất metadata để dựng lại trục thời gian bằng vị trí dòng.

## 9. Cấu hình thực thi benchmark hiện tại

Track bảng môn học dùng benchmark trước grouping: CICIDS2017 tối đa 10.000 dòng hợp lệ/lớp; CICDDoS2019 tối đa 8.000/lớp. Lớp dưới cap giữ toàn bộ dòng hợp lệ. Seed 42, split nguyên nhóm khoảng 70/15/15 và `--train-budget all` để fit/xuất toàn bộ train, không lấy train subset lần hai. Counts dự kiến tối đa theo EDA là 79.323 và 96.439; counts/split thực tế ghi trong report. Phân bố benchmark khác raw; không suy thành temporal holdout hoặc chuỗi TCN. Cấu hình mới chưa chạy dữ liệu thật. Lệnh thực thi tại [hướng dẫn](../notes/preprocessing.md), mục 8–9; các ngân sách khác trong tài liệu là tùy chọn.
