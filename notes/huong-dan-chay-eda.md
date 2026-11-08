# Hướng dẫn chạy EDA CICDDoS2019 và CICIDS2017

## 1. Chuẩn bị

Chạy các lệnh PowerShell từ thư mục gốc dự án:

```powershell
cd D:\_Code\ATTT\tcn-network-detection
```

Nếu chưa có môi trường Python, tạo môi trường và cài thư viện:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Các ví dụ bên dưới gọi trực tiếp Python trong `.venv`, không cần kích hoạt môi trường.

Dữ liệu đầu vào mặc định:

```text
data/raw/cicddos2019/*.csv
data/raw/cicids2017/*.csv
```

Mỗi script đọc tất cả file `*.csv` ngay trong thư mục tương ứng, không tìm trong thư mục con. Dữ liệu phải có cột `Label` sau khi bỏ khoảng trắng quanh tên cột.

## 2. Các lệnh thường dùng

### Chạy thử trước khi quét toàn bộ

Đọc tối đa 1.000 dòng đầu mỗi file, chia chunk 500 dòng, tạo báo cáo chung:

```powershell
.\.venv\Scripts\python.exe src/eda-cicddos2019.py --row 1000 --chunk 500 --all --output-dir reports/cicddos2019/eda_smoke
.\.venv\Scripts\python.exe src/eda-cicids2017.py --row 1000 --chunk 500 --all --output-dir reports/cicids2017/eda_smoke
```

### Quét toàn bộ dữ liệu và tạo báo cáo chung

```powershell
.\.venv\Scripts\python.exe src/eda-cicddos2019.py --row 0 --chunk 100000 --all
.\.venv\Scripts\python.exe src/eda-cicids2017.py --row 0 --chunk 100000 --all
```

`--row 0` yêu cầu đọc hết từng file. `--chunk 100000` yêu cầu xử lý mỗi khối tối đa 100.000 dòng. Hai dataset vẫn có báo cáo độc lập.

### Quét toàn bộ và tạo báo cáo riêng từng CSV

```powershell
.\.venv\Scripts\python.exe src/eda-cicddos2019.py --row 0 --chunk 100000 --file
.\.venv\Scripts\python.exe src/eda-cicids2017.py --row 0 --chunk 100000 --file
```

Trong chế độ `--file`, kiểm tra duplicate chỉ nằm trong CSV đang xử lý. Dùng `--all` nếu cần kiểm tra thêm duplicate giữa các CSV.

### Giới hạn số dòng và tăng kích thước mẫu phân tích

```powershell
.\.venv\Scripts\python.exe src/eda-cicddos2019.py --row 500000 --chunk 50000 --sample-size 200000 --plot-sample 10000 --all
.\.venv\Scripts\python.exe src/eda-cicids2017.py --row 500000 --chunk 50000 --sample-size 200000 --plot-sample 10000 --all
```

Mỗi CSV được đọc tối đa 500.000 dòng. Báo cáo chung giữ tối đa 200.000 dòng mẫu từ tất cả dòng đã quét; scatter/pairplot dùng tối đa 10.000 dòng trong mẫu đó.

## 3. Ý nghĩa tham số

| Tham số | Mặc định | Ý nghĩa |
| --- | --- | --- |
| `--row N` hoặc `--rows N` | `100000` | Số dòng tối đa **mỗi CSV**. `0` là đọc hết; N không âm |
| `row` ở vị trí đầu | Không truyền | Cách viết thay cho `--row`, ví dụ `python src/eda-cicddos2019.py 1000 --all`. Không dùng đồng thời với `--row` |
| `--all` | Bật nếu không chọn chế độ | Một báo cáo chung cho các CSV trong thư mục đầu vào |
| `--file` | Tắt | Một báo cáo riêng cho từng CSV; không truyền cùng `--all` |
| `--chunk N` | Không bật | Đọc theo khối N dòng, N phải lớn hơn 0 |
| `--chunk` không kèm N | `100000` | Bật chunking với 100.000 dòng/khối |
| `--sample-size N` | `50000` | Giới hạn mẫu giữ trong RAM **khi chunking**; N phải lớn hơn 0 |
| `--plot-sample N` | `5000` | Số dòng tối đa cho scatter/pairplot; N phải lớn hơn 0 |
| `--seed N` | `42` | Seed lấy mẫu để tái lập kết quả khi giữ cùng đầu vào/thứ tự file |
| `--data-dir PATH` | Theo dataset | Thư mục chứa CSV cần khảo sát |
| `--output-dir PATH` | `reports/<dataset>/eda` | Thư mục gốc lưu kết quả |
| `--encoding NAME` | `cp1252` | **Chỉ CICIDS2017**: encoding của CSV, có thể đổi thành `utf-8-sig` |
| `--help` | — | Xem các tùy chọn của script |

