# Báo cáo kiểm thử ứng dụng

## Mở hỗ trợ Linux — 21/11/2026

- Backend và điều kiện Start hỗ trợ Windows/Npcap hoặc Linux x86_64/libpcap, cả hai dataset/sáu model. Quyền capture hiện có, smoke CPU, bundle và giới hạn tài nguyên vẫn được kiểm tra; không tự cài/cấp quyền. Launcher Linux và validator CLI hỗ trợ Linux, không kiểm thử giao diện trực tiếp.
- Regression Windows: **76 bài, 75 đạt và 1 bỏ qua**, 59,224 giây (symlink không đủ quyền). Log: `runtime/linux-support-regression.log`. Logic JS chọn backend Linux và chặn thiếu quyền đã qua kiểm tra tự động.
- Kali Linux WSL2 x86_64, Python 3.14.7: **12 bài chức năng đạt**, 5,320 giây, gồm parser/feature, quyền, và packet tổng hợp → flow → predictor mô phỏng → Stop/mở lại cho cả hai dataset/sáu lựa chọn model. Log: `runtime/linux-wsl-functional.log`. Đây không phải suy luận model thật trên Linux.
- Trên cùng Linux: **25 bài HTTP/lịch sử đạt**, 86,503 giây, gồm API CSV với engine mô phỏng, phân trang/lọc trên 5.005 dòng, tải file nguyên byte, đọc khi thiếu model, phiên lỗi và symlink trỏ ra ngoài thư mục. Log: `runtime/linux-wsl-http-history.log`. Tổng cộng 37 bài chức năng Linux đạt.
- libpcap 1.10.6 nạp thật, ABI timeval=16 byte/header=24 byte, liệt kê được eth0 IPv4 và loại any/lo đúng phạm vi. Tiến trình thiếu CAP_NET_RAW nên Live bị khóa đúng, không mở capture hoặc thay quyền. Python khác môi trường tham chiếu; chưa nghiệm thu CPU inference/capture thật toàn luồng trên Linux.
- Cú pháp start.sh và các lệnh --help của launcher/validate_live.py đã chạy trên Linux. Hướng dẫn vận hành và thu thập lỗi: [LINUX.md](LINUX.md).

## Chức năng Lịch sử Live — 21/11/2026

- Bộ regression cuối: **74 bài, 73 đạt và 1 bỏ qua**, 55,880 giây. Bài tạo symlink thực bị bỏ qua vì tài khoản Windows không có quyền tạo symlink; không bổ sung quyền hoặc thay cấu hình hệ thống. Log: `runtime/live-history-regression-final.log`.
- Lịch sử có 13 bài kiểm thử Python, gồm fixture 5.005 dòng cho cả hai dataset, mã UUID/schema cũ, dòng sau 2.000 và trang cuối, lọc AND chính xác trước phân trang, tổng số dòng thực tế và tải file nguyên byte.
- Kiểm tra đọc lại khi bộ nhớ phiên rỗng/khởi động lại, không có thư viện model, summary thiếu/hỏng, file CSV thiếu/rỗng/hỏng, trạng thái degraded/failed/incomplete và chặn phiên đang chạy. File `.finalizing` còn sót không khóa phiên đã xác nhận kết thúc; giữ nguyên mọi file và báo cảnh báo riêng.
- Chức năng đọc lịch sử không chiếm WorkGate hoặc thay đổi phiên Live/CSV. API chỉ giữ tối đa hàng của trang trả về và đọc CSV theo luồng; không có giới hạn tổng số dòng 2.000 trong lịch sử.
- Theo yêu cầu bàn giao, đợt này chỉ nghiệm thu chức năng và API; không nghiệm thu hình ảnh/bố cục giao diện. Không chạy capture mạng thật trong đợt thêm lịch sử.
- Kiểm tra trực tiếp 10 phiên hiện còn trong runtime/live: đọc được trang đầu/cuối của mọi phiên, 47 file còn tồn tại khớp hash ban đầu. Có 44 file thuộc các thư mục UUID cũ trong bản ghi ban đầu không còn trên đĩa tại lần kiểm tra cuối nên không thể đối chiếu lại. Chi tiết: `runtime/live-history-release-check.json`.
- ZIP được kiểm tra từng file theo manifest, chứa bộ đọc lịch sử, script và các bài test mới; loại runtime. Server kiểm tra tạm đã đóng.

