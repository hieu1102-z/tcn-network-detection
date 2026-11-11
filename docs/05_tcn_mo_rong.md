# Giai đoạn 5 — Phân tích lựa chọn và huấn luyện TCN mở rộng

Cập nhật ngày 11/11/2026 theo [kế hoạch TCN thu gọn](../private/plan/tcn.md). Phạm vi hiện tại gồm TCN gốc và một mở rộng attention pooling + last state; thay thế phương án multi-scale + attention và ngân sách khảo sát lớn trong bản trước. Đây là kế hoạch thực nghiệm, chưa xác nhận mô hình đã được huấn luyện hoặc mở rộng có hiệu quả.

## 1. Mục tiêu, input và output

**Mục tiêu:** kiểm tra liệu lịch sử flow và attention có cải thiện Macro-F1 đa lớp so với baseline mạnh nhất trên cùng dữ liệu hay không.

**Input để train:** chuỗi `[N,F,L]`, nhãn flow cuối, target IDs, split, feature schema và preprocessing đã khóa. Kết quả validation baseline phục vụ phân tích và so sánh, không phải điều kiện để bắt đầu thiết kế hay train thử TCN.

**Output:** cấu hình, TCN gốc, TCN mở rộng, ablation, checkpoints, learning curves, predictions và log tài nguyên. Thực nghiệm độc lập trên CICDDoS2019 và CICIDS2017.

Bài toán chính là đa lớp: head trả logits `[B,K]`, y integer `[B]`, dùng CrossEntropyLoss hoặc weighted CrossEntropyLoss và argmax để dự đoán. Không softmax trước loss. Binary chỉ dùng smoke test hoặc kết quả phụ, không thay đánh giá đa lớp.

## 2. Điều kiện dữ liệu và quan hệ với baseline

Có thể thiết kế model, kiểm tra forward/backward và tính causal trong lúc baseline đang chạy. Train trên dữ liệu thật chỉ bắt đầu khi metadata, split và cửa sổ hợp lệ; kết luận cải thiện cần baseline đã hoàn thành trên cùng protocol và target IDs.

Theo [kế hoạch chuỗi](../private/plan/tcn.md), cần xác minh timestamp, đơn vị duration, capture và host đích của CICDDoS2019; với CICIDS2017 cần tìm nguồn IP/time hoặc PCAP có thể đối chiếu xác định. Đây là các điều kiện cần kiểm tra, không phải xác nhận metadata hiện tại đã đủ. Thiếu metadata ở bộ thứ hai phải ghi blocker; TCN chỉ trên một bộ chưa đáp ứng mục tiêu hai bộ.

Hợp đồng cửa sổ theo [tài liệu 03](03_tien_xu_ly_va_chia_tap.md):

- Nhóm theo `(capture_id, destination_host)`, tách segment khi gap vượt G chọn từ train; sắp theo `availability_time` đã xác minh, tie-break bằng row_id.
- Chia split trước, fit preprocessing trên train, rồi tạo cửa sổ trong từng segment/split. Khóa horizon H, xử lý flow cắt biên và embargo theo protocol.
- Khởi đầu L=32, stride=1, nhãn là flow cuối. Bỏ target chưa đủ history, lưu coverage/support từng lớp và lý do; chưa dùng padding/mask hoặc sweep độ dài.
- Chọn đoạn liên tục cho train; ngân sách khởi đầu khoảng 50.000 cửa sổ, điều chỉnh theo segment/support thực tế và khóa trước thực nghiệm chính.
- Lưu IDs/offset tới feature shards, tạo tensor theo batch, không materialize toàn bộ cửa sổ chồng lấn.
- Baseline flow-only, history baseline và TCN phải cùng target IDs trong bảng temporal. Nếu đổi L, tạo common target set trước so sánh.

Benchmark bảng lấy mẫu theo lớp và group split hiện tại là track riêng; không ghép các dòng đã lấy mẫu ngẫu nhiên thành chuỗi. Không biến chiều feature thành thời gian hoặc dùng thứ tự file thay timestamp. Baseline bảng vẫn tiếp tục khi xử lý điều kiện dữ liệu TCN.

## 3. TCN gốc — đối chứng bắt buộc