Ví dụ xem trợ giúp:

```powershell
.\.venv\Scripts\python.exe src/eda-cicddos2019.py --help
.\.venv\Scripts\python.exe src/eda-cicids2017.py --help
```

**Phân biệt ba giới hạn:** `--row` giới hạn số dòng được quét mỗi file; `--chunk` giới hạn số dòng đọc mỗi lượt; `--sample-size` giới hạn số dòng mẫu giữ lại cho phân tích. Tăng `--sample-size` không làm chương trình đọc thêm dòng nếu đã đạt giới hạn `--row`.

## 4. Cách đọc tiến độ

Khi bật chunking, chương trình in ngay sau mỗi chunk:

```text
[2/11] DrDoS_LDAP.csv | chunk 3 | chunk_rows=50,000 | file_rows=150,000 | total_rows=650,000
```

- `[2/11]`: đang xử lý file thứ 2 trong 11 file.
- `chunk 3`: chunk thứ 3 của file hiện tại; đếm lại từ 1 khi đổi file.
- `chunk_rows`: số dòng trong chunk vừa xử lý; chunk cuối có thể nhỏ hơn kích thước cấu hình.
- `file_rows`: số dòng đã quét trong file hiện tại.
- `total_rows`: tổng số dòng đã quét qua các file trong lần chạy.

Sau khi quét, chương trình in `Đang tạo báo cáo ...`, rồi `Đã ghi ...` khi hoàn tất. Giai đoạn vẽ hình vẫn cần thời gian dù đã quét hết dữ liệu. Script hiện không tính phần trăm hoàn thành hoặc thời gian còn lại.

## 5. Dữ liệu nào được tính đầy đủ khi chunking?

| Nội dung | Phạm vi |
| --- | --- |
| Số dòng, số cột, 5 dòng đầu/cuối | Toàn bộ phần dữ liệu đã quét |
| Số giá trị hữu hạn, mean, std, min/max của feature số | Tổng hợp qua tất cả chunk |
| Missing, +inf, -inf và phân bố nhãn | Toàn bộ phần dữ liệu đã quét |
| Duplicate | Fingerprint 128-bit lưu SQLite trên đĩa, xét xuyên chunk và xuyên file khi dùng `--all` |
| Trung vị và các phân vị | Ước lượng từ mẫu ngẫu nhiên |
| Thống kê phi số, histogram, boxplot, bar chart port/protocol | Trên mẫu; bar chart nhãn dùng số đếm toàn bộ |
| Pearson correlation và heatmap | Trên mẫu |
| Scatter plot và pairplot | Lấy tiếp tối đa `--plot-sample` dòng từ mẫu |
| Số lượng/tỷ lệ ngoại lai IQR và Z-score | Trên mẫu, không phải tổng số ngoại lai của dataset |

Mẫu được chọn ngẫu nhiên xuyên các chunk. Trong `--all`, kích thước mẫu áp dụng cho báo cáo chung; trong `--file`, mỗi file có mẫu riêng. Mẫu lớn hơn thường mô tả phân bố tốt hơn nhưng tốn thêm RAM/thời gian; lớp hiếm vẫn có thể vắng trên mẫu.

Duplicate bỏ các cột index `Unnamed:*`; ở chế độ chunking, fingerprint dựa trên biểu diễn chuỗi CSV sau chuẩn hóa nhãn. Giá trị ghi `1` và `1.0` có thể không khớp. Fingerprint có xác suất va chạm rất nhỏ và chưa phải kiểm chứng từng bản ghi nghi trùng.

Nếu **không dùng `--chunk`**, chương trình nạp phần dữ liệu đã chọn vào RAM; các thống kê và ngoại lai tính trên phần đó, scatter/pairplot vẫn lấy mẫu theo `--plot-sample`. `--sample-size` không có tác dụng trong chế độ này. Với `--all`, RAM phải chứa dữ liệu các file cộng với bộ đệm phục vụ thống kê.

## 6. Vị trí và nội dung kết quả

```text
reports/<dataset>/eda/
  all/
    eda_report.md
    tables/
    figures/
  files/
    <ten-file-khong-co-duoi-csv>/
      eda_report.md
      tables/
      figures/
```

`<dataset>` là `cicddos2019` hoặc `cicids2017`. `all/` được tạo khi chạy `--all`, còn `files/` được tạo khi chạy `--file`.

Mở `eda_report.md` để xem báo cáo và các hình nhúng.

