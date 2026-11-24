# TCN — CSV và Live predict

Đồ án môn học minh họa hai luồng: **CSV flow → preprocessing → TCN → web/CSV** và **Npcap → packet → flow → feature → preprocessing → TCN → web/CSV**. Dữ liệu đã dùng để train, schema và tham số model trong bundle là chuẩn của đồ án. Chấp nhận sai lệch khi trích feature từ mạng thực; không yêu cầu đối chiếu PCAP–CSV để chạy Live.

**Live predict** dùng Windows x64/Npcap hoặc Linux x86_64/libpcap, hỗ trợ **CICIDS2017 và CICDDoS2019**, mặc định A2 và cho chọn A0/A1. Mỗi dataset dùng đúng preprocessing/scaler, checkpoint và mapping trong bundle riêng. Xem [hướng dẫn vận hành](DEPLOYMENT.md), [mô tả capture](CAPTURE_VALIDATION.md) và [kết quả kiểm thử chức năng](VALIDATION.md).

Toàn bộ triển khai, tham số và đầu ra nằm trong `model_depoy`. Ứng dụng đọc **các bản sao trong `bundles/`**, không cần `artifacts/`, `data/`, `src/` hoặc `notebooks/` của repo khi chạy. Không train lại, không cài hoặc tải package.

## Bố cục thư mục

- `docs/`: README, hướng dẫn triển khai và báo cáo kiểm thử Markdown.
- `tests/`: các bài test Python/JavaScript và helper đường dẫn.
- `bundles/`, `fixtures/`, `static/`: tham số model, mẫu tổng hợp và giao diện.
- `runtime/`, `dist/`: dữ liệu vận hành và ZIP đóng gói.
- Code ứng dụng, cấu hình và launcher vẫn nằm ngay trong `model_depoy/`.

Hướng dẫn Linux từ giải nén, chọn Python, kiểm tra môi trường đến chạy CSV/Live và gửi lỗi: [LINUX.md](LINUX.md).

## Khởi chạy trên Windows

Mở PowerShell tại thư mục gốc dự án:

```powershell
& .\.venv\Scripts\python.exe -X utf8 -B .\model_depoy\server.py
```

Hoặc chạy launcher dùng chính `.venv` đó:

```powershell
.\model_depoy\start.ps1
```

Mở **http://127.0.0.1:8765**. Dừng bằng `Ctrl+C`. Nếu cổng đang bận, thêm `--port 8766` vào lệnh Python hoặc `-Port 8766` vào launcher. Không cần Node.js, Flask, FastAPI, Streamlit, Docker hoặc kết nối Internet. Launcher không thay đổi execution policy của PowerShell; dùng lệnh Python nếu máy không cho chạy `.ps1`.

Các thư viện đã có trong môi trường huấn luyện: PyTorch, NumPy, pandas, SciPy, scikit-learn, joblib. Chạy CPU, batch 256, tối đa 4 luồng PyTorch. HTML/CSS/JavaScript dùng tài nguyên local, không CDN.

### Đóng gói hoặc di chuyển

Mang theo thư mục `model_depoy` với code, `static/` và **toàn bộ `bundles/`**, hoặc dùng ZIP trong `dist/`. Có thể bỏ `runtime/` (file upload và kết quả); thư mục này tự tạo khi chạy. Không cần dataset, notebook hoặc `.venv` của máy phát triển.

Máy chạy vẫn cần Python và các thư viện đã có nêu trên; gói này không phải file executable kèm Python. Launcher tìm Python trong `.venv` ngay trong gói, `.venv` của thư mục cha, rồi `python` trong PATH. Có thể chỉ định môi trường đã cài sẵn, không tải gì thêm:

```powershell
.\start.ps1 -Python 'D:\duong-dan-moi-truong-hien-co\Scripts\python.exe'
```

Đường dẫn bundle được tính theo vị trí `inference.py`, không phụ thuộc thư mục hiện tại hoặc đường dẫn repo ban đầu. Dùng `python -X utf8 -B server.py` tương tự trên hệ điều hành khác với môi trường thư viện tương thích.

## Sử dụng

