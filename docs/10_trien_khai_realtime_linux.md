# Triển khai giám sát realtime trên Linux

## 1. Phạm vi, input và output

Module R10 kế thừa dự kiến, chuẩn bị cho Linux/Kali trong mạng lab. Dashboard và tự động chặn IP là tùy chọn nâng cao; cấu hình ban đầu chỉ phát hiện và ghi cảnh báo.

**Input:** interface capture, extractor/config đã kiểm chứng, model bundle, mapping nhãn, cấu hình flow/window, ngưỡng và chính sách cảnh báo.

**Output:** chương trình giám sát, hướng dẫn cài/chạy/dừng, service config, `alerts.jsonl`, health metrics, replay/live test logs và benchmark tài nguyên. Các thành phần này là đầu ra cần triển khai, chưa được tạo bởi việc viết tài liệu.

## 2. Kiến trúc đề xuất

```text
Interface/PCAP replay
  -> capture + bounded queue
  -> flow/session state + host/window/graph features
  -> kiểm tra schema + preprocessing + sequence buffer
  -> classifier TCN hoặc baseline
  -> alerts + health logs

Feature stream -> Gaussian score (song song ban đầu)
Flow events   -> beaconing/graph module (nếu trong phạm vi)
```

Chỉ bật cascade Gaussian → classifier sau khi đã đo recall end-to-end theo tài liệu 06. Có thể chạy graph song song để tránh gate bỏ mất botnet. Không yêu cầu mọi mẫu qua mọi module nếu chưa có dữ liệu/feature tương thích.

## 3. Model bundle

| Thành phần | Nội dung |
| --- | --- |
| Weights | TCN state_dict cùng mô tả kiến trúc; baseline theo định dạng phù hợp |
| Preprocessor | Imputer, scaler, encoding và feature order |
| Schema | Dtype/đơn vị, extractor version, missing policy, feature mode |
| Labels | K lớp và thứ tự score columns, mapping hash |
| Window config | Nhóm, L/W/S, H/G, timeout, padding/warm-up policy |
| Decision config | Argmax đa lớp, binary/anomaly threshold, alert aggregation |
| Provenance | Dataset/split/config hash, library versions, model ID |

Chỉ load bundle do dự án kiểm soát; không dùng pickle không rõ nguồn. Không refit scaler bằng live traffic. Model yêu cầu feature không khả dụng phải fail rõ và log, không tự điền 0 cho mọi cột thiếu để tiếp tục dự đoán.

## 4. Các bước triển khai

1. Chuẩn bị Linux, môi trường Python khóa dependency, quyền capture và interface nhìn thấy traffic cần quan sát. Xác minh đồng hồ host và topology lab.
2. Cài extractor và thư viện cần dùng; Scapy cho capture, model framework cho inference, NetworkX nếu có graph. Lưu manifest môi trường, không cài thêm mọi framework không dùng.
3. Chạy PCAP replay trước live; kiểm tra feature parity, mapping, target identity và dự đoán giữa offline/replay.
4. Capture bằng cơ chế không giữ toàn bộ packet vô hạn; cấu hình bộ lọc, queue capacity, flow-state TTL và giới hạn memory. Tham khảo [Scapy sniffing](https://scapy.readthedocs.io/en/latest/usage.html).
5. Tách capture/extraction/inference để theo dõi nghẽn; log dropped packets, queue lag, active flows và processing rate. Khi overload, chính sách drop/backpressure phải công bố và đưa vào đánh giá.
6. Phát mẫu đúng mode: flow đóng, timeout hoặc snapshot. Snapshot phải dùng model train trên feature cùng thời điểm; không gọi flow-completion model là early-detection model.
7. Với TCN, duy trì buffer riêng từng nhóm theo thứ tự khả dụng. Chưa đủ L thì trả trạng thái warm-up hoặc dùng mask đã train; không nối host để đủ L. Ghi coverage và thời gian chờ lịch sử.
8. Suy luận eval/inference mode; binary dùng threshold đã khóa, đa lớp argmax. Gộp cảnh báo theo host/type/time với cooldown cố định và lưu cả event gốc để kiểm toán.
9. Chạy foreground để debug rồi đóng gói chạy nền/service trên Linux, có restart/log rotation/health checks. Dừng có kiểm soát, flush state theo chính sách.

## 5. Schema cảnh báo

```text
alert_id, capture_id, event_time, observed_at, emitted_at,
source_ip, destination_ip, flow_or_window_id, predicted_label,
model_id, feature_mode, score_type, score, evidence,
processing_ms, warmup_state
```

IP là endpoint quan sát; DDoS spoofing/reflector có thể khiến IP nguồn không phải kẻ điều khiển thực. Ghi “nguồn quan sát/nghi vấn”, không khẳng định danh tính attacker. Softmax max và Gaussian score không tự là confidence đã calibration; ghi đúng score_type.

## 6. Thang đo và nghiệm thu

- Feature parity, số flow/window emitted và label/score consistency khi replay.
- Latency extraction/inference/queue và end-to-end p50/p95; CPU, RAM/VRAM, throughput, packet drop rate.
- Time-to-first-alert kể từ onset gồm thời gian chờ flow/window/lịch sử; không chỉ đo hàm predict.
- Detection rate, false alerts/giờ, coverage, unknown/warm-up/error counts và hỗ trợ từng lớp.

**Nghiệm thu:** replay tái lập, service chạy được trên Linux, cảnh báo đủ trường, tài nguyên không tăng vô hạn theo thời gian, logs về drops và kết quả lab theo tài liệu 11. Chỉ tuyên bố “thời gian thực” trong tải thử và độ trễ đã đo. Nếu chưa triển khai thì giữ trạng thái CHƯA TRIỂN KHAI.
