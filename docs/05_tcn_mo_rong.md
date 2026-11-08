# Giai đoạn 5 — Phân tích lựa chọn và huấn luyện TCN mở rộng

## 1. Mục tiêu, input và output

**Mục tiêu:** kiểm tra liệu mô hình hóa lịch sử flow bằng TCN và phần mở rộng có cải thiện Macro-F1 so với baseline mạnh nhất hay không.

**Input:** chuỗi `[N, F, L]`, nhãn flow cuối, target IDs, split và preprocessing đã khóa; kết quả validation baseline.

**Output:** phân tích lựa chọn kiến trúc, cấu hình, TCN gốc, TCN mở rộng, ablation, checkpoints, training logs và predictions. Kiến trúc dưới đây là đề xuất cần kiểm chứng, chưa phải đóng góp mới đã được xác nhận.

**Hai cấu hình nhiệm vụ:** các sơ đồ 1-logit/BCE bên dưới mô tả bản nhị phân khởi đầu. Với bài toán chính đa lớp, thay head bằng `Linear(..., K)` cho logits `[B,K]`, dùng cross-entropy/weighted cross-entropy, y integer `[B]`, và argmax để dự đoán. Softmax chỉ dùng khi cần xuất xác suất, không áp trước CrossEntropyLoss. Weighted loss lấy trọng số từng lớp từ cửa sổ train. Phải huấn luyện và báo cáo bản đa lớp, không chỉ đổi tên kết quả binary.

## 2. Vì sao thử TCN?

