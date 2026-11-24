# Vận hành gói TCN

Các lệnh dưới đây chạy từ thư mục `model_depoy`, dùng Python và thư viện đã có. Không cần GPU, không tự cài package/driver hoặc nâng quyền. Tài liệu ở `docs/`, test ở `tests/`.

## Khởi chạy

Windows PowerShell, chỉ định môi trường hiện có khi cần:

```powershell
.\start.ps1 -Python 'D:\moi-truong-da-co\Scripts\python.exe' -Port 8765
```

Nếu máy không cho chạy launcher, gọi Python trực tiếp:

```powershell
& 'D:\moi-truong-da-co\Scripts\python.exe' -X utf8 -B .\server.py --port 8765
```

Linux có launcher cho CSV và Live; xem [hướng dẫn Linux từng bước](LINUX.md):

```sh
sh ./start.sh --python /duong/dan/moi-truong/bin/python --port 8765
```

Mở **http://127.0.0.1:8765** trên máy chạy server. Mỗi cổng chỉ cho một server; cổng bận thì dừng bản đang chạy hoặc chọn cổng khác. Thông báo khởi chạy ghi PID để nhận biết tiến trình. Dừng bằng Ctrl+C; thông báo đã dừng chỉ xuất hiện sau khi hoàn tất đóng capture và socket server.

## Kiểm tra môi trường

```sh
python -X utf8 -B preflight.py --port 8765
```

Lệnh kiểm tra Python/package, OS/kiến trúc, cổng, quyền ghi runtime, hash bundle và chạy thử sáu model CPU bằng CSV tổng hợp. Việc kiểm tra backend/liệt kê interface không mở capture. Thiếu package hoặc bundle lỗi sẽ được báo; web vẫn phục vụ trang chẩn đoán khi model chưa dùng được.

Phiên bản môi trường đã chạy được ghi trong `tested_environment.json`: Python 3.13.x; PyTorch 2.11.0, NumPy 2.5.4, pandas 3.0.6, SciPy 1.18.1, scikit-learn 1.9.1 và joblib 1.6.0. Môi trường khác cần chạy kiểm tra tương thích; chương trình giữ nguyên thông báo sai phiên bản/cảnh báo pickle.

## CSV và Live

| Chức năng | Điều kiện |
|---|---|
| CSV CICIDS2017/CICDDoS2019 | Model và bundle sẵn sàng; runtime ghi được |
| Live CICIDS2017/CICDDoS2019 | Windows x64/Npcap hoặc Linux x86_64/libpcap, Python 64-bit, quyền capture hiện tại và interface IPv4 phù hợp |
| Live Linux | Cần CAP_NET_RAW hiện có; không tự cấp quyền/cài libpcap; xem [LINUX](LINUX.md) |

**CSV:** chọn dataset/model, dùng mẫu hoặc tải file, chạy phân tích rồi tải kết quả. Nếu có cột nhãn hợp lệ, xem accuracy, Macro-F1 và confusion matrix. CSV không nhãn vẫn dự đoán bình thường. Cấu trúc cột và đơn vị xem [README](README.md).

**Live:** chọn CICIDS2017 hoặc CICDDoS2019, A2 (mặc định) hoặc A0/A1, chọn rõ card mạng rồi bấm **Bắt đầu Live predict**. Chương trình dùng bundle riêng của dataset đã chọn, kiểm tra quyền mở interface bằng quyền hiện có; không gọi helper nâng quyền. Npcap AdminOnly=1 hoặc không xác định sẽ bị từ chối. Chỉ một CSV job hoặc phiên Live chạy tại một thời điểm; dừng phiên trước khi đổi dataset/model.

Dữ liệu train và bundle là chuẩn của đồ án. Chấp nhận sai lệch feature capture thực tế, không yêu cầu PCAP–CSV đối chứng. Giữ history L=16, gap=120 giây, horizon=600 giây, block=64; kết quả thường chờ watermark 121 giây sau cuối flow. Bấm **Dừng phiên** để đóng capture, xử lý queue và flow còn lại; tải CSV sau khi phiên kết thúc. Có thể chạy lại phiên mới.

