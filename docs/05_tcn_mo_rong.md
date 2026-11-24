# Giai đoạn 5 — TCN có mask và một mở rộng attention

Cập nhật 12/11/2026 theo [kế hoạch 200k và Linux](../private/plan/master-plan-200k-tcn-linux.md). Thay thiết kế L=32/bốn block/bỏ warm-up và ngân sách riêng trước đây bằng protocol chung trong [03](03_tien_xu_ly_va_chia_tap.md). Đây là kế hoạch, chưa xác nhận code/model đã hoàn thành.

## 1. Mục tiêu và quan hệ với baseline

Kiểm tra lịch sử flow và **masked attention pooling + last state** có cải thiện Macro-F1 đa lớp trên CICDDoS2019 và CICIDS2017 hay không. Mỗi dataset có model/transformer/mapping riêng; không trộn hai benchmark hoặc gộp probabilities khác K.

Thiết kế, forward/backward smoke và train TCN có thể thực hiện trong khi baseline đang chạy, sau khi data contract và benchmark hợp lệ đã khóa. Không phải chờ baseline hoàn thành mới viết TCN. Kết luận cải thiện cần đủ năm flow-only baseline, RF-history/XGBoost-history và paired test predictions theo [04](04_mo_hinh_baseline.md)/[06](06_danh_gia_va_bao_cao.md).

TCN là một giả thuyết thực nghiệm; không bảo đảm vượt RF/XGBoost. Phạm vi chính chỉ thêm attention, chưa thêm multi-scale, Transformer, focal loss hoặc sweep kiến trúc lớn.

## 2. Hợp đồng input chung

- Một benchmark khoảng 200.000 unique flow/dataset, train/validation/test mục tiêu 140.000/30.000/30.000; **mỗi flow là một target**, cùng IDs/y cho mọi model.
- X `[B,F,16]`, mask boolean `[B,16]`, y integer `[B]`, target IDs và mapping K lớp. Logits `[B,K]`, không softmax trước CrossEntropyLoss; đa lớp dự đoán argmax. Binary chỉ là kết quả phụ.
- History chỉ từ chính benchmark, cùng capture/host/block/segment/split, L=16, G=120 giây, H=600 giây khởi đầu; khóa trong config trước train. Target luôn ở cuối.
- Left-padding bằng zero sau scaling, mask tường minh; singleton hợp lệ, không bỏ flow đầu block để đủ 16 token. Không dùng nhãn lịch sử làm input hoặc nối block độc lập.
- Dựng window từ offsets/shards theo batch, không lưu full tensor `[200000,16,F]`. Flow-only lấy target, hai history models aggregate đúng token mask true.
- Protocol là **within-capture group split**, không temporal holdout. Timestamp/ước tính completion và tie-break có giới hạn precision; causal theo tensor không chứng nhận thứ tự event-time thật.

Metadata, parser thời gian, duration units và grouping phải được kiểm tra trên cả hai dataset. Code/pilot cũ chưa mặc nhiên đáp ứng padding/sampling/split mới; xem gate [03](03_tien_xu_ly_va_chia_tap.md).

## 3. Backbone TCN gốc

```text
X [B,F,16], mask [B,16]
  -> zero token padding
  -> projection 1x1: F -> C=32
  -> zero hidden padding
  -> 3 causal residual blocks, dilation 1/2/4
     mỗi block: 2 Conv1d kernel=3, ReLU, dropout=0,2
     zero hidden padding sau block
  -> H [B,32,16]
  -> last valid hidden [B,32]
  -> Linear(32,K) -> logits [B,K]
```