Để chạy Live: mở tab **Capture Live**, chọn **CICIDS2017 hoặc CICDDoS2019**, A2 (hoặc A0/A1) và đúng card mạng IPv4; bấm **Bắt đầu Live predict**. Khi model, capture và runtime sẵn sàng, có thể bắt đầu ngay. Kết quả thường chờ flow hoàn tất và watermark 121 giây; bấm **Dừng phiên** để xử lý phần còn lại rồi tải CSV dự đoán/feature. Linux đã mở Live khi có libpcap và CAP_NET_RAW hiện có; xem [hướng dẫn Linux](LINUX.md). Mỗi kết quả ghi mode, dataset, model, contract và chất lượng phiên. Dừng phiên hiện tại trước khi đổi dataset/model.

Live tiếp tục chạy khi Npcap báo drops hoặc gặp packet/flow lỗi: dữ liệu không dùng được bị bỏ và đếm, flow còn dùng được và history được giữ. Web hiển thị **Đang capture — có cảnh báo dữ liệu**, chất lượng `degraded`, số flow bị bỏ và nút tải báo cáo `rejected_flows.csv`. Stop sạch vẫn kết thúc `completed`; lỗi capture/model/đĩa thực sự mới làm phiên dừng không đầy đủ. Tốc độ gom flow và watermark không đổi.

1. Chọn dataset và model. Mặc định A2 attention; A0/A1 cũng dùng được. Validation Macro-F1 được hiển thị từ metadata hiện có, không phải điểm đánh giá file vừa tải.
2. Chọn CSV hoặc bấm **Dùng CSV mẫu**. Mẫu gồm 5 flow tổng hợp, không có ground truth, chỉ dùng kiểm tra ứng dụng.
3. Bấm **Bắt đầu phân tích**. Xem số flow giữ/loại, phân bố dự đoán, bảng chi tiết và tải CSV kết quả. Nếu có dòng bị loại, tải báo cáo lý do riêng.
4. Nếu CSV có nhãn thật hợp lệ, ứng dụng hiển thị Accuracy, Macro-F1 và confusion matrix. Macro-F1 tính trên toàn bộ mapping model, `zero_division=0`. Nhãn trống/ngoài mapping không tính vào metrics nhưng flow vẫn được dự đoán; nhãn không ảnh hưởng preprocessing hoặc lịch sử.

### Lọc bảng kết quả

Cả bảng CSV và Live đều có bộ lọc riêng gồm **IP nguồn**, **IP đích** và **Nhãn dự đoán**. Nhập IP đầy đủ; khoảng trắng đầu/cuối được loại bỏ và địa chỉ phải khớp chính xác. Để trống IP hoặc chọn **Tất cả** ở nhãn để bỏ giới hạn tiêu chí đó. Khi dùng nhiều tiêu chí, flow phải thỏa tất cả điều kiện (AND). Danh sách nhãn lấy từ mapping của dataset thuộc kết quả đang xem.

Bấm **Lọc** hoặc nhấn Enter để áp dụng; **Xóa bộ lọc** để xem lại toàn bộ bảng. Bộ lọc chỉ tác động đến bảng chi tiết; thống kê tổng quan, phân bố nhãn và file tải xuống vẫn chứa toàn bộ kết quả. Bắt đầu job CSV hoặc phiên Live mới sẽ xóa bộ lọc của bảng tương ứng.

CSV lọc trên toàn bộ kết quả của job trước khi phân trang và đưa về trang 1 khi áp dụng bộ lọc. Tab capture Live lọc trong tối đa **2.000 kết quả gần nhất trên web**; bộ đếm cho biết số khớp, số đang lưu trên web và tổng dự đoán của phiên. Bộ lọc Live được giữ khi polling, có thể đổi trong lúc capture hoặc sau Stop; kết quả mới phù hợp tự xuất hiện. Để xem đầy đủ kết quả phiên đã lưu, dùng tab **Lịch sử Live** hoặc tải CSV. Nếu không có dòng khớp, bảng hiển thị **Không có flow phù hợp với bộ lọc**.

### Xem lại Lịch sử Live

Mở tab **Lịch sử Live**, bấm **Làm mới** khi cần rồi chọn **Xem kết quả** tại phiên muốn đọc. Danh sách lấy trực tiếp từ `runtime/live`, sắp phiên mới nhất trước và hiển thị mã phiên, thời gian, dataset/model, trạng thái, chất lượng cùng số dự đoán. Các phiên vẫn xem được sau khi khởi động lại server, kể cả khi thư viện model hoặc backend capture chưa sẵn sàng. Chức năng này chỉ dành cho Live; chính sách lưu job CSV giữ nguyên.