## Cập nhật giao diện và bộ lọc — 21/11/2026

- **61 bài kiểm thử Python PASS**, 38,548 giây: CSV, HTTP, parser/lifecycle, streaming, bundle và portable. Log: `runtime/ui-filters-regression.log`.
- **Frontend Node PASS**: ba tiêu chí kết hợp AND, IP đầy đủ và loại khoảng trắng, nhãn theo mapping của kết quả, xóa/reset bộ lọc, phân trang CSV, phản hồi cũ và job cũ không ghi đè bảng. Log: `runtime/ui-filters-frontend.log`.
- HTTP kiểm tra cả hai dataset: lọc toàn bộ kết quả trước phân trang, tìm đúng dòng ngoài trang đầu, phân biệt IP gần giống, trả `total`/`unfiltered_total`; summary và file tải xuống vẫn đầy đủ.
- Live được kiểm tra bằng DOM giả lập và luồng polling thật của frontend với phản hồi API mô phỏng: giữ cursor và các dòng chưa lọc, nhận dòng mới phù hợp, đổi lọc khi không có dòng mới hoặc đã Stop, tối đa 2.000 dòng và không đổi trạng thái chất lượng/Stop.
- Trình duyệt Chrome chạy CSV mẫu với model A2 thật cho CICIDS2017 và CICDDoS2019: mỗi job dự đoán 5 dòng; xác nhận bộ lọc, phím Enter, trường hợp không khớp, xóa bộ lọc và mapping nhãn khi đổi dataset. Tab Live dùng tên **Live predict**, nút **Bắt đầu Live predict**, huy hiệu **LOCAL**.
- Đã xem ảnh giao diện ở viewport 1440×1000 và 390×844. Bộ lọc chuyển sang một cột ở màn hình hẹp; chiều rộng trang không vượt viewport, bảng có vùng cuộn ngang riêng. Ảnh: `runtime/ui-filters-wide.jpg`, `runtime/ui-filters-narrow.jpg`.
- Không chạy lại capture mạng thật trong đợt thay đổi giao diện này. Model, bundle, preprocessing, lifecycle capture, watermark và định danh `predict_experimental` giữ nguyên. Server kiểm tra dùng cổng tạm riêng và được đóng sau khi kiểm tra.

## Kiểm thử Live tiếp tục khi dữ liệu không đầy đủ

Ngày **20/11/2026**, Windows x64, dùng Python/thư viện/Npcap đã có. Chỉ thay đổi trong model_depoy; bundle, checkpoint và scaler giữ nguyên. CSV giữ hành vi hiện có.

## Kiểm thử phần mềm

- **59 bài regression PASS**, 52,445 giây: CSV, HTTP, parser/lifecycle, streaming, bundle và portable. Log: `runtime/tolerant-regression.log`.
- Sửa vòng đời server: **11 bài HTTP PASS**, 6,160 giây, gồm chặn server thứ hai dùng trùng cổng trên Windows; đã kiểm tra mở lại cùng cổng sau HTTP/shutdown. Log: `runtime/server-exclusive-port-tests.log`. Thông báo dừng nằm sau bước đóng capture/socket; startup ghi PID.
- Sau bổ sung chặn dữ liệu số lỗi trước imputer, chạy lại **5 bài streaming PASS**, 8,612 giây, gồm subtest cả hai dataset/sáu model. Log: `runtime/tolerant-stream-final.log`.
- Frontend Node PASS: trạng thái running/degraded, Stop còn dùng được, số drops/flow bị bỏ và link tải báo cáo. Browser webview kiểm tra trực tiếp không attach được trong đợt này; kiểm tra giao diện dựa trên DOM giả lập, không công bố nghiệm thu hình ảnh mới.
- Drops `0 → 316 → 316 → 320`: phiên vẫn chạy, dự đoán tiếp tục, history không reset và không lặp cảnh báo cho bộ đếm không tăng.
- Batch trộn tốt/xấu và toàn flow lỗi: trả đúng chỉ số nguồn/flow ID, không impute flow lỗi, không đưa flow bị loại vào history. Scaled history/mask và logits hợp lệ vẫn khớp đường CSV nội bộ.
- Packet/flow muộn, queue/state/history đầy: bỏ dữ liệu mới tương ứng, không vượt giới hạn và không xóa history đang dùng.
- Lỗi capture/model/preprocessing/đĩa và lỗi nội bộ không xác định vẫn dừng, đóng handle và giải phóng quyền chạy. CSV có nhãn giữ accuracy/Macro-F1/confusion matrix.
- HTTP kiểm tra riêng hai dataset, tải predictions/flows/rejected, chất lượng cuối phiên và chặn CSV khi Live đang chạy. Portable chạy ở đường dẫn có dấu cách/Unicode khi chặn đọc repo dữ liệu gốc.

