# Giai đoạn 3 — Hai benchmark 200.000 flow, chia nhóm và tạo chuỗi

Cập nhật 12/11/2026 theo [kế hoạch triển khai](../private/plan/master-plan-200k-tcn-linux.md). Đây là hợp đồng thiết kế mới, chưa xác nhận CLI hiện tại đã triển khai đủ. Các cap theo lớp của benchmark bảng cũ và temporal pilot không còn là protocol chính.

## 1. Mục tiêu và hợp đồng dữ liệu

Tạo hai benchmark độc lập: `cicddos2019` và `cicids2017`. Mỗi benchmark gồm **khoảng 200.000 flow nguồn duy nhất**, tổng train + validation + test, mục tiêu 140.000/30.000/30.000. Cho phép lệch khoảng 2% nếu khả thi để giữ nguyên nhóm; báo counts thực, không bỏ riêng lớp hiếm để ép số.

Mỗi flow vừa được lưu một lần vừa là một target dự đoán. Baseline flow-only, RF/XGBoost-history và TCN có **cùng train/validation/test IDs và nhãn**. Lịch sử TCN chỉ lấy trong benchmark này, không thêm flow raw ngoài 200.000 dòng. Một benchmark có nhiều loader, không tạo bộ dữ liệu riêng cho từng model.

Đa lớp là bài toán chính: BENIGN và các nhãn thực có trong phạm vi nguồn, dự kiến K=13 với CICDDoS2019, K=15 với CICIDS2017; phải kiểm chứng và khóa mapping thực tế. Binary là kết quả phụ. Không gộp/bỏ lớp hoặc chuyển binary âm thầm khi thiếu support.

**Luồng thực hiện:** khóa nguồn và feature contract → cleaning cố định → index metadata → chọn nguyên block → chia nguyên component → fit transformer train-only → xuất .npy → dựng window theo batch.

## 2. Metadata, thời gian và feature contract

| Phần | Nội dung | Vai trò |
| --- | --- | --- |
| Metadata nguồn | row_id, source hash, raw record index, capture_id | Truy vết; không vào X |
| Metadata mạng/thời gian | src/dst IP, Flow ID nếu có, timestamp gốc/chuẩn hóa, precision, end estimate | Nhóm và sắp thứ tự; không vào X |
| Metadata benchmark | block/component/segment/split, shard/local offset | Sampling, isolation và loader |
| Predictors | Duration, packet/byte statistics, IAT, flags, Protocol, port theo allowlist | X sau biến đổi train-only |
| Nhãn | raw/canonical label, multiclass ID, binary label | Chỉ y |

`row_id = source_sha256:raw_record_index`, tạo trước mọi lọc/sort. Record index là chỉ số bản ghi CSV gốc được reader xác định nhất quán, không phải vị trí sau khi drop row.

Ước tính thứ tự flow hoàn tất từ start timestamp + duration **sau khi xác minh format, AM/PM, ngày/capture và đơn vị**. Lưu quy tắc theo nguồn; không sửa giờ hoặc gán UTC theo suy đoán. Timestamp thô và tie-break bằng source hash/index chỉ tạo thứ tự tái lập, không chứng nhận đúng thứ tự hoàn tất thực tế. Không khôi phục toàn bộ timestamp từ PCAP trên đường xử lý nhanh này.

Chốt `deployable_feature_contract.json` trước train: tên/thứ tự, dtype, đơn vị, forward/backward, byte semantics, ddof, missing policy và thời điểm khả dụng. Prototype một PCAP nhỏ bằng extractor Linux; loại feature không tái lập được **trước freeze**. Không mặc định tất cả cột của CSV đều dùng được khi deploy; xem [07](07_pcap_va_trich_xuat_dac_trung.md) và [10](10_trien_khai_realtime_linux.md).

## 3. Cleaning và index nhanh

1. Khóa source manifest/hash, encoding, alias cột/nhãn. CICIDS2017 dùng cp1252 khi phù hợp bytes nguồn; CICDDoS2019 khóa encoding sau đọc strict. Không decode replacement để che lỗi nhãn.
2. Quét chunk 50.000–100.000 dòng, giảm khi RAM không đủ. Bỏ record toàn rỗng; nhãn thiếu/lạ cách ly hoặc fail có thống kê.
3. Duration âm/không parse/không hữu hạn: cách ly theo reason; duration 0 giữ. Rate vô cực chuyển missing, ghi count. Port ngoài miền, numeric parse failure và overflow float32 có policy/log theo lớp.
4. Không abs hoặc xóa mọi feature âm nếu chưa rõ semantics. Chưa fit median, encoder, cột hằng hay scaler tại đây.
5. Tạo scratch index gọn trên đĩa: source/index, capture ID, host đích ID, end estimate và y. Fingerprint chỉ tính cho selected flows sau chọn block và trước component split; start/precision/IP text đọc lại cho selected metadata. **Không ghi toàn bộ vector feature của 50 triệu flow vào SQLite.** Có thể gộp counts chất lượng/EDA vào lượt này.
6. Chỉ tái dùng index khi source hashes, schema, cleaning/time rules tương thích; không kế thừa split cũ mặc định. Log chi phí tạo index và lượt đọc raw.

