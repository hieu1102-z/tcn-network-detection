# Triển khai TCN attention phát hiện trên Linux

Cập nhật 12/11/2026 theo [kế hoạch 200k](../private/plan/master-plan-200k-tcn-linux.md). Mục tiêu là detector **flow hoàn tất**, replay trước live, CLI/service và logs trước dashboard. Đây là thiết kế cần triển khai, chưa xác nhận service hoặc parity đã đạt.

## 1. Phạm vi và điều kiện đầu vào

Input: bundle TCN A2 đã đánh giá, extractor/config có feature contract tương thích CSV, PCAP hoặc interface lab. Output: detector, environment lock cho Linux, systemd config, hướng dẫn cài/chạy/dừng, raw detections, alerts/health JSONL và parity/lab reports.

Huấn luyện độc lập trên CICDDoS2019 và CICIDS2017. Deploy bằng **bundle được chỉ định**, không tự đoán dataset của packet hoặc gộp probabilities giữa các mapping 13/15 lớp. Ưu tiên một bundle đã qua parity để hoàn thành live detector đầu tiên; bundle còn lại kiểm tra replay riêng và ghi đúng phạm vi live đã đo.

Full-flow features chỉ có khi flow đóng/timeout. Không coi mô hình này là detector snapshot hoặc phát hiện sớm giữa flow; thay feature mode cần dữ liệu huấn luyện/đánh giá tương ứng.

## 2. Kiến trúc

```text
NIC hoặc PCAP replay
 -> capture + bounded queue
 -> extractor phát completed-flow events
 -> schema validation + preprocessing của bundle
 -> buffer theo capture/session/destination host, G/H/L và mask
 -> TCN attention eval/inference
 -> argmax K lớp + raw detections
 -> alert aggregation + alerts.jsonl + health.jsonl
```

Gaussian có thể log score song song; beaconing/graph dùng stream riêng nếu thuộc phạm vi. Không đặt Gaussian gate trước classifier khi chưa đo recall end-to-end; xem [06](06_danh_gia_va_bao_cao.md), [08](08_gaussian_anomaly_detection.md), [09](09_beaconing_va_do_thi_botnet.md). Không thêm host/graph features vào input TCN đã train trên schema flow khác.

## 3. Chốt extractor trước train chính

1. Ưu tiên một phiên bản **CICFlowMeter đã kiểm chứng**, pin code/config; không tự viết lại toàn bộ TCP statistics nếu công cụ phù hợp.
2. Prototype PCAP nhỏ ở bước feature contract [03](03_tien_xu_ly_va_chia_tap.md). Khóa bidirectional 5-tuple, hướng gói đầu, byte/duration/IAT semantics, units, ddof, FIN/RST, active/idle timeout, UDP/ICMP và missing policy.
3. Chỉ giữ feature extractor tái lập được trước freeze benchmark. Tên cột giống nhau không chứng minh cùng định nghĩa; không điền 0 cho cột hoàn toàn không tính được để model chạy tiếp.
4. CLI chỉ xuất khi kết thúc PCAP đủ cho replay, **chưa đủ live**. Nếu cần, bổ sung adapter/worker xuất closed-flow events theo cùng semantics rồi kiểm tra lại parity; không chia ngẫu nhiên packet thành micro-PCAP khiến đổi flow statistics.
5. Timeout khác nguồn có thể đổi segmentation và phân bố. Nếu không đạt compatibility, sửa contract/extractor; nếu buộc trích lại train từ PCAP thì đó là thay đổi phạm vi/kế hoạch, không âm thầm tạo benchmark thứ ba.

[07](07_pcap_va_trich_xuat_dac_trung.md) quy định PCAP audit và feature definitions. Không cần trích lại toàn bộ CSV benchmark từ PCAP trên đường triển khai nhanh này.

## 4. Ba mức parity riêng trước live

| Mức | Đối chiếu | Điều kiện/bằng chứng |
| --- | --- | --- |
| Windows → Linux inference | Cùng frozen features/windows/masks, cùng bundle | IDs/order/mapping khớp, logits/predictions trong tolerance đã khóa |
| Offline extractor → replay/live extractor | Cùng PCAP và config | Flow identities/counts/timeout boundaries, categorical/count exact, float theo tolerance per-feature |
| CSV benchmark → extractor dùng deploy | Tuple/time join có provenance khi khả thi, units và feature definitions | Sai lệch/khả năng ghép flow được báo; chỉ feature đã xác minh compatibility được giữ |

Khóa tolerance theo feature và numerical precision trước kiểm tra, không nới sau để che mismatch. Ghi unmatched flows, missing/inf, parse/drop counts và coverage. Hai mode của extractor mới giống nhau chưa chứng minh giống CSV tác giả. CSV replay chỉ là smoke inference, không thay bằng chứng packet-level detection. Chưa có CSV compatibility thì chưa tuyên bố model sẵn sàng live.

## 5. Bundle tái lập