## Lọc kết quả trên web

Bảng CSV và Live có bộ lọc độc lập: **IP nguồn**, **IP đích**, **Nhãn dự đoán**. IP được loại khoảng trắng đầu/cuối rồi khớp chính xác địa chỉ đầy đủ; không tìm theo tiền tố. Nhãn lấy từ mapping của dataset thuộc bảng kết quả đang xem, có lựa chọn **Tất cả**. Ô IP trống hoặc nhãn **Tất cả** bỏ giới hạn tương ứng; các tiêu chí còn lại kết hợp AND.

Bấm **Lọc** hoặc nhấn Enter để áp dụng, **Xóa bộ lọc** để khôi phục bảng. CSV lọc toàn bộ kết quả trước phân trang và quay về trang 1. Live tiếp tục nhận kết quả mỗi giây, giữ bộ lọc đang áp dụng và tự hiển thị dòng mới phù hợp; có thể đổi bộ lọc sau Stop. Live chỉ lọc trong tối đa 2.000 kết quả gần nhất đang lưu trên web, có bộ đếm số khớp/số đang lưu/tổng dự đoán của phiên. Bảng không có dòng khớp sẽ báo **Không có flow phù hợp với bộ lọc**.

Tổng quan, biểu đồ và file tải xuống vẫn phản ánh toàn bộ kết quả. Mỗi job/phiên mới xóa bộ lọc của bảng tương ứng. Giao diện dùng tên **Live predict** và huy hiệu **LOCAL**; API/file vẫn giữ định danh chế độ `predict_experimental`, model và quy tắc xử lý không đổi.

## Xem lại Lịch sử Live

Tab **Lịch sử Live** đọc các thư mục phiên trong `runtime/live` từ đĩa, không phụ thuộc danh sách phiên còn giữ trong bộ nhớ. Bấm **Làm mới** để tải danh sách, chọn **Xem kết quả** để mở thông tin phiên và bảng dự đoán. Danh sách có phân trang, phiên mới nhất trước, hiển thị mã/thời gian/dataset/model/trạng thái/chất lượng/số dự đoán. Lịch sử vẫn dùng được sau khi khởi động lại server hoặc khi model/capture chưa sẵn sàng; chỉ cần Python chuẩn và quyền đọc file đã lưu.

Lịch sử xem **toàn bộ dòng** của `predictions.csv` bằng phân trang **25/50/100 hàng**, mặc định 25, có Trước/Sau và chọn số trang. Giới hạn 2.000 dòng chỉ còn áp dụng cho bảng trong tab capture Live đang chạy. Bộ lọc IP nguồn, IP đích và nhãn dự đoán khớp chính xác sau khi loại khoảng trắng, kết hợp AND trên toàn bộ file trước phân trang. Nhãn lấy từ dữ liệu đã lưu. Bấm **Lọc** hoặc Enter để áp dụng, **Xóa bộ lọc** để bỏ điều kiện; đổi phiên hoặc bộ lọc về trang 1. Bộ đếm hiển thị số khớp/tổng dòng; thống kê phiên và file tải xuống vẫn đầy đủ.

Các nút tải chỉ xuất hiện cho file đang tồn tại: dự đoán, feature, flow bị loại và health. Nội dung file được giữ nguyên. Phiên `degraded`, `failed` hoặc `incomplete` vẫn xem được phần dự đoán đã ghi; phiên đang capture/dừng/finalizing phải chờ hoàn tất ghi file. Xem lịch sử không chiếm quyền chạy CSV/Live và không dừng capture đang hoạt động.

