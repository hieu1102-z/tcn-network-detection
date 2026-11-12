# Kiểm thử lab và nghiệm thu toàn pipeline

Cập nhật 12/11/2026 theo [03](03_tien_xu_ly_va_chia_tap.md)–[06](06_danh_gia_va_bao_cao.md) và [10](10_trien_khai_realtime_linux.md): nghiệm thu hai benchmark 200k chung classifier, padding/mask và detector flow hoàn tất; không dùng kết quả baseline/pilot cũ thay benchmark mới.

## 1. Mục tiêu, input và output

Module R11–R12 kế thừa dự kiến. Kiểm chứng trên mạng lab do nhóm quản lý; ghi giới hạn tải và máy đích trước khi chạy. Tài liệu này lập kế hoạch, không tự chạy kịch bản hoặc triển khai vào mạng đang sử dụng.

**Input:** pipeline Linux, model bundle, topology lab, capture/ground-truth logger, test plan và dữ liệu benign control.

**Output:** `lab_topology.md`, `scenarios.csv`, `ground_truth.jsonl`, PCAP/logs, `alerts.jsonl`, `lab_metrics.csv`, ảnh minh chứng và `acceptance_report.md`.

## 2. Kịch bản

Làm ít nhất 2–3 kịch bản theo phạm vi đã xác nhận; đề xuất scan, flood có giới hạn và beaconing. Nếu cần nghiệm thu topology, bổ sung cả centralized/P2P, không coi beaconing đơn nguồn là đủ.

| Kịch bản | Input thử nghiệm | Quan sát mong đợi | Negative control |
| --- | --- | --- | --- |
| Scan | Kết nối nhiều cổng trên host lab, ghi tốc độ/thời lượng | unique ports tăng, cảnh báo scan hoặc anomaly | Client dùng ít dịch vụ hợp lệ |
| Flood | Lưu lượng TCP/ICMP/UDP có giới hạn tới đích lab | Rate tăng, cảnh báo phù hợp nhãn đã train | Benign burst cùng tải gần tương đương |
| Beaconing | Client lab gọi server giả lập định kỳ | IAT/CV, host/window score | Health check hợp lệ và kết nối có jitter |
| Centralized/P2P | Nhiều client–server hoặc peer lab | Kết quả topology theo ground truth | Benign star và peer exchange hợp lệ |

Không gọi một nguồn flood là DDoS nhiều nguồn. Không kỳ vọng classifier nhận diện chính xác lớp chưa có trong train: ghi unknown/OOD/anomaly nếu có cơ chế, hoặc báo nhãn thực sự dự đoán và lỗi. Một mô phỏng tương tự SYN flood không tự mang ground truth đúng với mọi nhãn DDoS dataset.

## 3. Quy trình một lần chạy

1. Gán run/scenario ID, lưu topology, IP/interface, model/config hash và thời gian đồng bộ.
2. Bắt đầu benign control để đo baseline false alarm và health metrics.
3. Bật PCAP và ground-truth logger độc lập với model. Ghi onset/end, endpoints, protocol, mức tải và class/topology kỳ vọng.
4. Thực hiện kịch bản theo giới hạn đã chốt; giữ nguyên model và threshold test, không tuning ngay theo lỗi live.
5. Lưu alert gốc và alert đã gộp, PCAP, drops/queue/resource logs, screenshots có run ID.
6. Lặp đề xuất ít nhất 3 lần/kịch bản và thêm tải thấp/vừa/cao trong khả năng lab. Đây là khuyến nghị, không phải số lần thầy đã quy định.
7. Tắt traffic thử, flush logs; đối chiếu event labels và tạo bảng kết quả. Các thay đổi model sau đó tạo vòng đánh giá mới.

## 4. Cách tính chỉ số

| Chỉ số | Định nghĩa |
| --- | --- |
| Event detection rate | Số attack episode có cảnh báo khớp / tổng episode có ground truth |
| Correct-class event rate | Episode được cảnh báo đúng loại / tổng episode |
| FPR window | Benign windows bị cảnh báo / tổng benign windows đủ điều kiện |
| False alerts/hour | Cảnh báo giả sau aggregation / số giờ benign quan sát |
| Time-to-first-alert | Thời điểm emitted alert đầu khớp − onset; ms hoặc giây ghi rõ |
| Processing latency | Thời gian xử lý từ mẫu khả dụng đến alert, tách queue/extraction/inference |
| Coverage | Mẫu/episode có feature hợp lệ và prediction / tổng phạm vi cần giám sát; báo riêng valid length, reset/drop/error; thiếu đủ L vẫn dự đoán bằng mask |
| Packet drop rate | Packets mất theo counters đo được / tổng packets theo nguồn counter đã định nghĩa |

