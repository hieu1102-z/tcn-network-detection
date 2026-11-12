# Kiểm tra metadata phục vụ TCN — 11/11/2026

## Phạm vi và phương pháp

Đọc header của toàn bộ 19 CSV raw và 10.000 dòng vật lý đầu mỗi file: 80.000 dòng CICIDS2017, 110.000 dòng CICDDoS2019. Đây là kiểm tra schema và mẫu đầu file, không phải quét toàn tập hoặc xác nhận protocol temporal đã khả thi. Raw không bị sửa. Thống kê chi tiết: [sample_metadata.json](sample_metadata.json).

Python hệ thống và Python trong .venv không khởi chạy được trong phiên kiểm tra. Dùng PowerShell StreamReader, tách cột theo dấu phẩy theo định dạng quan sát; chưa phải CSV validation đầy đủ cho trường có dấu phẩy/newline được quote. Header liên quan metadata rõ ràng; thống kê mẫu cần kiểm chứng lại bằng CSV parser chuẩn khi môi trường chạy được. ConvertFrom-Csv mặc định không xử lý được header Fwd Header Length trùng của CICIDS2017.

## Kết quả

| Bộ | File | Cột mỗi file | Metadata cần cho chuỗi | Quyết định |
|---|---:|---:|---|---|
| CICIDS2017 | 8 | 79 | Không có Source IP, Destination IP, Timestamp, Flow ID, Protocol; có Flow Duration | Chưa đủ dữ liệu cho chuỗi theo host/time |
| CICDDoS2019 | 11 | 88 | Có Source IP, Destination IP, Timestamp, Flow ID, Protocol, Flow Duration; header cũng có port | Có schema để thử dựng chuỗi, chưa xác nhận đủ điều kiện train |

### CICIDS2017

Thiếu IP/time ở cả tám header, không chỉ là ô rỗng trong mẫu. Duration không thể khôi phục thời điểm hoặc host. Trong mẫu mỗi file, duration tối đa khoảng 120 triệu đơn vị; hai file Infilteration và Wednesday có mỗi file một giá trị -1. Không suy đơn vị chỉ từ độ lớn. Tiếp tục baseline bảng; cần CSV có metadata từ cùng nguồn hoặc PCAP với đối chiếu xác định. Không join mơ hồ theo feature hoặc dùng thứ tự dòng làm thời gian.

### CICDDoS2019

- 110.000/110.000 giá trị Source IP và Destination IP trong mẫu parse được thành IP.
- Timestamp mẫu parse được; biểu diễn có sáu chữ số phần thập phân, không ghi timezone. Độ chính xác biểu diễn không chứng minh độ chính xác đồng hồ.
- Tất cả mẫu timestamp nằm ngày 2018-12-01, tổng khoảng 09:17:11–13:34:28 theo các mẫu. Cần xác minh nguồn và cách xuất ngày; không tự đổi thành ngày tấn công hoặc timezone theo suy đoán.
- Không gặp timestamp giảm giữa hai dòng liền kề trong từng mẫu; NTP và UDP có timestamp trùng. Cần tie-break row_id và vẫn sort theo availability_time sau xác minh ngữ nghĩa timestamp/duration.
- Destination IP 192.168.50.1 có hơn 32 flow trong mẫu của cả 11 file, nên có ứng viên nhóm đủ độ dài L=32. Đây chưa phải coverage sau session, horizon, split và cleaning.
- Flow ID lặp trong một số mẫu (DNS: 9.348 ID khác nhau/10.000 dòng); không dùng Flow ID làm unique row ID.
- Duration mẫu không âm, từ 0 tới 119.999.958. Chưa xác minh độc lập đơn vị và start/end semantics bằng phiên bản extractor/PCAP. Chưa chốt availability_time = timestamp + duration.
- Không có capture_id tường minh trong schema quan sát. Cần manifest nguồn xác nhận capture/ngày và quan hệ giữa các file; tên file loại tấn công không tự là capture/session độc lập.

## Nguồn đối chiếu

Nguồn chính thức [CICIDS2017](https://www.unb.ca/cic/datasets/ids-2017.html) mô tả capture 03–07/07/2017 và CSV flow được gắn nhãn theo timestamp/IP/port/protocol. Điều này không có nghĩa bản CSV cục bộ giữ các cột đó.

Nguồn chính thức [CICDDoS2019](https://www.unb.ca/cic/datasets/ddos-2019.html) mô tả CICFlowMeter-V3, metadata timestamp/IP/port/protocol và hai ngày train/test có danh sách lớp khác nhau. Không đủ căn cứ từ tên dataset để sửa timestamp cục bộ hoặc coi 11 file là đầy đủ official train/test.

## Bước tiếp theo

1. CICIDS2017: bổ sung nguồn flow CSV có IP/time hoặc PCAP; giữ bản raw hiện tại cho baseline bảng.
2. CICDDoS2019: xác minh nguồn/capture manifest, cách biểu diễn ngày, timezone, timestamp start/end và đơn vị duration từ extractor/PCAP hoặc tài liệu đúng phiên bản. Sau đó quét metadata toàn tập theo chunk.
3. Thống kê lớp theo block thời gian và host/session trước khi khóa split. Các loại tấn công xuất hiện theo đợt nên temporal split có thể thiếu lớp; không mặc định closed-set đa lớp khả thi.
4. Thử window L=32 trên segment liên tục, đo coverage/support theo lớp. Chỉ khi đạt điều kiện mới khóa target IDs chung và chạy baseline/TCN cùng track.

Chưa tạo cửa sổ, chưa thay split/preprocessing và chưa huấn luyện model trong lần kiểm tra này.