## Capture thật với Npcap

Hai dataset chạy tuần tự trên Intel Wi-Fi 6E AX211 đã được chọn, A2, mỗi phiên chính 180 giây và mở lại 3 giây. Tài khoản không Administrator, Npcap 1.88/libpcap 1.10.6. Cả bốn phiên **completed**.

| Số đo | CICIDS2017 chính | CICIDS2017 mở lại | CICDDoS2019 chính | CICDDoS2019 mở lại |
|---|---:|---:|---:|---:|
| Packet đọc | 75.960 | 1.673 | 17.963 | 181 |
| Flow trích xuất | 217 | 6 | 217 | 21 |
| Dự đoán thành công | 208 | 6 | 212 | 21 |
| Flow bị loại | 9 | 0 | 5 | 0 |
| Drops backend báo | 1.767 | 0 | 0 | 0 |
| Dự đoán trước Stop | 57 | 0 | 33 | 0 |
| Stop và xử lý phần còn lại | 0,398 giây | 0,220 giây | 0,390 giây | 0,254 giây |
| Chất lượng cuối | degraded | degraded | degraded | no_reported_loss |

CICIDS2017 có **mất packet thật**: sau lần đầu báo drops, health ghi thêm 14 quan sát vẫn running; dự đoán tăng từ 53 lên 57 trước Stop. Kết thúc vẫn completed/degraded, không reset flow/history. Có 87 packet thiếu dữ liệu/malformed và 9 flow duration 0 bị loại; phiên mở lại có 1 packet malformed. Queue/reorder tối đa 7.237.922 byte, dưới 32 MiB.

CICDDoS2019 có 55 packet thiếu dữ liệu/malformed và 5 flow duration 0 bị loại, tiếp tục dự đoán và kết thúc completed/degraded. Phiên mở lại không có cảnh báo được ghi nhận. Queue/reorder tối đa 4.750.267 byte. Drops bằng 0 chỉ phản ánh số backend báo được.

Đã tải ba CSV qua HTTP, đối chiếu số hàng với bộ đếm và metadata chất lượng cuối phiên. Báo cáo: `runtime/native-smoke-20261120-212815.json` và `runtime/native-smoke-20261120-213130.json`. Log tương ứng: `runtime/tolerant-native-cicids2017.log`, `runtime/tolerant-native-cicddos2019.log`.

## Hành vi bàn giao

- Đang chạy có lỗi dữ liệu: status running, quality degraded, complete=false. Khi Stop sạch: status completed, quality vẫn degraded. Lỗi vận hành nghiêm trọng: failed/incomplete.
- `flows.csv` chứa flow trích xuất; `predictions.csv` chứa flow dự đoán thành công; `rejected_flows.csv` chứa flow ID/thời gian/lý do bỏ qua. Health/summary có bộ đếm và cảnh báo; nhãn/score đã phát giữ nguyên.
- Timeout 120 giây, bộ đệm packet 1 giây, watermark 121 giây và history/mask hiện tại giữ nguyên. Feature contract vẫn legacy-captured-tail-v1. Không bắt buộc đủ 16 flow mới dự đoán.
- Native hiện kiểm tra A2 trên Windows/Npcap; A0/A1 có kiểm thử CPU/streaming và chọn phiên cho cả hai dataset. Linux chưa mở Live.
- Không đặt ngưỡng độ chính xác mạng thật để nghiệm thu đồ án; dữ liệu train/bundle là chuẩn. Không lưu payload/PCAP live, không chỉnh mạng hoặc gửi telemetry. Runtime bị loại khỏi ZIP, tham số giữ nguyên byte và manifest SHA256 được kiểm tra.

Xem [README](README.md), [hướng dẫn vận hành](DEPLOYMENT.md) và [mô tả capture](CAPTURE_VALIDATION.md).
