# Các lệnh chạy từ thư mục gốc dự án

## Môi trường

```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## EDA

Khảo sát nhanh 1.000 dòng đầu mỗi CSV, tạo báo cáo riêng từng file:

```powershell
python src/eda-cicddos2019.py --row 1000 --chunk 500 --file --output-dir reports/cicddos2019/eda_smoke
python src/eda-cicids2017.py --row 1000 --chunk 500 --file --encoding utf-8-sig --output-dir reports/cicids2017/eda_smoke
```

Quét toàn bộ từng dataset, giữ mẫu 200.000 dòng và tạo báo cáo tổng hợp:

```powershell
python src/eda-cicddos2019.py --row 0 --chunk 100000 --sample-size 200000 --plot-sample 10000 --all
python src/eda-cicids2017.py --row 0 --chunk 100000 --sample-size 200000 --plot-sample 10000 --all --encoding utf-8-sig
```

`--row` giới hạn số dòng mỗi CSV; `0` là toàn bộ. `--file` tạo báo cáo từng CSV, `--all` tạo báo cáo chung. `--data-dir` chỉ định thư mục CSV; không truyền tên file làm đối số vị trí. Xem [hướng dẫn EDA](huong-dan-chay-eda.md).

## Tiền xử lý

Chạy trực tiếp `preprocess.py`. Các lệnh dưới chỉ khảo sát pipeline hiện có, chưa đáp ứng chia tập theo nhóm/thời gian cho TCN. Mã hiện đổi mọi nhãn khác BENIGN thành tên file; cần sửa trước khi dùng với CSV đa nhãn hoặc CICIDS2017. Dùng output riêng cho mỗi cấu hình vì script có thể ghi đè các split.

Thử trên 1.000 dòng mỗi file CICDDoS2019:

```powershell
python src/preprocess.py --input-dir data/raw/cicddos2019 --all-files --nrows 1000 --output data/processed_test
```

Quét toàn bộ khi đã kiểm tra quy tắc nhãn và dung lượng:

```powershell
python src/preprocess.py --input-dir data/raw/cicddos2019 --all-files --all-rows --chunksize 25000 --sample-rows 10000 --output data/processed
```

Xem [quy trình tiền xử lý và chia tập](../docs/03_tien_xu_ly_va_chia_tap.md).
