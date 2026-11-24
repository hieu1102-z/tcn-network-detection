# Giai đoạn 1 — Lựa chọn và quản lý dataset

Cập nhật phương pháp 12/11/2026: đã chọn CICDDoS2019 và CICIDS2017; mỗi bộ tạo một benchmark khoảng 200.000 flow theo [03](03_tien_xu_ly_va_chia_tap.md). CSV có metadata là nguồn train chính; PCAP nhỏ phục vụ feature contract/parity và lab, không cần trích lại toàn bộ benchmark.

## 1. Mục tiêu, input và output

**Mục tiêu:** chọn ít nhất hai bộ dữ liệu phù hợp với phát hiện tấn công mạng và có đủ thông tin để kiểm chứng mô hình chuỗi.

**Input:** CSV/PCAP, mô tả chính thức, tài nguyên máy và các file CICDDoS2019 hiện có.

**Output:** `dataset_card.md`, `manifest.csv`, `schema.json`, `label_mapping.json`, `scope.md` cho từng dataset. Các file này được tạo trong bước triển khai sau; tài liệu hiện tại định nghĩa nội dung cần có.

## 2. Hai bộ dữ liệu lựa chọn

| Tiêu chí | CICDDoS2019 — đã chọn | CICIDS2017 — đã chọn |
| --- | --- | --- |
| Trọng tâm | Phát hiện và phân loại DDoS | Phát hiện xâm nhập mạng với nhiều họ tấn công |
| Dữ liệu công bố | Flow CSV và PCAP | Flow CSV và PCAP |
| Công cụ đặc trưng | CICFlowMeter-V3 | CICFlowMeter |
| Giá trị cho đề tài | Nghiên cứu chuyên sâu DDoS | Kiểm tra kiến trúc trên bối cảnh IDS rộng hơn |
| Điều cần kiểm tra cục bộ | Ngày capture, nhãn, phiên bản CSV | Bản CSV có timestamp/định danh cần cho tạo chuỗi hay không |