Giả thuyết của đề tài: lịch sử lưu lượng quanh một đích có thể chứa thông tin hữu ích ngoài thống kê của một flow. TCN cho phép học phụ thuộc trên trục thời gian qua convolution causal và dilation; residual giúp tối ưu mạng sâu hơn. Tham khảo [Bai, Kolter, Koltun — TCN](https://arxiv.org/abs/1803.01271) và [mã nguồn tác giả](https://github.com/locuslab/TCN).

Đây không phải bằng chứng TCN sẽ thắng trên hai dataset. Nếu các thống kê flow đã phân biệt lớp gần hoàn hảo, cây/boosting có thể đạt điểm rất cao; lịch sử hoặc attention có thể không cải thiện, thậm chí overfit.

Không đổi tensor `[N, F]` thành `[N, 1, F]` rồi gọi F là thời gian. Trục L phải là các flow có thứ tự và cùng nhóm theo tài liệu 03.

## 3. TCN gốc — đối chứng bắt buộc

Kiến trúc khởi đầu:

```text
Input [B,F,L]
  -> projection 1x1: F -> C
  -> residual block d=1
  -> residual block d=2
  -> residual block d=4
  -> residual block d=8
  -> hidden state ở flow cuối [B,C]
  -> Linear(C,1) -> logit ATTACK
```

Mỗi block có hai Conv1d causal kernel k, dilation d, activation ReLU và dropout. Residual dùng projection 1×1 nếu số channel thay đổi. Có thể dùng weight normalization như cấu hình tham chiếu; phải ghi chính xác lựa chọn, không gọi LayerNorm/BatchNorm/WeightNorm là tương đương.

Với hai convolution/block, stride 1, cùng kernel k và các dilation d_i:

`R = 1 + 2 * (k - 1) * sum(d_i)`.

Ví dụ k = 3, d = {1,2,4,8} cho receptive field R = 61 flow; phù hợp L = 32, nhưng nếu L = 64 muốn phủ toàn cửa sổ thì cần thêm block hoặc điều chỉnh kernel. Padding chỉ bên trái hoặc dùng crop đúng để không trộn tương lai; giữ nguyên độ dài L.

## 4. Mở rộng đề xuất: Multi-scale Causal TCN + Attention

### 4.1. Thành phần và giả thuyết

| Thành phần | Cách thiết kế | Giả thuyết cần kiểm tra |
| --- | --- | --- |
| Multi-scale causal block | Hai nhánh kernel 3 và 5, cùng dilation, cùng đầu vào | Học tín hiệu trên các độ rộng lịch sử khác nhau |
| Fusion + residual | Concat hai nhánh, Conv1d 1×1 đưa về C, cộng residual | Kết hợp tín hiệu và ổn định tối ưu |
| Attention pooling | Trọng số trên các hidden states trong cửa sổ | Tập trung vào flow lịch sử hữu ích cho nhãn cuối |
| Last-state connection | Concat pooling với h_L | Giữ thông tin flow đích khi gộp lịch sử |
| Weighted loss | BCEWithLogitsLoss có class weight hoặc focal loss trong ablation | Giảm bỏ sót lớp hiếm |

### 4.2. Sơ đồ tính toán

```text
X [B,F,L] -> 1x1 projection -> H [B,C,L]
  -> 4 multi-scale residual blocks (d=1,2,4,8):
       nhánh A: causal conv k=3 -> ReLU -> dropout -> causal conv k=3
       nhánh B: causal conv k=5 -> ReLU -> dropout -> causal conv k=5
       concat -> 1x1 fusion -> dropout -> residual + ReLU
  -> attention pooling [B,C] + last hidden state [B,C]
  -> concat [B,2C] -> MLP -> 1 logit
```

Attention dùng `e_t = v^T tanh(W h_t + b)`, `a_t = softmax(e_t)`, `z = sum(a_t h_t)`. Nếu padding cần mask trước softmax. Cả cửa sổ đều có sẵn tại thời điểm dự đoán flow cuối, nên pooling trên cửa sổ không dùng tương lai của flow đích. Nếu sau này dự đoán tại **mọi bước**, phải thiết kế mask/pooling riêng theo từng tiền tố.

Tránh BatchNorm gộp chiều thời gian nếu muốn bảo đảm tính causal cho mọi bước; ưu tiên weight normalization hoặc LayerNorm theo channel ở từng timestep. Attention weight chỉ là tín hiệu phân tích, không mặc nhiên là giải thích quan hệ nhân quả.

## 5. Cấu hình khởi đầu và tuning

| Thành phần | Khởi đầu | Miền khảo sát |
| --- | --- | --- |
| Window L | 32 | 16, 32, 64; cùng target IDs theo L_max |
| Channels C | 64 | 32, 64, 128 |
| Blocks | 4 | 3–5; kiểm tra receptive field |
| Dropout | 0,2 | 0,1; 0,2; 0,3; 0,5 |
| Optimizer | AdamW | lr = 1e-4, 3e-4, 1e-3 |
| Weight decay | 1e-4 | 0, 1e-5, 1e-4, 1e-3 |
| Batch size | 256 | 64, 128, 256 theo VRAM |
| Epoch tối đa | 100 | Khóa trước thực nghiệm chính |
| Early stopping | patience 10 | Theo validation Macro-F1 |
| Gradient clipping | norm 1,0 | Ghi lại khi thay đổi |

Khuyến nghị ngân sách khởi đầu 30 trial/kiến trúc/dataset và 4 giờ; đây không phải yêu cầu thầy. Khóa ngân sách phù hợp sau smoke run như baseline. Ghi trials, phần cứng, tổng ngân sách qua các ablation; cùng số trial không có nghĩa bằng compute. Không tăng ngân sách sau khi nhìn test.

Với BCE, nếu dùng `pos_weight`, tính `n_BENIGN/n_ATTACK` từ **cửa sổ train**; không mặc định lớn hơn 1. Phân biệt `pos_weight` với trọng số loss theo từng mẫu. Focal loss là ablation có kiểm soát, không mặc nhiên tốt hơn weighted BCE.

## 6. Quy trình huấn luyện

1. Smoke run trên các segment train nhỏ: kiểm tra shape, forward/backward, loss hữu hạn và mapping labels. Kiểm tra causal convolution bằng thay đổi input tương lai và xác nhận hidden state quá khứ không đổi ở eval mode.
2. Cố định seeds Python/NumPy/framework, DataLoader, threads và deterministic settings nếu có. Ghi giới hạn không xác định của GPU.
3. Train theo batch; chỉ shuffle thứ tự **cửa sổ train**, không shuffle các timestep trong cửa sổ. Validation/test không weighted-sample.
4. Mỗi epoch lưu train/validation loss, Macro-F1 và recall từng lớp. Đa lớp dùng argmax nhất quán; binary dùng threshold cố định, ví dụ sigmoid >= 0,5, trong early stopping. FPR vận hành tính bằng BENIGN so với mọi attack.
5. Lưu checkpoint có validation Macro-F1 tốt nhất. Chỉ bản binary chọn threshold sau đó trên validation; bản đa lớp dùng argmax, mọi calibration/reject rule nếu có phải chọn trước test và báo riêng.
6. Tuning chỉ train/validation; lựa chọn kiến trúc/siêu tham số theo validation. Chạy 5 seed như baseline trên cấu hình đã khóa.
7. Đánh giá test đúng một giai đoạn cuối; lưu logits/scores và target IDs, không chỉ nhãn dự đoán.
8. Không refit train+validation nếu còn dùng validation đó để chọn threshold/early stopping. Nếu muốn refit, phải có giao thức calibration/epoch count độc lập được khóa trước; mặc định đề tài giữ nguyên train/validation.

## 7. Ablation tối thiểu

Bảng dưới là tên loss cho bản binary. Với bản đa lớp, A0 dùng cross-entropy thường; A1–A4 dùng weighted cross-entropy. A5 chỉ làm khi có định nghĩa focal loss đa lớp rõ ràng. Giữ cùng task, K, mapping và target IDs khi so sánh ablation.

| ID | Kiến trúc | Loss | Câu hỏi |
| --- | --- | --- | --- |
| A0 | TCN gốc | BCE thường | Mốc kiến trúc |
| A1 | TCN gốc | Weighted BCE | Đóng góp xử lý mất cân bằng |
| A2 | Multi-scale TCN, lấy last state | Weighted BCE | Đóng góp multi-scale so với A1 |
| A3 | TCN một scale + attention và last state | Weighted BCE | Đóng góp attention so với A1 |
| A4 | Multi-scale TCN + attention và last state | Weighted BCE | Mô hình mở rộng đầy đủ |
| A5 tùy chọn | A4 | Focal loss | Focal có thực sự cải thiện? |

Cùng split, target IDs, seed set và cơ chế tuning. Báo số tham số/FLOPs nếu tính được vì cải thiện có thể do mô hình lớn hơn. Đối chứng số tham số gần bằng nhau là phép thử phụ hữu ích. Không chọn A4 làm kết quả chính nếu validation cho thấy một biến thể đơn giản hơn tốt hơn; báo cấu hình thắng thực tế.

## 8. Các rủi ro và hướng xử lý

- Chuỗi ngắn/nhóm ít flow: đo coverage trước, không nối các host hoặc file không liên quan.
- Lớp hiếm quá ít: nhiều seed không tạo thêm mẫu độc lập; cần CI theo block và giới hạn kết luận.
- Cửa sổ chồng lấn gây kết quả quá lạc quan: chia trước windowing và bootstrap theo nhóm/block.
- Overfit lịch tấn công hoặc port: ablation bỏ feature nhạy và temporal holdout; không đưa timestamp/IP trực tiếp vào X.
- RF/XGBoost gần trần: cải thiện có thể rất nhỏ; phân tích lỗi validation, thử lịch sử và regularization theo kế hoạch, không sửa test để tạo ưu thế.

## 9. Nghiệm thu

Có TCN gốc và tối thiểu A1–A4, cấu hình đầy đủ, learning curves, checkpoint, parameter count và paired predictions. Chỉ gọi mở rộng có ích khi so sánh ablation hỗ trợ nhận định. PyTorch/XGBoost và script huấn luyện chưa có trong repository; bước triển khai sau phải bổ sung và khóa môi trường.

Để triển khai realtime, đóng gói weights/state_dict, kiến trúc, label mapping, feature schema, transformers và window config; không chỉ lưu checkpoint rời. Benchmark flow hoàn tất không chứng minh khả năng phát hiện giữa flow. Snapshot model phải được train/evaluate trên snapshot theo tài liệu 07 và 10.
