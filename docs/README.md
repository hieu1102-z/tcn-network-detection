# Quy trình nghiên cứu TCN attention và triển khai Linux

Cập nhật **12/11/2026** theo [kế hoạch triển khai chi tiết](../private/plan/master-plan-200k-tcn-linux.md). Tài liệu `00`–`11` được giữ làm bộ quy trình của đề tài; thiết kế hiện hành nằm ở 03/04/05/06/10 và tóm tắt dưới đây. Đây là kế hoạch, không phải báo cáo đã huấn luyện hoặc nghiệm thu thành công.

## 1. Phạm vi và các quyết định đã chốt

1. **Hai thực nghiệm độc lập:** CICDDoS2019 và CICIDS2017. Mỗi bộ có đúng một benchmark khoảng **200.000 flow nguồn duy nhất**, tổng train/validation/test mục tiêu 140.000/30.000/30.000; cho phép lệch nhỏ để giữ nguyên nhóm.
2. CSV flow → chọn nguyên block liên tục theo host/thời gian → group split theo block/component → fit preprocessing train-only → lưu feature **.npy chưa scale**, metadata/manifest riêng. Không trích lại toàn bộ benchmark từ PCAP.
3. Mỗi stored flow cũng là một target. Flow-only/history/TCN dùng cùng target IDs, y và split; history chỉ từ các flow thuộc benchmark, không thêm raw ngoài 200k.
4. Window khởi đầu **L=16, G=120 giây, H=600 giây**, block tối đa 64 flow. Left-padding + mask giữ target thiếu history; không bỏ warm-up trong protocol chính.
5. Đa lớp là chính, dự kiến K=13/K=15 theo phạm vi nhãn được kiểm chứng; binary là kết quả phụ. Không âm thầm gộp/bỏ lớp để đạt support hoặc tăng điểm.
6. Năm baseline flow-only: DT, RF, XGBoost, **LinearSVC**, KNN. Thêm **RF-history và XGBoost-history bắt buộc theo phương pháp dự án**, không phải yêu cầu mới được xác nhận từ thầy.
7. TCN có ba cấu hình: A0 last state + CE; A1 cùng backbone + weighted CE; A2 **masked attention pooling + last state**, cùng weighted CE của A1. Lượt đầu một seed chính 42, tuning nhỏ.
8. Metric chính Macro-F1 đa lớp; chọn mọi cấu hình bằng validation, test mở sau khóa toàn bộ lựa chọn. Báo đủ per-class metrics, FPR_BENIGN, tài nguyên và kết luận thật riêng mỗi dataset.
9. Linux dùng detector **flow hoàn tất**, extractor đã kiểm chứng và bundle riêng dataset. Kiểm tra feature contract sớm, parity/replay trước live; triển khai CLI/service và logs trước dashboard.

Không có bảo đảm TCN attention sẽ vượt RF/XGBoost. Gaussian/graph là phần kế thừa được theo dõi qua [ma trận yêu cầu](00_doi_chieu_yeu_cau.md); chưa có xác nhận miễn thì không tự bỏ. Dashboard/firewall là tùy chọn làm sau.

## 2. Tài liệu theo giai đoạn

| Mục | Tài liệu | Đầu ra cần có |
| --- | --- | --- |
| 00 | [Đối chiếu yêu cầu](00_doi_chieu_yeu_cau.md) | R-ID, phân biệt yêu cầu thầy và lựa chọn dự án |
| 01 | [Dataset](01_lua_chon_dataset.md) | Nguồn, version/hash, schema, nhãn và phạm vi |
| 02 | [EDA](02_eda.md) | Full counts/chất lượng, timestamp/duration audit, phân bố raw/benchmark |
| 03 | [Preprocess và chuỗi](03_tien_xu_ly_va_chia_tap.md) | Hai benchmark 200k, group split, .npy/mask/common targets |
| 04 | [Baseline](04_mo_hinh_baseline.md) | Năm flow-only + RF/XGBoost-history, models/predictions |
| 05 | [TCN mở rộng](05_tcn_mo_rong.md) | A0/A1/A2 có mask, checkpoints và ablation |
| 06 | [Đánh giá](06_danh_gia_va_bao_cao.md) | Metrics từng dataset, paired Delta, kết luận và giới hạn |
| 07 | [PCAP và feature contract](07_pcap_va_trich_xuat_dac_trung.md) | Extractor/semantics và đối chiếu feature |
| 08 | [Gaussian](08_gaussian_anomaly_detection.md) | Normal-only model/threshold và metric riêng nếu trong scope |
| 09 | [Beaconing/graph](09_beaconing_va_do_thi_botnet.md) | Nhãn host/graph, centralized/P2P và controls nếu trong scope |
| 10 | [Linux detector](10_trien_khai_realtime_linux.md) | Bundle, parity ba mức, replay/live, service/health/alerts |
| 11 | [Lab và nghiệm thu](11_kiem_thu_lab_va_nghiem_thu.md) | Ground truth, 2–3 kịch bản, latency/drops và bàn giao |

