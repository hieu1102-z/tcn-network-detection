# PCAP → flow-level, host-level và hợp đồng đặc trưng

Cập nhật 12/11/2026: benchmark train chính dùng CSV → block/chuỗi theo [03](03_tien_xu_ly_va_chia_tap.md); PCAP phục vụ prototype feature contract sớm, parity/replay/live và lab theo [10](10_trien_khai_realtime_linux.md). Không trích lại toàn bộ 200k benchmark từ PCAP trong kế hoạch nhanh.

## 1. Mục tiêu, input và output

Phần kế thừa dự kiến R06. Mục tiêu tạo dữ liệu có cấu trúc và dùng cùng định nghĩa đặc trưng khi huấn luyện/triển khai.

**Input:** PCAP có nguồn/hash, capture metadata, kịch bản/nhãn theo thời gian, cấu hình extractor. CSV sẵn có chỉ là nguồn benchmark/đối chiếu.

**Output:** `packets_audit.json`, `flows.parquet`, `host_windows.parquet`, `feature_schema.json`, `label_provenance.parquet`, `extractor_config.json`, `feature_parity_report.md`. Tên là hợp đồng đầu ra cần triển khai.

## 2. Định nghĩa thời điểm quan sát

| Mode | Khi nào xuất mẫu | Dữ liệu được dùng | Giới hạn |
| --- | --- | --- | --- |
| completed_flow | FIN/RST hoặc flow timeout | Gói đã quan sát của flow đóng | Có thể phát hiện muộn với flow dài |
| timeout_flow | Active timeout/idle timeout đã chốt | Đoạn flow tới timeout | Khác định nghĩa CSV gốc nếu timeout khác |
| snapshot | Mỗi bước cửa sổ W, stride S | Chỉ gói tới thời điểm snapshot | Phải train trên snapshot tương ứng |

Mode chính là completed-flow với timeout/segmentation tương thích nguồn benchmark, được kiểm chứng và khóa trước freeze. Không tự đặt timeout ngắn để gọi là phát hiện sớm; timeout khác có thể đổi feature/distribution. Snapshot là track riêng nếu có dữ liệu/model tương ứng, không thuộc đường train nhanh hiện tại. Không dùng feature đầy đủ tương lai trong snapshot.

## 3. Các bước chuyển đổi

1. Kiểm kê PCAP: thời gian, interface, link type, snaplen, timestamp resolution, packet count, lỗi parse và packet truncation. Không bỏ lỗi im lặng.
2. Ưu tiên một bản CICFlowMeter chạy được trên Linux và đã kiểm chứng semantics; pin code/config. Chỉ tự viết extractor khi cần, với hợp đồng và parity riêng. Với Python có thể đọc PCAP bằng Scapy; API tham khảo [Scapy Usage](https://scapy.readthedocs.io/en/latest/usage.html). Khóa phiên bản/tool config và lưu lệnh thực dùng.
3. Parse L3/L4; khai báo xử lý IPv4/IPv6, TCP/UDP/ICMP, fragmentation và packet ngoài phạm vi. Thống kê số bị bỏ.
4. Gom flow hai chiều theo cặp endpoint và protocol; xác định forward từ gói đầu, giữ reverse chung flow. ICMP cần quy tắc khóa riêng, không ép port giả thành TCP/UDP.
5. Quản lý active/idle timeout, FIN/RST, packet muộn và thứ tự timestamp. Chốt timeout event-time khi replay; live có chính sách watermark/độ trễ được ghi rõ.
6. Tính features theo flow, host/window; gán nhãn có bằng chứng; lưu metadata riêng khỏi X.
7. Chạy EDA chất lượng, kiểm tra hữu hạn/đơn vị và row counts. Feature contract của classifier phải khóa trước train; parity/lab outputs không tạo thêm benchmark train. Nếu tạo track PCAP độc lập phải công bố protocol riêng, không trộn với kết quả CSV chính.

## 4. Hợp đồng feature tối thiểu

| Nhóm | Ví dụ | Đơn vị/điều kiện |
| --- | --- | --- |
| Flow | duration, fwd/bwd packet count, byte count | giây hoặc microsecond ghi rõ; byte L3 hay payload cần cố định |
| Tốc độ | packets/s, bytes/s | Duration 0 có quy tắc, không âm thầm tạo inf |
| Thời gian | IAT mean/std/min/max | Chỉ khoảng giữa sự kiện đã thấy; ddof cố định |
| TCP | SYN/ACK/RST counts | Chỉ TCP; giá trị thiếu/không áp dụng có quy tắc |
| Host/window | unique destination IP/port, flow rate | Cửa sổ quá khứ kết thúc tại thời điểm mẫu |
| Beaconing | số kết nối, mean/std/CV khoảng cách | Cặp host–đích và số quan sát tối thiểu được khóa |

Mỗi feature có tên, dtype, đơn vị, định nghĩa, hướng, missing policy, thời điểm khả dụng, extractor version. ID/IP giữ trong metadata để nhóm và cảnh báo, không đưa trực tiếp vào model classification chính.

## 5. Gán nhãn

- Ưu tiên nhãn tác giả hoặc ground truth lab có start/end, endpoints và event ID. Không lấy toàn bộ một file làm một loại attack nếu có benign xen kẽ.
- Join bằng tuple/time có tolerance được khai báo. Mẫu giao ranh giới hoặc nhãn mâu thuẫn đưa quarantine; báo coverage nhãn.
- Host/graph label cần ground truth đúng đơn vị; một flow attack không tự chứng minh cả graph là botnet/P2P.
- Với snapshot, ghi nhãn tại thời điểm snapshot và thời gian onset; không gán nhãn dựa trên tương lai chưa xảy ra.
- CSV của tác giả và feature tự trích có thể khác; giữ version/provenance từng nguồn kiểm chứng, không ghép cột gần giống rồi coi là cùng schema. Output PCAP phục vụ deployment không tự trở thành tập train thứ ba.

## 6. Kiểm chứng và thang đo

1. Tạo capture nhỏ có ground truth: một chiều/hai chiều, duration 0, timeout, FIN/RST và packet đến muộn. Kiểm tra số packet/byte theo định nghĩa.
2. Cho cùng PCAP qua offline extractor và chế độ replay online; join theo flow/window identity, so sánh categorical/count chính xác và float theo tolerance khai báo từng feature.
3. Đo parse success, label coverage, unmatched flows, tỷ lệ thiếu/inf, absolute/relative feature error, packet drops và rows emitted. Không chỉ so accuracy model.
4. Đối chiếu CSV tác giả để xác minh compatibility cho feature được giữ: join tuple/time có provenance khi khả thi, units/definitions và sai lệch. Làm sớm trước freeze; feature không tái lập được phải loại trước train, không thay bằng 0 lúc deploy.
5. Theo [10](10_trien_khai_realtime_linux.md), ba bằng chứng riêng là Windows–Linux inference trên frozen windows/masks, extractor offline–replay/live trên cùng PCAP, và compatibility với CSV nguồn. Đạt parity giữa hai mode của extractor chưa chứng minh giống CSV.
6. Extractor chỉ xuất cuối file mới đủ replay; live cần closed-flow emission/adapter đúng semantics và kiểm tra lại. Chưa đạt CSV compatibility/live emission thì ghi chưa đạt live, không gọi CSV replay là packet detection.

**Nghiệm thu:** tái lập được từ PCAP sang bảng, có schema/nhãn/provenance, không dùng tương lai, parity đạt tolerance đã công bố hoặc mọi sai khác được giải quyết. Chưa có code trong tài liệu này; không đưa lệnh script chưa tồn tại như lệnh đã chạy được.