Bảng lịch sử đọc toàn bộ `predictions.csv` bằng phân trang **25/50/100 hàng**, mặc định 25, không giới hạn tổng số dòng ở 2.000. Dùng Trước/Sau hoặc chọn số trang để đi tới các dòng sau; đổi số hàng mỗi trang theo nhu cầu. Bộ lọc **IP nguồn**, **IP đích**, **Nhãn dự đoán** áp dụng trên toàn bộ file trước khi phân trang, khớp chính xác sau khi loại khoảng trắng và kết hợp AND. Nhãn được lấy từ kết quả đã lưu. Bấm **Lọc** hoặc Enter, **Xóa bộ lọc** để bỏ điều kiện; đổi phiên hoặc bộ lọc đưa về trang 1.

Thông tin phiên và thống kê đã lưu vẫn phản ánh toàn bộ phiên. Các file đã có được tải nguyên nội dung: dự đoán (`predictions.csv`), feature (`flows.csv`), flow bị loại (`rejected_flows.csv`) và health (`health.jsonl`). Phiên có chất lượng `degraded` hoặc trạng thái `failed`/`incomplete` vẫn cho xem phần dự đoán đã lưu; phiên đang chạy/dừng phải chờ hoàn tất ghi file trước khi đọc qua lịch sử. Xem lịch sử không dừng capture khác đang chạy.

Bộ đọc hỗ trợ mã UUID cũ, mã `YYYYMMDD-<mã>` và các cột bổ sung của phiên bản cũ. Nếu summary thiếu/hỏng, giao diện báo metadata chưa đầy đủ, dùng phần đọc được từ CSV và đánh dấu thời gian từ file là ước tính. File thiếu/hỏng được báo riêng, không làm mất danh sách các phiên khác. Ứng dụng chỉ đọc, không sửa/xóa hoặc dự đoán lại dữ liệu lịch sử; mỗi lần đọc chỉ giữ các dòng của trang cần hiển thị trong RAM.

`runtime` tiếp tục bị loại khỏi ZIP. Khi chuyển máy và cần mang theo lịch sử, giữ riêng các thư mục phiên trong `runtime/live`; bỏ runtime đồng nghĩa không còn các kết quả đó để xem lại.

## Hợp đồng CSV

UTF-8 (có hoặc không BOM), phân cách dấu phẩy, một dòng tiêu đề. Nếu UTF-8 không đọc được, thử Windows-1252 để hỗ trợ CSV CICIDS2017 gốc và ghi encoding vào kết quả. Khoảng trắng quanh tên cột được loại; cột trùng, số trường sai, file rỗng, trên 100 MB hoặc trên 200.000 dòng bị từ chối. Có thể giữ các cột thừa từ CSV nguồn; chúng không được đưa vào model.

13 cột số bắt buộc:

```text
Flow Duration, Source Port, Destination Port,
Total Fwd Packets, Total Backward Packets,
Total Length of Fwd Packets, Total Length of Bwd Packets,
Fwd Packet Length Mean, Bwd Packet Length Mean,
Flow IAT Mean, Flow IAT Std, Flow Bytes/s, Flow Packets/s
```

Thêm `Protocol`, `Source IP`, `Destination IP` và một trong hai kiểu thời gian:

- **`Timestamp` từ CSV dataset:** CICIDS2017 dùng `dd/mm/yyyy H:MM[:SS]`, các ngày 03–07/07/2017 và daytime rule của benchmark (giờ 1–5 được cộng 12, giờ 6–7 không hợp lệ, giờ 8–12 giữ nguyên). CICDDoS2019 dùng `2018-12-01 HH:MM:SS[.ffffff]` theo source run hiện có, dù tên dataset là 2019.
- **`event_time` cho capture mới:** ISO 8601, ví dụ `2026-11-20T10:00:00+07:00`. Được ưu tiên nếu có cả hai cột; quy về UTC, timestamp không timezone được coi là UTC. Đây là **thời điểm bắt đầu flow**; duration được cộng để sắp thứ tự hoàn tất. Không áp correction thời gian đặc thù dataset lên cột này.

`Flow ID` tùy chọn; không có sẽ tạo ID theo dòng. Có thể thêm đúng một cột nhãn `Label`, `Class` hoặc `Attack` (không phân biệt hoa/thường). Chọn dataset thủ công; ứng dụng không tự đoán hoặc ghép hai label mapping.

