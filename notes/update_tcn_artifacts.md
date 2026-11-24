# Cập nhật bảng tổng hợp TCN từ artifacts hiện tại

Hai notebook TCN đã được sửa để tự cập nhật `comparison.csv` và `ablation_deltas.json` khi cell Test hoàn tất. Cell so sánh và cell Test dùng chung helper [tcn_summary.py](../../src/baseline/tcn_summary.py). Thay đổi này không tự cập nhật các run đã lưu trước đó.

## Cách 1: chạy một lệnh PowerShell cho cả hai run FINAL

Mở terminal tại thư mục dự án và chạy:

```powershell
Set-Location 'D:\_Code\ATTT\tcn-network-detection'
& '.\.venv\Scripts\python.exe' '.\src\baseline\tcn_summary.py' `
  '.\artifacts\tcn\cicids2017\tcn_comparison\FINAL' `
  '.\artifacts\tcn\cicddos2019\tcn_comparison\FINAL'
```

Helper chỉ dùng thư viện chuẩn Python (Python 3.11 trở lên), không cần import PyTorch, pandas hoặc scikit-learn. Nếu dùng Python khác, thay đường dẫn interpreter ở đầu lệnh.

Đối với các artifacts FINAL đã có đủ kết quả, mỗi dòng thông báo sẽ kết thúc bằng:

```text
refreshed comparison.csv and ablation_deltas.json; 3/3 models tested. No training or inference.
```

## Cách 2: dùng cell độc lập trong notebook

1. Mở [TCN-cicids2017.ipynb](../../notebooks/TCN/TCN-cicids2017.ipynb) hoặc [TCN-cicddos2019.ipynb](../../notebooks/TCN/TCN-cicddos2019.ipynb).
2. Có thể Restart Kernel, rồi chuyển thẳng đến **mục 7 — Cập nhật artifacts của run đã có (không train/test lại)**.
3. Trong cell của mục 7, đặt hai đường dẫn tuyệt đối nếu thư mục làm việc của kernel không phải `notebooks/TCN`. Ví dụ cho CICIDS2017:

   ```python
   SUMMARY_HELPER = Path(r"D:\_Code\ATTT\tcn-network-detection\src\baseline\tcn_summary.py")
   SUMMARY_RUN_DIR = Path(r"D:\_Code\ATTT\tcn-network-detection\artifacts\tcn\cicids2017\tcn_comparison\FINAL")
   ```

4. **Chỉ chạy cell mục 7.** Không chạy Run All, cell initialize-run, Train hoặc Test. Muốn cập nhật CICDDoS2019, mở notebook tương ứng hoặc đổi dataset trong `SUMMARY_RUN_DIR` thành `cicddos2019` rồi chạy lại cell này.

Trong kernel mới, cell mặc định dùng run FINAL của dataset tương ứng. Nếu kernel đã có biến `RUN_DIR`, cell mặc định dùng run đang hoạt động; đặt đường dẫn tường minh như ví dụ trên để chọn chính xác run cần cập nhật.

## Kiểm tra kết quả

Mỗi `comparison.csv` phải có ba dòng A0/A1/A2 với `test_status=completed` và thêm bốn cột:

- `test_macro_f1`
- `test_accuracy`
- `test_weighted_f1`
- `test_fpr_benign`

Macro-F1 test dự kiến, làm tròn bốn chữ số:

| Run FINAL | A0 | A1 | A2 |
| --- | ---: | ---: | ---: |
| CICIDS2017 | 0.9864 | 0.9805 | 0.9815 |
| CICDDoS2019 | 0.8234 | 0.8201 | 0.8308 |

Mỗi `ablation_deltas.json` phải có thêm ba trường `delta_test_macro_f1_A1_minus_A0`, `delta_test_macro_f1_A2_minus_A1` và `delta_test_macro_f1_A2_minus_A0`. Delta lưu trên thang 0–1; nhân 100 nếu cần biểu diễn bằng điểm phần trăm.

Helper đọc `config.json` và `validation_comparison.csv` của chính run, sau đó kiểm tra `test_protocol.json`, hash `best_model.pt` và `test_metrics.json` của từng model. Chỉ hai bảng dẫn xuất nói trên được ghi lại. Checkpoint, scaler, metrics, predictions, protocol, `run_status.json` và thời điểm test được giữ nguyên. Trường `status=validation_completed` trong `run_status.json` không được đổi bởi thao tác tổng hợp; kiểm tra `tested_models` và `test_completed` để biết trạng thái test.

Có thể chạy lại lệnh/cell tổng hợp nhiều lần với cùng artifacts. Nếu một model chưa có cả metrics lẫn protocol thì giữ `not_evaluated`; nếu chỉ có một trong hai, hash checkpoint sai hoặc metric không hợp lệ, helper dừng trước khi ghi các bảng tổng hợp của run đó. Cần kiểm tra tính đầy đủ/nhất quán của nguồn thay vì sửa trạng thái thủ công hoặc tự động test lại.