Nguồn dữ liệu: [CICDDoS2019 — UNB](https://www.unb.ca/cic/datasets/ddos-2019.html), [CICIDS2017 — UNB](https://www.unb.ca/cic/datasets/ids-2017.html). Trích dẫn công trình tương ứng khi sử dụng hoặc công bố lại dữ liệu.

**Lý do chọn CICIDS2017:** thuận tiện xây pipeline xử lý flow tương tự, trong khi mở rộng loại tấn công để kiểm chứng. Hai bộ vẫn có liên hệ về nguồn và công cụ trích đặc trưng; thành công trên cả hai không đồng nghĩa tổng quát hóa tới mọi mạng thực tế. Đây là lựa chọn thực nghiệm của đề tài.

## 3. Chốt phạm vi bài toán trước EDA chuyên sâu

### 3.1. Nhị phân — bước khởi đầu và anomaly detection

- CICDDoS2019: BENIGN và các nhãn tấn công hợp lệ có trong phạm vi đã chọn.
- CICIDS2017: BENIGN và tất cả nhãn tấn công hợp lệ trong phạm vi đã chọn.
- Nhãn thiếu hoặc chưa xác định: đưa vào quarantine, thống kê riêng; không tự đổi thành ATTACK.
- Lưu song song `label_raw`, `label_canonical`, `label_binary`; không suy diễn nhãn chỉ bằng tên CSV.

Nếu cần phép thử DDoS tương đồng giữa hai bộ, tạo **bài toán phụ** BENIGN–DDoS với allowlist nhãn rõ ràng. Không gộp DoS đơn nguồn thành DDoS nếu không có định nghĩa nghiên cứu tương ứng.

### 3.2. Đa lớp — mục tiêu chính trong kế hoạch

Mỗi họ tấn công là một lớp. Chỉ báo cáo closed-set khi mọi lớp cần đánh giá có trong train. Lớp chỉ xuất hiện ở test là tình huống open-set; báo cáo riêng, không gộp âm thầm vào lớp khác để tăng điểm.

Bao gồm BENIGN trong không gian nhãn chính; lưu `label_multiclass_id` và thứ tự K lớp cố định. Không gộp nhiều loại tấn công chỉ để làm điểm cao hơn. Nếu báo thêm attack-only classification, phải tách thành bảng phụ và tính cả sai sót tầng phát hiện khi đánh giá pipeline.

## 4. Các bước thực hiện

1. Kiểm kê mọi CSV hiện có: tên, đường dẫn, byte size, SHA-256, số dòng, header, nhãn, khoảng thời gian, nguồn tải.
2. Với hai bộ đã có, xác minh nguồn tải, ngày truy cập, tên gói và bản gốc; chỉ tải bổ sung khi thiếu nguồn/schema cần thiết. Nếu dùng mirror phải ghi URL, người phát hành, biến đổi đã thực hiện và khả năng đối chiếu hash.
3. Giữ raw bất biến; xử lý trong `interim`/`processed`. Không đổi tên nhãn ngay trong raw.
4. Phân biệt bản CSV dành cho ML và bản có metadata. Kiểm tra trực tiếp header và mẫu thời gian; không giả định mọi bản tải có cùng schema.
5. Tạo từ điển alias cho tên cột, kiểu, đơn vị và ý nghĩa. Tên giống nhau chưa chắc cùng cách tính.
6. Ghi nhận các nhãn thực tế và đối chiếu tài liệu tác giả. Trang CICDDoS2019 có cách gọi PortMap/PortScan không nhất quán giữa các phần; quyết định theo dữ liệu tải và ghi rõ bằng chứng, không áp mapping suy đoán.
7. Chốt toàn bộ hay subset, ngày/file/nhãn được đưa vào và lý do. Nếu chỉ dùng 11 CSV cục bộ, tên báo cáo phải nói rõ đó là subset cho đến khi xác minh đủ dữ liệu.
8. Ước lượng chi phí lưu trữ, RAM, số cửa sổ trước khi huấn luyện; chọn đọc chunk hoặc Parquet/memory map nếu cần.

## 5. Mẫu manifest

```text
dataset_id,version,source_url,downloaded_at,relative_path,sha256,bytes,
row_count,column_count,capture_day,time_min,time_max,label_counts_json,
has_timestamp,has_group_metadata,scope_notes
```

`row_count` phải là số bản ghi parse thành công, không chỉ đếm ký tự xuống dòng. Ghi riêng dòng lỗi parse, encoding và delimiter. Hash định danh file; thống kê được cập nhật khi hoàn tất quét toàn bộ.

Mỗi `dataset_card.md` cần có: mục đích thu thập, nguồn, phạm vi dùng, nhãn, metadata, khác biệt schema, giới hạn tái lập và trích dẫn.

## 6. Thang đo lựa chọn và điều kiện thông qua

| Kiểm tra | Đạt khi | Nếu không đạt |
| --- | --- | --- |
| Truy xuất nguồn | Có URL và hash cho mọi file | Bổ sung nguồn hoặc loại file khỏi thực nghiệm chính |
| Nhãn | Có BENIGN và ATTACK, mapping được kiểm tra | Tìm lại bản dữ liệu hoặc thay phạm vi minh bạch |
| Chuỗi thời gian | Có timestamp và khóa nhóm đủ tin cậy | Lấy bản có metadata/PCAP; chưa triển khai TCN theo thời gian |
| Khả thi | Có dự toán RAM, disk, thời gian | Dùng chunk hoặc subset xác định trước |
| Đủ hỗ trợ đánh giá | Đa lớp: nhãn test có trong train, báo support từng lớp/split và số nhóm độc lập | Thiết kế lại trước train hoặc ghi thiếu bằng chứng; không dùng binary thay thế |

Không cho điểm dataset dựa trên việc TCN dễ thắng. Số lượng tối thiểu từng lớp phụ thuộc độ chính xác ước lượng cần đạt; báo cáo support và CI thay vì đặt một số mẫu tùy ý rồi xem là đủ.

## 7. Lưu ý về tài nguyên và thực nghiệm chéo bộ

- CSV có thể dùng cho thực nghiệm offline ban đầu; yêu cầu kế thừa PCAP → features cần có ít nhất một pipeline chuyển đổi và bộ kiểm chứng PCAP riêng theo tài liệu 07, không được thay hoàn toàn bằng CSV có sẵn.
- Lấy mẫu phải có seed và danh sách row ID; không coi `head(100000)` là mẫu đại diện.
- CICDDoS2019 và CICIDS2017 huấn luyện/đánh giá độc lập. Một thí nghiệm train bộ A, test bộ B là **cross-dataset** riêng, cần feature intersection tương thích, mapping nhãn và preprocessing học trên A.
- Không dùng kết quả cross-dataset thay cho yêu cầu so sánh các mô hình trên cùng dataset.

## 8. Phiên bản dữ liệu và dữ liệu cho các module kế thừa

Ghi chú của thầy “CICDDoS2019 (xem version mới)” được xử lý bằng kiểm tra nguồn chính thức, ngày phát hành/cập nhật, phiên bản extractor và các bản sửa nhãn. Lưu kết quả vào `version_audit.md`, kể cả khi không tìm thấy bản mới có thể xác minh. Không đổi tên bộ khác thành CICDDoS2019 mới hoặc xem ngày tải là ngày phát hành. [Trang UNB](https://www.unb.ca/cic/datasets/ddos-2019.html) là điểm đối chiếu nguồn; tài liệu này chưa xác nhận có bản phát hành thay thế.

Giữ CICDDoS2019 và CICIDS2017 cho hai thực nghiệm phân loại. Nếu metadata/ground truth không đủ đánh giá botnet centralized/P2P, bổ sung CTU-13 hoặc capture lab có nhãn cấu trúc; đó là dữ liệu bổ sung cho module 09, không tự thay dataset thứ hai. Với CTU-13 phải phân biệt botnet, normal và background theo nguồn, không tự gán mọi background là BENIGN. Dataset card cần ghi rõ đơn vị nhãn flow/host/graph và bằng chứng topology.

Tách raw thành `data/raw/cicddos2019/`, `data/raw/cicids2017/`; dữ liệu bổ sung đặt trong thư mục riêng. EDA, preprocessing và kết quả luôn có dataset ID.
