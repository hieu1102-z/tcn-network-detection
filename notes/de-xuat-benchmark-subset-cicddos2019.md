# Đề xuất benchmark subset CICDDoS2019 cho môn học

**Cấu hình chính mới thay thế các mức ngân sách dưới đây:** CICIDS2017 cap 10.000/lớp, CICDDoS2019 cap 8.000/lớp; seed 42, chia khoảng 70/15/15, dùng toàn bộ train với `--train-budget all`. Xem [hướng dẫn cập nhật](preprocessing.md). Chưa chạy dữ liệu thật theo cấu hình mới. Nội dung cap 20.000/train 50.000 dưới đây giữ làm lịch sử thiết kế.

**Ngày:** 09/11/2026. **Trạng thái:** đã triển khai bộ chọn subset và cache tái sử dụng; đã kiểm thử dữ liệu tổng hợp, chưa chạy benchmark trên dataset thật. Người dùng chạy thủ công theo [hướng dẫn preprocessing, mục 8](preprocessing.md#8-benchmark-subset-cicddos2019).

## 1. Phạm vi đề xuất

Giữ CICIDS2017 đã preprocess toàn tập, với training subset 55.530 dòng của run hiện có. Với CICDDoS2019, chọn một benchmark subset cố định để giảm dung lượng và chi phí chạy đủ năm baseline.

Hai dataset có transformer, model và bảng kết quả riêng. Không cần cùng số dòng giữa hai bộ; các mô hình trong cùng phép so sánh phải dùng cùng train/validation/test IDs.

## 2. Cách chọn benchmark CICDDoS2019

- Tối đa **20.000 dòng hợp lệ mỗi lớp**.
- Lớp ít hơn giới hạn thì giữ toàn bộ dòng hợp lệ.
- Seed cố định **42**.
- Lấy mẫu xuyên mọi chunk/file thuộc phạm vi đã công bố, không lấy đầu mỗi CSV.

Theo phân bố EDA, 12 lớp có trên 20.000 dòng và WebDDoS có 439 dòng. Quy mô dự kiến tối đa:

```text
12 × 20.000 + 439 = 240.439 dòng
```

Counts thực tế có thể thấp hơn sau cleaning. Số dòng không đồng nghĩa số vector hoặc sự kiện độc lập; vẫn phải báo số nhóm và support.

## 3. Thứ tự xử lý để giảm dung lượng

```text
Raw đọc theo chunk
 → mapping nhãn và cleaning cố định
 → lấy mẫu theo lớp, tối đa 20.000 dòng/lớp
 → cố định subset cùng source/row IDs
 → nhóm predictor và báo nhóm nhiều nhãn
 → chia nguyên nhóm train/validation/test
 → chọn training subset và fit train-only
 → xuất dữ liệu benchmark
```

Có thể dùng reservoir sampling theo lớp. Bộ chọn cần lưu feature dạng số và tham chiếu nguồn trong giới hạn tài nguyên, không tạo manifest cấp dòng cho toàn bộ 50 triệu dòng trước khi chọn subset.

Vẫn phải quét toàn bộ nguồn để lấy mẫu xuyên dữ liệu, nên thời gian đọc/cleaning không giảm theo tỷ lệ subset. Phần giảm chính là kho nhóm, manifest và feature/metadata phải giữ lại.

CLI đã có `--all-rows --max-rows-per-class 20000` để chọn benchmark trước grouping và `--benchmark-dir` để tái sử dụng cache. `--train-budget` chỉ giới hạn train sau split; `--nrows` chỉ lấy đầu file, không thay thế bộ chọn benchmark này.

## 4. Chia tập và ngân sách train

- Mục tiêu split **70/15/15**, giữ nguyên nhóm predictor và nhãn gốc.
- Nhóm nhiều nhãn ở cùng một split, không lấy nhãn đa số hoặc quarantine chỉ vì predictor giống nhau.
- Với khoảng 240.000 dòng, validation/test dự kiến khoảng 36.000 dòng mỗi tập; tỷ lệ thực tế phụ thuộc ràng buộc nhóm.
- Bắt đầu train budget khoảng **50.000 dòng**, cùng IDs cho mọi baseline trong bảng chính.
- Khóa validation/test sau khi chọn phạm vi và chia tập; không cân bằng lại hoặc chọn lại theo điểm model.

240.000 dòng là tổng phạm vi benchmark, **không phải 240.000 dòng dùng để train**. Train budget 50.000 nghĩa mô hình chỉ học khoảng 50.000 dòng, có thể lệch do giữ nguyên nhóm.

## 5. 240.000 dòng có quá nhỏ không?

240.000 dòng chỉ khoảng **0,48%** của 50.063.112 dòng raw đã EDA. Tuy nhiên, tỷ lệ so với tổng dữ liệu không tự quyết định cỡ mẫu đủ hay thiếu.

Cần xem subset có giữ được:

- Đủ lớp và các kiểu flow trong từng lớp.
- Dữ liệu từ nhiều file, thời điểm và nhóm khác nhau.
- Đủ vector khác nhau thay vì nhiều duplicate.
- Support heldout phù hợp để đánh giá từng lớp.

Giới hạn 20.000 dòng/lớp là **ngân sách khởi đầu**, chưa phải cỡ mẫu đủ đã được chứng minh. Sampling theo lớp làm thay đổi mạnh phân bố: tăng tỷ trọng BENIGN và giảm tỷ trọng TFTP so với raw. Không gọi benchmark này là đánh giá trên phân bố lưu lượng gốc.

## 6. Kiểm chứng lựa chọn bằng đường học

1. Chốt benchmark khoảng 240.000 dòng và cố định validation/test.
2. Chạy DT/RF với train budget **25.000 → 50.000 → 100.000** nếu nhóm và tài nguyên cho phép.
3. Ưu tiên các training subset lồng nhau, giữ nguyên nhóm, cùng feature policy và seed. Transformer và weights được fit/tính lại trên đúng subset của từng ngân sách.
4. So sánh **validation Macro-F1, recall/support từng lớp, thời gian và RAM**; chưa mở test.
5. Nếu validation còn cải thiện rõ và nhất quán, tăng train budget. Nếu gần ổn định, giữ quy mô nhỏ và báo bằng chứng lựa chọn.
6. Nếu phải mở rộng cả benchmark, tạo phiên bản mới, khóa lại phạm vi/split trước đánh giá cuối và ghi rõ thay đổi. Không so các điểm khác test như cùng một đường học.

Không đặt trước một mức tăng tùy ý rồi gọi là đủ về thống kê. Chọn ngân sách bằng validation và tài nguyên, không bằng test. Khi chạy đủ năm baseline và TCN trong cùng track, chúng phải dùng cùng ngân sách/target IDs đã chốt.

## 7. Tài nguyên và giới hạn báo cáo

Ngoại suy sơ bộ từ pilot, output của benchmark khoảng 240.000 dòng có thể ở mức vài trăm MiB. Dành **2–3 GiB dự phòng** cho lần triển khai/thử đầu tiên, rồi đo lại; đây chưa phải bảo đảm dung lượng hoặc số đo peak temp.

Trong báo cáo cần ghi rõ: EDA trên toàn phạm vi CSV hiện có, nhưng mô hình được thực nghiệm trên subset theo lớp với seed và IDs cố định. Công bố counts trước/sau cleaning, sampling và split; số nhóm; phân bố mới; support và giới hạn lớp hiếm. Không suy kết quả subset thành hiệu quả trên toàn bộ 50 triệu flow hoặc mạng thực tế.

## 8. TCN là track riêng

Subset flow ngẫu nhiên phù hợp để bắt đầu baseline bảng, không được ghép thành chuỗi thời gian giả. TCN cần chọn đoạn liên tục với metadata hợp lệ, tạo benchmark temporal riêng và so baseline trên đúng target IDs của track đó.

CICIDS2017 vẫn cần giải quyết metadata trước khi kiểm chứng TCN theo thời gian trên bộ này.

## 9. Bước tiếp theo

1. Bổ sung bộ chọn benchmark subset vào preprocess trước grouping, không phụ thuộc kết quả audit.
2. Người dùng chạy thử và kiểm tra dung lượng/support thực tế.
3. Triển khai Dummy/DT/RF trên CICIDS2017 đã sẵn sàng và benchmark CICDDoS2019 sau khi tạo xong.
4. Dùng đường học để chốt ngân sách, rồi hoàn thành đủ DT/RF/XGBoost/SVM/KNN trước đánh giá cuối.

Tham khảo: [kế hoạch preprocess](../private/plan/preprocess.md), [baseline](../private/plan/baseline.md), [hướng dẫn preprocess hiện tại](preprocessing.md).
