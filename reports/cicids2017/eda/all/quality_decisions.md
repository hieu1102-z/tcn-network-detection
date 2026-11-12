# Quyết định chất lượng dữ liệu

Đây là đề xuất kiểm tra; chưa lọc dòng, sửa nhãn hoặc fit transformer.

| Vấn đề | Bằng chứng / số lượng | Quyết định |
|---|---|---|
| missing_count | 23,089,518 ô; 80 cột | Chọn imputation trên train; không fit từ toàn dataset. |
| inf_count | 4,376 ô; 2 cột | Đổi inf thành NaN khi tiền xử lý; đối soát số ô ảnh hưởng. |
| negative_count | 2,446,321 ô; 13 cột | Kiểm tra miền và sentinel từng cột; chưa xóa giá trị âm. |
| Duplicate | 288,804 dòng theo phép so sánh của báo cáo | Chưa xóa; xác minh nguồn và ngăn trùng giữa split. |
| Thiếu nhãn | 288,602 dòng | Giữ riêng; quarantine trước huấn luyện, không đổi thành attack. |
| Nhãn lỗi encoding / nhãn lạ | Chưa có danh sách nhãn hợp lệ để xác nhận | Đối chiếu nhãn gốc, mapping có kiểm tra; không tự gộp. |
| Cột hằng trên giá trị hữu hạn | 8 cột; xem tables/constant_features.csv | Kiểm tra missing/inf và xác nhận trên train trước khi loại. |
| Cột lặp | Chưa xác minh equality toàn tập; xem ma trận tương quan | Correlation cao không đồng nghĩa trùng cột; chưa loại. |
| Ngoại lai | Xem tables/outliers.csv; tính trên mẫu tổng quan | Không mặc định loại: có thể là tín hiệu tấn công. |
| Metadata | IP/timestamp/index nếu có | Giữ làm khóa kiểm toán/chia nhóm; chưa chọn làm feature. |

Số ô lỗi có thể chồng lấn trên cùng dòng; không cộng để suy ra số dòng phải loại.