# Báo cáo EDA final

Bộ báo cáo dành cho team gồm một bản tổng hợp cho mỗi dataset, có phân tích theo nhãn:

| Dataset | Báo cáo | Phạm vi đã quét |
|---|---|---|
| CICDDoS2019 | [EDA](cicddos2019/eda/all/eda_report.md) · [Quyết định chất lượng](cicddos2019/eda/all/quality_decisions.md) | 11 CSV, 50.063.112 dòng, 88 cột |
| CICIDS2017 | [EDA](cicids2017/eda/all/eda_report.md) · [Quyết định chất lượng](cicids2017/eda/all/quality_decisions.md) | 8 CSV, 2.830.743 dòng, 79 cột |

Xem [báo cáo tổng hợp đề tài](../docs/report.md) để đọc nhận xét và các giai đoạn chưa thực hiện. “Toàn bộ” chỉ toàn bộ CSV hiện có trong lần chạy, chưa xác nhận đầy đủ mọi phần của bản phát hành gốc. Đây là bản final của giai đoạn EDA mô tả; chưa có kết quả huấn luyện hay tiền xử lý chính thức.

## Cấu hình và tái tạo

Chạy từ thư mục gốc sau khi chuẩn bị dữ liệu và cài `requirements.txt`:

```powershell
.\.venv\Scripts\python.exe src/eda-cicddos2019.py --row 0 --chunk 100000 --sample-size 200000 --plot-sample 10000 --label-sample-size 2000 --seed 42 --all
.\.venv\Scripts\python.exe src/eda-cicids2017.py --row 0 --chunk 100000 --sample-size 200000 --plot-sample 10000 --label-sample-size 2000 --seed 42 --all --encoding utf-8-sig
```

Chunk 100.000 dòng, mẫu tổng quan 200.000, mẫu phân tầng tối đa 2.000 dòng/nhãn, seed tổng quan 42 và phân tầng 43. `--plot-sample 10000` là cấu hình tái tạo scatter/pairplot theo hướng dẫn chạy; báo cáo hiện chưa lưu đủ cấu hình/phiên bản môi trường để chứng nhận tái lập chính xác mọi hình của lần chạy đã có. Các lệnh ghi đè file cùng tên; để thử nghiệm, dùng `--output-dir` riêng.

## Phạm vi thống kê

- **Mọi dòng quét:** số dòng/nhãn, mean/std/min/max hữu hạn, missing/inf, kiểm tra trùng bằng fingerprint SQLite và chất lượng theo nhãn. Cột hằng được xét trên giá trị hữu hạn.
- **Mẫu tổng quan 200.000 dòng:** median/phân vị tổng quan, Pearson, histogram/boxplot tổng quan và tỷ lệ ngoại lai. Scatter/pairplot dùng mẫu nhỏ hơn theo `--plot-sample`.
- **Mẫu phân tầng tối đa 2.000 dòng/nhãn:** phân vị và hình theo nhãn; lớp nhỏ giữ toàn bộ. `sample_support.csv` ghi số mẫu thực tế. Hỗn hợp ATTACK trong hình phân tầng không phản ánh tỷ trọng tự nhiên các loại tấn công.

Giữ `eda_report.md`, `quality_decisions.md`, toàn bộ `tables/*.csv` và `figures/*.png` để các liên kết bằng chứng hoạt động. Không đưa bản cũ, smoke, SQLite hoặc thư mục `eda-chunks-*` vào bộ final. Raw data được chuẩn bị riêng, không nằm trong bộ báo cáo.
