# Báo cáo giai đoạn 2 - Tiền xử lý dữ liệu

## 1. Phạm vi thực hiện

Pipeline xử lý cùng 100.000 dòng `DrDoS_DNS.csv` đã dùng ở giai đoạn 1. Dữ liệu gốc được giữ nguyên; kết quả được lưu tại `data/processed/`.

## 2. Các bước đã thực hiện

- Chuẩn hóa tên cột và nhãn.
- Loại bỏ dòng trùng và dòng thiếu nhãn.
- Thay thế `+inf` và `-inf` bằng `NaN`.
- Loại bỏ các cột định danh hoặc dạng chữ không đưa trực tiếp vào mô hình: `Unnamed: 0`, `Flow ID`, IP nguồn/đích, `Timestamp` và `SimillarHTTP`.
- Giữ lại 81 đặc trưng số.
- Chia dữ liệu theo tỷ lệ 70/15/15 bằng stratified split với `random_state=42`.
- Điền giá trị thiếu bằng median học trên tập train.
- Chuẩn hóa bằng `StandardScaler` học trên tập train.
- Mã hóa nhãn bằng `LabelEncoder`:
  - `BENIGN` → 0
  - `DrDoS_DNS` → 1
- Tính class weight trên tập train để sử dụng khi huấn luyện.

## 3. Kết quả

| Tập | Số mẫu | Số đặc trưng | BENIGN | DrDoS_DNS |
| --- | ---: | ---: | ---: | ---: |
| Train | 70.000 | 81 | 1.197 | 68.803 |
| Validation | 15.000 | 81 | 256 | 14.744 |
| Test | 15.000 | 81 | 257 | 14.743 |

Sau xử lý, cả ba tập không còn giá trị `NaN` hoặc vô cực.

Class weight của tập train:

- `BENIGN`: `29.239766081871345`
- `DrDoS_DNS`: `0.5086987486010784`

## 4. Tệp đầu ra

- `train.csv`, `validation.csv`, `test.csv`: dữ liệu đã chuẩn hóa và có `label_id`.
- `train.npz`, `validation.npz`, `test.npz`: mảng `X` và `y` dùng trực tiếp cho PyTorch/NumPy.
- `preprocessing_artifacts.pkl`: imputer, scaler, label encoder và danh sách cột để tái sử dụng.
- `preprocessing_metadata.json`: thống kê và cấu hình xử lý.

## 5. Lưu ý cho bước huấn luyện TCN

Việc chia hiện tại là stratified row split để tạo baseline công bằng giữa hai lớp. Trước khi huấn luyện TCN chính thức, cần xác định quy tắc nhóm bản ghi thành chuỗi theo phiên máy/luồng hoặc cửa sổ thời gian; không nên xem các dòng CSV liên tiếp là chuỗi thời gian một cách máy móc.
