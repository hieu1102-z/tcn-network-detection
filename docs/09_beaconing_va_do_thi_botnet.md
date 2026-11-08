# Beaconing và phân tích đồ thị botnet

## 1. Phạm vi, input và output

Module R09 kế thừa dự kiến. Hai nhiệm vụ khác nhau: phát hiện kết nối định kỳ đáng ngờ và nhận diện cấu trúc giao tiếp centralized/P2P. Không xem tính định kỳ hoặc graph hình sao là bằng chứng đủ của botnet.

**Input:** flow/connection timestamps, host endpoints, capture/session ID, ground truth bot/normal và topology nếu có. Hai dataset chính chỉ dùng khi đủ metadata; nếu không, bổ sung dữ liệu riêng.

**Output:** `host_windows.parquet`, `graph_features.parquet`, `graphs/`, `botnet_predictions.parquet`, `topology_report.md`, metrics và hình minh họa có nhãn.

Nguồn bổ sung: [CTU-13 — Stratosphere Laboratory](https://www.stratosphereips.org/datasets-ctu13). Phân biệt botnet/normal/background; không mặc định background là benign. Phải kiểm tra từng scenario có ground truth topology phù hợp hay không, không suy ra nhãn P2P từ nhãn Bot.

## 2. Module beaconing

1. Định nghĩa connection event là bắt đầu kết nối/flow mới, không phải mọi packet; tránh đếm TCP retransmission thành lần kết nối mới.
2. Nhóm `(capture_id, source_host, destination_host, destination_port, protocol)`; sắp event-time trong cửa sổ quá khứ W, stride S.
3. Với n thời điểm kết nối, tính n−1 inter-connection intervals, mean, std, coefficient of variation `CV = std/mean` khi mean > 0; thêm packet/byte statistics nếu hợp lý.
4. Khởi đầu yêu cầu ít nhất 5 kết nối và W=60 giây, S=10 giây; đây là tham số thử nghiệm, tuning bằng train/validation. Thiếu kết nối trả “không đủ dữ liệu”, không tự trả benign.
5. Baseline rule: CV thấp và đủ sự kiện → cảnh báo nghi vấn. Chọn ngưỡng từ validation; thêm đối chứng jitter/mất packet để đo độ bền.
6. So RF, XGBoost và SVM trên cùng host/window features khi đủ nhãn. Không bắt buộc GNN; NetworkX + mô hình truyền thống là điểm khởi đầu.

Normal định kỳ như health check là negative control cần có. Beaconing mô phỏng chỉ chứng minh phát hiện kiểu kết nối đã thử, không chứng minh phát hiện mọi C2 thực tế.

## 3. Module đồ thị

Mỗi cửa sổ tạo directed weighted graph: node là host, edge là giao tiếp đã quan sát, weight là số kết nối/byte theo định nghĩa. Lưu mốc thời gian kết thúc graph; chỉ dùng dữ liệu quá khứ. Tham khảo [NetworkX centrality](https://networkx.org/documentation/stable/reference/algorithms/centrality.html).

| Feature | Đơn vị | Ý nghĩa cần kiểm chứng |
| --- | --- | --- |
| In/out-degree, weighted degree | Node/window | Mức kết nối/tập trung |
| Betweenness, clustering | Node hoặc graph, ghi rõ | Vai trò trung gian và liên kết cục bộ |
| Connected components, density, reciprocity | Graph/window | Mức phân tán/cấu trúc giao tiếp |
| Periodicity, shared destinations | Host/window | Tín hiệu bổ sung cho beaconing |

Với directed graph phải ghi có chuyển sang undirected khi tính chỉ số nào không. Định nghĩa weight phục vụ shortest-path khác với volume: nhiều byte không tự động là khoảng cách dài. Betweenness có thể đắt; dùng xấp xỉ với seed hoặc giới hạn kích thước và báo chi phí.

Đánh giá hai cấp riêng:

- **Host bot detection:** nhãn bot/normal tại host/window; RF/XGBoost/SVM dùng cùng graph features và split.
- **Topology classification:** graph/window nhãn centralized/P2P/normal; chỉ train classifier khi có đủ graph được gán nhãn độc lập. Nếu chỉ có vài kịch bản lab, trình bày kiểm chứng rule/khả năng tái hiện, không báo ML generalization như có nhiều scenario.

## 4. Ground truth và chia tập

Lưu scenario_id, bot hosts, controller/peer roles, event start/end và nguồn nhãn. Giữ toàn bộ scenario trong một split hoặc temporal split có purge đã công bố; không chia các graph chồng lấn của một sự kiện sang train/test.

Centralized lab: các client kết nối định kỳ tới một server lab. P2P lab: các peer trao đổi với nhiều peer theo lịch xác định. Thêm benign star (dịch vụ tập trung hợp lệ) và benign periodic traffic để tránh chỉ học topology hiển nhiên. Dữ liệu mô phỏng phải ghi rõ, không thay bằng chứng trên capture thực.

## 5. Thang đo và nghiệm thu

- Host/window: Precision/Recall/F1, Macro-F1, FPR, support; latency và coverage khi thiếu dữ liệu.
- Topology: confusion matrix, F1/support từng loại; báo số scenario độc lập, không chỉ số cửa sổ.
- Event: phát hiện được bao nhiêu episode, time-to-first-alert, false alerts/giờ benign.
- So rule beaconing, ML trên temporal features và ML trên graph features bằng cùng task/target IDs. Nếu khác đơn vị, tách bảng.

**Nghiệm thu:** có ground truth cho centralized/P2P, kiểm chứng cả hai cấu trúc và negative controls, bảng so thuật toán botnet, hình graph và logs. Nếu dữ liệu không có nhãn topology, ghi thiếu bằng chứng và bổ sung lab; không suy ra thành công chỉ từ hình graph đẹp.