Khóa quy tắc khớp alert–event theo time tolerance/endpoints/type trước chạy. Không tính nhiều alert của một episode thành nhiều TP. Với episode không phát hiện, ghi missed/censored, không bỏ khỏi detection rate hoặc chỉ báo mean latency của các episode thành công mà không nêu số bỏ sót. Khi không có false alert vẫn ghi thời lượng benign đo được.

## 5. So sánh offline, replay và live

Kiểm chứng riêng ba mức: Windows–Linux inference trên frozen features/windows/masks; extractor offline–replay/live trên cùng PCAP; và compatibility extractor với CSV benchmark theo tài liệu 10. Ghi cả unmatched flows và coverage. CSV replay không thay packet replay/live. Với replay frozen benchmark phải giữ đúng block/reset/mask; stream liên tục có policy hoặc phân bố khác cần báo domain shift và đo riêng. Không đặt accuracy flow offline cạnh event detection rate live rồi gọi đó là chênh accuracy.

Đối với cascade, lưu prediction từng tầng và quyết định cuối. Gaussian gate bỏ sót attack tính FN end-to-end; module graph chưa đủ dữ liệu trả trạng thái riêng. Báo cả classifier độc lập và pipeline hoàn chỉnh để xác định nguồn mất recall.

## 6. Checklist bàn giao

- [ ] Hai dataset có manifest/version audit, nhãn và phạm vi thực dùng.
- [ ] EDA từng file và tổng hợp toàn bộ; thống kê chính không chỉ từ đầu file.
- [ ] Hai benchmark khoảng 200.000 unique flow/dataset, counts thực và raw/selected proportions; group/component split và giới hạn within-capture.
- [ ] Preprocessing train-only, một target/window mỗi flow, mask/valid length, common IDs/y và leakage audit; không history ngoài benchmark.
- [ ] Đủ năm flow-only (DT/RF/XGBoost/LinearSVC/KNN) và RF-history/XGBoost-history bắt buộc theo phương pháp dự án trên cả hai dataset.
- [ ] TCN A0/A1/A2 có mask, cùng loss/weights/budget A1–A2, checkpoints/paired predictions và parameter counts; đa lớp và binary riêng.
- [ ] So sánh cùng test, Delta metric và kết luận đúng bằng chứng.
- [ ] Feature contract khóa trước train; PCAP → flow features, compatibility CSV, parity Windows–Linux và offline–replay/live; gán nhãn độc lập.
- [ ] Bundle riêng dataset; detector flow hoàn tất, bounded state/queues, systemd và logs, không chờ đủ L; block/reset/late-event policy được công bố.
- [ ] Gaussian được đánh giá hoặc có quyết định phạm vi được ghi rõ.
- [ ] Beaconing/graph, centralized/P2P và đối chứng hoặc quyết định phạm vi được ghi rõ.
- [ ] Linux monitor và ít nhất 2–3 kịch bản nếu thuộc phạm vi cuối cùng.
- [ ] Logs/ảnh, metrics độ trễ, false alarm, drops và tài nguyên.
- [ ] Mã nguồn, notebook, môi trường khóa phiên bản, hướng dẫn cài/chạy/tái lập.

## 7. Trạng thái nghiệm thu

Mỗi R-ID trong tài liệu 00 nhận một trong các trạng thái: CHƯA LÀM, ĐANG LÀM, ĐÃ KIỂM CHỨNG, CHƯA ĐẠT hoặc NGOÀI PHẠM VI ĐÃ XÁC NHẬN. Trạng thái cuối phải có ngày/lý do quyết định; “chờ xác nhận” không tương đương được miễn. Không tích checklist từ việc chỉ tạo tài liệu.

Biên tăng 0,005 và nhiều seed/CI là khuyến nghị cần phân biệt với yêu cầu giao đề tài. Lượt nhanh dùng seed chính 42; báo đúng số seed đã chạy, không yêu cầu 5 seed để coi là hoàn tất lượt này. RF/XGBoost-history là gate phương pháp dự án, tách khỏi yêu cầu nguyên văn của thầy. Độ trễ/tải/drops cần đo cho các tuyên bố detector live theo mục 4 và tài liệu 10. Nếu TCN chưa vượt baseline, vẫn bàn giao đầy đủ số liệu và ghi chưa đạt mục tiêu cải thiện; không chỉnh nhãn/test để tạo kết quả tốt.