Metadata ưu tiên `summary.json`; nếu summary thiếu/hỏng, giao diện báo rõ phần chưa đầy đủ, lấy metadata còn đọc được từ CSV và đánh dấu thời gian theo file là ước tính. Một file thiếu/hỏng chỉ gây lỗi cho phiên/file đó. Hỗ trợ UUID cũ, mã ngày mới và các cột cũ bổ sung. Bộ đọc dùng thư viện chuẩn Python, quét CSV theo luồng và chỉ giữ hàng của trang đang trả; không nạp cả file vào RAM, không sửa/xóa hay ghi đè dữ liệu phiên cũ. Chức năng này chỉ đọc Live, chính sách giữ job CSV không thay đổi.

ZIP tiếp tục loại `runtime`. Khi chuyển gói sang máy khác và muốn xem lại lịch sử, cần giữ riêng các thư mục phiên trong `runtime/live` cùng kết quả đã lưu.

## Kết quả và chất lượng phiên

Mỗi hàng Live mới có `mode`, `dataset`, `model`, `feature_contract`, `session_status`, `session_quality`. Phiên đang chạy chưa có cảnh báo là `provisional`; kết thúc sạch là `no_reported_loss`. Mất/bỏ dữ liệu tạo chất lượng **`degraded`**, phiên vẫn `running` và kết thúc bằng `completed` khi Stop sạch. Chỉ lỗi vận hành nghiêm trọng mới dẫn đến `failed`/`incomplete`. `complete=false` phản ánh độ đầy đủ dữ liệu, không phải yêu cầu dừng phiên. Drops bằng 0 chỉ phản ánh thống kê backend đo được. Kết quả cũ trong runtime được giữ nguyên định dạng.

Queue và reorder dùng chung budget 32 MiB; tối đa 10.000 state/flow chờ, web giữ 2.000 kết quả gần nhất và polling mỗi giây. Packet được sắp lại trong cửa sổ 1 giây. Khi queue/state đầy, bỏ dữ liệu mới cần thêm chỗ; packet/flow quá muộn được bỏ riêng. Npcap báo drops chỉ tạo cảnh báo cho phần bộ đếm tăng, không xóa flow hoặc reset history. Lỗi đọc capture, model/preprocessing hỏng, lỗi đĩa và lỗi nội bộ không xác định vẫn dừng có kiểm soát.

Live kiểm tra đủ 13 feature số + Protocol, metadata hợp lệ, số hữu hạn và miền giá trị trước suy luận. Flow thiếu/sai feature, duration 0 hoặc không hữu hạn sau scaling bị bỏ và ghi lý do, không tự impute để cứu dữ liệu lỗi. Một flow lỗi không làm hỏng batch; history dưới 16 flow vẫn được padding/mask bình thường. Giữ nguyên timeout 120 giây và watermark 121 giây.

Output ở `runtime/jobs/<id>` hoặc `runtime/live/<id>`. Live lưu `flows.csv` (flow trích xuất), `predictions.csv` (flow dự đoán thành công), `rejected_flows.csv` (flow ID, thời gian, lý do bỏ qua), health JSONL và summary JSON. API/health có `skipped_flows`, `skipped_flow_reasons`, `warning_counts`, `last_warning`; packet bị bỏ vẫn được đếm theo nguyên nhân. Chất lượng cuối phiên cập nhật vào mọi hàng CSV mà không đổi nhãn/score đã phát. Không lưu payload/PCAP live; không tạo kết nối Internet, gửi telemetry hoặc chặn mạng. IP/thời gian trong kết quả vẫn là dữ liệu của người chạy. Runtime bị loại khỏi ZIP.

Mã phiên CSV và Live mới có dạng **`YYYYMMDD-<12 ký tự hex ngẫu nhiên>`**, ví dụ `20261120-a3f47b12c9d0`. Ngày lấy theo giờ máy tại thời điểm tạo lượt chạy; phiên qua nửa đêm vẫn giữ mã ban đầu. Mã hiển thị trên web và dùng làm tên thư mục kết quả: CSV ở `runtime/jobs/<id>`, Live ở `runtime/live/<id>`. Các thư mục phiên cũ giữ nguyên tên.

## API

