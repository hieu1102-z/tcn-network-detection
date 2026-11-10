# Quy trình nghiên cứu phát hiện tấn công mạng bằng TCN mở rộng

## 1. Mục tiêu và phạm vi

Tài liệu hướng dẫn thực hiện nghiên cứu trên **CICDDoS2019** và bộ thứ hai đề xuất là **CICIDS2017**: lựa chọn dữ liệu → EDA → tiền xử lý và xây dựng chuỗi → baseline → TCN mở rộng → đánh giá, kết luận. Mỗi dataset là một thực nghiệm độc lập; không trộn dữ liệu của hai bộ rồi chia ngẫu nhiên.

Đây là **kế hoạch thực nghiệm**, không phải báo cáo đã huấn luyện thành công. Các ngưỡng, kiến trúc và ngân sách dưới đây là đề xuất cần khóa trước thực nghiệm chính thức. Không có bảo đảm lý thuyết rằng TCN luôn vượt RF hoặc XGBoost trên dữ liệu dạng bảng.

Cập nhật ngày 08/11/2026 theo mục 2.9 và quy trình tham chiếu mục 2.8 thầy cung cấp. [Ma trận yêu cầu](00_doi_chieu_yeu_cau.md) phân biệt yêu cầu trực tiếp của TCN, nội dung kế thừa đang chuẩn bị và khuyến nghị nghiên cứu. Phân loại đa lớp được đưa vào kế hoạch chính. Gaussian, botnet và realtime có tài liệu triển khai riêng; phạm vi bắt buộc cuối cùng của các module kế thừa cần được thầy xác nhận, không mặc định đã được miễn.

## 2. Các tài liệu theo giai đoạn

| Thứ tự | Tài liệu | Kết quả cần có |
| --- | --- | --- |
| 0 | [Đối chiếu yêu cầu và phạm vi](00_doi_chieu_yeu_cau.md) | Ma trận truy vết, mức ưu tiên và các điểm cần xác nhận |
| 1 | [Lựa chọn và quản lý dataset](01_lua_chon_dataset.md) | Hai dataset, manifest, định nghĩa nhãn và phạm vi bài toán |
| 2 | [EDA và kiểm tra chất lượng](02_eda.md) | Phân bố, chất lượng dữ liệu, khảo sát thời gian và rủi ro leakage |
| 3 | [Tiền xử lý, chia tập và tạo chuỗi](03_tien_xu_ly_va_chia_tap.md) | Split cố định, bộ biến đổi train-only, các mẫu đánh giá thống nhất |
| 4 | [Huấn luyện baseline](04_mo_hinh_baseline.md) | DT, RF, XGBoost, SVM, KNN đã tuning và dự đoán lưu lại |
| 5 | [Phân tích và huấn luyện TCN mở rộng](05_tcn_mo_rong.md) | TCN gốc, mô hình mở rộng, ablation và checkpoint |
| 6 | [Thang đo, so sánh và báo cáo](06_danh_gia_va_bao_cao.md) | Bảng metrics, độ bất định và kết luận đạt/chưa đạt |
| 7 | [PCAP và trích xuất đặc trưng](07_pcap_va_trich_xuat_dac_trung.md) | Flow/host features, nhãn và kiểm chứng offline–online |
| 8 | [Gaussian anomaly detection](08_gaussian_anomaly_detection.md) | Score bất thường, ngưỡng và kết quả nhị phân |
| 9 | [Beaconing và đồ thị botnet](09_beaconing_va_do_thi_botnet.md) | Host/window detection và kiểm chứng centralized/P2P |
| 10 | [Triển khai realtime Linux](10_trien_khai_realtime_linux.md) | Kiến trúc bắt gói, model bundle, cảnh báo và giám sát |
| 11 | [Kiểm thử lab và nghiệm thu](11_kiem_thu_lab_va_nghiem_thu.md) | 2–3 kịch bản, ground truth, độ trễ và bằng chứng |

## 3. Quy ước thực nghiệm chung

- Bài toán chính: **phân loại đa lớp gồm BENIGN và các loại tấn công**, đánh giá riêng từng dataset. Bài toán nhị phân BENIGN = 0, ATTACK = 1 là bước khởi đầu và phục vụ anomaly detection; không thay thế đánh giá đa lớp.
- CICIDS2017 dùng các loại tấn công hợp lệ trong phạm vi công bố; không gọi mọi nhãn tấn công của bộ này là DDoS. Nếu thiếu lớp trong train, xử lý open-set hoặc sửa protocol minh bạch trước huấn luyện.
- Đơn vị dự đoán offline: nhãn của flow cuối trong cửa sổ cùng nhóm, sau khi flow hoàn tất. Track realtime có thể dùng flow đóng theo timeout hoặc snapshot cửa sổ; phải trích lại dữ liệu huấn luyện tương ứng theo tài liệu 07 và 10.
- Metric chính đề xuất: **Macro-F1 đa lớp**; báo Accuracy, Precision/Recall/F1 và support từng lớp, confusion matrix. Theo dõi thêm FPR trên BENIGN, recall từng loại tấn công và tài nguyên.
- Chọn mô hình và threshold bằng validation; test được giữ kín đến khi khóa toàn bộ lựa chọn.
- Yêu cầu của thầy: metrics TCN mở rộng cao hơn baseline trên cùng dữ liệu. Biên tăng 0,005 Macro-F1, CI, 5 seed và ngân sách tuning là **khuyến nghị nghiên cứu**, không phải ngưỡng thầy đã quy định; xem tài liệu 06.
- Các mô hình phải cùng phiên bản dữ liệu, split, flow đích và chính sách nhãn. Dùng baseline có lịch sử để kiểm tra lợi ích thực sự của kiến trúc TCN.
- Giữ nguyên phân bố tự nhiên của validation/test. Không cố tình giảm sức mạnh baseline hoặc chọn một test thuận lợi cho TCN.