## 3. Phạm vi kết luận và công bằng

Protocol chính là **group benchmark trong phạm vi capture**, không temporal holdout/unseen-event evaluation. Chọn mẫu phân tầng làm tỷ lệ benchmark khác raw; validation/test giữ nguyên phân bố benchmark đã khóa. Các split có thể còn tương quan giữa các block của cùng sự kiện. Không dùng kết quả này để tự chứng minh tổng quát hóa sang ngày/mạng mới hoặc tỷ lệ false alerts thực tế.

Cùng target IDs bảo đảm so trên cùng mẫu. Flow-only nhìn một flow còn TCN nhìn tối đa 16; RF/XGBoost-history dùng chính history/mask đó dưới dạng thống kê `5F+2` chiều. Báo riêng đối chiếu R05 với năm baseline và kết quả history của dự án. A1–A2 giữ cùng loss/weights/backbone/budget để đánh giá phần attention/head; thắng history không chứng minh ưu thế kiến trúc phổ quát.

Thầy yêu cầu metrics cao hơn baseline trên cùng dataset. Macro-F1 ưu tiên, biên 0,005, CI và nhiều seed là cách cụ thể hóa/khuyến nghị nghiên cứu, không phải các ngưỡng thầy đã giao. Lượt nhanh dùng một seed; nếu chưa vượt baseline, ghi chưa đạt, không đổi test/làm yếu đối thủ.

## 4. Thiết kế và trạng thái triển khai

| Thành phần | Có thể tái dùng | Phần phải kiểm chứng/bổ sung |
| --- | --- | --- |
| `src/eda-cicddos2019.py`, `src/eda-cicids2017.py`, `scripts/audit_flow_csv.py` | Đọc chunk, chất lượng/nhãn và kiểm toán CSV | Khóa phiên bản nguồn/encoding; phân biệt thống kê toàn tập và mẫu |
| `src/preprocess.py`, `src/preprocessing/` | Cleaning, adapters, transformer/shards; code bảng và flow pilot | Sampler block/component, benchmark mới, padding/mask và common-target contract chưa mặc nhiên được đáp ứng |
| Notebook/artifacts baseline cũ | Utilities, cấu trúc log/predictions | Sửa loader/config; train lại trên benchmark mới, không tái dùng điểm benchmark cũ |
| Dependencies | EDA, scikit-learn/XGBoost được khai báo trong requirements | Kiểm tra môi trường thực, bổ sung/pin PyTorch và lock Linux riêng |
| TCN và Linux detector | Thiết kế trong 05/10 | CLI/model/service/parity cần triển khai và nghiệm thu bằng bằng chứng |

Đây không phải kiểm kê nghiệm thu code chi tiết. Sự tồn tại của tài liệu hoặc cờ `--mode flow-sequence` không chứng minh pipeline hiện tại tạo đúng protocol mới. Kết quả EDA/pilot/tabular cũ giữ làm lịch sử, ghi rõ source/run và không trộn với kết quả mới.

## 5. Đầu ra và cổng chuyển bước

Benchmark chính ở `data/processed/<dataset>/benchmark_200k/<run_id>/`, gồm .npy shards, metadata CSV, SQLite manifest, transformer/schema/mapping, common targets, reports và marker `COMPLETED` chỉ khi checks đạt. Mỗi dataset freeze một run chính; đổi dữ liệu sau freeze tạo run ID mới và train lại mọi model liên quan.

1. **Nguồn/EDA:** manifest/hash/encoding, nhãn, timestamp/precision/duration, quality decisions; full counts và mẫu biểu đồ được phân biệt.
2. **Feature contract:** kiểm chứng sớm trên PCAP nhỏ, feature giữ lại có đường tính Linux tương thích.
3. **Preprocess:** counts/coverage, group isolation, train-only transforms, common targets, padding/mask và finite feature assertions đạt.
4. **Train/validation:** đủ năm flow-only + RF/XGBoost-history và A0/A1/A2 trên cả hai dataset; budget, validation lựa chọn và artifacts đã khóa.
5. **Test:** IDs/y khớp, bảng riêng dataset, Delta/ablation/tài nguyên và kết luận không vượt bằng chứng.
6. **Linux:** inference parity Windows–Linux, extractor offline–replay/live và CSV compatibility; replay, service/lab và logs đạt theo scope.
7. **Bàn giao:** ma trận R-ID có trạng thái/bằng chứng; Gaussian/graph không bị bỏ âm thầm; dashboard/auto-block làm sau.

Các tên output/script dự kiến là hợp đồng triển khai, không phải lệnh đã tồn tại hoặc kết quả đã tạo. [Báo cáo cũ](report.md) giữ giá trị theo nguồn/run của nó, không thay báo cáo thực nghiệm benchmark mới.