- `GET /api/environment`: model, capture, interface, quyền ghi và phiên Live gần nhất.
- `POST /api/environment/check`: kiểm tra lại môi trường; `GET /api/interfaces`: danh sách card mạng.
- `POST /api/live`: JSON gồm `dataset` (`cicids2017` hoặc `cicddos2019`), `model`, `interface_id`. Có thể bỏ `mode`; mặc định `predict_experimental`. Tên cũ `predict` là bí danh cùng chế độ trên Windows x64/Npcap hoặc Linux x86_64/libpcap, hỗ trợ cả hai dataset. Giá trị khác bị từ chối.
- `GET /api/live` hoặc `GET /api/live/<id>`: trạng thái; `POST /api/live/<id>/stop`: dừng.
- `GET /api/live/<id>/results?after=0&limit=500`: kết quả theo cursor.
- `GET /api/live/<id>/download`: CSV dự đoán; thêm `?kind=flows`, `?kind=rejected` hoặc `?kind=health` để tải feature, flow bị loại hoặc health. Tải file sau khi Stop và hoàn tất ghi file.
- `GET /api/jobs/<id>/results?page=1&page_size=25`: kết quả CSV phân trang. Thêm `source_ip`, `destination_ip`, `predicted_label` để lọc chính xác sau khi loại khoảng trắng đầu/cuối, kết hợp AND trước phân trang. Bỏ tham số hoặc dùng giá trị trống để không giới hạn. `total` là số dòng khớp; `unfiltered_total` là số dòng trước lọc. Các API tạo job, tổng quan và tải CSV không đổi.
- `GET /api/history/live?page=1&page_size=25`: danh sách phiên Live trên đĩa, trả `sessions`, `total`, `page`, `page_size`.
- `GET /api/history/live/<id>`: thông tin phiên và summary đã lưu, cùng cảnh báo metadata/file nếu có.
- `GET /api/history/live/<id>/results?page=1&page_size=25`: dự đoán lịch sử; `page_size` chọn 25/50/100. Thêm `source_ip`, `destination_ip`, `predicted_label` để lọc toàn bộ file trước phân trang. Trả `rows`, `total` sau lọc, `unfiltered_total`, `page`, `page_size`, `labels` và `distribution` của toàn bộ kết quả đã lưu.
- `GET /api/history/live/<id>/download?kind=predictions`: tải file gốc; `kind` nhận `predictions`, `flows`, `rejected`, `health`. Phiên đang chạy/dừng chưa được đọc/tải qua lịch sử. API chỉ nhận ID phiên hợp lệ và tên file được cho phép trong `runtime/live`, không nhận đường dẫn tùy ý.

## Kiểm thử và đóng gói

```sh
python -X utf8 -B -m unittest discover -s tests -p 'test_*.py' -v
python -X utf8 -B package_portable.py
```

Nếu máy đã có Node, có thể chạy thêm `node tests/test_frontend.js`; không cần Node để sử dụng ứng dụng. ZIP ở `dist/model_depoy-portable.zip`, chứa code, static, bundles, docs, tests, fixture tổng hợp và manifest SHA256; loại runtime, cache, dist, .venv và dữ liệu train. Model/preprocessing được giữ nguyên byte.

Thử capture thực bằng interface đã chọn, không cần PCAP lớn:

```powershell
python -X utf8 -B .\validate_live.py --dataset cicids2017 --interface '\Device\NPF_{GUID-CUA-CARD}' --seconds 180
python -X utf8 -B .\validate_live.py --dataset cicddos2019 --interface '\Device\NPF_{GUID-CUA-CARD}' --seconds 180
```

Chạy một lệnh cho dataset cần thử; nếu bỏ `--dataset` thì dùng CICIDS2017. Có thể chọn model bằng `--model`. Script kiểm tra dự đoán thật, tải CSV, Stop và mở lại phiên; chỉ tạo HTTP localhost. Báo cáo ghi trong runtime. Trong lúc chạy có thể dùng trình duyệt/DNS bình thường.