Báo cáo `--all` có thêm biểu đồ tròn `figures/labels_pie.png` mô tả phần trăm từng nhãn trên toàn bộ dòng đã quét, kể cả khi dùng chunking. Chú giải ghi tỷ lệ của mọi nhãn; chỉ các lát từ 2% mới hiện số trực tiếp để tránh chồng chữ.

Các bảng CSV nằm trong `tables/`, gồm:

- `files.csv`, `schema.csv`: file đầu vào, số dòng đọc, số cột và kiểu dữ liệu.
- `descriptive_statistics.csv`: count, mean, std, min/max, trung vị, phân vị; khi chunking có thông tin phạm vi phân vị và số mẫu hữu hạn.
- `categorical_statistics.csv`: thống kê cột phi số nếu có dữ liệu phù hợp.
- `missing_and_infinity.csv`: số/tỷ lệ thiếu và số giá trị vô cực.
- `duplicates_by_file.csv`: số bản ghi lặp được gán cho từng file theo thứ tự đọc.
- `labels.csv`: phân bố nhãn.
- `correlation_pearson.csv`: ma trận tương quan nếu có ít nhất hai feature số biến thiên trên dữ liệu phân tích.
- `outliers.csv`: ngưỡng và số/tỷ lệ ngoại lai nếu có giá trị số hữu hạn.

Histogram/boxplot ưu tiên tối đa 8 feature; heatmap hiển thị tối đa 30 feature; pairplot tối đa 4 feature. File rỗng hoặc dữ liệu không đủ điều kiện sẽ có ghi chú thay cho các bảng/hình không thể tính.

Các lần chạy cùng đường dẫn có thể ghi đè file trùng tên; hình/bảng cũ không được tự dọn khi lần mới không tạo ra chúng. Nên dùng thư mục kết quả riêng cho từng cấu hình:

```powershell
.\.venv\Scripts\python.exe src/eda-cicids2017.py --row 0 --chunk 100000 --all --output-dir reports/cicids2017/eda_full_chunk100k_sample50k
```

## 7. Đọc missing và ngoại lai

```text
missing_pct = missing_count / tổng số dòng đã quét × 100
```

Ví dụ `missing_pct = 1.7254545454545454` nghĩa là khoảng **1,73%** giá trị trong cột bị thiếu, không cần nhân thêm 100. `+inf` và `-inf` được thống kê riêng, không nằm trong `missing_pct`. Khi không chunking, mẫu số là số dòng đã nạp.

Ngoại lai được gắn cờ theo:

- IQR: nhỏ hơn `Q1 - 1.5 × IQR` hoặc lớn hơn `Q3 + 1.5 × IQR`, với `IQR = Q3 - Q1`.
- Z-score: `abs((x - mean) / std) > 3`, dùng độ lệch chuẩn mẫu.

Tỷ lệ ngoại lai có mẫu số là số giá trị hữu hạn của cột trong dữ liệu phân tích. Khi chunking, cả ngưỡng và số ngoại lai đều tính trên mẫu. Không tự loại dòng chỉ vì bị gắn cờ: lưu lượng tấn công có thể tạo ra các giá trị đó một cách hợp lệ. Script chỉ báo cáo, không sửa raw.

## 8. Encoding và các tình huống thường gặp

### CICIDS2017 đã chuyển sang UTF-8

```powershell
.\.venv\Scripts\python.exe src/eda-cicids2017.py --row 0 --chunk 100000 --all --encoding utf-8-sig
```

Chọn encoding khớp bản CSV; kiểm tra nhãn có ký tự đặc biệt sau khi chạy. CICIDS2017 giữ riêng trường trùng tên bằng hậu tố `.1` hoặc `__duplicate_N`. Script CICDDoS2019 hiện không có tùy chọn `--encoding`.

### Không thấy CSV hoặc chỉ muốn khảo sát một file

Dùng `--data-dir` trỏ đúng thư mục. Script không có tùy chọn chọn tên CSV riêng; muốn chỉ khảo sát một file, dùng thư mục đầu vào chỉ chứa file cần phân tích. `--file` có nghĩa là tạo báo cáo riêng **cho từng CSV trong thư mục**, không phải chọn một CSV.

### RAM hoặc dung lượng đĩa không đủ

Giảm `--chunk`, `--sample-size` và `--plot-sample`. SQLite tạm dùng đĩa cho khóa duplicate, kích thước tăng theo số bản ghi khác nhau; cần dung lượng trống trong thư mục kết quả. File SQLite tạm được dọn khi chương trình thoát bình thường hoặc xử lý ngoại lệ; nếu tiến trình bị tắt đột ngột có thể còn thư mục `eda-chunks-*`.

### Chỉ quét được 100.000 dòng mỗi CSV