Đơn vị phải khớp dữ liệu train: duration và IAT theo microsecond, rate theo giây, protocol là số nguyên IP protocol (TCP=6, UDP=17), port nguyên trong 0–65535. Flow Duration phải hữu hạn, nguyên, không âm; protocol phải nguyên trong 0–255. Dòng lỗi IP/thời gian/duration/protocol bị loại và ghi lý do. Các ô predictor số thiếu/lỗi theo cleaning policy được impute bằng artifact đã fit, không tự fit lại và không tự điền 0 cho cột thiếu hoàn toàn. Protocol hợp lệ nhưng chưa thấy lúc train được encoder xử lý theo `handle_unknown='ignore'` và báo trong kết quả.

Mỗi upload là một capture độc lập. Lịch sử nhóm theo ngày/capture và host đích, sort theo thời điểm hoàn tất, tie theo thứ tự dòng; reset theo gap 120 giây, horizon 600 giây hoặc block 64 flow. Cửa sổ tối đa 16 flow; flow đầu vẫn có dự đoán. Padding trái bằng 0 sau scaling, mask phân biệt padding với flow thật. Các quy tắc lấy từ bundle, không suy ra từ nhãn.

## Model và đầu ra

- Đọc A0/A1/A2 tại `bundles/<dataset>/`. CICIDS2017 có 10 lớp, CICDDoS2019 có 12 lớp theo artifact thực tế.
- Mỗi dataset chứa 13 file sao chép nguyên byte: `config.json`, `data_reference.json`, `feature_schema.json`, `label_mapping.json`, `window_config.json`, `scaler.joblib`, `preprocessor.pkl`; mỗi thư mục A0/A1/A2 có `best_model.pt` và `best_metadata.json`. Không copy predictions, metrics, shards hoặc dữ liệu train.
- `preprocessor.pkl` được copy từ đúng source run ghi trong `data_reference.json`, các file còn lại từ run `FINAL` tương ứng. Có thêm `manifest.json` ghi SHA256 của 13 bản sao. Trước inference, kiểm tra manifest, hash từng file, checkpoint/provenance, schema và mapping. Không fallback sang file bên ngoài khi thiếu hoặc sai hash. Các đường dẫn nguồn trong provenance chỉ phục vụ truy vết, không được mở lúc chạy.
- `runtime/jobs/<job_id>/input.csv`: CSV nhận vào; `predictions.csv`: kết quả; `rejected.csv`: dòng bị loại; `summary.json`: thống kê. Chỉ giữ tối đa 5 job trong phiên chạy; lịch sử phiên trước không được nạp lại vào UI và vẫn nằm trên đĩa để người dùng tự quản lý.
- Dòng nguồn trong kết quả bắt đầu từ 2 (header là dòng 1; với trường CSV nhiều dòng đây là số thứ tự record + header). Kết quả giữ thứ tự dòng đầu vào, dù dựng lịch sử có sort theo thời gian.
- Score là softmax của nhãn được chọn, chưa calibration. Nhãn dự đoán là argmax, không thêm threshold hoặc tự chặn mạng.

Ứng dụng chỉ phục vụ localhost, không nhận đường dẫn tùy ý để nạp model, không thực thi nội dung CSV. Khi mở CSV kết quả bằng spreadsheet, chuỗi metadata có thể bị hiểu là công thức được thêm dấu `'` để giữ dạng văn bản.

## Kiểm thử chức năng

Chạy từ thư mục gốc; mọi file tạm của test nằm trong `model_depoy`:

```powershell
& .\.venv\Scripts\python.exe -X utf8 -B -m unittest discover -s .\model_depoy\tests -p 'test_*.py' -v
```

Kiểm thử gồm nạp sáu model bằng CSV tổng hợp trong gói, HTTP upload/poll/download, lỗi CSV, history/mask, parser/công thức feature, streaming inference, Start/Stop và đóng gói. Tất cả test chạy độc lập với dữ liệu train, PCAP nghiên cứu và notebook. Test portable kiểm tra chạy từ bản sao ở đường dẫn có dấu cách/Unicode, thiếu/sai hash tham số và chặn đọc dữ liệu repo gốc.

Từ thư mục `model_depoy`, dùng `python -X utf8 -B -m unittest discover -s tests -p 'test_*.py' -v`. Nếu đã có Node để kiểm tra giao diện, chạy `node tests/test_frontend.js`; Node không cần cho vận hành và không được tự cài.

Đồ án hoàn thành khi CSV và Live xử lý được toàn luồng, có kết quả trên web/CSV, Stop sạch và mở lại phiên được. Accuracy/Macro-F1/confusion matrix chỉ tính khi CSV có nhãn; score Live là điểm softmax của model.
