# Quy trình nghiên cứu phát hiện tấn công mạng bằng TCN mở rộng

## 1. Mục tiêu và phạm vi

Tài liệu hướng dẫn thực hiện nghiên cứu trên **CICDDoS2019** và bộ thứ hai đề xuất là **CICIDS2017**: lựa chọn dữ liệu → EDA → tiền xử lý và xây dựng chuỗi → baseline → TCN mở rộng → đánh giá, kết luận. Mỗi dataset là một thực nghiệm độc lập; không trộn dữ liệu của hai bộ rồi chia ngẫu nhiên.

Đây là **kế hoạch thực nghiệm**, không phải báo cáo đã huấn luyện thành công. Các ngưỡng, kiến trúc và ngân sách dưới đây là đề xuất cần khóa trước thực nghiệm chính thức. Không có bảo đảm lý thuyết rằng TCN luôn vượt RF hoặc XGBoost trên dữ liệu dạng bảng.

## 2. Các tài liệu theo giai đoạn

| Thứ tự | Tài liệu | Kết quả cần có |
| --- | --- | --- |
| 1 | [Lựa chọn và quản lý dataset](01_lua_chon_dataset.md) | Hai dataset, manifest, định nghĩa nhãn và phạm vi bài toán |
| 2 | [EDA và kiểm tra chất lượng](02_eda.md) | Phân bố, chất lượng dữ liệu, khảo sát thời gian và rủi ro leakage |
| 3 | [Tiền xử lý, chia tập và tạo chuỗi](03_tien_xu_ly_va_chia_tap.md) | Split cố định, bộ biến đổi train-only, các mẫu đánh giá thống nhất |
| 4 | [Huấn luyện baseline](04_mo_hinh_baseline.md) | DT, RF, XGBoost, SVM, KNN đã tuning và dự đoán lưu lại |
| 5 | [Phân tích và huấn luyện TCN mở rộng](05_tcn_mo_rong.md) | TCN gốc, mô hình mở rộng, ablation và checkpoint |
| 6 | [Thang đo, so sánh và báo cáo](06_danh_gia_va_bao_cao.md) | Bảng metrics, độ bất định và kết luận đạt/chưa đạt |

## 3. Quy ước thực nghiệm chung

- Bài toán chính: phân loại nhị phân **BENIGN = 0, ATTACK = 1**, đánh giá riêng từng dataset. CICIDS2017 dùng toàn bộ các loại tấn công cho bài toán IDS; không gọi mọi nhãn tấn công của bộ này là DDoS.
- Bài toán phụ: phân loại đa lớp nếu đủ lớp xuất hiện trong các tập; không thay thế bài toán chính sau khi xem test.
- Đơn vị dự đoán chính: **nhãn của flow cuối một cửa sổ các flow cùng nhóm theo thời gian**, sau khi flow đó đã hoàn tất. Các baseline cũng dự đoán đúng những flow cuối này.
- Metric chính: **Macro-F1**; chỉ số bảo vệ: Recall_ATTACK, Recall_BENIGN, FPR. Accuracy, AP, ROC-AUC, tài nguyên là chỉ số bổ sung.
- Chọn mô hình và threshold bằng validation; test được giữ kín đến khi khóa toàn bộ lựa chọn.
- Mục tiêu đề xuất: TCN mở rộng tăng ít nhất **0,005 Macro-F1**, tức **0,5 điểm phần trăm**, so với baseline mạnh nhất chọn bằng validation trên từng dataset; kèm CI chênh lệch và điều kiện bảo vệ ở tài liệu 06.
- Các mô hình phải cùng phiên bản dữ liệu, split, flow đích và chính sách nhãn. Dùng baseline có lịch sử để kiểm tra lợi ích thực sự của kiến trúc TCN.
- Giữ nguyên phân bố tự nhiên của validation/test. Không cố tình giảm sức mạnh baseline hoặc chọn một test thuận lợi cho TCN.

## 4. Đối chiếu với dự án hiện tại

Đối chiếu mã nguồn ngày 27/10/2026:

| Thành phần hiện có | Vai trò | Giới hạn cần giải quyết |
| --- | --- | --- |
| `data/raw/*.csv` | 11 file CICDDoS2019 đang có cục bộ | Chưa đủ bằng chứng về toàn bộ dataset hoặc cả hai ngày; cần manifest |
| `src/stage1_eda.py`, `src/eda.py` | EDA một CSV, hỗ trợ `--nrows 0` để đọc toàn bộ | Đọc đầu file khi giới hạn dòng; chưa thay thế EDA toàn bộ theo chunk/thời gian |
| `src/stage2_preprocess.py`, `src/preprocess.py` | Tiền xử lý CSV theo chunk, lưu artifacts | Chia deterministic theo row; bỏ timestamp/IP; không tạo chuỗi |
| `reports/stage1.md`, `reports/stage2.md` | Báo cáo lịch sử trên mẫu DNS | Không dùng các con số này làm thống kê toàn bộ dữ liệu |
| `requirements.txt` | Thư viện EDA và scikit-learn | Chưa khai báo XGBoost và framework deep learning |

**Khác biệt cần ghi nhận:** `reports/stage2.md` mô tả stratified split và đầu ra NPZ của lần chạy trước; mã `src/preprocess.py` hiện tại dùng `split_ids()` theo row, ghi CSV và không tạo NPZ. Mã hiện tại còn đổi mọi nhãn không phải BENIGN thành tên file. Vì vậy cần kiểm toán lại trước khi sử dụng, không suy ra hiện trạng chỉ từ báo cáo cũ.

Tài liệu này không sửa code và không chạy huấn luyện. Các đầu ra và script chưa tồn tại bên dưới là hợp đồng triển khai, không phải kết quả đã tạo.

## 5. Cấu trúc đầu ra đề xuất

```text
docs/                                  # Quy trình và tiêu chí
data/raw/                              # CICDDoS2019 hiện có, giữ nguyên
data/raw/cicids2017/                    # Dataset thứ hai khi tải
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
6. **Đánh giá:** test cố định, có phân tích lỗi, CI và kết luận riêng cho cả hai dataset. Nếu chưa vượt baseline, ghi **chưa đạt** và giải thích bằng chứng.
