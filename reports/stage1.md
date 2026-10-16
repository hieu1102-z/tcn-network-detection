# Báo cáo ngắn gọn giai đoạn 1 - Khám phá dữ liệu

## 1. Mục tiêu

Khảo sát bộ dữ liệu mạng trước khi tiền xử lý và huấn luyện mô hình TCN để phát hiện tấn công.

## 2. Kết quả kiểm tra dữ liệu

- Kích thước dữ liệu: **100.000 dòng, 88 cột**.
- Dữ liệu gồm các đặc trưng theo luồng mạng như địa chỉ IP, cổng, giao thức, thời lượng luồng, số lượng và kích thước gói tin, các cờ TCP, thông số thời gian và nhãn `Label`.
- Không phát hiện dòng trùng lặp.
- Phát hiện **2 giá trị thiếu** trong cột `Flow Bytes/s`.
- Phát hiện **8.308 giá trị vô cực** trong các đặc trưng số. Đây là nguyên nhân tạo cảnh báo khi Pandas tính độ lệch chuẩn và cần được xử lý trước khi huấn luyện.

## 3. Phân bố nhãn

| Nhãn | Số lượng | Tỷ lệ |
| --- | ---: | ---: |
| DrDoS_DNS | 98.290 | 98,29% |
| BENIGN | 1.710 | 1,71% |

Dữ liệu mất cân bằng rất nghiêm trọng: lớp tấn công `DrDoS_DNS` chiếm gần như toàn bộ dữ liệu. Nếu huấn luyện trực tiếp, mô hình có thể đạt Accuracy cao nhưng vẫn nhận diện kém traffic bình thường.

## 4. Nhận xét

- Tập dữ liệu hiện phù hợp cho bài toán phân loại nhị phân `DrDoS_DNS` và `BENIGN`.
- Các giá trị thiếu và vô cực phải được thay thế hoặc loại bỏ để tránh lỗi trong quá trình chuẩn hóa, tính thống kê và huấn luyện TCN.
- Accuracy không nên là chỉ số chính do mất cân bằng lớp; cần theo dõi thêm Precision, Recall, F1-score và Confusion Matrix cho từng lớp.

## 5. Công việc tiếp theo

1. Loại cột chỉ mục `Unnamed: 0` và các cột định danh không dùng trực tiếp cho mô hình, ví dụ `Flow ID`, IP và thời gian, hoặc chuyển đổi chúng thành đặc trưng phù hợp.
2. Thay thế giá trị vô cực bằng `NaN`, sau đó điền hoặc loại bỏ các giá trị thiếu theo phương án được chọn.
3. Mã hóa nhãn và chuẩn hóa các đặc trưng số.
4. Chia dữ liệu train/validation/test theo cách tránh rò rỉ dữ liệu.
5. Áp dụng xử lý mất cân bằng, ví dụ class weight hoặc lấy mẫu lại, trước khi huấn luyện baseline và TCN.