Giả thuyết: lịch sử quanh một đích có thể chứa tín hiệu ngoài thống kê flow đơn lẻ. TCN dùng causal convolution, dilation và residual để mô hình hóa lịch sử; tham khảo [Bai, Kolter, Koltun](https://arxiv.org/abs/1803.01271) và [mã nguồn tác giả](https://github.com/locuslab/TCN). Đây không phải bằng chứng TCN sẽ thắng RF/XGBoost trên hai dataset.

```text
Input [B,F,32]
  -> projection 1x1: F -> C=32
  -> 4 causal residual blocks, dilation=1,2,4,8
  -> last hidden state [B,C]
  -> Linear(C,K) -> logits [B,K]
```

Mỗi block có hai Conv1d kernel 3, ReLU và dropout 0,2; residual dùng projection 1×1 nếu số channel thay đổi. Padding chỉ bên trái hoặc crop đúng để giữ nguyên độ dài và không dùng tương lai. Ghi chính xác lựa chọn normalization trong config; chưa khảo sát nhiều loại normalization. Tránh BatchNorm gộp chiều thời gian nếu cần bảo đảm causal tại mọi bước.

Với hai convolution/block, stride 1 và dilation d_i:

`R = 1 + 2 * (k - 1) * sum(d_i)`.

Kernel 3 và dilation 1/2/4/8 cho receptive field 61 flow, đủ phủ L=32. Nếu sau này đổi L phải kiểm tra lại receptive field.

## 4. Một mở rộng: attention pooling + last state

Giữ nguyên backbone TCN gốc, thêm pooling có trọng số trên hidden states:

```text
X [B,F,L] -> cùng backbone TCN -> H [B,C,L]
  -> attention pooling z [B,C]
  -> concat(z, h_last) [B,2C]
  -> head phân loại -> K logits
```

Attention dùng `e_t = v^T tanh(W h_t + b)`, `a_t = softmax(e_t)` theo trục thời gian, `z = sum(a_t h_t)`. Softmax này tạo trọng số pooling, khác với softmax trên logits phân loại trước loss.

Giả thuyết: pooling chọn thông tin lịch sử hữu ích, còn last state giữ thông tin của flow đích. Cả cửa sổ có sẵn tại thời điểm dự đoán flow cuối, nên pooling không dùng tương lai của flow đích. Dự đoán tại mọi timestep sẽ cần pooling theo từng tiền tố. Attention weight không mặc nhiên là giải thích quan hệ nhân quả.

Phạm vi hiện tại chưa thêm multi-scale hoặc focal loss. Phải ghi parameter count vì attention và head làm tăng kích thước mô hình; ablation đo tác dụng của toàn bộ phần mở rộng pooling + last-state head.

## 5. Cấu hình và ngân sách khởi đầu

| Thành phần | Cấu hình |
| --- | --- |
| Framework | PyTorch; khóa dependency sau smoke run |
| Window / stride | 32 / 1 |
| Channels / blocks | 32 / 4 |
| Kernel / dilation | 3 / 1,2,4,8; hai convolution mỗi block |
| Dropout | 0,2 |
| Optimizer / learning rate | AdamW / 1e-3 |
| Weight decay | Ghi rõ giá trị trong config trước train |
| Batch size | 128; giảm nếu thiếu RAM/VRAM |
| Epoch tối đa | 30 |
| Early stopping | patience=5 theo validation Macro-F1 |
| Gradient clipping | norm=1 |
| Seed chọn cấu hình | 42 |
| Seed cấu hình cuối | Ưu tiên 13/42/2026; hoặc một seed với giới hạn công bố trước test |

Chỉ thử thêm lr=3e-4 khi validation cho thấy không hội tụ; áp cùng ngân sách tìm kiếm cho A0/A1/A2. Ghi trials, phần cứng, thời gian và RAM/VRAM; không mặc định 30 trial, 100 epoch hoặc 5 seed, không tăng ngân sách sau khi nhìn test.

Trọng số lớp tính từ target labels của train windows thực dùng, lưu công thức và counts. Không dùng validation/test để tính weight. Không mặc định weighting luôn tốt hơn loss thường.

## 6. Quy trình huấn luyện

1. Xác minh window manifest: cùng segment/split, đúng thứ tự, không raw row giao cắt split, không label/ID trong X; kiểm tra coverage/support và preprocessing train-only.
2. Smoke vài batch train: shape, mapping, forward/backward, loss hữu hạn. Kiểm tra causal bằng thay đổi input tương lai và xác nhận hidden state quá khứ không đổi ở eval mode.
3. Cố định seed Python/NumPy/PyTorch, DataLoader và ghi deterministic settings cùng giới hạn GPU. Chỉ shuffle thứ tự cửa sổ train, không shuffle timestep; không weighted-sample validation/test.
4. Lưu train/validation loss, Macro-F1 và recall từng lớp mỗi epoch. Đa lớp dùng argmax nhất quán; FPR vận hành tính BENIGN so với mọi attack.
5. Lưu checkpoint có validation Macro-F1 tốt nhất. Chọn cấu hình trên train/validation rồi chạy seed cuối theo ngân sách đã khóa. Nếu có bản binary, chọn threshold chỉ trên validation.
6. Giữ nguyên train/validation, không refit train+validation trong phạm vi hiện tại. Chỉ mở test ở giai đoạn đánh giá cuối sau khi khóa toàn bộ lựa chọn cùng baseline.
7. Lưu logits/scores, thứ tự lớp, target IDs, seed, config và checkpoint tương ứng; không chỉ lưu nhãn dự đoán hoặc ảnh confusion matrix.

## 7. Ablation tối thiểu

| ID | Kiến trúc | Loss | Câu hỏi |
| --- | --- | --- | --- |
| A0 | TCN gốc, last state | Cross-entropy | Mốc kiến trúc |
| A1 | TCN gốc, last state | Weighted cross-entropy | Tác dụng weighting so với A0 |
| A2 | TCN + attention pooling + last state | Weighted cross-entropy | Tác dụng phần mở rộng so với A1 |

Giữ cùng task, K, mapping, split, target IDs, seed set và ngân sách tìm kiếm. So sánh A2 với A0/A1 và baseline flow-only/history trên cùng track temporal; không xếp hạng chung với baseline bảng ở protocol khác. Nếu chỉ thắng flow-only nhưng thua history baseline, chưa chứng minh ưu thế kiến trúc TCN.

Báo parameter count và tài nguyên cho từng cấu hình. Chọn mô hình bằng validation; không mặc định A2 là kết quả chính nếu biến thể đơn giản hơn tốt hơn. Chưa coi attention là đóng góp mới hoặc có ích khi chưa có bằng chứng.

## 8. Rủi ro và giới hạn

- Chuỗi ngắn hoặc lớp mất sau windowing: báo coverage trước train, không nối host/segment không liên quan hoặc âm thầm bỏ lớp.
- Lớp hiếm có ít sự kiện độc lập: báo support và giới hạn kết luận; nhiều seed không tạo thêm dữ liệu độc lập. CI theo block là bổ sung nếu đủ nguồn lực.
- Cửa sổ chồng lấn: chia trước windowing; nếu bootstrap thì lấy theo nhóm/block thay vì từng cửa sổ độc lập.
- Học dấu vết port/lịch tấn công: giữ IP/time ngoài X, công bố giới hạn protocol; ablation feature nhạy là hướng bổ sung khi có bằng chứng validation, chưa phải việc bắt buộc hiện tại.
- RF/XGBoost mạnh hoặc history không thêm tín hiệu: phân tích lỗi validation và báo đúng kết quả, không làm yếu baseline hoặc thay test để tạo lợi thế.

## 9. Nghiệm thu

Có metadata temporal đã xác minh, manifest/split, coverage từng lớp, target alignment, ba cấu hình A0–A2, cấu hình đầy đủ, learning curves, checkpoints, parameter counts, tài nguyên và paired predictions. Tình trạng triển khai framework, window loader và CLI train phải được kiểm tra trong repository trước khi đưa lệnh chạy; tên script dự kiến không phải bằng chứng đã có công cụ.

Chỉ kết luận mở rộng có ích khi ablation và so sánh công bằng hỗ trợ nhận định. Thiếu dữ liệu chuỗi ở một dataset hoặc chưa vượt baseline phải ghi rõ phần chưa hoàn thành/chưa đạt.

Để triển khai realtime, đóng gói weights/state_dict, kiến trúc, label mapping, feature schema, transformers và window config. Benchmark flow hoàn tất không chứng minh phát hiện giữa flow; track snapshot cần train/evaluate trên snapshot theo tài liệu 07 và 10.