Cùng predictor nhưng khác nhãn chưa chứng minh nhãn nguồn sai: giữ nhãn, gom cùng component để chia tập. Duplicate thu thập chỉ loại khi có bằng chứng metadata/provenance và quy tắc rõ; không xóa flow hợp lệ chỉ vì cùng thống kê.

## 4. Chọn nguyên block liên tục để thu gọn

1. Sort metadata toàn cục theo capture/host đích/end estimate, tie-break source hash/index; không coi các chunk được sort riêng là toàn nguồn đã sorted.
2. Tách session khi gap > G. Cấu hình khởi đầu **G=120 giây, H=600 giây, L=16**, khóa trước train. Chỉ khác giữa dataset khi có lý do metadata được công bố.
3. Cắt block tối đa **64 flow thực**, cùng capture/host/session; tách thêm segment khi span vượt H. Không dùng nhãn để cắt block hoặc nối các block được chọn độc lập thành history.
4. Tính histogram nhãn theo block. Seed 42, chọn nguyên block theo quota công bố trước: giữ block mang lớp ít khi còn ngân sách; lớp phổ biến phân bổ theo `sqrt(count)` và cap. Mục tiêu BENIGN khoảng 40.000–60.000 là định hướng lấy mẫu, không phải ràng buộc sửa nhãn.
5. Block nhiều nhãn không bị tách riêng row để đạt quota. Lưu quota mong muốn/thực tế, số host/capture/block và phân bố trước/sau chọn.

Đây là **benchmark phân tầng theo lớp**, không giữ nguyên tỷ lệ raw. EDA phải trình bày cả hai phân bố. Không diễn giải accuracy/FPR của benchmark như ước lượng trực tiếp trên traffic vận hành.

## 5. Protocol chính: group split trong phạm vi capture

1. Từ các block ứng viên, chuẩn hóa predictor float32 + categorical Protocol trước learned transform để tạo fingerprint; thống nhất NaN và signed zero.
2. Nối các block chứa cùng predictor fingerprint thành **component**, kể cả component nhiều nhãn. Fingerprint-equivalence phục vụ isolation, không tự chứng minh cùng sự kiện mạng.
3. Chia nguyên component gần 70/15/15 theo histogram nhãn, seed 42. Mỗi block/component thuộc đúng một split; không random split các window chồng lấn.
4. Báo component lớn, số nhóm độc lập từng lớp và counts thực. Nếu coverage/ngân sách không đồng thời thỏa, điều chỉnh sampling bằng policy dữ liệu đã công bố trước train; không chọn split theo điểm TCN.
5. Test có lớp vắng train thì không đủ điều kiện gọi closed-set cho phạm vi đó. Thiếu support của lớp trong validation/test phải báo rõ; không tạo mẫu giả hoặc oversample hai split này.
6. Khóa common targets và manifest sau kiểm tra; không resample theo model. Không đặt ngưỡng ≥20 mẫu/lớp như yêu cầu của thầy.

**Giới hạn:** protocol đo trên các nhóm của capture sẵn có; không phải train quá khứ → test tương lai, unseen host hoặc unseen attack event. Các block khác split có thể gần nhau/chồng thời gian và còn tương quan sự kiện. Grouping predictor không loại được mọi liên hệ đó. Không áp blanket embargo H rồi gọi đây là temporal holdout. Temporal/official/unseen-event holdout là protocol bổ sung riêng nếu được yêu cầu, không trộn bảng kết quả với benchmark chính.

## 6. Fit train-only và lưu .npy

1. Đọc lại raw theo chunk/usecols, chỉ lấy offsets đã khóa. CSV vẫn có thể cần scan hết nguồn; không hứa chi phí như chỉ đọc file 200.000 dòng.
2. Fit median imputer, Protocol encoder unknown-safe, all-missing/constant filter và scaler trên **toàn bộ train flows**. Không chọn train subset lần hai. Mọi quyết định học từ dữ liệu chỉ dùng train.
3. Lưu một bản feature imputed/encoded **chưa scale**, float32 `[n,F]`, shard 25.000–50.000 flow. DT/RF/XGBoost đọc trực tiếp; LinearSVC/KNN/TCN áp scaler đã lưu khi đọc.
4. Không resample validation/test. Nếu cần xử lý mất cân bằng, dùng class/sample weights học từ train theo [04](04_mo_hinh_baseline.md)/[05](05_tcn_mo_rong.md), không SMOTE rồi giả lập thứ tự flow.