## 4. Đối chiếu với dự án hiện tại

Đối chiếu cấu trúc và mã nguồn ngày 08/11/2026; đây là kiểm kê khả năng, không xác nhận kết quả đã hoàn thành:

| Thành phần hiện có | Vai trò | Giới hạn cần giải quyết |
| --- | --- | --- |
| `data/raw/cicddos2019/`, `data/raw/cicids2017/` | Hai thư mục dữ liệu đã tách riêng | Cần manifest xác nhận phạm vi và phiên bản |
| `src/eda-cicddos2019.py`, `src/eda-cicids2017.py` | EDA theo dataset, có `--all`, `--file`, `--row 0`, `--chunk` | Báo cáo hiện có cần kiểm tra số dòng/cấu hình trước khi gọi là toàn bộ; chưa thay thế kiểm toán thời gian và nhãn |
| `src/preprocess.py`, `src/preprocessing/` | Pipeline đọc raw theo EDA, grouping/output float32, giữ port hợp lệ, chia nhóm bằng histogram và giữ nguyên nhãn; train budget và fit toàn subset | Track bảng group split; chưa chạy lại pilot sau sửa precision/port/mixed labels; chưa tạo chuỗi hoặc kiểm chứng full-run |
| [Báo cáo EDA final](../reports/README.md) và [báo cáo tổng hợp](report.md) | Kết quả quét 50.063.112 dòng CICDDoS2019 và 2.830.743 dòng CICIDS2017; thống kê toàn tập kết hợp mẫu | Chưa hoàn thành kiểm toán thời gian, tiền xử lý chính thức hoặc huấn luyện |
| `requirements.txt` | Thư viện EDA và scikit-learn | Chưa khai báo XGBoost và framework deep learning |

**Tiền xử lý hiện tại:** một pipeline duy nhất tại `src/preprocessing/pipeline.py`, đọc CSV raw và chia phân tầng theo nhóm predictor. Feature xuất shard NumPy đã impute/encode, chưa scale; metadata và transformer riêng. Đã kiểm thử fixture và CLI/loader, chưa xác nhận full-run hay temporal protocol. Xem [cấu trúc và cách chạy](../notes/preprocessing.md).

Tài liệu này không sửa code và không chạy huấn luyện. Các đầu ra và script chưa tồn tại bên dưới là hợp đồng triển khai, không phải kết quả đã tạo.

## 5. Cấu trúc đầu ra đề xuất

```text
docs/                                  # Quy trình và tiêu chí
data/raw/cicddos2019/                   # CSV/PCAP bộ thứ nhất
data/raw/cicids2017/                    # CSV/PCAP bộ thứ hai
data/manifests/<dataset>/               # Nguồn, checksum, schema, nhãn
data/interim/<dataset>/<protocol>/      # Metadata, split, bản ghi làm sạch
data/processed/<dataset>/<protocol>/    # Features, windows, transformers
configs/<dataset>/<protocol>/          # Cấu hình đã khóa
artifacts/<dataset>/<protocol>/<run>/   # Model, logs, predictions, metrics
reports/<dataset>/<protocol>/          # EDA, bảng, hình và kết luận
```

`dataset` nhận `cicddos2019` hoặc `cicids2017`; `protocol` phân biệt temporal/group và row-split phụ. Không ghi đè thư mục kết quả cũ khi thay đổi protocol.

## 6. Cổng nghiệm thu trước khi chuyển giai đoạn

1. **Dữ liệu:** có nguồn, hash, nhãn gốc, phạm vi đầy đủ/subset và quyền sử dụng.
2. **EDA:** có hỗ trợ lớp theo split dự kiến, metadata thời gian dùng được và danh sách vấn đề chất lượng.
3. **Xử lý:** không trùng flow/nhóm cần cô lập giữa các split; không cửa sổ cắt qua biên; preprocessing fit trên train.
4. **Baseline:** đủ năm mô hình, cùng tập đích, tuning có log và cùng ngân sách đã công bố.
5. **TCN:** có TCN gốc, mở rộng và ablation; model tốt nhất chọn bằng validation.
6. **Đánh giá:** test cố định, đủ kết quả đa lớp và kết luận riêng cho cả hai dataset. CI là khuyến nghị bổ sung. Nếu chưa vượt baseline, ghi **chưa đạt** và giải thích bằng chứng.
7. **Pipeline kế thừa:** có PCAP → features; Gaussian, botnet và realtime/lab được theo dõi bằng ma trận yêu cầu, ghi rõ hoàn thành/chưa làm/chờ xác nhận phạm vi. Dashboard và tự động chặn IP là tùy chọn nâng cao.