Đây là giới hạn mặc định của `--row`. Thêm `--row 0` để quét hết; chỉ thêm `--chunk` không thay đổi giới hạn này.

### Schema khác nhau trong chế độ chunking `--all`

Chương trình dừng nếu các file có tập tên cột khác nhau. Chạy `--file` để khảo sát từng CSV rồi kiểm tra sự khác biệt trước khi hợp nhất schema.

### Python trong `.venv` không chạy được

Kiểm tra `python --version` và đường dẫn Python trong `.venv/pyvenv.cfg`. Nếu môi trường tham chiếu bản Python đã mất hoặc không truy cập được, tạo lại môi trường bằng bản Python đang hoạt động và cài lại `requirements.txt` trước khi chạy.

## 9. Giới hạn diễn giải

EDA giúp hiểu cấu trúc, chất lượng và phân bố dữ liệu. Không dùng các thống kê toàn dataset để fit imputer/scaler hoặc chọn ngưỡng mô hình trước khi chia train/validation/test. Báo cáo hiện chưa tự thiết kế temporal split hoặc tạo cửa sổ TCN; không suy thứ tự thời gian từ chỉ số dòng khi CSV thiếu timestamp và metadata nhóm.
# EDA bổ sung theo nhãn

Hai script dùng chung `src/eda_labels.py`. Tham số `--label-sample-size` (mặc định **2000**) giới hạn số dòng ngẫu nhiên giữ riêng **mỗi nhãn**, bổ sung cho mẫu tổng quan `--sample-size`. Seed của mẫu phân tầng là `--seed + 1`; chạy cùng cấu hình và thứ tự đọc cho kết quả tái lập. Bộ nhớ tăng theo số lớp × giới hạn mẫu mỗi lớp × số cột; mẫu này không ghi SQLite riêng.

Đầu ra bổ sung trong mỗi báo cáo:

- `tables/label_quality.csv`: missing, inf, parse failure và số giá trị âm theo cột/nhãn, trên mọi dòng đã đọc. Giá trị âm là cảnh báo kiểm tra, chưa mặc định là lỗi miền.
- `tables/feature_stats_by_label.csv`: số giá trị hữu hạn, p25, median, p75 và p95 trên mẫu phân tầng.
- `tables/sample_support.csv`: số dòng đã quét, số mẫu tổng quan, số mẫu phân tầng và cảnh báo lớp có dưới 30 mẫu. Ngưỡng 30 chỉ cảnh báo mô tả.
- `tables/constant_features.csv`: các cột có min=max trên giá trị hữu hạn của mọi dòng đã đọc; cần xem thêm missing/inf trước khi loại.
- `figures/by_label_*.png`: boxplot theo nhãn gốc, boxplot nhị phân và histogram nhị phân. Trục symlog/signed-log chỉ dùng trực quan. Boxplot ẩn điểm ngoại lai để dễ đọc, không xóa dòng.
- `quality_decisions.md`: bằng chứng, số ô/dòng/cột liên quan và đề xuất xử lý. Chưa thực hiện lọc, mapping nhãn hay fit transformer.

Các lớp tấn công trong hình nhị phân được trộn từ mẫu phân tầng, **không phản ánh tỷ trọng tự nhiên giữa các loại tấn công**. Tỷ lệ nhãn thật vẫn lấy từ `tables/labels.csv`. Nhãn thiếu giữ riêng, không gộp thành ATTACK. Các cột chứa giá trị không chuyển được sang số được loại khỏi thống kê số bổ sung; cần kiểm tra schema gốc để xác minh kiểu cột.

Lệnh tái tạo báo cáo final tại `reports/<dataset>/eda/all/` (ghi đè các file cùng tên). Nếu cần thử cấu hình khác, dùng `--output-dir` trỏ tới thư mục riêng và kiểm tra hoàn tất trước khi thay bản final. Xem [chỉ mục báo cáo](../reports/README.md).

```powershell
.\.venv\Scripts\python.exe src/eda-cicddos2019.py --row 0 --chunk 100000 --sample-size 200000 --plot-sample 10000 --label-sample-size 2000 --seed 42 --all
.\.venv\Scripts\python.exe src/eda-cicids2017.py --row 0 --chunk 100000 --sample-size 200000 --plot-sample 10000 --label-sample-size 2000 --seed 42 --all --encoding utf-8-sig
```

Các báo cáo smoke trên **1.000 dòng đầu mỗi CSV** không thuộc bộ final dành cho team, không dùng để kết luận toàn dataset và có thể chưa gặp lớp hiếm. Mẫu phân tầng chỉ đại diện các dòng đã đọc, không khắc phục thiên lệch khi giới hạn `--row`.