```text
data/processed/<dataset>/benchmark_200k/<run_id>/
  run_config.json
  source_manifest.json
  feature_schema.json
  label_mapping.json
  preprocessor.pkl
  shards.csv
  flow_shards/
    features_000000.npy
    metadata_000000.csv
  manifest.sqlite
  common_targets.csv
  reports/
    cleaning_summary.csv
    sampling_summary.csv
    split_support.csv
    history_coverage.csv
    leakage_checks.json
    preprocessing_report.md
  COMPLETED
```

Manifest chứa y integer, metadata và tham chiếu history offsets; có thể cache `y_<split>.npy` sau đối soát. Không lưu thêm full tensor chồng lấn `[200000,16,F]`. CSV train/validation/test nếu xuất để xem chỉ là bản đọc được của cùng IDs/features, không phải benchmark thứ hai.

## 7. Một window cho mỗi flow: padding + mask

- Với target t, lấy tối đa 15 flow trước + chính nó, cùng block/segment/split, gap ≤ G, span ≤ H. Nhãn là **flow cuối**, không majority vote hoặc nhãn tương lai.
- Có m flow thực thì left-pad `L-m` token; mask false ở padding, true ở token thật. Target luôn ở vị trí cuối và hợp lệ. **Không bỏ warm-up targets** trong protocol chính.
- TCN loader trả X `[B,F,16]`, mask `[B,16]`, y `[B]`, target IDs. Không suy mask từ X=0.
- Scale token thật rồi padding bằng zero trong không gian model; không đưa padding qua imputer như flow thật. Zero lại hidden padding sau projection/block; attention loại token padding khỏi softmax.
- Singleton hợp lệ, không window toàn padding. Báo valid_length 1–16, span và metric theo valid length; không đồng nhất mọi target với 16 flow lịch sử thật.
- Chỉ shuffle thứ tự train targets, không shuffle timestep. Label/ID/IP/tên file không vào X.

Timestamp precision có thể làm flow thực cùng mốc thời gian; tie-break đã khóa không chứng nhận strict event-time causality. Conv causal theo thứ tự tensor và causal theo thời gian vật lý là hai kiểm tra khác nhau.

## 8. Ba cách đọc chung benchmark

| Track | Input | IDs/y/split |
| --- | --- | --- |
| Năm baseline flow-only | Feature của target `[B,F]` | Cùng toàn bộ common targets |
| RF-history, XGBoost-history | `last + mean + std + min + max + span_seconds + valid_count`, `[B,5F+2]` | Cùng window/mask và common targets |
| TCN A0/A1/A2 | Window `[B,F,16]` và mask | Cùng window/mask và common targets |

History vector tính từ feature chưa scale; aggregates bỏ padding, std ddof=0; singleton std=0, span=0, count=1. Nếu thêm model history cần scaling thì fit scaler riêng trên history train; scaler F chiều không áp lên vector 5F+2.

**RF-history và XGBoost-history bắt buộc theo phương pháp dự án trên cả hai dataset**, không phải yêu cầu mới được xác nhận từ thầy. Chúng kiểm tra việc sử dụng cùng nguồn lịch sử dưới dạng thống kê; không bao phủ mọi cách biểu diễn chuỗi. Chi tiết nghiệm thu tại [04](04_mo_hinh_baseline.md).

## 9. Cổng nghiệm thu và trạng thái code

- Khoảng 200.000 unique flow IDs/dataset; counts train + validation + test khớp tổng thực; mỗi row đúng một target.
- Không row ID/component cần cô lập giao split; history chỉ từ benchmark, cùng block/segment/split, đúng thứ tự G/H.
- Flow-only/history/TCN có cùng IDs, y, mapping; mask và aggregates đúng, không future/label leakage, feature hữu hạn.
- Transformer fit train-only; hashes config/sources/schema/split/windows, shard checksums và support từng lớp được lưu.
- Báo cleaned/selected/excluded, raw/benchmark proportions, valid length và giới hạn within-capture; lỗi không ghi `COMPLETED`.

`src/preprocess.py --mode benchmark-200k` hiện có implementation compact-index v2 trong `benchmark_200k.py`/`compact_index.py`: scratch metadata số nguyên, selected-only fingerprints, manifest selected-only, preflight và cleanup. Cấu hình thời gian xấp xỉ đã được chấp nhận; feature contract vẫn chờ Linux parity. Hướng dẫn chạy tại [manual](../private/plan/preprocess-200k-manual.md). Các phần `pipeline.py`, `flow_sequence.py`, `window_selection.py` là track cũ được giữ. **Lệnh `--mode flow-sequence` hiện có không tự chứng minh đã đáp ứng sampler block/component, 200k common targets và padding/mask mới.** Các kết quả bảng/pilot trước đây giữ làm lịch sử; không dùng baseline cũ thay kết quả benchmark mới. Trước freeze cần kiểm chứng feature contract, chạy pilot 5.000–10.000 flow và kiểm tra các báo cáo rồi chọn một run chính/dataset. Thay dữ liệu sau freeze phải đổi run ID và train lại mọi model liên quan.