```text
deployment/bundles/<dataset>/<model_id>/
  model_state.pt
  model_config.json
  preprocessor.pkl
  feature_schema.json
  label_mapping.json
  window_config.json
  extractor_config.json
  decision_config.json
  provenance.json
  requirements.lock.txt
```

Model config chứa backbone/attention/K; window config chứa L=16, G/H, destination-host grouping, session/segment/block/reset rules, sort/tie/late-event policy và padding/mask. Provenance chứa dataset/benchmark/split/schema/mapping/config hashes và phiên bản thư viện. Decision config khóa argmax, binary threshold nếu có, aggregation/cooldown.

Không refit imputer/encoder/scaler trên live. Chỉ load artifact do dự án kiểm soát; không nạp pickle không rõ nguồn. Cài môi trường Linux riêng và khóa sau smoke, không chép nguyên environment lock Windows rồi giả định chạy được. Model yêu cầu cột không có phải fail/log rõ; missing numeric hợp lệ chỉ impute theo schema đã train.

## 6. Buffer, lịch sử và domain shift

- Duy trì buffer riêng từng capture/session/host đích, tối đa L flow; không nối host hoặc dùng nhãn dự đoán để reset/history.
- Sắp flow events theo availability policy cố định; event-time và thời điểm extractor phát phải được ghi riêng. Late event có giới hạn reorder/drop/reset rõ và counter, không lặng lẽ chèn lại để đổi prediction đã phát.
- Áp G/H, mask/left-padding sau scaling như offline. Target đầu vẫn có prediction; không chờ đủ 16 flow. Mask false token/hidden padding, log valid_length/span và lý do reset.
- Offline dùng block tối đa 64 flow, nên bundle phải mang boundary/reset rule. Nếu live duy trì liên tục thay vì reset theo block tương đương thì ghi đó là policy khác, replay đo ảnh hưởng và nêu domain shift; không gọi là window parity tuyệt đối.
- Live có mật độ traffic và phân bố nhãn khác benchmark phân tầng; không mặc định metrics offline chuyển nguyên sang vận hành. Nếu parity kiểm tra trên frozen offline windows thì giữ đúng block/mask của manifest.

## 7. Triển khai detector và service

1. Chuẩn bị Ubuntu/Kali/Linux phù hợp lab, dependency/CPU/RAM/GPU config, interface thực sự nhìn thấy traffic, quyền capture cần thiết và đồng hồ host.
2. Tách capture/extraction/inference bằng bounded queues. Cấu hình queue capacity, overload drop/backpressure, max active flows/hosts, state TTL và giới hạn buffer; log mọi eviction/drop.
3. PCAP/log rotation tránh giữ dữ liệu vô hạn. Theo dõi queue lag, packet drops, active flows, completion lag, inference rate, CPU/RAM/VRAM và heartbeat.
4. Chạy eval/inference mode, argmax theo mapping cố định; log raw detections rồi gộp theo destination host + type + cooldown, khởi đầu 10 giây khóa trước lab. Không bỏ detections gốc để chỉ giữ cảnh báo đẹp.
5. Debug foreground, kiểm tra replay và tài nguyên, rồi đóng gói systemd với config file, restart policy, log rotation, stop/flush behavior và hướng dẫn vận hành.
6. Chạy 2–3 kịch bản có ground truth độc lập theo [11](11_kiem_thu_lab_va_nghiem_thu.md); giữ model/threshold cố định. Chưa tự động chặn firewall, dashboard làm sau detector.

## 8. Schema logs

Raw detections/alerts liên kết bằng flow/event/run ID; tối thiểu có:

```text
alert_id, run_id, capture_id, flow_id,
event_time, observed_at, emitted_at,
source_ip, destination_ip, protocol, predicted_label,
score_type, score, model_id, schema_hash, feature_mode,
valid_length, span_seconds, processing_ms, reset_reason
```

Health có packet/flow counts, parse/schema errors, queue sizes/lag, drops/evictions, active state, CPU/RAM và throughput. Softmax score không phải xác suất đã calibration. IP nguồn là endpoint quan sát; spoofing/reflector không cho phép suy ra danh tính người điều khiển.

## 9. Đánh giá và nghiệm thu

Báo parity/coverage, throughput, memory stability, extraction/queue/inference latency p50/p95 và **end-to-end latency gồm chờ flow hoàn tất**. Time-to-first-alert tính từ onset có ground truth; ghi misses, không chỉ đo predict milliseconds. Báo event detection/correct-class rate, false alerts/giờ benign, packet drops và schema/late-event errors.

Nghiệm thu: parity có bằng chứng, bundle rõ dataset, replay tái lập, service Linux chạy/dừng được, tài nguyên có giới hạn, alerts/health đủ trường và lab report có negative controls. Chỉ gọi realtime trong tải/độ trễ đã đo; replay nhanh hơn thời gian thực không thay live benchmark. Chưa triển khai/chưa đạt ghi đúng trạng thái, không tích nghiệm thu từ việc viết tài liệu.