Causal padding bên trái giữ nguyên độ dài; residual projection nếu đổi channels. Không BatchNorm trong cấu hình đầu; không normalization gộp thông tin từ timestep tương lai. Đề xuất backbone dựa trên causal/dilated residual TCN, tham khảo [bài báo TCN](https://arxiv.org/abs/1803.01271) và [mã tác giả](https://github.com/locuslab/TCN); không coi tài liệu tham khảo là bằng chứng hiệu quả trên benchmark này.

Với hai convolution/block, kernel k=3, dilations 1/2/4, receptive field `R = 1 + 2*(k-1)*sum(d) = 29`, đủ phủ L=16. Không tăng L mà bỏ kiểm tra receptive field.

Padding input và hidden states cần xử lý đúng để bias tại token giả không tạo tín hiệu. Nếu block có cấu trúc khác mô tả trên, phải kiểm chứng lại mask propagation bằng tests, không chỉ mask ở attention cuối.

## 4. Mở rộng duy nhất: masked attention pooling + last state

```text
Cùng backbone -> H [B,32,16]
  -> masked attention pooling z [B,32]
  -> concat(z, h_last) [B,64]
  -> Linear(64,K) -> logits [B,K]
```

Tính `e_t = v^T tanh(W h_t + b)`. Gán logits padding = -inf trước `a=softmax(e)` theo thời gian; `z=sum(a_t*h_t)` chỉ trên token hợp lệ. Mỗi window có ít nhất target thật nên softmax không gặp toàn -inf.

Giả thuyết: pooling chọn thông tin hữu ích trong lịch sử; last state giữ thông tin target. Pooling chỉ nhìn cửa sổ kết thúc tại target, không future theo thứ tự tensor đã khóa. Nếu triển khai dự đoán ở mọi timestep thì cần pooling riêng từng tiền tố. Attention weights không phải giải thích nhân quả; báo parameter count/head tăng thêm.

## 5. Ba cấu hình ablation tối thiểu

| ID | Kiến trúc/readout | Loss | So sánh |
| --- | --- | --- | --- |
| A0 | TCN gốc, last state | CE | Mốc TCN |
| A1 | Cùng backbone/last state | Weighted CE | A1 − A0: tác dụng weighting |
| A2 | Cùng backbone + masked attention + last state | **Cùng weighted CE của A1** | A2 − A1: phần mở rộng attention/head |

Giữ cùng benchmark, masks, mapping, target IDs, preprocessing, seed set, backbone/training config và ngân sách search. Khác biệt A2−A1 bao gồm pooling cùng head concat, không tách thành bằng chứng attention độc lập khỏi head.

Weight khởi đầu từ train targets: `u_c=1/sqrt(n_c_train)`; `w_c=min(u_c/mean(u),10)`. Lưu counts và vector thực dùng; A1/A2 dùng đúng cùng weights. Không dùng validation/test để tính weight. Class train vắng phải xử lý gate dữ liệu, không chia cho 0 hoặc tự tạo lớp.

## 6. Ngân sách huấn luyện

| Thành phần | Cấu hình khởi đầu |
| --- | --- |
| Framework | PyTorch, kiểm tra và pin phiên bản thực tế |
| L / channels / blocks | 16 / 32 / 3 |
| Kernel / dilation / dropout | 3 / 1,2,4 / 0,2 |
| Optimizer | AdamW, lr=1e-3, weight_decay=1e-4 |
| Batch size | 256 nếu đủ RAM/VRAM; điều chỉnh chung và ghi config |
| Epoch / early stopping | Tối đa 20, patience=4 theo validation Macro-F1 |
| Gradient clip | norm=1 |
| Seed chính | 42 |
| Bổ sung nếu đủ thời gian | Hai seed cố định thêm, ví dụ 13/2026, khóa trước test |

Chỉ bổ sung lr=3e-4 nếu validation cho thấy chưa hội tụ; áp ngân sách nhất quán A0–A2. Không sweep L/architecture trong lượt chính đầu, không tăng ngân sách sau xem test. Một seed không chứng minh độ ổn định nhiều seed; báo đúng số seed từng model được lặp.

## 7. Quy trình và kiểm tra trước train chính

1. Kiểm tra hashes, target alignment, support lớp, train-only transforms và window contract; không flow/history ngoài benchmark hoặc xuyên split/block.
2. Smoke batch train: shapes/mapping, loss hữu hạn, forward/backward. Kiểm tra singleton/mask không NaN, attention padding weight=0.
3. Trong eval mode, thay future input không đổi hidden quá khứ; thay giá trị input bị mask không đổi prediction. Causal test không thay kiểm chứng timestamp raw.
4. Khóa Python/NumPy/PyTorch/DataLoader seeds và deterministic settings; shuffle targets train, giữ timestep. Không resample validation/test.
5. Lưu train/validation loss, Macro-F1, per-class recall và valid-length metrics mỗi epoch. Best checkpoint chọn bằng validation theo quy tắc hòa [04](04_mo_hinh_baseline.md).
6. Giữ train/validation riêng, không refit train+validation; khóa cả baseline và TCN trước test. A2 vẫn là mô hình mở rộng cần báo cáo dù A0/A1 tốt hơn; không đổi tên finalist thành bằng chứng mở rộng thắng.
7. Lưu checkpoints/state_dict, model/window config, weights, curves, parameter count, runtime, RAM/VRAM và predictions có target IDs/score columns/mapping hash.

## 8. Diễn giải kết quả và rủi ro

A2 so riêng với từng baseline, tham chiếu flow-only chọn bằng validation, tham chiếu gồm history chọn bằng validation và A0/A1. Nếu chỉ thắng flow-only nhưng thua history, ghi đúng lợi ích quan sát, chưa vượt đối chứng có lịch sử. Nếu A2 không hơn A1 thì chưa có bằng chứng phần mở rộng giúp cải thiện. Không làm yếu baseline hoặc đổi test để đạt mục tiêu.

Báo support lớp hiếm, valid length/span, sampling-induced block boundaries và phụ thuộc trong cùng capture. Nhiều flow/seed không tạo thêm sự kiện độc lập. RF/XGBoost mạnh, lịch sử ít tín hiệu hoặc gần trần là kết quả có thể xảy ra.

## 9. Nghiệm thu và chuyển sang Linux

Có hai benchmark hợp lệ, A0/A1/A2 cùng contract, checkpoints/logs/paired predictions, ablation, resource report và kết luận thật theo [06](06_danh_gia_va_bao_cao.md). Thiếu dataset/model hoặc chưa vượt baseline ghi rõ chưa hoàn thành/chưa đạt; tài liệu không phải bằng chứng nghiệm thu.

Bundle A2 gồm weights, model config, transformer/schema/mapping, G/H/L/mask/time/segmentation rules và extractor config; xem [10](10_trien_khai_realtime_linux.md). Benchmark full-flow chỉ hỗ trợ detector khi flow hoàn tất. Không gọi inference kernel nhanh là phát hiện sớm giữa flow; snapshot cần dữ liệu/model tương ứng riêng.
