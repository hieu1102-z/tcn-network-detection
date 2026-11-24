# PHÁT HIỆN TẤN CÔNG MẠNG BẰNG TCN KẾT HỢP ATTENTION POOLING

## THÔNG TIN BÁO CÁO

### Tên môn học

### Sinh viên thực hiện và mã sinh viên

### Nhóm học phần

### Giảng viên hướng dẫn

## MỤC LỤC

- [Danh sách hình ảnh](#danh-sách-hình-ảnh)
- [Danh sách bảng biểu](#danh-sách-bảng-biểu)
- [Danh sách từ viết tắt](#danh-sách-từ-viết-tắt)
- [Bảng phân công công việc](#bảng-phân-công-công-việc)
- [Mở đầu](#mở-đầu)
  - [1. Tổng quan về đề tài](#1-tổng-quan-về-đề-tài)
  - [2. Mục đích và ý nghĩa của đề tài](#2-mục-đích-và-ý-nghĩa-của-đề-tài)
    - [2.1. Mục đích](#21-mục-đích)
    - [2.2. Ý nghĩa](#22-ý-nghĩa)
  - [3. Đối tượng và phạm vi nghiên cứu](#3-đối-tượng-và-phạm-vi-nghiên-cứu)
  - [4. Phương pháp thực hiện](#4-phương-pháp-thực-hiện)
  - [5. Bố cục báo cáo](#5-bố-cục-báo-cáo)
- [Chương 1. Cơ sở lý thuyết](#chương-1-cơ-sở-lý-thuyết)
  - [1.1. Bài toán phát hiện tấn công mạng](#11-bài-toán-phát-hiện-tấn-công-mạng)
  - [1.2. Biểu diễn lưu lượng bằng flow và chuỗi flow](#12-biểu-diễn-lưu-lượng-bằng-flow-và-chuỗi-flow)
  - [1.3. Các mô hình baseline](#13-các-mô-hình-baseline)
    - [1.3.1. Decision Tree và Random Forest](#131-decision-tree-và-random-forest)
    - [1.3.2. XGBoost](#132-xgboost)
    - [1.3.3. Linear SVM](#133-linear-svm)
    - [1.3.4. KNN](#134-knn)
  - [1.4. Temporal Convolutional Network](#14-temporal-convolutional-network)
  - [1.5. Attention pooling và xử lý chuỗi ngắn](#15-attention-pooling-và-xử-lý-chuỗi-ngắn)
  - [1.6. Nguyên tắc huấn luyện và đánh giá](#16-nguyên-tắc-huấn-luyện-và-đánh-giá)
    - [1.6.1. Chia dữ liệu và phòng tránh rò rỉ](#161-chia-dữ-liệu-và-phòng-tránh-rò-rỉ)
    - [1.6.2. Trọng số lớp và dừng sớm](#162-trọng-số-lớp-và-dừng-sớm)
    - [1.6.3. Các chỉ số đánh giá](#163-các-chỉ-số-đánh-giá)
  - [1.7. Kết chương](#17-kết-chương)
- [Chương 2. Phân tích và thiết kế hệ thống](#chương-2-phân-tích-và-thiết-kế-hệ-thống)
  - [2.1. Phát biểu bài toán và yêu cầu](#21-phát-biểu-bài-toán-và-yêu-cầu)
  - [2.2. Kiến trúc tổng thể của quy trình thực nghiệm](#22-kiến-trúc-tổng-thể-của-quy-trình-thực-nghiệm)
    - [2.2.1. Nhánh xử lý và huấn luyện ngoại tuyến](#221-nhánh-xử-lý-và-huấn-luyện-ngoại-tuyến)
    - [2.2.2. Nhánh phát hiện trên Linux](#222-nhánh-phát-hiện-trên-linux)
  - [2.3. Dữ liệu và phương pháp khảo sát](#23-dữ-liệu-và-phương-pháp-khảo-sát)
    - [2.3.1. Nguồn và phạm vi hai dataset](#231-nguồn-và-phạm-vi-hai-dataset)
    - [2.3.2. Phương pháp EDA](#232-phương-pháp-eda)
    - [2.3.3. Những vấn đề chất lượng cần xử lý](#233-những-vấn-đề-chất-lượng-cần-xử-lý)
  - [2.4. Thiết kế tiền xử lý và benchmark](#24-thiết-kế-tiền-xử-lý-và-benchmark)
    - [2.4.1. Phạm vi nhãn](#241-phạm-vi-nhãn)
    - [2.4.2. Hợp đồng đặc trưng](#242-hợp-đồng-đặc-trưng)
    - [2.4.3. Làm sạch và fit các phép biến đổi](#243-làm-sạch-và-fit-các-phép-biến-đổi)
    - [2.4.4. Quy tắc thời gian và dựng block](#244-quy-tắc-thời-gian-và-dựng-block)
    - [2.4.5. Chọn mẫu và chia tập](#245-chọn-mẫu-và-chia-tập)
    - [2.4.6. Xây dựng cửa sổ và common targets](#246-xây-dựng-cửa-sổ-và-common-targets)
    - [2.4.7. Tổ chức lưu trữ và kiểm tra dữ liệu](#247-tổ-chức-lưu-trữ-và-kiểm-tra-dữ-liệu)
  - [2.5. Thiết kế các mô hình baseline](#25-thiết-kế-các-mô-hình-baseline)
    - [2.5.1. Đầu vào và lựa chọn cấu hình](#251-đầu-vào-và-lựa-chọn-cấu-hình)
    - [2.5.2. Cấu hình thực nghiệm](#252-cấu-hình-thực-nghiệm)
    - [2.5.3. Lưu kết quả](#253-lưu-kết-quả)
  - [2.6. Thiết kế ba cấu hình TCN](#26-thiết-kế-ba-cấu-hình-tcn)
    - [2.6.1. Backbone và đầu vào](#261-backbone-và-đầu-vào)
    - [2.6.2. A0 sử dụng last state và CE](#262-a0-sử-dụng-last-state-và-ce)
    - [2.6.3. A1 sử dụng last state và weighted CE](#263-a1-sử-dụng-last-state-và-weighted-ce)
    - [2.6.4. A2 kết hợp masked attention pooling và last state](#264-a2-kết-hợp-masked-attention-pooling-và-last-state)
    - [2.6.5. Huấn luyện và chọn checkpoint](#265-huấn-luyện-và-chọn-checkpoint)
    - [2.6.6. Thiết kế phân tích đối chứng](#266-thiết-kế-phân-tích-đối-chứng)
  - [2.7. Thiết kế detector trên Linux](#27-thiết-kế-detector-trên-linux)
    - [2.7.1. Kiểm chứng extractor và hợp đồng đặc trưng](#271-kiểm-chứng-extractor-và-hợp-đồng-đặc-trưng)
    - [2.7.2. Đóng gói model và các thành phần tiền xử lý](#272-đóng-gói-model-và-các-thành-phần-tiền-xử-lý)
    - [2.7.3. Quản lý lịch sử flow và trạng thái host](#273-quản-lý-lịch-sử-flow-và-trạng-thái-host)
    - [2.7.4. Suy luận và ghi log cảnh báo](#274-suy-luận-và-ghi-log-cảnh-báo)
    - [2.7.5. Xử lý lỗi và giám sát tài nguyên](#275-xử-lý-lỗi-và-giám-sát-tài-nguyên)
  - [2.8. Tổ chức chương trình đã xây dựng](#28-tổ-chức-chương-trình-đã-xây-dựng)
  - [2.9. Kết chương](#29-kết-chương)
- [Chương 3. Triển khai và đánh giá kết quả](#chương-3-triển-khai-và-đánh-giá-kết-quả)
  - [3.1. Môi trường thực nghiệm](#31-môi-trường-thực-nghiệm)
  - [3.2. Kết quả EDA](#32-kết-quả-eda)
    - [3.2.1. Phạm vi khảo sát và ý nghĩa các thống kê](#321-phạm-vi-khảo-sát-và-ý-nghĩa-các-thống-kê)
    - [3.2.2. Phân bố nhãn và mức mất cân bằng](#322-phân-bố-nhãn-và-mức-mất-cân-bằng)
    - [3.2.3. Độ phủ của mẫu EDA đối với các lớp hiếm](#323-độ-phủ-của-mẫu-eda-đối-với-các-lớp-hiếm)
    - [3.2.4. Thiếu dữ liệu và các trường tốc độ không hữu hạn](#324-thiếu-dữ-liệu-và-các-trường-tốc-độ-không-hữu-hạn)
    - [3.2.5. Giá trị âm, sentinel và sai miền](#325-giá-trị-âm-sentinel-và-sai-miền)
    - [3.2.6. Phân bố đơn biến, độ lệch và khác biệt giữa hai nguồn](#326-phân-bố-đơn-biến-độ-lệch-và-khác-biệt-giữa-hai-nguồn)
    - [3.2.7. Đặc trưng theo nhãn và khả năng chồng lấn](#327-đặc-trưng-theo-nhãn-và-khả-năng-chồng-lấn)
    - [3.2.8. Dòng trùng, cột hằng và tương quan](#328-dòng-trùng-cột-hằng-và-tương-quan)
    - [3.2.9. Ngoại lai và metadata có nguy cơ gây rò rỉ](#329-ngoại-lai-và-metadata-có-nguy-cơ-gây-rò-rỉ)
    - [3.2.10. Kết luận EDA và yêu cầu đặt ra cho tiền xử lý](#3210-kết-luận-eda-và-yêu-cầu-đặt-ra-cho-tiền-xử-lý)
  - [3.3. Kết quả tiền xử lý](#33-kết-quả-tiền-xử-lý)
    - [3.3.1. Phạm vi nhãn và phiên bản benchmark](#331-phạm-vi-nhãn-và-phiên-bản-benchmark)
    - [3.3.2. Thực hiện pipeline và cấu hình chạy](#332-thực-hiện-pipeline-và-cấu-hình-chạy)
    - [3.3.3. Chính sách làm sạch và đối soát số dòng](#333-chính-sách-làm-sạch-và-đối-soát-số-dòng)
    - [3.3.4. Kết quả chuẩn hóa thời gian và dựng block](#334-kết-quả-chuẩn-hóa-thời-gian-và-dựng-block)
    - [3.3.5. Hợp đồng đặc trưng và biến đổi chỉ học từ train](#335-hợp-đồng-đặc-trưng-và-biến-đổi-chỉ-học-từ-train)
    - [3.3.6. Kết quả lấy mẫu theo quota và bảo toàn nhóm](#336-kết-quả-lấy-mẫu-theo-quota-và-bảo-toàn-nhóm)
    - [3.3.7. Chia theo component và support từng lớp](#337-chia-theo-component-và-support-từng-lớp)
    - [3.3.8. Cửa sổ lịch sử, padding và coverage thực tế](#338-cửa-sổ-lịch-sử-padding-và-coverage-thực-tế)
    - [3.3.9. Dữ liệu đầu ra và khả năng truy vết](#339-dữ-liệu-đầu-ra-và-khả-năng-truy-vết)
    - [3.3.10. Kiểm tra hoàn tất, rò rỉ dữ liệu và giới hạn](#3310-kiểm-tra-hoàn-tất-rò-rỉ-dữ-liệu-và-giới-hạn)
  - [3.4. Quá trình huấn luyện baseline](#34-quá-trình-huấn-luyện-baseline)
  - [3.5. Quá trình huấn luyện TCN](#35-quá-trình-huấn-luyện-tcn)
    - [3.5.1. Epoch và checkpoint được lựa chọn](#351-epoch-và-checkpoint-được-lựa-chọn)
    - [3.5.2. Diễn biến học và ý nghĩa dừng sớm](#352-diễn-biến-học-và-ý-nghĩa-dừng-sớm)
  - [3.6. Kết quả trên CICIDS2017](#36-kết-quả-trên-cicids2017)
    - [3.6.1. Kết quả tổng hợp](#361-kết-quả-tổng-hợp)
    - [3.6.2. Kết quả từng lớp](#362-kết-quả-từng-lớp)
  - [3.7. Kết quả trên CICDDoS2019](#37-kết-quả-trên-cicddos2019)
    - [3.7.1. Kết quả tổng hợp](#371-kết-quả-tổng-hợp)
    - [3.7.2. Kết quả từng lớp và nhầm lẫn chính](#372-kết-quả-từng-lớp-và-nhầm-lẫn-chính)
  - [3.8. Phân tích đối chiếu và chi phí thực nghiệm](#38-phân-tích-đối-chiếu-và-chi-phí-thực-nghiệm)
    - [3.8.1. Ảnh hưởng của weighting và attention](#381-ảnh-hưởng-của-weighting-và-attention)
    - [3.8.2. Ảnh hưởng của độ dài history](#382-ảnh-hưởng-của-độ-dài-history)
    - [3.8.3. Thời gian, kích thước và tài nguyên](#383-thời-gian-kích-thước-và-tài-nguyên)
  - [3.9. Kết quả triển khai trên Linux](#39-kết-quả-triển-khai-trên-linux)
    - [3.9.1. Môi trường Linux và phiên bản extractor](#391-môi-trường-linux-và-phiên-bản-extractor)
    - [3.9.2. Kết quả kiểm chứng tương thích đặc trưng](#392-kết-quả-kiểm-chứng-tương-thích-đặc-trưng)
    - [3.9.3. Kết quả đóng gói và đối chiếu suy luận Windows Linux](#393-kết-quả-đóng-gói-và-đối-chiếu-suy-luận-windows-linux)
    - [3.9.4. Kịch bản replay PCAP](#394-kịch-bản-replay-pcap)
    - [3.9.5. Kịch bản lưu lượng bình thường trong lab](#395-kịch-bản-lưu-lượng-bình-thường-trong-lab)
    - [3.9.6. Kịch bản tấn công trong lab](#396-kịch-bản-tấn-công-trong-lab)
    - [3.9.7. Độ trễ và tỷ lệ cảnh báo nhầm trong vận hành](#397-độ-trễ-và-tỷ-lệ-cảnh-báo-nhầm-trong-vận-hành)
  - [3.10. Đánh giá tổng hợp và hạn chế](#310-đánh-giá-tổng-hợp-và-hạn-chế)
  - [3.11. Kết chương](#311-kết-chương)
- [Kết luận và hướng phát triển](#kết-luận-và-hướng-phát-triển)
  - [1. Kết quả đạt được](#1-kết-quả-đạt-được)
  - [2. Những hạn chế còn tồn tại](#2-những-hạn-chế-còn-tồn-tại)
  - [3. Kiến nghị và hướng phát triển](#3-kiến-nghị-và-hướng-phát-triển)
    - [3.1. Hoàn thiện kiểm chứng extractor trên hai dataset](#31-hoàn-thiện-kiểm-chứng-extractor-trên-hai-dataset)
    - [3.2. Đóng gói và triển khai detector trên Linux](#32-đóng-gói-và-triển-khai-detector-trên-linux)
    - [3.3. Đánh giá replay và các kịch bản lab](#33-đánh-giá-replay-và-các-kịch-bản-lab)
    - [3.4. Đánh giá nhiều seed và độ bất định của kết quả](#34-đánh-giá-nhiều-seed-và-độ-bất-định-của-kết-quả)
    - [3.5. Thử nghiệm tổng quát hóa sang capture hoặc sự kiện mới](#35-thử-nghiệm-tổng-quát-hóa-sang-capture-hoặc-sự-kiện-mới)
    - [3.6. Điều chỉnh tối ưu hóa và phân tích sâu các lớp dễ nhầm](#36-điều-chỉnh-tối-ưu-hóa-và-phân-tích-sâu-các-lớp-dễ-nhầm)
- [Tài liệu tham khảo](#tài-liệu-tham-khảo)
- [Phụ lục](#phụ-lục)
  - [Phụ lục A. Danh sách đặc trưng và phạm vi nhãn](#phụ-lục-a-danh-sách-đặc-trưng-và-phạm-vi-nhãn)
    - [A.1. Đặc trưng đầu vào](#a1-đặc-trưng-đầu-vào)
    - [A.2. Phạm vi nhãn benchmark chính](#a2-phạm-vi-nhãn-benchmark-chính)
  - [Phụ lục B. Chỉ mục dữ liệu và kết quả](#phụ-lục-b-chỉ-mục-dữ-liệu-và-kết-quả)
    - [B.1. Benchmark sử dụng](#b1-benchmark-sử-dụng)
    - [B.2. Notebook và run FINAL](#b2-notebook-và-run-final)
    - [B.3. Thành phần bằng chứng](#b3-thành-phần-bằng-chứng)
  - [Phụ lục C. Hướng dẫn tái lập tiền xử lý và huấn luyện](#phụ-lục-c-hướng-dẫn-tái-lập-tiền-xử-lý-và-huấn-luyện)
    - [C.1. Lệnh tạo benchmark](#c1-lệnh-tạo-benchmark)
    - [C.2. Trình tự chạy notebook](#c2-trình-tự-chạy-notebook)
  - [Phụ lục D. Bằng chứng triển khai Linux](#phụ-lục-d-bằng-chứng-triển-khai-linux)
    - [D.1. Phiên bản và cấu hình extractor](#d1-phiên-bản-và-cấu-hình-extractor)
    - [D.2. Kết quả đối chiếu flow và đặc trưng](#d2-kết-quả-đối-chiếu-flow-và-đặc-trưng)
    - [D.3. Cấu hình detector và kịch bản lab](#d3-cấu-hình-detector-và-kịch-bản-lab)
    - [D.4. Log cảnh báo và số liệu vận hành](#d4-log-cảnh-báo-và-số-liệu-vận-hành)

## DANH SÁCH HÌNH ẢNH

- Hình 3.1. Phân bố nhãn CICIDS2017 trên toàn bộ record quét, gồm nhóm thiếu nhãn.
- Hình 3.2. Phân bố nhãn CICDDoS2019 trên toàn bộ record quét.
- Hình 3.3. Flow Duration CICIDS2017 theo nhãn trên mẫu phân tầng.
- Hình 3.4. Flow Duration CICDDoS2019 theo nhãn trên mẫu phân tầng.
- Hình 3.5. Heatmap Pearson CICIDS2017 trên mẫu tổng quan; hình hiển thị một phần ma trận.
- Hình 3.6. Heatmap Pearson CICDDoS2019 trên mẫu tổng quan; hình hiển thị một phần ma trận.
- Hình 3.7. Diễn biến loss và validation Macro-F1 của A2 trên CICIDS2017.
- Hình 3.8. Diễn biến loss và validation Macro-F1 của A2 trên CICDDoS2019.
- Hình 3.9. Confusion matrix chuẩn hóa theo hàng của A2 trên test CICIDS2017 10 lớp.
- Hình 3.10. Confusion matrix chuẩn hóa theo hàng của A2 trên test CICDDoS2019 12 lớp.

## DANH SÁCH BẢNG BIỂU

- Bảng 2.1. Không gian cấu hình của năm baseline.
- Bảng 2.2. Thiết lập tối ưu của các run TCN hiện tại.
- Bảng 2.3. Các thành phần chương trình phục vụ thực nghiệm.
- Bảng 3.1. Môi trường của các nhóm run huấn luyện.
- Bảng 3.2. Tổng quan hai nguồn dữ liệu trong khảo sát EDA.
- Bảng 3.3. Phân bố toàn bộ nhãn nguồn CICIDS2017 trước tiền xử lý.
- Bảng 3.4. Phân bố toàn bộ nhãn nguồn CICDDoS2019 trước tiền xử lý.
- Bảng 3.5. Missing và Inf ở hai trường tốc độ trên dữ liệu nguồn.
- Bảng 3.6. Một số giá trị âm và vấn đề miền được ghi nhận trong EDA.
- Bảng 3.7. So sánh median của một số đặc trưng trên mẫu EDA tổng quan.
- Bảng 3.8. Các dấu hiệu đặc trưng theo nhãn quan sát trên mẫu phân tầng.
- Bảng 3.9. Một số cặp đặc trưng tương quan cao trên mẫu tổng quan.
- Bảng 3.10. Các nhãn bị loại khỏi phạm vi benchmark chính và căn cứ lựa chọn.
- Bảng 3.11. Kết quả cleaning, lập index và chọn nhóm của hai run tiền xử lý.
- Bảng 3.12. Các lỗi ô và duration trên nguồn sau lọc phạm vi, trước quarantine.
- Bảng 3.13. Allowlist 13 đặc trưng số dùng chung cho baseline và TCN.
- Bảng 3.14. Quota và target được chọn của CICIDS2017 sau cleaning.
- Bảng 3.15. Quota và target được chọn của CICDDoS2019 sau cleaning.
- Bảng 3.16. Số target và sai lệch tổng so với mục tiêu 200.000.
- Bảng 3.17. Phân bố target và component mang từng lớp của benchmark CICIDS2017.
- Bảng 3.18. Phân bố target và component mang từng lớp của benchmark CICDDoS2019.
- Bảng 3.19. Coverage lịch sử thực tế trên train, validation và test.
- Bảng 3.20. Các kiểm tra dữ liệu và cách ly split được ghi nhận đạt ở hai run.
- Bảng 3.21. Checksum khóa tập common targets của hai benchmark hiện tại.
- Bảng 3.22. Kết quả lựa chọn trial baseline bằng validation Macro-F1.
- Bảng 3.23. Diễn biến validation và checkpoint tốt nhất của A0/A1/A2.
- Bảng 3.24. Kết quả validation và test trên benchmark CICIDS2017 10 lớp.
- Bảng 3.25. F1 từng lớp trên test CICIDS2017, thang 0–1.
- Bảng 3.26. Kết quả validation và test trên benchmark CICDDoS2019 12 lớp.
- Bảng 3.27. F1 từng lớp trên test CICDDoS2019, thang 0–1.
- Bảng 3.28. Các cặp nhầm lẫn lớn của A2 trên test CICDDoS2019.
- Bảng 3.29. Chênh lệch Macro-F1 giữa các cấu hình TCN, đơn vị điểm phần trăm.
- Bảng 3.30. Macro-F1 của hai nhóm độ dài history ở đầu và cuối dải 1–16 trên test.
- Bảng 3.31. Chi phí của trial baseline được chọn và file best_model.joblib.
- Bảng 3.32. Số tham số, checkpoint và tài nguyên TCN đã ghi nhận.
- Bảng 3.33. Môi trường triển khai Kali Linux đã ghi nhận.
- Bảng 3.34. Phạm vi kiểm thử chức năng và suy luận khi triển khai.
- Bảng 3.35. Kết quả phiên Live CICIDS2017/A2 trên Kali Linux.
- Bảng 3.36. Độ trễ và tài nguyên ghi nhận trong phiên Kali Linux.

## DANH SÁCH TỪ VIẾT TẮT

| Từ viết tắt | Thuật ngữ | Diễn giải |
| --- | --- | --- |
| IDS | Intrusion Detection System | Hệ thống phát hiện xâm nhập |
| TCN | Temporal Convolutional Network | Mạng tích chập theo thời gian |
| DT | Decision Tree | Cây quyết định |
| RF | Random Forest | Rừng ngẫu nhiên |
| SVM | Support Vector Machine | Máy vector hỗ trợ |
| KNN | K Nearest Neighbors | Thuật toán các láng giềng gần nhất |
| CE | Cross Entropy | Hàm mất mát entropy chéo |
| PCAP | Packet Capture | Dữ liệu bắt gói tin mạng |
| EDA | Exploratory Data Analysis | Phân tích khám phá dữ liệu |
| FPR | False Positive Rate | Tỷ lệ cảnh báo nhầm |
| CPU | Central Processing Unit | Bộ xử lý trung tâm |
| GPU | Graphics Processing Unit | Bộ xử lý đồ họa |

## BẢNG PHÂN CÔNG CÔNG VIỆC

# MỞ ĐẦU

## 1. Tổng quan về đề tài

Lưu lượng mạng phản ánh hoạt động trao đổi dữ liệu giữa các thiết bị, đồng thời chứa những dấu hiệu có thể liên quan đến hành vi tấn công. Khi số lượng kết nối tăng lên, việc theo dõi thủ công từng kết nối trở nên khó thực hiện. Bài toán phát hiện tấn công vì vậy cần những phương pháp có khả năng xử lý nhiều mẫu dữ liệu và phân biệt lưu lượng bình thường với các dạng hành vi bất thường.

Học máy cho phép xây dựng bộ phân loại từ các đặc trưng thống kê của lưu lượng. Tuy nhiên, kết quả của một bộ phân loại phụ thuộc đáng kể vào dữ liệu, cách chọn mẫu và cách chia tập đánh giá. Những mẫu gần giống nhau hoặc có quan hệ thời gian nếu được phân tán không phù hợp giữa các tập có thể làm kết quả đánh giá cao hơn khả năng thực tế. Bên cạnh đó, một mô hình có độ chính xác tổng thể cao vẫn có thể bỏ sót các nhóm tấn công ít xuất hiện.

Đề tài nghiên cứu phương pháp phân loại tấn công mạng bằng Temporal Convolutional Network kết hợp attention pooling. Dữ liệu đầu vào được xây dựng từ các flow CSV, trong đó mỗi flow cần phân loại được đặt trong ngữ cảnh những flow trước đó đến cùng máy đích. Cách biểu diễn này tạo điều kiện để mô hình khai thác quan hệ giữa các flow, đồng thời giữ được đơn vị đánh giá chung với các phương pháp học máy truyền thống.

Hai bộ dữ liệu CICIDS2017 và CICDDoS2019 được sử dụng cho hai thực nghiệm độc lập. Các baseline gồm Decision Tree, Random Forest, XGBoost, Linear SVM và KNN. Mô hình TCN được triển khai thành ba cấu hình để phân tích lần lượt tác động của trọng số lớp và cơ chế tổng hợp ngữ cảnh bằng attention.

## 2. Mục đích và ý nghĩa của đề tài

### 2.1. Mục đích

Mục đích của đề tài là xây dựng một quy trình thực nghiệm từ khảo sát dữ liệu, tiền xử lý đến huấn luyện và đánh giá mô hình phân loại tấn công. Quy trình cần tạo ra một bộ dữ liệu thu gọn thống nhất cho từng dataset, cho phép baseline và TCN được đánh giá trên cùng các flow đích, nhãn và tập kiểm tra.

Trên nền dữ liệu đó, đề tài thiết kế TCN sử dụng attention pooling có mask kết hợp trạng thái cuối, rồi so sánh với các baseline và các cấu hình TCN đối chứng. Mục tiêu cải thiện được đánh giá chủ yếu bằng Macro-F1, kết hợp độ chính xác, kết quả từng lớp và tỷ lệ cảnh báo nhầm. Phần triển khai xây dựng ứng dụng CSV/Live trên Windows và Linux, lấy dữ liệu train làm tham chiếu trong phạm vi môn học và tách kết quả vận hành chức năng khỏi đánh giá độ chính xác trên mạng thật.

### 2.2. Ý nghĩa

Về phương pháp, đề tài làm rõ mối quan hệ giữa dữ liệu flow riêng lẻ và dữ liệu chuỗi flow trong cùng một bài toán đánh giá. Việc giữ chung tập mẫu đích giúp tránh so sánh các mô hình trên những tập kiểm tra khác nhau. Các cấu hình đối chứng còn cho phép nhận diện phần cải thiện gắn với hàm mất mát và phần thay đổi gắn với attention.

Về thực hành, quy trình tạo ra dữ liệu có thể truy vết, các notebook huấn luyện và bộ kết quả lưu kèm cấu hình. Những thành phần này hỗ trợ việc tái lập thực nghiệm và chuẩn bị chuyển mô hình sang môi trường phát hiện. Kết quả cũng giúp xác định các hạn chế cần giải quyết, đặc biệt là sai khác đặc trưng giữa CSV huấn luyện và extractor trên Linux.

## 3. Đối tượng và phạm vi nghiên cứu

Đối tượng nghiên cứu là các mô hình phân loại có giám sát trên đặc trưng flow và chuỗi flow. Mỗi dataset được thu gọn còn khoảng 200.000 flow, bao gồm train, validation và test. CICIDS2017 được đánh giá trên tập con 10 lớp sau khi loại năm nhãn; CICDDoS2019 được đánh giá trên tập con 12 lớp sau khi loại WebDDoS. Phạm vi EDA vẫn mô tả đầy đủ 15 và 13 nhãn có giá trị của nguồn CSV cục bộ.

Phạm vi kết quả đã hoàn thành gồm phân loại đa lớp ngoại tuyến trên hai benchmark và ứng dụng dự đoán CSV/Live chạy CPU trên Windows và Linux. Capture thật đã được kiểm tra với A2 cho cả hai dataset trên Windows; trên Kali Linux, phiên CICIDS2017/A2 đã hoàn thành toàn luồng. Chuỗi kết thúc tại flow cần dự đoán, đặc trưng được sử dụng sau khi flow hoàn tất; Live có thêm thời gian chờ sắp thứ tự. Kết quả vận hành xác nhận chức năng, chưa đo độ chính xác trên mạng thực hoặc khả năng phát hiện sớm giữa flow.

## 4. Phương pháp thực hiện

Quá trình nghiên cứu được thực hiện theo các bước: khảo sát toàn bộ CSV để nhận diện vấn đề chất lượng; xác định phạm vi nhãn và đặc trưng; xây dựng benchmark có các nhóm flow liên tục; chia tập và fit bộ tiền xử lý chỉ trên train; huấn luyện các baseline; huấn luyện ba cấu hình TCN; cuối cùng tổng hợp và phân tích kết quả đã lưu. Mọi lựa chọn trial và checkpoint đều dựa trên validation. Test được sử dụng để đánh giá cấu hình sau bước lựa chọn.

Nguồn số liệu thực nghiệm là các run FINAL và hai bộ dữ liệu đã hoàn tất tiền xử lý của dự án, được tổng hợp trong [báo cáo EDA](reports/EDA.md), [báo cáo tiền xử lý](reports/preprocess.md) và [báo cáo huấn luyện](reports/Train.md), cập nhật ngày 19/11/2026. Bản v2 đối chiếu các kết quả đã lưu, không chạy lại EDA, tiền xử lý hoặc huấn luyện. Mỗi cấu hình chốt có một seed: baseline dùng 42 trên cả hai bộ; TCN dùng 30 với CICIDS2017 và 42 với CICDDoS2019. Seed sampling/split tương ứng là 30 và 42. Các kết luận được giới hạn theo thiết kế này. Phần triển khai cập nhật riêng đến 22/11/2026 từ tài liệu kiểm thử ứng dụng và log/summary Linux do người triển khai cung cấp; không thay đổi metric huấn luyện.

## 5. Bố cục báo cáo

Chương 1 trình bày cơ sở lý thuyết về dữ liệu lưu lượng, các thuật toán phân loại, TCN và thang đo đánh giá. Chương 2 mô tả bài toán, kiến trúc xử lý dữ liệu và thiết kế các mô hình. Chương 3 trình bày riêng kết quả EDA và kết quả tiền xử lý, sau đó mô tả môi trường huấn luyện, kết quả trên từng dataset và các phân tích so sánh. Phần cuối tổng hợp kết quả đạt được, hạn chế và các nội dung triển khai cần hoàn thiện.

# CHƯƠNG 1 CƠ SỞ LÝ THUYẾT

## 1.1. Bài toán phát hiện tấn công mạng

Trong bài toán phân loại lưu lượng có giám sát, mỗi mẫu được biểu diễn bởi một vector đặc trưng và một nhãn. Nhãn có thể cho biết mẫu thuộc lưu lượng bình thường hoặc một loại tấn công cụ thể. Phân loại đa lớp yêu cầu mô hình không chỉ nhận biết có tấn công mà còn phân biệt được các nhóm hành vi trong phạm vi nhãn đã xác định.

Trong nghiên cứu này, BENIGN đại diện cho lưu lượng bình thường. Các lớp còn lại là các nhãn tấn công của từng dataset. Phạm vi lớp giữa hai bộ khác nhau, vì vậy mô hình và kết quả được xây dựng riêng cho từng bộ. Không lấy điểm số của bài toán CICIDS2017 10 lớp để so trực tiếp với bài toán CICDDoS2019 12 lớp như hai lần đo trên cùng phân bố dữ liệu.

## 1.2. Biểu diễn lưu lượng bằng flow và chuỗi flow

Packet là một đơn vị dữ liệu được truyền qua mạng. Tệp PCAP lưu lại các packet cùng thông tin phục vụ phân tích. Flow là biểu diễn tổng hợp của một nhóm packet thuộc một quá trình giao tiếp, thường dựa trên địa chỉ, cổng, giao thức và các quy tắc thời gian của extractor. Các đặc trưng flow mô tả số packet, số byte, độ dài packet, thời gian tồn tại hoặc khoảng cách giữa các lần truyền.

Một mẫu flow riêng lẻ mô tả đặc điểm của một giao tiếp. Trong khi đó, chuỗi flow đặt flow hiện tại vào một ngữ cảnh gồm nhiều giao tiếp đã quan sát. Chuỗi này không yêu cầu các flow thuộc cùng một kết nối. Với thiết kế của đề tài, điều kiện liên kết chính là cùng capture, cùng máy đích và nằm trong giới hạn thời gian của một block.

Sự phân biệt giữa chuỗi packet và chuỗi flow có ý nghĩa đối với cách diễn giải kết quả. TCN trong đề tài nhận đặc trưng thống kê của từng flow; mô hình không đọc payload hay chuỗi byte của packet. Thứ tự chuỗi cũng phụ thuộc chất lượng timestamp và quy tắc thời gian của CSV nguồn.

## 1.3. Các mô hình baseline

### 1.3.1. Decision Tree và Random Forest

Decision Tree phân tách không gian đặc trưng bằng các điều kiện tại nút cây để đưa mẫu đến một nút lá chứa quyết định phân loại. Độ sâu và số mẫu tối thiểu ở lá ảnh hưởng đến mức chi tiết của các quy tắc. Cây quá phức tạp có thể học sát train, trong khi cây quá đơn giản có thể không biểu diễn được ranh giới cần thiết.

Random Forest tổng hợp dự đoán của nhiều cây, mỗi cây được tạo từ các lựa chọn mẫu và đặc trưng có tính ngẫu nhiên. Trong đề tài, hai mô hình này đóng vai trò đối chứng trên đặc trưng dạng bảng. Việc điều chỉnh độ sâu và trọng số lớp được sử dụng để kiểm soát độ phức tạp và ảnh hưởng của mất cân bằng nhãn.

### 1.3.2. XGBoost

XGBoost xây dựng một tập hợp cây theo quá trình boosting. Các cây được bổ sung để cải thiện hàm mục tiêu qua nhiều vòng cập nhật. Các tham số như độ sâu cây, learning rate, tỷ lệ lấy mẫu và regularization điều chỉnh tốc độ học cùng mức độ phức tạp của bộ phân loại.

Trong thực nghiệm, XGBoost được dùng cho phân loại đa lớp với đầu ra xác suất và dự đoán bằng lớp có xác suất lớn nhất. Validation được sử dụng để dừng sớm quá trình boosting, đồng thời là căn cứ so sánh những trial đã thực hiện.

### 1.3.3. Linear SVM

Linear SVM tìm các ranh giới tuyến tính để phân biệt lớp. Tham số C điều chỉnh mức đánh đổi giữa độ rộng biên phân tách và sai số trên dữ liệu huấn luyện. Do độ lớn các chiều đặc trưng ảnh hưởng đến bài toán tối ưu, dữ liệu được chuẩn hóa trước khi đưa vào mô hình.

Đề tài sử dụng LinearSVC nhằm có một baseline tuyến tính có thể huấn luyện trên toàn bộ tập train. Kết quả của cấu hình này phản ánh khả năng của bộ phân loại tuyến tính đã thử, không đại diện cho toàn bộ các biến thể SVM dùng kernel khác.

### 1.3.4. KNN

KNN dự đoán lớp của mẫu mới từ những mẫu train gần nhất trong không gian đặc trưng. Số láng giềng và cách tính trọng số theo khoảng cách ảnh hưởng trực tiếp đến quyết định phân loại. Chuẩn hóa dữ liệu giúp hạn chế việc một đặc trưng có thang đo lớn chi phối phép đo khoảng cách.

KNN có giai đoạn fit đơn giản nhưng cần so sánh mẫu mới với dữ liệu đã lưu khi dự đoán. Do đó, thời gian fit ngắn không đồng nghĩa chi phí suy luận thấp. Đây là khía cạnh cần xem xét khi đánh giá khả năng ứng dụng của mô hình.

## 1.4. Temporal Convolutional Network

TCN sử dụng các phép tích chập để học biểu diễn chuỗi. Causal convolution bảo đảm đầu ra tại một vị trí không sử dụng phần tử nằm sau vị trí đó. Dilated convolution mở rộng vùng tiếp nhận bằng cách tăng khoảng cách giữa các vị trí lấy mẫu; residual connection hỗ trợ truyền thông tin qua các tầng. Các thành phần này là cơ sở của kiến trúc TCN được mô tả trong nghiên cứu của Bai, Kolter và Koltun [3].

Vùng tiếp nhận cho biết phạm vi đầu vào có thể tác động đến một đầu ra. Khi thiết kế TCN cho cửa sổ flow, vùng tiếp nhận cần bao phủ chiều dài chuỗi được lựa chọn. Đề tài dùng backbone gọn để phù hợp tài nguyên hiện có, đồng thời giữ nguyên backbone giữa các cấu hình đối chứng.

## 1.5. Attention pooling và xử lý chuỗi ngắn

Last state sử dụng biểu diễn tại timestep cuối để phân loại target. Cách đọc này giữ liên hệ trực tiếp với flow cần dự đoán, nhưng quá trình tổng hợp ngữ cảnh phải được thực hiện thông qua backbone. Attention pooling bổ sung một cách đọc khác: mô hình tính điểm cho từng hidden state, chuẩn hóa thành trọng số và tổng hợp các trạng thái theo những trọng số đó.

Trong A2, vector pooled được nối với last state trước tầng phân loại. Thiết kế này cho phép bộ phân loại đồng thời tiếp cận biểu diễn tổng hợp của cửa sổ và biểu diễn tại target. Attention ở đây là phép pooling theo thời gian, không phải khối self-attention của Transformer.

Các target ở đầu block thường chưa có đủ lịch sử. Nếu loại những target này, tập đánh giá TCN sẽ khác baseline. Vì vậy, đề tài giữ chúng bằng left-padding và mask. Padding bổ sung vị trí trống để tensor có cùng kích thước; mask cho biết vị trí nào là flow thật. Mask phải được áp trong quá trình mã hóa và pooling để các vị trí trống không tạo ra tín hiệu phân loại.

## 1.6. Nguyên tắc huấn luyện và đánh giá

### 1.6.1. Chia dữ liệu và phòng tránh rò rỉ

Train được dùng để học tham số; validation phục vụ lựa chọn cấu hình và thời điểm dừng; test dùng để đánh giá sau bước lựa chọn. Các phép biến đổi học từ dữ liệu, chẳng hạn điền thiếu theo median hoặc chuẩn hóa, cần fit trên train rồi áp dụng cho các tập còn lại.

Với dữ liệu có quan hệ thời gian hoặc trùng lặp, chia ngẫu nhiên từng dòng có thể đưa những mẫu rất gần nhau vào nhiều tập. Đề tài giải quyết một phần vấn đề này bằng cách chia nguyên nhóm block/component và kiểm tra fingerprint predictor giữa các split. Biện pháp đó không tự chứng minh tính độc lập về mọi sự kiện mạng, nhưng xác định rõ những dạng giao nhau đã được kiểm soát.

### 1.6.2. Trọng số lớp và dừng sớm

Khi phân bố nhãn lệch, các lớp nhiều mẫu có thể chi phối quá trình tối ưu. Trọng số lớp điều chỉnh đóng góp của từng lớp vào hàm mất mát. Trọng số được tính từ train để tránh đưa thông tin về phân bố nhãn test vào quá trình học.

Early stopping theo dõi kết quả validation qua các epoch hoặc boosting round. Khi tiêu chí không cải thiện trong số lần chờ đã định, quá trình huấn luyện dừng và checkpoint tốt nhất được sử dụng. Giới hạn epoch là mức tối đa, không phải cam kết rằng mọi cấu hình phải chạy đủ số đó.

### 1.6.3. Các chỉ số đánh giá

Precision phản ánh tỷ lệ dự đoán đúng trong các mẫu được gán vào một lớp; recall phản ánh tỷ lệ phát hiện được trong các mẫu thật của lớp đó. F1 cân bằng hai đại lượng. Macro-F1 lấy trung bình F1 theo lớp, còn Weighted-F1 cân theo số mẫu. Accuracy phản ánh tỷ lệ đúng trên toàn bộ test [4].

Macro-F1 được chọn làm tiêu chí chính vì đề tài cần đánh giá cả lớp ít mẫu. Báo cáo đồng thời dùng BENIGN FPR để thể hiện tỷ lệ lưu lượng bình thường bị cảnh báo thành tấn công. Support là số mẫu thật của từng lớp; metric trên lớp ít support cần được diễn giải thận trọng. Định nghĩa chi tiết của các phép đo tuân theo tài liệu đánh giá của scikit-learn [4].

## 1.7. Kết chương

Chương này xác định cơ sở của việc học từ flow và chuỗi flow, giới thiệu các nhóm baseline và giải thích những thành phần được sử dụng trong TCN mở rộng. Các nguyên tắc chia tập, chuẩn hóa, xử lý mất cân bằng và lựa chọn metric là cơ sở để xây dựng thực nghiệm có thể đối chiếu trong chương tiếp theo.

# CHƯƠNG 2 PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG

## 2.1. Phát biểu bài toán và yêu cầu

Với mỗi flow target, hệ thống cần dự đoán một nhãn trong tập lớp đã xác định cho dataset. Baseline nhận vector đặc trưng của target, còn TCN nhận cửa sổ gồm target và tối đa 15 flow trước đó. Nhãn cần dự đoán luôn là nhãn của flow cuối; không gán nhãn cho toàn cửa sổ theo biểu quyết hay theo sự xuất hiện của một flow tấn công.

Yêu cầu đối với dữ liệu là có một benchmark duy nhất cho mỗi dataset, tổng khoảng 200.000 flow trên ba split. Mọi mô hình phải dùng cùng target IDs và nhãn. Các mẫu có lịch sử ngắn phải được giữ trong đánh giá chính. Đầu ra thực nghiệm cần có checkpoint, cấu hình, dự đoán từng mẫu và metric để kiểm tra lại kết quả.

Mục tiêu đánh giá là xác định liệu TCN mở rộng có cải thiện so với các baseline đã chạy hay không. Mức cải thiện phải được kết luận riêng cho mỗi dataset và mỗi metric, không giả định trước rằng mô hình mở rộng sẽ đạt kết quả cao hơn.

## 2.2. Kiến trúc tổng thể của quy trình thực nghiệm

Quy trình ngoại tuyến được tổ chức thành ba khối. Khối dữ liệu thực hiện khảo sát CSV, chuẩn hóa metadata, lựa chọn flow, chia tập và xuất benchmark. Khối huấn luyện đọc benchmark để tạo đầu vào cho từng mô hình. Khối đánh giá tổng hợp metric, dự đoán, confusion matrix và thông tin tài nguyên.

Điểm liên kết giữa các khối là hợp đồng dữ liệu gồm feature schema, label mapping, common targets và manifest. Cách tổ chức này giúp việc thay đổi mô hình không đòi hỏi tạo lại dữ liệu nếu phạm vi đặc trưng, nhãn và split được giữ nguyên. Ngược lại, khi các yếu tố đó thay đổi, kết quả mới phải gắn với benchmark tương ứng để tránh trộn thực nghiệm.

### 2.2.1. Nhánh xử lý và huấn luyện ngoại tuyến

Luồng đã xây dựng là CSV nguồn → kiểm tra chất lượng → chọn block → chia component → fit tiền xử lý trên train → xuất feature và metadata → huấn luyện baseline/TCN → đánh giá. Tại mỗi bước, các quyết định và số lượng mẫu được lưu để truy vết từ kết quả dự đoán về dữ liệu nguồn.

### 2.2.2. Nhánh phát hiện trên Linux

Nhánh triển khai trong `model_depoy` gồm đọc CSV hoặc capture packet, trích xuất flow, áp preprocessor/scaler của dataset, quản lý history theo host đích, suy luận CPU và trả kết quả qua web local. Backend Windows dùng Npcap, Linux dùng libpcap qua ctypes. Ứng dụng đã vận hành trên Kali Linux trong VMware; bằng chứng và giới hạn được trình bày tại mục 3.9, tách khỏi metric benchmark ngoại tuyến.

## 2.3. Dữ liệu và phương pháp khảo sát

### 2.3.1. Nguồn và phạm vi hai dataset

CICIDS2017 và CICDDoS2019 được công bố bởi Canadian Institute for Cybersecurity thuộc University of New Brunswick. Nguồn CICIDS2017 cung cấp PCAP cùng các flow đã gán nhãn; CICDDoS2019 được xây dựng cho nghiên cứu phát hiện và phân loại tấn công DDoS [1], [2]. Báo cáo sử dụng các CSV hiện có trong dự án và thống kê trực tiếp trên nguồn cục bộ, không mặc định rằng nguồn cục bộ bao gồm mọi phần của bản phát hành.

CICIDS2017 có 8 CSV với schema hợp nhất gồm 85 cột và 15 nhãn hợp lệ quan sát được. CICDDoS2019 có 11 CSV, 88 cột và 13 nhãn. Các trường IP, timestamp, cổng, protocol và duration phục vụ kiểm tra metadata và dựng chuỗi. Những trường định danh không được đưa trực tiếp thành predictor.

### 2.3.2. Phương pháp EDA

EDA được thực hiện bằng cách quét toàn bộ CSV theo chunk, tổng hợp số record, phân bố nhãn, dữ liệu thiếu và giá trị vô cực. Các thống kê count và chất lượng được tính trên toàn nguồn đã quét. Các phân tích cần nhiều bộ nhớ như phân vị, tương quan và biểu đồ tổng quan sử dụng mẫu ngẫu nhiên tối đa 200.000 record.

Việc phân biệt thống kê toàn nguồn với thống kê mẫu giúp tránh diễn giải sai quy mô vấn đề. Ví dụ, số điểm ngoại lai trên mẫu không được nhân lên để khẳng định tổng số dòng phải loại. Tương tự, kiểm tra trùng biểu diễn chuỗi trong EDA không được dùng thay cho kiểm tra predictor fingerprint của bước chia tập.

### 2.3.3. Những vấn đề chất lượng cần xử lý

Các vấn đề chính được ghi nhận gồm record rỗng, nhãn hiếm, giá trị thiếu hoặc Inf ở feature tốc độ, duration không hợp lệ và timestamp cần quy tắc diễn giải riêng. Một số flow có duration bằng 0 làm các phép tính tốc độ trở nên không xác định hoặc vô cực. Thiết kế tiền xử lý vì vậy tách lỗi metadata khiến flow không thể dùng khỏi lỗi ở một ô feature có thể điền thiếu.

## 2.4. Thiết kế tiền xử lý và benchmark

### 2.4.1. Phạm vi nhãn

Benchmark chính dùng tập con 10 lớp CICIDS2017 và 12 lớp CICDDoS2019, gồm BENIGN. CICIDS2017 loại Heartbleed, Web Attack - Sql Injection, Infiltration, Web Attack - XSS và Web Attack - Brute Force, tổng 2.227 dòng nguồn. CICDDoS2019 loại WebDDoS với 439 dòng nguồn. Các nhãn bị loại không được đổi thành BENIGN hay OTHER; dữ liệu raw được giữ nguyên.

Căn cứ lựa chọn là support theo flow và số component có thể phân bổ vào ba split. Quyết định phạm vi bổ sung ngày 17/11/2026 được đưa ra sau khi đã xem các thí nghiệm cũ. Vì vậy, không dùng mức thay đổi Macro-F1 giữa benchmark 12/13 lớp cũ và 10/12 lớp mới để kết luận mô hình tiến bộ. Toàn bộ so sánh trong bản v2 dùng các run đã huấn luyện, đánh giá lại trên benchmark mới. Số liệu và lý do từng nhãn được trình bày ở mục 3.3.1.

### 2.4.2. Hợp đồng đặc trưng

Đầu vào có 13 đặc trưng số và 3 chiều one-hot của Protocol, tổng cộng 16 chiều. Các đặc trưng số mô tả duration, cổng, số packet, số byte, độ dài packet trung bình, khoảng thời gian giữa packet và tốc độ flow. Danh sách đầy đủ được trình bày ở Phụ lục A.

IP, Flow ID, Timestamp và Label không được dùng làm predictor. IP và thời gian phục vụ grouping hoặc truy vết. Hai cột SYN Flag Count và ACK Flag Count đã được loại khỏi hợp đồng. Tập đặc trưng hiện đủ phục vụ thực nghiệm ngoại tuyến, nhưng tính tương thích với extractor Linux chưa được xác nhận hoàn chỉnh. Việc giữ 16 chiều trong train không tự chứng minh rằng extractor khi triển khai tái lập đúng 16 chiều cùng ngữ nghĩa.

### 2.4.3. Làm sạch và fit các phép biến đổi

Record rỗng được bỏ và ghi nhận riêng. Nhãn được chuẩn hóa theo bảng mapping trước khi áp dụng phạm vi lớp. Những dòng có metadata không hợp lệ, chẳng hạn timestamp không parse được, IP sai hoặc duration âm/không hữu hạn, được cách ly theo lý do. Duration bằng 0 vẫn được giữ.

Đối với feature số, missing, lỗi parse, Inf, overflow float32 hoặc giá trị cổng không hợp lệ được chuyển thành missing theo quy tắc của pipeline. Dòng không bị xóa toàn bộ chỉ vì một feature tốc độ vô cực. Median imputation và bộ mã hóa Protocol được fit sau khi split đã được khóa, chỉ bằng các train target.

Feature xuất ra được điền thiếu và mã hóa nhưng chưa scale. DT, RF và XGBoost sử dụng biểu diễn này. SVM/KNN fit StandardScaler trong pipeline trên train. TCN fit scaler trên từng flow train duy nhất, sau đó mới dựng các cửa sổ; một flow được lặp trong nhiều history không làm tăng số lần đóng góp khi fit scaler. Validation và test chỉ được transform.

### 2.4.4. Quy tắc thời gian và dựng block

CICIDS2017 dùng quy tắc parse ngày/tháng/năm trong khoảng 03–07/07/2017; các giờ 1–5 được giả định tương ứng 13–17, còn giờ 8–12 được giữ. CICDDoS2019 giữ ngày ISO 2018-12-01 theo CSV cục bộ. Những quy tắc này là quyết định xử lý của dự án đối với dữ liệu đang có, không phải khẳng định mọi timestamp nguồn đã được phục hồi chính xác từ PCAP.

Flow được sắp xếp trong capture và máy đích theo thời điểm kết thúc ước tính từ timestamp cộng duration. Khi hòa thời gian, source hash và record index được dùng để tạo thứ tự xác định. Các timestamp có độ phân giải hạn chế khiến thứ tự này chỉ là xấp xỉ; causal convolution trong mô hình không thể khắc phục một thứ tự đầu vào chưa hoàn toàn chính xác.

Block được tạo từ các flow cùng capture và máy đích. Block mới bắt đầu khi block trước đã có đủ 64 flow, gap giữa hai flow vượt 120 giây hoặc span vượt 600 giây. Nhãn không được dùng để cắt block. Nhờ vậy chuỗi vẫn biểu diễn một đoạn hoạt động liên tục theo quy tắc dữ liệu đã công bố.

### 2.4.5. Chọn mẫu và chia tập

Ngân sách khởi đầu cho BENIGN tối đa là một phần tư tổng mục tiêu. Phần còn lại được phân bổ theo căn bậc hai tần suất lớp có giới hạn bởi số flow sẵn có. Phương pháp này giúp tăng khả năng giữ các lớp ít mẫu trong một benchmark thu gọn, nhưng không bảo toàn phân bố nhãn tự nhiên của raw.

Pipeline chọn nguyên block và không cắt những dòng cuối để ép đúng 200.000. Sau đó, các block có predictor fingerprint giống nhau được nối thành component. Mỗi component được đưa trọn vào một split, với tỷ lệ mục tiêu 70% train, 15% validation và 15% test. Cách chia tránh việc fingerprint predictor và component cùng xuất hiện ở nhiều split.

Đây là thiết kế benchmark theo nhóm trong phạm vi capture. Nó chưa phải thử nghiệm giữ riêng ngày mới, host mới hoặc sự kiện mới cho test. Khả năng mô hình nhận diện trên môi trường chưa gặp cần được đánh giá bằng một thiết kế khác.

### 2.4.6. Xây dựng cửa sổ và common targets

Mỗi flow đã chọn có đúng một target và một cửa sổ kết thúc tại flow đó. History chỉ lấy từ các flow đã lưu trong benchmark, cùng block và cùng split, tối đa 16 flow tính cả target. Không bổ sung lịch sử từ raw ngoài tập đã chọn.

Nếu một target chỉ có m flow thật với m nhỏ hơn 16, phần đầu cửa sổ được pad bằng zero sau scaling. Mask phân biệt m vị trí hợp lệ với phần trống. Như vậy baseline nhận vector 16 chiều và TCN nhận tensor 16 đặc trưng × 16 timestep, nhưng cả hai đều dự đoán cho cùng một target ID và nhãn. Thiết kế giữ được tập đánh giá chung trong cả giai đoạn thiếu lịch sử.

### 2.4.7. Tổ chức lưu trữ và kiểm tra dữ liệu

Feature được chia thành các `.npy` shard dạng float32. Metadata CSV lưu các thông tin tương ứng; manifest SQLite lưu quan hệ giữa flow, block, split và history. `common_targets.csv` xác định tập target chung; schema và label mapping mô tả cách hiểu feature/nhãn. Định danh nguồn và checksum giúp phát hiện thay đổi dữ liệu giữa các giai đoạn.

Để giảm dung lượng tạm, index toàn nguồn chủ yếu lưu metadata, sử dụng ID cho host và capture. Feature và fingerprint được đọc/tính cho các flow đã chọn trong lượt sau. Bộ dữ liệu không lưu sẵn một bản tensor lớn lặp mọi history; notebook dựng cửa sổ từ feature và manifest khi cần.

Trước khi huấn luyện, pipeline kiểm tra số target, support lớp, phạm vi fit transformer, vị trí xuất shard và các ràng buộc history. Marker hoàn tất ngoại tuyến chỉ được ghi khi các kiểm tra đạt. Thư mục `current/` cung cấp đường dẫn ổn định cho notebook, còn source run ID và hash vẫn được giữ để truy vết.

## 2.5. Thiết kế các mô hình baseline

### 2.5.1. Đầu vào và lựa chọn cấu hình

Mỗi baseline sử dụng toàn bộ train targets với seed 42. Trial được chọn bằng validation Macro-F1 cao nhất; nếu bằng nhau giữ trial đầu. Sau validation thành công, checkpoint đã chọn được dùng để đánh giá test, không gộp validation vào train để fit lại. Các dự đoán test được lưu kèm target ID để đối chiếu giữa mô hình.

### 2.5.2. Cấu hình thực nghiệm

*Bảng 2.1. Không gian cấu hình của năm baseline*

| Mô hình | Không gian cấu hình | Xử lý đặc trưng và mất cân bằng |
| --- | --- | --- |
| DT | max_depth 20 hoặc 11; min_samples_leaf 5 | Không scale; class_weight balanced |
| RF | 200 cây; max_depth 10/5 ở CICIDS2017, 20/10 ở CICDDoS2019; min_samples_leaf 5; max_features sqrt | Không scale; balanced_subsample |
| XGBoost | Tối đa 1.000 round; max_depth 6 hoặc 3; learning_rate 0,05 | Không scale; sample weight balanced từ train |
| Linear SVM | C 0,1; max_iter 20.000; tol 0,001 | StandardScaler; class_weight balanced |
| KNN | k bằng 5 hoặc 11; trọng số distance; p bằng 2 | StandardScaler; tìm kiếm brute |

Với XGBoost, subsample và colsample_bytree cùng bằng 0,7; min_child_weight bằng 5 và reg_lambda bằng 5. Mô hình chạy hist trên CPU, sử dụng mục tiêu multi:softprob. Early stopping theo validation mlogloss không trọng số, chờ 50 round. Sau bước chọn round, các trial được đối chiếu bằng Macro-F1. Vì vậy, booster được giữ không nhất thiết là round có Macro-F1 cao nhất trong toàn quá trình.

### 2.5.3. Lưu kết quả

Mỗi run lưu cấu hình, các trial, metadata của mô hình chọn, môi trường, tham chiếu dữ liệu và trạng thái hoàn tất. Kết quả validation/test gồm metric tổng hợp, metric từng lớp, confusion matrix và dự đoán từng target. Cấu trúc lưu thống nhất giúp việc tổng hợp dựa trên artifact thay vì ghi lại thủ công các số trên màn hình notebook.

## 2.6. Thiết kế ba cấu hình TCN

### 2.6.1. Backbone và đầu vào

TCN nhận tensor theo thứ tự batch × feature × timestep, tương ứng B × 16 × 16, cùng mask B × 16. Projection Conv1d kernel 1 chuyển 16 feature sang C channel; ba residual block tiếp theo dùng dilation 1, 2 và 4. Mỗi block có hai causal convolution kernel 3, ReLU và dropout. Trong các run hiện tại, C bằng 64 ở CICIDS2017 và 32 ở CICDDoS2019.

Vùng tiếp nhận lý thuyết là 1 + 2 × (3 − 1) × (1 + 2 + 4) = 29 timestep, bao phủ cửa sổ 16 flow. Padding của convolution chỉ nằm bên trái. Mask được áp vào input, projection và sau từng convolution/residual để token đệm không tạo tín hiệu qua bias hoặc lan sang token thật.

### 2.6.2. A0 sử dụng last state và CE

A0 lấy hidden state C chiều tại timestep cuối, đưa qua tầng tuyến tính để tạo logits cho K lớp. Hàm mất mát CrossEntropy không dùng trọng số lớp. Đây là cấu hình TCN cơ sở, dùng làm mốc so sánh khi bổ sung weighting và attention pooling.

### 2.6.3. A1 sử dụng last state và weighted CE

A1 giữ nguyên backbone và readout của A0, thay CE bằng weighted CE. Với n_c target train của lớp c, đặt u_c = 1/sqrt(n_c), sau đó w_c = min(u_c/mean(u), 10). Trong mỗi batch, tổng loss có trọng số được chia cho tổng trọng số nhãn của các target xuất hiện. Trọng số không được tính lại từ validation/test.

Trọng số thực tế ở CICIDS2017 nằm trong khoảng 0,4317–2,1764, ở CICDDoS2019 là 0,5010–1,6920; không lớp nào chạm giới hạn 10. Cơ chế này tăng ảnh hưởng của lớp ít target khi tối ưu, nhưng hiệu quả phải được kiểm tra bằng validation và kết quả từng lớp.

### 2.6.4. A2 kết hợp masked attention pooling và last state

A2 dùng weighted CE giống A1. Hidden states đi qua Conv1d kernel 1 → Tanh → Conv1d kernel 1 để tạo điểm số theo timestep. Điểm của padding được gán âm vô cực trước softmax. Tổng hidden state có trọng số attention tạo pooled vector C chiều; nối với last state thành vector 2C chiều trước tầng phân loại.

Đối chiếu A2 với A1 đánh giá attention pooling kèm head nối có nhiều tham số hơn. Thiết kế hiện tại chưa tách riêng tác động pooling khỏi tác động tăng kích thước head. Attention là phép tổng hợp theo thời gian, không phải self-attention của Transformer.

### 2.6.5. Huấn luyện và chọn checkpoint

Các thông số thực chạy được khóa theo từng dataset; trong mỗi dataset, A0/A1/A2 dùng chung backbone, scaler, target IDs, seed và ngân sách tối đa.

*Bảng 2.2. Thiết lập tối ưu của các run TCN hiện tại*

| Tham số | CICIDS2017 | CICDDoS2019 |
| --- | --- | --- |
| Channels / dropout | 64 / 0,25 | 32 / 0,40 |
| Optimizer | AdamW | AdamW |
| Learning rate ban đầu | 0,001 | 0,0005 |
| Weight decay | 0,0001 | 0,01 |
| Batch size / clipping norm | 256 / 1,0 | 256 / 1,0 |
| Epoch tối đa / patience | 60 / 20 | 60 / 10 |
| Seed A0/A1/A2 | 30 | 42 |
| Scheduler | Tắt | ReduceLROnPlateau theo validation Macro-F1 |
| Scheduler factor / patience / min LR | Không áp dụng | 0,5 / 4 / 0,00001 |

Train chỉ shuffle thứ tự target, giữ nguyên timestep và giữ batch cuối. Seed được reset trước mỗi model và sau khởi tạo. Sau mỗi epoch, validation được đánh giá ở chế độ eval; checkpoint chỉ thay khi Macro-F1 tăng, bằng điểm giữ checkpoint trước. Scheduler CICDDoS2019 dùng threshold tuyệt đối 0,0001. Run dừng theo patience hoặc đạt 60 epoch, sau đó nạp lại checkpoint tốt nhất để kiểm tra save/load và đánh giá test tại cell riêng.

### 2.6.6. Thiết kế phân tích đối chứng

Ba đối chiếu là A1−A0 cho weighting, A2−A1 cho attention pooling kết hợp head và A2−A0 cho tổng thay đổi. Kết quả được báo riêng trên validation và test. Hai dataset có siêu tham số khác nhau; baseline và TCN CICIDS2017 còn khác seed, nên so sánh phản ánh các cấu hình đã chạy, chưa tách hoàn toàn tác động kiến trúc khỏi mọi yếu tố huấn luyện.

## 2.7. Thiết kế detector trên Linux

### 2.7.1. Kiểm chứng extractor và hợp đồng đặc trưng

Ứng dụng sử dụng contract `legacy-captured-tail-v1`, tạo 13 feature số và Protocol từ Ethernet IPv4 TCP/UDP liên quan IPv4 của interface được chọn. Không capture promiscuous, không hỗ trợ Linux `any`, loopback, IPv6 hoặc monitor mode. Packet fragment, lỗi hoặc ngoài phạm vi được bỏ qua có thống kê. Với quy mô môn học, dữ liệu train được chấp nhận làm dữ liệu tham chiếu; đối chiếu đầy đủ PCAP–CSV không phải điều kiện mở Live. Kiểm thử fixture và pipeline kiểm tra tính nhất quán của chương trình, chưa chứng minh feature tái lập đúng toàn bộ CSV train.

### 2.7.2. Đóng gói model và các thành phần tiền xử lý

Gói ZIP chứa mã ứng dụng, giao diện, launcher, requirements, tài liệu, fixture/test và hai bundle với A0/A1/A2. Mỗi bundle giữ checkpoint, preprocessor, scaler, schema, mapping, cấu hình cửa sổ và manifest SHA256; không huấn luyện hoặc fit lại khi deploy. Gói không mang theo `.venv`, driver, dữ liệu train hoặc runtime. Máy đích chuẩn bị Python/thư viện và backend capture; ứng dụng không tự cài đặt, cấp quyền hoặc sửa cấu hình mạng.

### 2.7.3. Quản lý lịch sử flow và trạng thái host

History được giữ xuyên suốt phiên theo ngày UTC và host đích, với L=16, gap=120 giây, horizon=600 giây và block=64. History ngắn được left-padding cùng mask; không cần đợi đủ 16 flow. Flow engine giữ timeout 120 giây, bộ đệm sắp thứ tự packet 1 giây và watermark flow 121 giây. Flow quá muộn để đưa vào thứ tự đã phát bị loại, không sửa dự đoán cũ.

### 2.7.4. Suy luận và ghi log cảnh báo

Web nghe localhost, có các chế độ CSV, Live và Lịch sử Live. Mỗi lần chỉ chạy một job CSV hoặc một phiên Live; dataset, model và interface được chọn trước phiên. Live cập nhật kết quả khi flow đủ điều kiện, không đợi Stop. Bộ lọc IP nguồn, IP đích và nhãn kết hợp AND; bảng Live giữ 2.000 kết quả gần nhất, lịch sử đọc file đầy đủ và phân trang không bị giới hạn tổng 2.000 dòng. Nhãn và score là đầu ra model, chưa phải ground truth hoặc độ tin cậy đã hiệu chuẩn.

Các file phiên gồm `flows.csv`, `predictions.csv`, `rejected_flows.csv`, `health.jsonl` và `summary.json`, nằm dưới `runtime/live/<YYYYMMDD-mã>/`; kết quả CSV nằm dưới `runtime/jobs/`. Stop đóng capture, drain queue, flush flow và hoàn tất ghi kết quả. Ứng dụng không lưu payload/PCAP live, không tự tạo kết nối Internet hoặc chặn traffic.

### 2.7.5. Xử lý lỗi và giám sát tài nguyên

Queue/reorder được giới hạn 32 MiB và state/flow chờ theo giới hạn hiện tại 10.000. Drops backend, packet lỗi/muộn, flow thiếu hoặc sai feature và quá tải có thể bỏ qua được ghi nhận theo nguyên nhân; phiên tiếp tục dự đoán flow hợp lệ và mang chất lượng `degraded`. Không xóa flow đang mở hoặc reset history chỉ vì drops. Lỗi capture, model/preprocessing, đĩa hoặc lỗi nội bộ không xác định vẫn dừng có kiểm soát. Trạng thái chạy và chất lượng dữ liệu tách biệt: Stop sạch có thể là `completed` nhưng `complete=false` và `session_quality=degraded`.

## 2.8. Tổ chức chương trình đã xây dựng

Mã chương trình được chia theo nhiệm vụ để tách xử lý dữ liệu khỏi huấn luyện. Điểm vào preprocess nằm tại `src/preprocess.py`; các thành phần xử lý benchmark nằm trong `src/preprocessing/`. Hai nhóm notebook baseline và TCN đọc cùng dữ liệu đã xuất nhưng tạo representation phù hợp với từng mô hình.

*Bảng 2.3. Các thành phần chương trình phục vụ thực nghiệm*

| Thành phần | Vai trò |
| --- | --- |
| `src/preprocess.py` và `src/preprocessing/` | Tạo benchmark, chia tập, feature và manifest |
| `src/baseline/benchmark_data.py` | Đọc dữ liệu benchmark cho baseline |
| `src/baseline/metrics.py` | Tính metric và confusion matrix thống nhất |
| `src/baseline/artifacts.py` | Quản lý lưu cấu hình và kết quả |
| `notebooks/baseline/` | Huấn luyện năm baseline cho từng dataset |
| `notebooks/TCN/` | Chuẩn bị chuỗi, huấn luyện và đánh giá A0/A1/A2 |
| `data/processed/<dataset>/current/` | Đường dẫn benchmark đang sử dụng |
| `artifacts/baseline/` và `artifacts/tcn/` | Checkpoint, cấu hình, dự đoán và metric |
| `model_depoy/` | Ứng dụng CSV/Live, bundle đóng gói, web local, lịch sử và hướng dẫn Windows/Linux |

Mỗi dataset có notebook TCN riêng, trong đó ba cấu hình được huấn luyện bằng ba cell độc lập và dùng chung các hàm xử lý. Notebook không phụ thuộc những script ghi chú trong thư mục riêng của dự án để thực hiện huấn luyện.

## 2.9. Kết chương

Thiết kế được xây dựng quanh một benchmark duy nhất cho mỗi dataset và một tập target chung giữa các mô hình. Các lựa chọn về block, component, history và mask phục vụ đồng thời việc bảo toàn ngữ cảnh và kiểm soát các dạng giao nhau đã xác định giữa split. Ba cấu hình TCN giữ phần lớn thành phần chung để hỗ trợ phân tích ảnh hưởng của loss và readout trong kết quả thực nghiệm.

# CHƯƠNG 3 TRIỂN KHAI VÀ ĐÁNH GIÁ KẾT QUẢ

## 3.1. Môi trường thực nghiệm

*Bảng 3.1. Môi trường của các nhóm run huấn luyện*

| Nhóm run | Môi trường được lưu |
| --- | --- |
| Baseline CICIDS2017 | Windows 11; CPU AMD, 16 logical CPU; RAM khoảng 23,31 GiB; Python 3.14.4 |
| Baseline CICDDoS2019 | Windows 11; CPU Intel, 12 logical CPU; RAM khoảng 15,65 GiB; Python 3.13.14 |
| TCN cả hai dataset | Windows 11; CPU Intel, 12 logical CPU; RAM khoảng 15,65 GiB; Python 3.13.14; RTX 2050; PyTorch 2.11.0+cu128, CUDA runtime 12.8 |

Các environment lưu NumPy 2.5.4, pandas 3.0.6, scikit-learn 1.9.1 và XGBoost 3.4.1. Baseline chạy CPU; TCN chạy GPU RTX 2050 với PyTorch 2.11.0+cu128 và CUDA runtime 12.8. RF/XGBoost dùng 4 luồng, KNN 2 luồng; DT/LinearSVC 1 luồng. TCN dùng 2 CPU thread cùng GPU.

Baseline CICIDS2017 và TCN chạy trên máy/môi trường khác nhau. Các thời gian trong báo cáo chỉ mô tả chi phí của run tương ứng; chưa phải phép đo tốc độ công bằng trên cùng phần cứng và cùng phạm vi xử lý.

## 3.2. Kết quả EDA

### 3.2.1. Phạm vi khảo sát và ý nghĩa các thống kê

EDA quét toàn bộ 8 CSV CICIDS2017 và 11 CSV CICDDoS2019, đọc lần lượt 3.119.345 và 50.063.112 record. CICIDS2017 dùng encoding cp1252, chunk 50.000 record; CICDDoS2019 dùng chunk 100.000 record. Mỗi bộ giữ mẫu ngẫu nhiên tổng quan tối đa 200.000 record với seed 42 và mẫu phân tầng tối đa 2.000 record/nhãn. Mẫu theo nhãn dùng luồng ngẫu nhiên riêng với seed 43.

Số file, số record, nhãn, missing, Inf và giá trị âm là thống kê toàn nguồn đã quét. Count hữu hạn, mean, std, min và max cũng được tổng hợp streaming trên toàn nguồn; std dùng ddof=1. Các phân vị, Pearson, ngoại lai và hình tổng quan tính trên mẫu. Thống kê theo lớp tính trên mẫu phân tầng, có thể giữ toàn bộ lớp nhỏ. Mẫu EDA 200.000 record phục vụ khảo sát; benchmark gần 200.000 target được tạo ở giai đoạn sau có mục đích và thành phần khác.

Nguồn số liệu của mục này là [báo cáo tổng hợp EDA](reports/EDA.md), các bảng và hình dưới `reports/<dataset>/eda/all/`. Các kết luận chỉ áp dụng cho CSV cục bộ đã quét, không mặc định bao phủ toàn bộ bản phát hành dataset.

*Bảng 3.2. Tổng quan hai nguồn dữ liệu trong khảo sát EDA*

| Tiêu chí | CICDDoS2019 | CICIDS2017 |
| --- | --- | --- |
| Số CSV | 11 | 8 |
| Record đã quét | 50.063.112 | 3.119.345 |
| Dung lượng CSV trên đĩa | 22.310.877.833 byte ≈ 20,779 GiB | 1.203.105.382 byte ≈ 1,120 GiB |
| Số cột schema | 88 | 85 |
| Kiểu cột trong schema | 82 numeric; 5 string; 1 numeric/string | 80 numeric; 5 numeric/string |
| Trường trong thống kê số, chưa phải predictor cuối | 81 | 80 |
| Nhãn có giá trị | 13 = BENIGN + 12 loại tấn công | 15 = BENIGN + 14 loại tấn công |
| Thiếu nhãn | 0 | 288.602 (9,2520% record) |
| Record có nhãn | 50.063.112 | 2.830.743 |
| BENIGN | 56.863 (0,1136%) | 2.273.097 (72,8710% raw; 80,3004% phần có nhãn) |
| ATTACK từ các nhãn đã ghi nhận | 50.006.249 (99,8864%) | 557.646 (17,8770% raw; 19,6996% phần có nhãn) |
| Lớp lớn nhất | TFTP: 20.082.580 | BENIGN: 2.273.097 |
| Lớp nhỏ nhất có nhãn | WebDDoS: 439 | Heartbleed: 11 |
| Tỷ số lớp lớn nhất/nhỏ nhất | 45.746,20 lần | 206.645,18 lần |
| Dòng trùng theo EDA | 0 | 288.804 (≈ 9,2585% raw) |
| Trùng bổ sung khi gộp file | 0 | 0 |
| Cột hằng trên giá trị hữu hạn | 12 | 8 |
| Ô thiếu trên toàn schema | 249.024 | 24.532.528 |
| Ô thiếu trong các trường số ở label_quality | 249.024 trên 81 trường | 23.089.518 trên 80 trường |
| Ô +inf; không ghi nhận −inf | 2.477.448 trên 2 cột | 4.376 trên 2 cột |
| Ô số âm hữu hạn | 122.301.922 trên 6 cột | 2.446.321 trên 13 cột |
| Mẫu tổng quan | 200.000 (≈ 0,3995% raw) | 200.000 (≈ 6,4116% raw) |
| Mẫu phân tầng tổng cộng, gồm nhóm thiếu nhãn nếu có | 24.439 | 24.193 |
| Số giá trị hữu hạn để tính quantile Flow Duration | 200.000 | 181.561 |
| Số giá trị hữu hạn để tính quantile hai trường tốc độ | 194.512 | 181.407 |

CICDDoS2019 lớn hơn khoảng 16,05 lần về số record. Schema 85/88 cột bao gồm metadata và Label; không phải số predictor cuối. CICDDoS2019 có thêm `Unnamed: 0`, `SimillarHTTP` và `Inbound`; CICIDS2017 có năm trường metadata/nhãn bị ghi kiểu numeric/string qua các chunk, không có nghĩa IP, Timestamp hay Label là biến số cho mô hình.

### 3.2.2. Phân bố nhãn và mức mất cân bằng

CICIDS2017 có 15 nhãn có giá trị và một nhóm thiếu nhãn; CICDDoS2019 có 13 nhãn, không thiếu Label. Các nhãn bị loại khỏi benchmark vẫn được giữ trong EDA để mô tả đầy đủ nguồn. Với CICIDS2017, cần phân biệt mẫu số toàn raw 3.119.345 với 2.830.743 record có nhãn. Nhóm `<MISSING>` không phải lớp tấn công thứ 16.

*Bảng 3.3. Phân bố toàn bộ nhãn nguồn CICIDS2017 trước tiền xử lý*

| Nhãn/nhóm | Số dòng | % toàn raw | % phần có nhãn |
| --- | --- | --- | --- |
| BENIGN | 2.273.097 | 72,870971% | 80,300366% |
| `<MISSING>` | 288.602 | 9,252006% | Không áp dụng |
| DoS Hulk | 231.073 | 7,407741% | 8,162981% |
| PortScan | 158.930 | 5,094980% | 5,614427% |
| DDoS | 128.027 | 4,104291% | 4,522735% |
| DoS GoldenEye | 10.293 | 0,329973% | 0,363615% |
| FTP-Patator | 7.938 | 0,254477% | 0,280421% |
| SSH-Patator | 5.897 | 0,189046% | 0,208320% |
| DoS slowloris | 5.796 | 0,185808% | 0,204752% |
| DoS Slowhttptest | 5.499 | 0,176287% | 0,194260% |
| Bot | 1.966 | 0,063026% | 0,069452% |
| Web Attack – Brute Force | 1.507 | 0,048311% | 0,053237% |
| Web Attack – XSS | 652 | 0,020902% | 0,023033% |
| Infiltration | 36 | 0,001154% | 0,001272% |
| Web Attack – Sql Injection | 21 | 0,000673% | 0,000742% |
| Heartbleed | 11 | 0,000353% | 0,000389% |

*Bảng 3.4. Phân bố toàn bộ nhãn nguồn CICDDoS2019 trước tiền xử lý*

| Nhãn | Số dòng | Tỷ lệ toàn tập |
| --- | --- | --- |
| TFTP | 20.082.580 | 40,114526% |
| DrDoS_SNMP | 5.159.870 | 10,306730% |
| DrDoS_DNS | 5.071.011 | 10,129236% |
| DrDoS_MSSQL | 4.522.492 | 9,033581% |
| DrDoS_NetBIOS | 4.093.279 | 8,176238% |
| DrDoS_UDP | 3.134.645 | 6,261387% |
| DrDoS_SSDP | 2.610.611 | 5,214640% |
| DrDoS_LDAP | 2.179.930 | 4,354364% |
| Syn | 1.582.289 | 3,160589% |
| DrDoS_NTP | 1.202.642 | 2,402252% |
| UDP-lag | 366.461 | 0,731998% |
| BENIGN | 56.863 | 0,113583% |
| WebDDoS | 439 | 0,000877% |

![Phân bố nhãn CICIDS2017 trên toàn bộ record quét, gồm nhóm thiếu nhãn.](../reports/cicids2017/eda/all/figures/labels.png)

*Hình 3.1. Phân bố nhãn CICIDS2017 trên toàn bộ record quét, gồm nhóm thiếu nhãn.*

![Phân bố nhãn CICDDoS2019 trên toàn bộ record quét.](../reports/cicddos2019/eda/all/figures/labels.png)

*Hình 3.2. Phân bố nhãn CICDDoS2019 trên toàn bộ record quét.*

BENIGN chiếm 72,8710% raw CICIDS2017 nhưng 80,3004% phần có nhãn; các nhãn tấn công có 557.646 record, chiếm 19,6996% phần có nhãn. Ba lớp BENIGN, DoS Hulk và PortScan chiếm 94,0778% phần có nhãn. Tỷ số lớp lớn nhất/nhỏ nhất khoảng 206.645 lần; Heartbleed chỉ có 11 flow, Sql Injection 21 và Infiltration 36.

Ngược lại, CICDDoS2019 có ATTACK chiếm 99,8864%, BENIGN chỉ 0,1136%. Ba lớp TFTP, DrDoS_SNMP và DrDoS_DNS chiếm 60,5505% toàn nguồn. TFTP có hơn 20 triệu flow, trong khi WebDDoS chỉ 439; tỷ số khoảng 45.746 lần. Vì vậy, mất cân bằng nhị phân và mất cân bằng giữa các loại tấn công là hai vấn đề riêng.

Mốc dự đoán cố định minh họa nguy cơ đọc Accuracy đơn lẻ: luôn dự đoán BENIGN trên phần có nhãn CICIDS2017 đã đạt 80,3004% Accuracy nhưng recall tấn công bằng 0; luôn dự đoán ATTACK trên CICDDoS2019 đạt 99,8864% nhưng FPR BENIGN bằng 100%. Đây là phép tính từ phân bố raw, không phải kết quả mô hình hoặc metric benchmark. Macro-F1, metric từng lớp và FPR cần được xem cùng Accuracy.

### 3.2.3. Độ phủ của mẫu EDA đối với các lớp hiếm

Mẫu tổng quan chỉ chiếm khoảng 6,4116% raw CICIDS2017 và 0,3995% raw CICDDoS2019. Trên CICIDS2017, Heartbleed và Sql Injection không xuất hiện trong mẫu 200.000 record; Infiltration chỉ có một record. Trên CICDDoS2019, mẫu tổng quan có 204 BENIGN và 3 WebDDoS. Vì vậy, hình tổng quan hoặc pairplot không đủ mô tả riêng lớp hiếm.

Mẫu phân tầng khắc phục một phần giới hạn quan sát: CICIDS2017 có tổng 24.193 record, trong đó 2.000 thuộc nhóm thiếu nhãn, còn phần có nhãn là 22.193; CICDDoS2019 có 24.439 record, gồm toàn bộ 439 WebDDoS và 2.000 record cho mỗi lớp còn lại. Phân tầng giúp so sánh đặc trưng theo nhãn nhưng không tạo thêm capture hoặc sự kiện độc lập. Boxplot ATTACK gộp từ mẫu này là hỗn hợp theo thiết kế lấy mẫu, không biểu diễn tỷ lệ traffic tự nhiên.

### 3.2.4. Thiếu dữ liệu và các trường tốc độ không hữu hạn

Khối thiếu dữ liệu CICIDS2017 có cấu trúc: 288.602 record thiếu Label đồng thời không có giá trị hữu hạn ở cả 80 trường số. Tổng missing ở 80 trường số là 23.089.518 ô; riêng khối này đóng góp 288.602 × 80 = 23.088.160 ô. Phần còn lại chỉ là 1.358 missing ở Flow Bytes/s, gồm BENIGN 409 và DoS Hulk 949. Tổng missing toàn schema 85 cột là 24.532.528 ô; chênh 1.443.010 ô so với thống kê số bằng 5 × 288.602 của năm trường phi số.

EDA xác nhận cấu trúc thiếu theo nhãn, chưa xác định đầy đủ nguyên nhân và giao theo row ID. Kết quả preprocess sau đó ghi nhận bỏ 288.602 record toàn rỗng. Không impute Label hoặc tạo feature giả để biến nhóm thiếu này thành dữ liệu học có giám sát; cũng không suy nhóm thiếu thuộc file nào chỉ từ hai số đếm bằng nhau.

*Bảng 3.5. Missing và Inf ở hai trường tốc độ trên dữ liệu nguồn*

| Dataset | Feature | Missing toàn raw | +Inf | −Inf | Count hữu hạn |
| --- | --- | ---: | ---: | ---: | ---: |
| CICIDS2017 | Flow Bytes/s | 289.960 | 1.509 | 0 | 2.827.876 |
| CICIDS2017 | Flow Packets/s | 288.602 | 2.867 | 0 | 2.827.876 |
| CICDDoS2019 | Flow Bytes/s | 249.024 | 1.114.212 | 0 | 48.699.876 |
| CICDDoS2019 | Flow Packets/s | 0 | 1.363.236 | 0 | 48.699.876 |

Sau khi chỉ xét phần có nhãn CICIDS2017, mỗi cột tốc độ còn 2.867 giá trị không hữu hạn, khoảng 0,1013% trên 2.830.743 record. Trên CICDDoS2019, tỷ lệ này là 2,7230% cho mỗi cột. Missing/Inf khác nhau theo lớp: tỷ lệ Flow Bytes/s không hữu hạn ở Syn là 12,7857%, UDP-lag 9,9279%, trong khi BENIGN là 0,7703%. Xóa mọi flow có ô lỗi có thể làm lệch thêm phân bố lớp.

Hai cột có count lỗi tương ứng bằng nhau, phù hợp với giả thuyết các phép tính tốc độ chịu ảnh hưởng của duration bằng 0. Tuy vậy, count bằng nhau chưa xác nhận cùng tập dòng lỗi. Tổng 4.376 ô +Inf của CICIDS2017 hay 2.477.448 ô của CICDDoS2019 không được diễn giải thành số flow duy nhất bị ảnh hưởng. Pipeline thực hiện Inf → missing và median imputation trên train, không thay Inf bằng số rất lớn tùy ý.

### 3.2.5. Giá trị âm, sentinel và sai miền

EDA đếm 2.446.321 ô âm hữu hạn trên 13 feature CICIDS2017 và 122.301.922 ô trên 6 feature CICDDoS2019. Số ô lớn hơn số dòng ở CICDDoS2019 vì nhiều cột có thể cùng âm trong một flow. Các nhóm có bản chất khác nhau cần được phân biệt.

*Bảng 3.6. Một số giá trị âm và vấn đề miền được ghi nhận trong EDA*

| Dataset | Feature | Số ô âm | Min toàn nguồn | Nhận xét |
| --- | --- | ---: | ---: | --- |
| CICIDS2017 | Flow Duration | 115 | −13 | Vi phạm miền thời gian; preprocess cách ly duration không hợp lệ |
| CICIDS2017 | Flow IAT Min | 2.891 | −14 | Cần kiểm chứng quy tắc thời gian/extractor |
| CICIDS2017 | Init_Win_bytes_backward | 1.441.552 | −1 | Khoảng 50,9249% phần có nhãn; có khả năng sentinel |
| CICIDS2017 | Fwd Header Length | 35 | −32.212.234.632 | Độ dài âm lớn, cần kiểm toán nguồn |
| CICDDoS2019 | Init_Win_bytes_backward | 49.748.607 | −1 | Khoảng 99,3718% raw; không thể xử lý bằng xóa mọi dòng âm |
| CICDDoS2019 | Init_Win_bytes_forward | 47.963.383 | −1 | Khoảng 95,8058% raw; cần xác minh sentinel |
| CICDDoS2019 | Fwd Header Length | 7.343.100 | −252.927.116.050 | Có thể liên quan biểu diễn/xuất dữ liệu; chưa xác nhận nguyên nhân |
| CICDDoS2019 | min_seg_size_forward | 9.903.535 | −1.408.237.563 | Không phù hợp diễn giải độ dài vật lý trực tiếp |

Giá trị −1 lặp lại ở cửa sổ khởi tạo có thể biểu diễn không áp dụng hoặc không quan sát được; EDA chưa xác minh ngữ nghĩa extractor. Số âm rất lớn ở header/segment cần được kiểm tra riêng, không tự lấy trị tuyệt đối. Các feature sentinel/header chưa rõ ngữ nghĩa nằm ngoài allowlist benchmark hiện tại. Với feature được giữ, cleaning áp quy tắc miền cụ thể; không mặc định mọi ô âm đều làm cả dòng bị loại.

### 3.2.6. Phân bố đơn biến, độ lệch và khác biệt giữa hai nguồn

Bảng dưới dùng median từ mẫu tổng quan; các số này chưa phải phân vị chính xác của toàn raw. CICIDS2017 còn 181.561 giá trị hữu hạn cho Flow Duration và 181.407 cho mỗi cột tốc độ; CICDDoS2019 tương ứng là 200.000 và 194.512.

*Bảng 3.7. So sánh median của một số đặc trưng trên mẫu EDA tổng quan*

| Feature | Median CICDDoS2019 | Median CICIDS2017 | Điều cần lưu ý |
| --- | --- | --- | --- |
| Flow Duration | 2 | 31.359 | Khác biệt rất lớn, nhưng median mỗi tập còn chịu thành phần lớp |
| Total Fwd Packets | 2 | 2 | Cùng median không có nghĩa cùng đuôi; max và std rất khác |
| Total Backward Packets | 0 | 2 | Khác biệt về đối xứng hai chiều |
| Total Length of Fwd Packets | 1.896 | 62 | Các mode kích thước/loại traffic khác nhau |
| Total Length of Bwd Packets | 0 | 122 | Chiều ngược phổ biến hơn ở CICIDS2017 |
| Flow Bytes/s | 516.000.000 | 4.592,348 | Chênh khoảng 112 nghìn lần ở median; không dùng chung ngưỡng trực tiếp |
| Flow Packets/s | 1.000.000 | 106,474 | Rất nhạy với duration, thành phần lớp và extractor |
| Flow IAT Mean | 2 | 11.782,647 | Bối cảnh thời gian ở mức flow rất khác |

Cả hai nguồn có đuôi phải dài. Mean Flow Duration toàn bộ giá trị hữu hạn là khoảng 14.785.663,93 ở CICIDS2017, cao hơn nhiều median mẫu 31.359; ở CICDDoS2019, mean khoảng 1.123.535,399 nhưng median chỉ 2. Max của cả hai gần 120 triệu. Khi giả định đơn vị microsecond của CSV được xác minh, đây là max gần 120 giây; quy đổi không chứng minh chính xác đơn vị hoặc timeout extractor trong triển khai.

CICDDoS2019 thể hiện bất đối xứng hai chiều mạnh: trên mẫu tổng quan, Total Backward Packets và tổng độ dài ngược có cả p25, median, p75, p95 và p99 bằng 0, dù max toàn nguồn khác 0. CICIDS2017 có median 2 packet ngược và tổng độ dài ngược 122, cho thấy trao đổi hai chiều phổ biến hơn trong mẫu. Tốc độ rất lớn của nhiều flow CICDDoS2019 có thể xuất phát từ duration cực nhỏ; không dùng tốc độ từng flow để suy trực tiếp băng thông tổng mạng.

Chênh thang đo giữa duration, packet, độ dài và rate là căn cứ cần scaling cho SVM/KNN/TCN. Tuy nhiên, khuyến nghị log1p, RobustScaler hoặc clipping trong EDA chưa phải thao tác đã thực hiện. Benchmark hiện dùng median imputation, Protocol one-hot và StandardScaler fit trên train khi mô hình yêu cầu; không công bố đã log-transform hoặc cắt ngoại lai.

### 3.2.7. Đặc trưng theo nhãn và khả năng chồng lấn

So sánh theo nhãn dùng median mẫu phân tầng, tối đa 2.000 record/lớp, lớp nhỏ giữ toàn bộ. Mỗi median chỉ dùng giá trị hữu hạn của cột đó; median ở các cột không nhất thiết thuộc cùng một flow.

*Bảng 3.8. Các dấu hiệu đặc trưng theo nhãn quan sát trên mẫu phân tầng*

| Dataset / lớp | Median đặc trưng đáng chú ý | Ý nghĩa khảo sát |
| --- | --- | --- |
| CICIDS2017 / BENIGN và Bot | Bytes/s: 5.129,238 và 5.021,954; IAT Mean: 10.640 và 11.460,833 | Một ngưỡng tốc độ riêng lẻ khó tách hai nhóm |
| CICIDS2017 / PortScan | Duration 48; packet thuận/ngược 1/1 | Flow ngắn; cần kiểm tra thêm ngữ cảnh cổng/host |
| CICIDS2017 / DoS slowloris | Duration 97.086.103; Packets/s 0,18 | Tấn công có thể kéo dài, tốc độ trên flow thấp |
| CICIDS2017 / DoS Slowhttptest | Duration 63.116.593,5; Packets/s 0,111 | Không đồng nhất mọi DoS với flow ngắn, tốc độ cao |
| CICIDS2017 / FTP-Patator và SSH-Patator | Packet thuận/ngược lần lượt 9/15 và 18,5/22,5 | Có trao đổi hai chiều rõ trên mẫu |
| CICDDoS2019 / DrDoS_DNS và DrDoS_LDAP | Duration 1; packet thuận/ngược 2/0; độ dài thuận 2.944 | Cùng median ở cả tám feature được khảo sát trong báo cáo EDA |
| CICDDoS2019 / DrDoS_NTP | Duration 999; packet thuận 40; độ dài thuận 17.384 | Khác nhiều nhóm có median 2 packet |
| CICDDoS2019 / TFTP | Duration 2.997.872; Packets/s 1,334 | Khác các nhóm DrDoS duration cực nhỏ |
| CICDDoS2019 / Syn và UDP-lag | Độ dài hai chiều và Bytes/s đều 0; Packets/s 2.000.000 | Cần kiểm chứng ngữ nghĩa độ dài; hai lớp có nhiều đặc trưng gần nhau |

![Flow Duration CICIDS2017 theo nhãn trên mẫu phân tầng.](../reports/cicids2017/eda/all/figures/by_label_1.png)

*Hình 3.3. Flow Duration CICIDS2017 theo nhãn trên mẫu phân tầng.*

![Flow Duration CICDDoS2019 theo nhãn trên mẫu phân tầng.](../reports/cicddos2019/eda/all/figures/by_label_1.png)

*Hình 3.4. Flow Duration CICDDoS2019 theo nhãn trên mẫu phân tầng.*

Các hình theo nhãn dùng thang symlog và ẩn fliers để quan sát phân bố; không dùng độ rộng hộp hoặc khoảng tách trên hình làm ngưỡng triển khai. Median DNS/LDAP giống nhau không chứng minh hai lớp không thể phân loại bằng tổ hợp feature; khác median cũng chưa chứng minh biên lớp tách hoàn toàn. EDA gợi ý các cặp cần phân tích sau huấn luyện, chưa chứng minh TCN khai thác history tốt hơn baseline.

### 3.2.8. Dòng trùng, cột hằng và tương quan

CICIDS2017 có 288.804 dòng lặp sau lần xuất hiện đầu theo tiêu chí EDA; CICDDoS2019 có 0. Fingerprint EDA so sánh toàn bộ cột trừ index `Unnamed:*` và nguồn file, vẫn bao gồm metadata và Label. Đây là tiêu chí khác fingerprint predictor dùng để cách ly split. Kết quả 0 dòng trùng không loại trừ các flow có cùng predictor nhưng khác timestamp hoặc nhãn.

Trong CICIDS2017, 288.602 lượt lặp được ghi ở file WebAttacks, còn các file khác cộng 202. Các bảng EDA không có giao missing × duplicate theo row ID, vì vậy không cộng số dòng thiếu nhãn với số lặp để suy số dòng phải xóa, cũng không gọi 202 là số duplicate chắc chắn còn sau cleaning. Preprocess hiện giữ các flow đã chọn và nối nhóm khi predictor giống nhau; không thực hiện dedup hàng loạt dựa trên số đếm EDA.

Có 8 cột hằng bằng 0 trên giá trị hữu hạn ở CICIDS2017 và 12 ở CICDDoS2019. Tám cột chung gồm sáu trường bulk hai chiều cùng Bwd PSH Flags và Bwd URG Flags. CICDDoS2019 có thêm ECE Flag Count, FIN Flag Count, Fwd URG Flags và PSH Flag Count. Danh sách hằng khác nhau cho thấy cần kiểm tra từng nguồn và fit bộ lọc feature trên train.

Ma trận Pearson đầy đủ có 72 trường biến thiên ở CICIDS2017, 69 ở CICDDoS2019; tương ứng có 39 và 62 cặp không trùng thứ tự với |r| ≥ 0,95. Heatmap chỉ hiển thị tối đa 30 trường đầu, nên không dùng số ô trên hình làm số cặp của ma trận đầy đủ.

*Bảng 3.9. Một số cặp đặc trưng tương quan cao trên mẫu tổng quan*

| Cặp feature | r CICIDS2017 | r CICDDoS2019 |
| --- | ---: | ---: |
| Total Fwd Packets / Subflow Fwd Packets | 1 | 1 |
| Total Backward Packets / Subflow Bwd Packets | 1 | 1 |
| Total Length of Fwd Packets / Subflow Fwd Bytes | 1 | 1 |
| Fwd Packet Length Mean / Avg Fwd Segment Size | 1 | 1 |
| Bwd Packet Length Mean / Avg Bwd Segment Size | 1 | 1 |
| Fwd Header Length / Fwd Header Length.1 | 1 | 1 |
| Flow Duration / Fwd IAT Total | 0,998514902 | 0,999952054 |

![Heatmap Pearson CICIDS2017 trên mẫu tổng quan; hình hiển thị một phần ma trận.](../reports/cicids2017/eda/all/figures/correlation_heatmap.png)

*Hình 3.5. Heatmap Pearson CICIDS2017 trên mẫu tổng quan; hình hiển thị một phần ma trận.*

![Heatmap Pearson CICDDoS2019 trên mẫu tổng quan; hình hiển thị một phần ma trận.](../reports/cicddos2019/eda/all/figures/correlation_heatmap.png)

*Hình 3.6. Heatmap Pearson CICDDoS2019 trên mẫu tổng quan; hình hiển thị một phần ma trận.*

Các quan hệ total/subflow và mean packet/mean segment gợi ý dư thừa thông tin. Một số quan hệ cờ khác nhau theo nguồn: Fwd PSH Flags tương quan 1 với SYN Flag Count ở CICIDS2017 nhưng với RST Flag Count ở CICDDoS2019. Pearson trên mẫu có thể bị chi phối bởi thành phần lớp và điểm lớn; r bằng 1 chưa xác nhận equality trên toàn raw hoặc quan hệ giao thức phổ quát. Benchmark dùng allowlist đã chốt, chưa thực hiện PCA hay chọn feature tự động từ toàn ma trận EDA.

### 3.2.9. Ngoại lai và metadata có nguy cơ gây rò rỉ

EDA dùng quy tắc IQR ngoài [Q1 − 1,5×IQR; Q3 + 1,5×IQR] và Z-score |z| > 3 trên mẫu hữu hạn. CICDDoS2019 có Flow IAT Min với IQR=0, khiến khoảng 30,3515% mẫu bị gắn cờ chỉ vì khác giá trị 1; Flow Duration có 21,9155% theo IQR nhưng 0,4905% theo Z-score. CICIDS2017 có Fwd IAT Mean bị gắn cờ 23,8394% theo IQR và 1,5036% theo Z-score. Các tỷ lệ là dấu hiệu phân bố lệch/nhiều cụm, chưa chứng minh dữ liệu sai.

Destination Port CICIDS2017 có khoảng 22,2118% mẫu bị gắn cờ IQR. Cổng là mã dịch vụ/kết nối rời rạc; giá trị lớn trong miền hợp lệ không phải lỗi cần clipping. Pipeline hiện không loại mọi flow có ngoại lai và không cộng tỷ lệ theo feature để suy tổng số flow cần bỏ.

Metadata CICDDoS2019 tập trung mạnh: Source IP phổ biến nhất và Destination IP phổ biến nhất mỗi cột đều xuất hiện 199.741/200.000 lần, tức 99,8705% mẫu. Đây là hai thống kê biên, chưa chứng minh cùng cặp IP trên tất cả dòng. CICIDS2017 có 6.477 Source IP và 9.671 Destination IP trên phần phi thiếu của mẫu; Timestamp chỉ có 14.887 chuỗi khác nhau và một chuỗi lặp 2.959 lần. Các dấu hiệu này yêu cầu kiểm soát khả năng mô hình ghi nhớ host, thời điểm hoặc kịch bản.

IP, Flow ID, tên file, chỉ số dòng và Timestamp được giữ làm metadata, không đưa trực tiếp vào predictor. Protocol được xử lý như categorical. Cổng/protocol vẫn có thể phản ánh kịch bản thu thập, nên loại định danh trực tiếp chưa bảo đảm loại mọi shortcut. Timestamp của CICIDS2017 có độ phân giải hạn chế; CICDDoS2019 có ví dụ ngày 2018-12-01 dù tên dataset là 2019. Quy tắc diễn giải thời gian được công bố riêng ở phần tiền xử lý.

### 3.2.10. Kết luận EDA và yêu cầu đặt ra cho tiền xử lý

EDA xác định ba nhóm yêu cầu chính. Thứ nhất, xử lý chất lượng theo nguyên nhân: tách record rỗng/thiếu nhãn khỏi missing feature, phân biệt sentinel với sai miền và giữ dấu vết từng quyết định. Thứ hai, thiết kế benchmark theo support nhãn và nhóm, bởi số flow lớn chưa bảo đảm nhiều quan sát độc lập. Thứ ba, khóa feature, thứ tự thời gian, split và các phép biến đổi để baseline và TCN được đối chiếu trên cùng target.

Hai dataset có phân bố khác nhau mạnh nên được xử lý và huấn luyện độc lập. EDA mô tả toàn bộ 15/13 nhãn nguồn; phạm vi benchmark 10/12 lớp được quyết định ở bước sau. Các thống kê trên mẫu, cặp tương quan và ngưỡng ngoại lai là căn cứ khảo sát, không tự chứng minh lợi ích history, tính tương thích extractor hoặc chất lượng detector trong mạng thực.

## 3.3. Kết quả tiền xử lý

### 3.3.1. Phạm vi nhãn và phiên bản benchmark

Quy trình dùng method `within-capture-block-component-200k-v2`, tạo hai benchmark độc lập với tổng mục tiêu 200.000 target mỗi bộ và tỷ lệ train/validation/test 70/15/15. Theo [báo cáo tiền xử lý](reports/preprocess.md), CICIDS2017 dùng source run `20261118T171644-28c13510`, CICDDoS2019 dùng `20261117T200149-24f34b6d`. Hai bộ đã được đưa vào `current/` ngày 18/11/2026; run ID và checksum xác định phiên bản, tên `current/` chỉ là đường dẫn ổn định.

*Bảng 3.10. Các nhãn bị loại khỏi phạm vi benchmark chính và căn cứ lựa chọn*

| Dataset | Nhãn canonical bị loại | Dòng EDA | Căn cứ lựa chọn |
| --- | --- | ---: | --- |
| CICIDS2017 | Heartbleed | 11 | Quá ít mẫu để đánh giá từng lớp trên ba split |
| CICIDS2017 | Web Attack - Sql Injection | 21 | Run cũ chỉ có hai component mang lớp, không phủ được ba split khi giữ nguyên nhóm |
| CICIDS2017 | Infiltration | 36 | Support validation/test của run cũ chỉ 6/5 |
| CICIDS2017 | Web Attack - XSS | 652 | Benchmark 12 lớp trước đó có 115/68 target validation/test, chỉ 2/2 component |
| CICIDS2017 | Web Attack - Brute Force | 1.507 | Benchmark 12 lớp trước đó có 210/213 target validation/test, chỉ 4/4 component |
| CICDDoS2019 | WebDDoS | 439 | Benchmark 13 lớp trước đó có 16/30 target validation/test, chỉ 1/2 component |

Ba nhãn đầu CICIDS2017 đã được loại theo quyết định 12/11; XSS, Web Attack - Brute Force và WebDDoS được loại bổ sung theo quyết định 17/11. Tổng ngoài phạm vi là 2.227 dòng CICIDS2017 và 439 dòng CICDDoS2019. Đây là count nguồn, không phải số target chỉ cần trừ khỏi benchmark cũ. Bộ lọc được đặt sau chuẩn hóa alias, trước cleaning feature, dựng block, sampling và split; nhãn loại được đếm riêng, raw được giữ nguyên.

Quyết định thu hẹp phục vụ khả năng đánh giá theo số mẫu/nhóm, không chứng minh các lớp bị loại sai hoặc không thể học. Do đã xem các thí nghiệm cũ trước khi chốt phạm vi mới, báo cáo công bố thay đổi này và chỉ so các mô hình đã chạy lại trên cùng benchmark mới. EDA vẫn giữ đủ nhãn nguồn; metric từ đây trở đi áp dụng cho 10/12 lớp được giữ, đều gồm BENIGN.

### 3.3.2. Thực hiện pipeline và cấu hình chạy

`src/preprocess.py` nhận CLI; `benchmark_200k.py` thực hiện cleaning, sampling, split, cửa sổ và các gate; `compact_index.py` dùng SQLite cho metadata gọn. Hai run đọc toàn bộ raw theo chunk 25.000 record, shard tối đa 25.000 dòng, `max_fit_gib=4`, `min_free_gib=1`, `pilot=false`, `all_rows=true`. Seed sampling/split là 30 ở CICIDS2017 và 42 ở CICDDoS2019, phân biệt với seed huấn luyện baseline.

Luồng thực hiện gồm khóa config và hash nguồn → gán record index → chuẩn hóa/lọc nhãn và cleaning → sort metadata/dựng block → chọn nguyên block theo quota → đọc lại feature được chọn/tính fingerprint → nối component/chia split → dựng target/history → fit biến đổi chỉ trên train → xuất shard/manifest và nghiệm thu. Source hash được đối chiếu giữa các lượt đọc để phát hiện raw thay đổi.

Index toàn nguồn chỉ lưu metadata gọn và ID số cho capture/host. Vector feature và fingerprint chỉ tính cho selected flows ở lượt sau, giảm dữ liệu trung gian cho hơn 50 triệu record CICDDoS2019. `nrows=100000` trong snapshot bị bỏ qua khi `all_rows=true`; `train_budget=50000` thuộc track khác, không làm giảm số dòng fit của benchmark-200k. `max_fit_gib` là giới hạn ước tính cấp phát khi fit, chưa phải RSS cứng của tiến trình.

### 3.3.3. Chính sách làm sạch và đối soát số dòng

Record toàn rỗng được bỏ, nhãn ngoài phạm vi ghi `excluded_by_scope`. Dòng thiếu/lạ nhãn, IP hoặc timestamp không hợp lệ được cách ly theo reason. Protocol phải là số nguyên 0–255; duration phải hữu hạn, không âm, nguyên và không vượt 10^15 microsecond. Duration bằng 0 vẫn được giữ và đếm riêng.

Với feature số, missing, lỗi parse, Inf hoặc overflow float32 được chuyển thành missing; cổng không nguyên hoặc ngoài 0–65.535 cũng chuyển ô thành missing. Giá trị âm hữu hạn ở các feature khác được thống kê, không tự lấy trị tuyệt đối hoặc xóa hàng loạt khi chưa rõ ngữ nghĩa. Lỗi metadata làm mất khả năng xác định flow được phân biệt với lỗi ở một ô còn có thể impute.

*Bảng 3.11. Kết quả cleaning, lập index và chọn nhóm của hai run tiền xử lý*

| Hạng mục | CICIDS2017 | CICDDoS2019 |
| --- | ---: | ---: |
| Record nguồn | 3.119.345 | 50.063.112 |
| Record rỗng bị bỏ | 288.602 | 0 |
| Ngoài phạm vi nhãn | 2.227 | 439 |
| Quarantine invalid_duration | 115 | 0 |
| Flow đủ điều kiện vào index | 2.828.401 | 50.062.673 |
| Host đích khác nhau trong index | 19.112 | 598 |
| Block trước sampling | 193.931 | 785.685 |
| Block được chọn | 6.123 | 6.130 |
| Component được chọn, đếm trực tiếp manifest | 5.911 | 5.989 |
| Flow được chọn / fingerprint thực tính | 200.061 | 200.047 |

Đối soát CICIDS2017: 288.602 + 2.227 + 115 + 2.828.401 = 3.119.345 record. Đối soát CICDDoS2019: 439 + 50.062.673 = 50.063.112 record. Cả 115 dòng duration không hợp lệ của CICIDS2017 thuộc BENIGN, giảm số BENIGN từ 2.273.097 trong EDA xuống 2.272.982 sau cleaning. CICDDoS2019 không có quarantine theo rule hiện hành, nhưng vẫn cần xử lý ô numeric lỗi.

*Bảng 3.12. Các lỗi ô và duration trên nguồn sau lọc phạm vi, trước quarantine*

| Cell issue trước quarantine, sau lọc phạm vi | CICIDS2017 | CICDDoS2019 |
| --- | ---: | ---: |
| Flow Bytes/s: missing | 1.358 | 249.024 |
| Flow Bytes/s: Inf | 1.509 | 1.114.212 |
| Flow Packets/s: Inf | 2.867 | 1.363.236 |
| Flow Duration: zero | 2.867 | 1.363.236 |
| Flow Duration: metadata_invalid | 115 | 0 |

Các count lỗi ô được tổng hợp trên nguồn trong phạm vi, chưa phải số ô được impute trong benchmark 200k. Một dòng có thể có nhiều lỗi; không cộng các count để suy số dòng bị loại. Giữ duration bằng 0 và chuyển rate không hữu hạn thành missing giúp tránh xóa hàng loạt flow có metadata còn hợp lệ chỉ do phép tính tốc độ.

### 3.3.4. Kết quả chuẩn hóa thời gian và dựng block

CICIDS2017 dùng rule `cicids-daytime-v1`: parse ngày/tháng/năm trong khoảng 03–07/07/2017, chấp nhận chuỗi có hoặc không có giây; giờ 1–5 được giả định thành 13–17, giờ 8–12 giữ nguyên, các giờ ngoài rule bị loại. CICDDoS2019 dùng `cicddos-local-20181201-v1`, giữ ngày ISO 2018-12-01 của CSV cục bộ, không suy ngày từ tên archive/dataset.

Capture ID được lấy theo ngày timestamp đã parse. Trong cùng capture và host đích, flow được sắp theo end estimate = Timestamp + Flow Duration; hòa thời gian dùng source hash và raw record index. Timezone lưu `capture-local-naive`, time validation là `accepted_approximate`. Thứ tự này có thể tái lập nhưng chưa phải chronology packet chính xác hoặc UTC đã xác minh.

Block mới bắt đầu khi đổi capture/host, gap giữa hai flow liên tiếp vượt G=120 giây, span từ flow đầu vượt H=600 giây hoặc block trước đã đủ 64 flow. Nhãn không dùng để cắt block. CICIDS2017 tạo 193.931 block trước sampling, chọn 6.123; CICDDoS2019 tạo 785.685, chọn 6.130. Một block có thể gồm nhiều kết nối đến cùng host; chuỗi đưa vào TCN là chuỗi flow, không phải packet hay một kết nối duy nhất.

### 3.3.5. Hợp đồng đặc trưng và biến đổi chỉ học từ train

Từ schema 85/88 cột, pipeline dùng allowlist 13 feature số cùng Protocol. SYN Flag Count, ACK Flag Count và các feature sentinel/header chưa rõ ngữ nghĩa không thuộc contract. IP, Timestamp, Flow ID, nguồn file, record index và Label nằm ngoài predictor; chúng phục vụ truy vết, grouping và mục tiêu dự đoán.

*Bảng 3.13. Allowlist 13 đặc trưng số dùng chung cho baseline và TCN*

| Nhóm | Feature |
| --- | --- |
| Thời gian flow | Flow Duration |
| Cổng | Source Port; Destination Port |
| Số packet | Total Fwd Packets; Total Backward Packets |
| Tổng byte theo ngữ nghĩa CSV | Total Length of Fwd Packets; Total Length of Bwd Packets |
| Độ dài packet trung bình | Fwd Packet Length Mean; Bwd Packet Length Mean |
| Khoảng cách giữa packet | Flow IAT Mean; Flow IAT Std |
| Tốc độ | Flow Bytes/s; Flow Packets/s |

Protocol được fit one-hot trên train với `handle_unknown='ignore'`; hai run tạo ba chiều theo thứ tự `Protocol_value:0`, `Protocol_value:17`, `Protocol_value:6`, tổng 16 predictor. Giá trị 17 và 6 tương ứng UDP/TCP; mã 0 được giữ theo train, ngữ nghĩa và khả năng tái lập bằng extractor Linux còn cần xác minh. Tổng độ dài/byte được hiểu theo CSV, chưa đồng nhất với byte trên đường truyền.

Sau khi khóa split, pipeline loại cột số toàn missing trên train, fit median imputer, fit encoder, loại feature hằng theo train và fit StandardScaler trên biểu diễn train đã impute/encode. Mỗi flow train đóng góp một lần; số dòng fit là 140.152 ở CICIDS2017 và 139.976 ở CICDDoS2019. Validation/test chỉ được transform, không tham gia tính median, category, bộ lọc hay tham số scale.

Feature xuất ra là float32, đã impute/encode nhưng chưa scale. DT/RF/XGBoost dùng biểu diễn này; SVM/KNN fit StandardScaler trong pipeline của model. TCN chuẩn hóa trên các train flow duy nhất trước khi dựng cửa sổ. Không fit trên token history bị lặp hoặc padding. Run lưu preprocessor/schema để các notebook đọc đúng thứ tự 16 chiều và không tự chọn cột lại.

### 3.3.6. Kết quả lấy mẫu theo quota và bảo toàn nhóm

Quota khởi đầu dành tối đa 50.000 target cho BENIGN, tức một phần tư tổng mục tiêu. Ngân sách còn lại phân theo căn bậc hai tần suất từng lớp và giới hạn bởi số flow sẵn có. Pipeline ưu tiên lớp ít flow, chọn nguyên block theo thứ tự có seed rồi bổ sung nếu chưa đủ tổng. Quota mềm; không cắt các dòng cuối block để ép đúng 200.000.

*Bảng 3.14. Quota và target được chọn của CICIDS2017 sau cleaning*

| Nhãn | Flow sau cleaning | Quota | Target thực chọn |
| --- | ---: | ---: | ---: |
| BENIGN | 2.272.982 | 50.000 | 49.901 |
| Bot | 1.966 | 1.966 | 1.966 |
| DDoS | 128.027 | 32.853 | 32.912 |
| DoS GoldenEye | 10.293 | 9.314 | 9.341 |
| DoS Hulk | 231.073 | 44.135 | 44.172 |
| DoS Slowhttptest | 5.499 | 5.499 | 5.499 |
| DoS slowloris | 5.796 | 5.796 | 5.796 |
| FTP-Patator | 7.938 | 7.938 | 7.938 |
| PortScan | 158.930 | 36.602 | 36.639 |
| SSH-Patator | 5.897 | 5.897 | 5.897 |

*Bảng 3.15. Quota và target được chọn của CICDDoS2019 sau cleaning*

| Nhãn | Flow sau cleaning | Quota | Target thực chọn |
| --- | ---: | ---: | ---: |
| BENIGN | 56.863 | 50.000 | 50.059 |
| DrDoS_DNS | 5.071.011 | 16.103 | 16.125 |
| DrDoS_LDAP | 2.179.930 | 10.558 | 10.558 |
| DrDoS_MSSQL | 4.522.492 | 15.207 | 15.231 |
| DrDoS_NetBIOS | 4.093.279 | 14.468 | 14.523 |
| DrDoS_NTP | 1.202.642 | 7.842 | 7.849 |
| DrDoS_SNMP | 5.159.870 | 16.243 | 16.256 |
| DrDoS_SSDP | 2.610.611 | 11.553 | 11.578 |
| DrDoS_UDP | 3.134.645 | 12.660 | 12.668 |
| Syn | 1.582.289 | 8.994 | 9.024 |
| TFTP | 20.082.580 | 32.044 | 31.824 |
| UDP-lag | 366.461 | 4.328 | 4.352 |

Trong run CICIDS2017, Bot, DoS Slowhttptest, DoS slowloris, FTP-Patator và SSH-Patator được giữ toàn bộ flow sau cleaning. BENIGN chiếm 24,94% benchmark CICIDS2017 và 25,02% CICDDoS2019. Đối chiếu với raw có nhãn, BENIGN CICIDS2017 từ 80,3004% giảm còn khoảng một phần tư, trong khi BENIGN CICDDoS2019 từ 0,1136% tăng lên khoảng một phần tư. Benchmark vì vậy là tập đánh giá đã thiết kế lại phân bố, không phải mẫu giữ nguyên prevalence traffic tự nhiên.

### 3.3.7. Chia theo component và support từng lớp

Sau sampling, numeric predictor được canonical hóa missing, float32 và signed zero rồi kết hợp Protocol để tạo fingerprint trước imputation/scaling. Các block chứa cùng fingerprint được nối bắc cầu thành component, kể cả khi nhãn khác nhau. Các flow giống predictor vẫn được giữ; grouping này phục vụ cách ly split, không tự xác định duplicate thu thập hoặc nhãn sai.

Thuật toán greedy chia nguyên component theo histogram lớp để tiến gần 70/15/15 và duy trì coverage. Không chia ngẫu nhiên các window chồng lấn. CICIDS2017 có 5.911 component được chọn; CICDDoS2019 có 5.989. Sampling/split dùng nhãn để thiết kế benchmark, không dùng điểm dự đoán của từng model.

*Bảng 3.16. Số target và sai lệch tổng so với mục tiêu 200.000*

| Dataset | Train | Validation | Test | Tổng | Dư so với mục tiêu |
| --- | ---: | ---: | ---: | ---: | ---: |
| CICIDS2017 | 140.152 | 30.022 | 29.887 | 200.061 | 61 (0,0305%) |
| CICDDoS2019 | 139.976 | 30.098 | 29.973 | 200.047 | 47 (0,0235%) |

Tỷ lệ thực train/validation/test là 70,05%/15,01%/14,94% ở CICIDS2017 và 69,97%/15,05%/14,98% ở CICDDoS2019. Mức dư 61 và 47 target đều trong gate ±2%. Các split không rỗng, tất cả lớp giữ lại đều có support.

*Bảng 3.17. Phân bố target và component mang từng lớp của benchmark CICIDS2017*

| Nhãn | Train | Validation | Test | Tổng | Component train / val / test |
| --- | ---: | ---: | ---: | ---: | --- |
| BENIGN | 34.931 | 7.485 | 7.485 | 49.901 | 1.743 / 1.139 / 1.141 |
| Bot | 1.374 | 300 | 292 | 1.966 | 72 / 7 / 8 |
| DDoS | 23.056 | 4.928 | 4.928 | 32.912 | 362 / 77 / 77 |
| DoS GoldenEye | 6.525 | 1.408 | 1.408 | 9.341 | 103 / 22 / 22 |
| DoS Hulk | 30.924 | 6.656 | 6.592 | 44.172 | 349 / 104 / 103 |
| DoS Slowhttptest | 3.850 | 820 | 829 | 5.499 | 64 / 13 / 13 |
| DoS slowloris | 4.021 | 891 | 884 | 5.796 | 51 / 14 / 14 |
| FTP-Patator | 5.617 | 1.163 | 1.158 | 7.938 | 96 / 19 / 19 |
| PortScan | 25.695 | 5.504 | 5.440 | 36.639 | 403 / 86 / 85 |
| SSH-Patator | 4.159 | 867 | 871 | 5.897 | 74 / 15 / 15 |

*Bảng 3.18. Phân bố target và component mang từng lớp của benchmark CICDDoS2019*

| Nhãn | Train | Validation | Test | Tổng | Component train / val / test |
| --- | ---: | ---: | ---: | ---: | --- |
| BENIGN | 35.041 | 7.509 | 7.509 | 50.059 | 1.541 / 1.096 / 1.094 |
| DrDoS_DNS | 11.261 | 2.432 | 2.432 | 16.125 | 168 / 38 / 38 |
| DrDoS_LDAP | 7.358 | 1.600 | 1.600 | 10.558 | 110 / 25 / 25 |
| DrDoS_MSSQL | 10.623 | 2.304 | 2.304 | 15.231 | 166 / 36 / 36 |
| DrDoS_NetBIOS | 10.171 | 2.176 | 2.176 | 14.523 | 156 / 34 / 34 |
| DrDoS_NTP | 5.484 | 1.213 | 1.152 | 7.849 | 86 / 19 / 18 |
| DrDoS_SNMP | 11.392 | 2.432 | 2.432 | 16.256 | 165 / 38 / 38 |
| DrDoS_SSDP | 8.122 | 1.728 | 1.728 | 11.578 | 126 / 27 / 27 |
| DrDoS_UDP | 8.828 | 1.920 | 1.920 | 12.668 | 138 / 30 / 30 |
| Syn | 6.336 | 1.344 | 1.344 | 9.024 | 99 / 21 / 21 |
| TFTP | 22.288 | 4.800 | 4.736 | 31.824 | 342 / 75 / 74 |
| UDP-lag | 3.072 | 640 | 640 | 4.352 | 48 / 10 / 10 |

Một component có thể mang nhiều nhãn, nên không cộng số component theo lớp để suy tổng toàn bộ benchmark. Bot có support đánh giá ít nhất trong CICIDS2017: 300/292 target validation/test, chỉ 7/8 component. UDP-lag có 640/640 target và 10/10 component trên CICDDoS2019. Đủ lớp ở mọi split xác nhận coverage, chưa chứng minh metric ổn định qua nhiều sự kiện độc lập.

### 3.3.8. Cửa sổ lịch sử, padding và coverage thực tế

Mỗi stored flow có đúng một target. Cửa sổ kết thúc tại target, gồm chính nó và tối đa 15 flow trước đã được chọn trong benchmark, cùng block/split và đáp ứng gap/span. Không thêm raw history ngoài benchmark, không nối các block độc lập và không gán nhãn cửa sổ bằng biểu quyết. Nhãn dự đoán là nhãn của flow cuối.

Với m flow thật, token thật được scale rồi left-pad 16−m vị trí bằng 0. Mask boolean xác định timestep hợp lệ, không suy mask bằng cách kiểm tra feature bằng 0. Singleton và target đầu block được giữ để TCN và baseline đánh giá cùng common targets. Flow-only có shape [B,16]; TCN có [B,16,16] theo batch × feature × timestep và mask [B,16]. Loader còn hỗ trợ history thống kê [B,82], nhưng báo cáo huấn luyện hiện không có kết quả RF-history/XGBoost-history.

*Bảng 3.19. Coverage lịch sử thực tế trên train, validation và test*

| Dataset | Split | Target có đủ 16 flow | Tỷ lệ | Target chỉ có 1 flow |
| --- | --- | ---: | ---: | ---: |
| CICIDS2017 | train | 104.262 | 74,39% | 3.202 |
| CICIDS2017 | validation | 20.094 | 66,93% | 1.460 |
| CICIDS2017 | test | 19.987 | 66,88% | 1.461 |
| CICDDoS2019 | train | 103.041 | 73,61% | 3.202 |
| CICDDoS2019 | validation | 19.165 | 63,68% | 1.457 |
| CICDDoS2019 | test | 19.047 | 63,55% | 1.471 |

Chỉ 66,88% test CICIDS2017 và 63,55% test CICDDoS2019 đủ 16 flow thật. Các target còn lại có 1–15 flow thật; tensor đủ 16 timestep không có nghĩa đủ lịch sử quan sát. Do đó, mask là yêu cầu thực tế của benchmark. Không bỏ target thiếu history để tăng điểm hoặc làm lệch tập test so với baseline; kết quả theo valid length được phân tích riêng ở mục 3.8.2.

### 3.3.9. Dữ liệu đầu ra và khả năng truy vết

Mỗi run xuất `flow_shards/features_*.npy`, metadata CSV, `manifest.sqlite`, `common_targets.csv`, `shards.csv`, `preprocessor.pkl`, mapping, feature/history schema, window config và config snapshot. Metadata gắn `row_id = source_sha256:raw_record_index`; raw record index được giữ từ trước lọc/sort. Manifest lưu quan hệ flow–block–component–split và history, còn shards.csv định vị feature cùng checksum.

Hai bộ đều có 10 feature shard. Manifest cuối của CICIDS2017 là 70.156.288 byte, CICDDoS2019 là 69.398.528 byte; scratch snapshot sau copy selected metadata tương ứng 202.612.736 và 3.227.996.160 byte. Scratch được dọn sau thành công. Đây là snapshot dung lượng, chưa phải peak disk/RAM hoặc tổng thời gian xử lý được đo liên tục.

Không lưu thêm tensor chồng lặp [N,F,L]; loader dựng history theo batch từ cùng feature nguồn và manifest. `CURRENT_SOURCE.json` ghi source run và checksum của bản đưa vào sử dụng. Khi tái lập phải dùng đúng run/hash/config/schema/mapping; không dùng tên `current/` làm định danh phiên bản duy nhất.

### 3.3.10. Kiểm tra hoàn tất, rò rỉ dữ liệu và giới hạn

*Bảng 3.20. Các kiểm tra dữ liệu và cách ly split được ghi nhận đạt ở hai run*

| Check | Ý nghĩa trong phạm vi pipeline |
| --- | --- |
| one_target_per_stored_flow | Mỗi flow lưu có đúng một target |
| no_predictor_cross_split | Fingerprint predictor không xuất hiện ở nhiều split |
| no_component_cross_split | Component không bị chia qua các split |
| train_fit_count | Số dòng fit transformer khớp số target train |
| all_exported | Mọi flow đã chọn có vị trí shard xuất |
| history_block_split_order_gap_span | History cùng block/split, đúng thứ tự, gap và span |

Hai run có marker `OFFLINE_COMPLETED`, `offline_training_ready=true` và `missing_class_support=[]`. Số dòng fit transformer khớp 140.152/139.976 train targets. Theo lần đối soát được ghi trong báo cáo preprocess ngày 19/11/2026, checksum 45 file trên mỗi dataset đều khớp danh sách CURRENT_SOURCE; manifest có đúng 200.061/200.047 target duy nhất, mỗi stored flow là một target, số fingerprint/component giao split đều bằng 0.

*Bảng 3.21. Checksum khóa tập common targets của hai benchmark hiện tại*

| Dataset | common_targets.csv SHA-256 |
| --- | --- |
| CICIDS2017 | `30e3943f1498c31693b744e1c483503d3af6a90a107ce30718d19aaf150596eb` |
| CICDDoS2019 | `576075b135b34766f05d52498e9b020c1f31511c44dc755751ee83a049c86b66` |

Các số liệu kiểm tra trên được dẫn từ báo cáo nguồn và artifact đã lưu; lần biên soạn v2 không chạy lại pipeline toàn raw. Các check xác nhận những invariant được thiết kế, chưa loại mọi tương quan cùng host/capture hoặc chứng minh tổng quát sang ngày, host và sự kiện mới. Thời gian được chấp nhận xấp xỉ, phân bố lớp đã thay đổi bởi quota và history có ranh giới do block/sampling.

Feature validation vẫn là `provisional`, time validation là `accepted_approximate`, `deployment_ready=false`. Hoàn tất preprocess ngoại tuyến chưa chứng nhận ngữ nghĩa byte/length, extractor parity hoặc khả năng phát hiện sớm khi flow đang diễn ra. Kết quả mô hình ở các mục sau chỉ dùng đúng benchmark đã khóa này.

## 3.4. Quá trình huấn luyện baseline

Năm baseline dùng toàn bộ train targets của mỗi dataset; DT/RF/XGBoost/KNN có hai trial, LinearSVC một trial, tổng 9 trial/dataset. Các notebook kiểm tra schema, feature hữu hạn, marker và common targets trước khi fit. Cả 10 run FINAL đều ghi completed và test_completed=true. Trial chọn theo validation Macro-F1, không refit trên train + validation; test dùng mô hình đã chốt.

*Bảng 3.22. Kết quả lựa chọn trial baseline bằng validation Macro-F1*

| Dataset | Mô hình | Macro-F1 trial 1 | Macro-F1 trial 2 | Trial được chọn và tham số chính |
| --- | --- | ---: | ---: | --- |
| CICIDS2017 | Decision Tree | 0,9805 | 0,9073 | Trial 1, depth 20 |
| CICIDS2017 | Random Forest | 0,9928 | 0,8550 | Trial 1, depth 10, 200 cây |
| CICIDS2017 | XGBoost | 0,9955 | 0,9961 | Trial 2, depth 3, 996 rounds được giữ |
| CICIDS2017 | LinearSVC | 0,7744 | — | Trial 1, C = 0,1 |
| CICIDS2017 | KNN | 0,9748 | 0,9711 | Trial 1, k = 5 |
| CICDDoS2019 | Decision Tree | 0,7223 | 0,7075 | Trial 1, depth 20 |
| CICDDoS2019 | Random Forest | 0,7334 | 0,7191 | Trial 1, depth 20, 200 cây |
| CICDDoS2019 | XGBoost | 0,7251 | 0,7261 | Trial 2, depth 3, 360 rounds được giữ |
| CICDDoS2019 | LinearSVC | 0,5692 | — | Trial 1, C = 0,1 |
| CICDDoS2019 | KNN | 0,6965 | 0,6996 | Trial 2, k = 11 |

CICIDS2017 chọn RF depth 10 và XGBoost depth 3; CICDDoS2019 chọn RF depth 20 và XGBoost depth 3. XGBoost giữ 996 và 360 rounds tương ứng. Bên trong trial, round chọn theo validation logloss không weight với patience 50; giữa các trial, tiêu chí là Macro-F1. Không đồng nhất hai bước lựa chọn này.

LinearSVC hội tụ sau 139 iteration trên CICIDS2017 và 211 trên CICDDoS2019, không có warning được ghi trong trial FINAL. Kết quả thấp của cấu hình C=0,1 không xuất phát từ dừng trước hội tụ. Tìm kiếm cấu hình còn nhỏ; bảng phản ánh các trial đã chạy, chưa phải tối ưu toàn diện từng thuật toán. Baseline chọn theo validation là XGBoost cho CICIDS2017 và RF cho CICDDoS2019; thứ hạng test không được dùng để đổi lựa chọn này.

## 3.5. Quá trình huấn luyện TCN

### 3.5.1. Epoch và checkpoint được lựa chọn

*Bảng 3.23. Diễn biến validation và checkpoint tốt nhất của A0/A1/A2*

| Dataset | Biến thể | Val Macro-F1 epoch 1 | Epoch tốt nhất / đã chạy | Val Macro-F1 tốt nhất | Val Macro-F1 epoch cuối | Kết thúc |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| CICIDS2017 | A0 | 0,8738 | 47 / 60 | 0,9888 | 0,9884 | Đạt giới hạn 60 epoch |
| CICIDS2017 | A1 | 0,9051 | 34 / 54 | 0,9864 | 0,9860 | Early stopping |
| CICIDS2017 | A2 | 0,9193 | 57 / 60 | 0,9876 | 0,9864 | Đạt giới hạn 60 epoch |
| CICDDoS2019 | A0 | 0,6628 | 28 / 38 | 0,8113 | 0,8057 | Early stopping |
| CICDDoS2019 | A1 | 0,7127 | 9 / 19 | 0,8088 | 0,7980 | Early stopping |
| CICDDoS2019 | A2 | 0,7152 | 28 / 38 | 0,8243 | 0,8121 | Early stopping |

A0/A1 có 75.850 tham số trên CICIDS2017, A2 có 80.715; trên CICDDoS2019 tương ứng là 19.564 và 21.037. Khác biệt giữa hai dataset phù hợp với channels 64/32 và số lớp 10/12, thay vì dùng chung một kiến trúc kích thước cố định như các run cũ.

Các run đều nạp lại best checkpoint trước test. Theo báo cáo Train, sáu hash checkpoint TCN khớp best_metadata và test_protocol, nên metric test gắn với checkpoint được chọn bằng validation, không mặc định là epoch cuối. Mỗi dataset chỉ có một seed TCN; các chênh lệch nhỏ chưa có độ lệch chuẩn hoặc khoảng tin cậy.

### 3.5.2. Diễn biến học và ý nghĩa dừng sớm

A2 CICIDS2017 tăng validation Macro-F1 từ 0,9193 ở epoch 1 lên 0,9876 tại epoch 57. Train loss giảm tiếp từ 0,0133 ở checkpoint xuống 0,0119 tại epoch 60, nhưng validation Macro-F1 còn 0,9864. A0 đạt điểm tốt nhất ở epoch 47; A1 ở epoch 34 rồi dừng tại 54. Giảm train loss tiếp không bảo đảm cải thiện metric chọn model.

Trên CICDDoS2019, A2 đạt checkpoint epoch 28 và dừng epoch 38. A1 đạt điểm tốt nhất sớm ở epoch 9; dù train loss và validation loss tiếp tục giảm đến epoch 19, Macro-F1 lại giảm từ 0,8088 xuống 0,7980. Scheduler giảm LR sau các epoch 23/33/38 của A0, 14/19 của A1 và 22/33/38 của A2; LR mới áp dụng từ epoch kế tiếp. Chưa có run đối chứng tắt scheduler để định lượng riêng lợi ích của nó.

![Diễn biến loss và validation Macro-F1 của A2 trên CICIDS2017.](../artifacts/tcn/cicids2017/tcn_comparison/FINAL/A2_tcn_attention/figures/learning_curves.png)

*Hình 3.7. Diễn biến loss và validation Macro-F1 của A2 trên CICIDS2017.*

![Diễn biến loss và validation Macro-F1 của A2 trên CICDDoS2019.](../artifacts/tcn/cicddos2019/tcn_comparison/FINAL/A2_tcn_attention/figures/learning_curves.png)

*Hình 3.8. Diễn biến loss và validation Macro-F1 của A2 trên CICDDoS2019.*

A0 dùng CE, A1/A2 dùng weighted CE, nên không xếp hạng model bằng cách so trực tiếp độ lớn loss khác hàm mục tiêu. Train accuracy trong log là số đo online khi model còn cập nhật và dropout hoạt động; validation đo model cố định ở chế độ eval cuối epoch.

## 3.6. Kết quả trên CICIDS2017

### 3.6.1. Kết quả tổng hợp

Tám mô hình đánh giá cùng 29.887 target test, gồm 7.485 BENIGN. Các cột P/R là Macro-Precision/Macro-Recall; metric dùng thang 0–1, riêng FPR là %. Số liệu bảng giữ mức làm tròn của báo cáo Train; chênh lệch điểm phần trăm được dẫn từ metric gốc trong báo cáo đó.

*Bảng 3.24. Kết quả validation và test trên benchmark CICIDS2017 10 lớp*

| Mô hình | Val Macro-F1 | Test Accuracy | Test P | Test R | Test Macro-F1 | Test Weighted-F1 | FPR BENIGN (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Decision Tree | 0,9805 | 0,9883 | 0,9735 | 0,9785 | 0,9758 | 0,9883 | 2,5651 |
| Random Forest | 0,9928 | 0,9957 | 0,9887 | 0,9957 | 0,9921 | 0,9957 | 1,2959 |
| **XGBoost** | **0,9961** | **0,9965** | **0,9905** | **0,9979** | **0,9941** | **0,9965** | **1,2024** |
| LinearSVC | 0,7744 | 0,8190 | 0,7463 | 0,8415 | 0,7646 | 0,8205 | 39,9198 |
| KNN | 0,9748 | 0,9760 | 0,9667 | 0,9837 | 0,9748 | 0,9758 | 7,8557 |
| TCN A0 | 0,9888 | 0,9924 | 0,9854 | 0,9875 | 0,9864 | 0,9924 | 1,8971 |
| TCN A1 | 0,9864 | 0,9905 | 0,9741 | 0,9877 | 0,9805 | 0,9905 | 2,7923 |
| TCN A2 | 0,9876 | 0,9895 | 0,9786 | 0,9847 | 0,9815 | 0,9895 | 3,2064 |

XGBoost dẫn đầu validation và test: test Macro-F1 0,9941, Accuracy 0,9965, FPR 1,2024%. Macro-F1 test cao hơn RF 0,2002 điểm phần trăm và TCN A0 0,7678 điểm phần trăm. A0 là biến thể TCN tốt nhất; A2 đạt 0,9815, thấp hơn A0 và hai ensemble cây dẫn đầu.

FPR thấp nhất của XGBoost vẫn tương ứng 90/7.485 BENIGN bị báo thành tấn công; A2 có 240 trường hợp trên cùng tập. LinearSVC có FPR 39,9198%, cho thấy Accuracy tổng thể cần đi cùng tải cảnh báo giả. Các cấu hình TCN hiện tại chưa cải thiện baseline mạnh nhất của benchmark này.

### 3.6.2. Kết quả từng lớp

*Bảng 3.25. F1 từng lớp trên test CICIDS2017, thang 0–1*

| Lớp | Support test | XGBoost | TCN A0 | TCN A1 | TCN A2 |
| --- | ---: | ---: | ---: | ---: | ---: |
| BENIGN | 7.485 | 0,9935 | 0,9858 | 0,9821 | 0,9800 |
| Bot | 292 | 0,9733 | 0,9444 | 0,9082 | 0,9158 |
| DDoS | 4.928 | 0,9996 | 0,9993 | 0,9998 | 0,9995 |
| DoS GoldenEye | 1.408 | 0,9863 | 0,9968 | 0,9950 | 0,9922 |
| DoS Hulk | 6.592 | 0,9970 | 0,9961 | 0,9973 | 0,9959 |
| DoS Slowhttptest | 829 | 0,9958 | 0,9928 | 0,9904 | 0,9922 |
| DoS slowloris | 884 | 0,9966 | 0,9706 | 0,9678 | 0,9747 |
| FTP-Patator | 1.158 | 1,0000 | 0,9914 | 0,9881 | 0,9872 |
| PortScan | 5.440 | 0,9999 | 0,9962 | 0,9945 | 0,9919 |
| SSH-Patator | 871 | 0,9989 | 0,9908 | 0,9818 | 0,9858 |

Bot là lớp ít target test nhất và có F1 thấp tương đối: XGBoost 0,9733, A0 0,9444, A1 0,9082 và A2 0,9158. XGBoost có recall Bot 1,0000 nhưng precision 0,9481, nên không thể gọi là hoàn toàn không có lỗi Bot. A0 lại hơn XGBoost ở F1 DoS GoldenEye, cho thấy dẫn đầu Macro-F1 không đồng nghĩa tốt nhất ở mọi lớp.

Các lớp Web Attack, Infiltration và Heartbleed không thuộc benchmark hiện tại; kết quả không chứng minh khả năng phát hiện chúng. Tập test đủ support cho cả 10 lớp giữ lại nhưng Bot chỉ thuộc 8 component, cần giữ giới hạn này khi diễn giải.

![Confusion matrix chuẩn hóa theo hàng của A2 trên test CICIDS2017 10 lớp.](../artifacts/tcn/cicids2017/tcn_comparison/FINAL/A2_tcn_attention/figures/test_confusion_normalized.png)

*Hình 3.9. Confusion matrix chuẩn hóa theo hàng của A2 trên test CICIDS2017 10 lớp.*

## 3.7. Kết quả trên CICDDoS2019

### 3.7.1. Kết quả tổng hợp

Tám mô hình đánh giá cùng 29.973 target test, gồm 7.509 BENIGN. Quy ước thang đo giống mục 3.6.1.

*Bảng 3.26. Kết quả validation và test trên benchmark CICDDoS2019 12 lớp*

| Mô hình | Val Macro-F1 | Test Accuracy | Test P | Test R | Test Macro-F1 | Test Weighted-F1 | FPR BENIGN (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Decision Tree | 0,7223 | 0,8304 | 0,7478 | 0,7499 | 0,7450 | 0,8297 | 0,4794 |
| Random Forest | 0,7334 | 0,8473 | 0,7718 | 0,7650 | 0,7626 | 0,8427 | **0,0533** |
| XGBoost | 0,7261 | 0,8470 | 0,7754 | 0,7758 | 0,7694 | 0,8424 | 0,3995 |
| LinearSVC | 0,5692 | 0,6669 | 0,5843 | 0,5952 | 0,5638 | 0,6557 | 19,3102 |
| KNN | 0,6996 | 0,8111 | 0,7367 | 0,7205 | 0,7222 | 0,8056 | 0,6259 |
| TCN A0 | 0,8113 | 0,8856 | 0,8451 | 0,8272 | 0,8234 | 0,8792 | 0,7990 |
| TCN A1 | 0,8088 | 0,8813 | 0,8327 | 0,8240 | 0,8201 | 0,8766 | 2,5436 |
| **TCN A2** | **0,8243** | **0,8857** | **0,8475** | **0,8317** | **0,8308** | **0,8839** | 0,8523 |

A2 dẫn đầu validation và test, đạt test Macro-F1 0,8308, Accuracy 0,8857 và Weighted-F1 0,8839. Macro-F1 cao hơn XGBoost 6,1398 điểm phần trăm và RF 6,8227 điểm phần trăm. Cả ba TCN vượt năm baseline về Macro-F1 test, nhưng chưa có đối chứng loại/đảo history để tách lợi ích ngữ cảnh khỏi kiến trúc.

RF đạt FPR thấp nhất 0,0533%, tương ứng 4/7.509 BENIGN bị báo sai, so với 30 của XGBoost, 60 của A0 và 64 của A2. A2 tốt nhất về phân loại đa lớp tổng thể, còn RF giảm cảnh báo giả tốt hơn trong các run này. RF vẫn là baseline được chọn bằng validation; XGBoost có test Macro-F1 cao hơn RF là quan sát sau đánh giá, không thay đổi quy tắc lựa chọn.

### 3.7.2. Kết quả từng lớp và nhầm lẫn chính

*Bảng 3.27. F1 từng lớp trên test CICDDoS2019, thang 0–1*

| Lớp | Support test | Random Forest F1 | XGBoost F1 | TCN A0 F1 | TCN A2 F1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| BENIGN | 7.509 | 0,9995 | 0,9979 | 0,9956 | 0,9955 |
| DrDoS_DNS | 2.432 | 0,6381 | 0,6174 | 0,7859 | 0,7614 |
| DrDoS_LDAP | 1.600 | 0,5406 | 0,5636 | 0,7156 | 0,7228 |
| DrDoS_MSSQL | 2.304 | 0,9679 | 0,9661 | 0,9786 | 0,9784 |
| DrDoS_NetBIOS | 2.176 | 0,9670 | 0,9646 | 0,9622 | 0,9624 |
| DrDoS_NTP | 1.152 | 0,9857 | 0,9811 | 0,9965 | 0,9905 |
| DrDoS_SNMP | 2.432 | 0,8149 | 0,8003 | 0,9295 | 0,9307 |
| DrDoS_SSDP | 1.728 | 0,3653 | 0,3376 | 0,2704 | 0,4055 |
| DrDoS_UDP | 1.920 | 0,5841 | 0,5982 | 0,6333 | 0,6050 |
| Syn | 1.344 | 0,8340 | 0,8410 | 0,9168 | 0,9159 |
| TFTP | 4.736 | 0,9960 | 0,9977 | 0,9919 | 0,9945 |
| UDP-lag | 640 | 0,4575 | 0,5672 | 0,7046 | 0,7068 |

A2 cải thiện so với baseline ở LDAP, SNMP và UDP-lag. So với A0, mức tăng nổi bật nằm ở SSDP, từ F1 0,2704 lên 0,4055, trong khi DNS và UDP giảm. Hiệu quả attention không đồng đều theo lớp.

*Bảng 3.28. Các cặp nhầm lẫn lớn của A2 trên test CICDDoS2019*

| Nhãn thật → dự đoán | Số target sai | Tỷ lệ trong lớp thật |
| --- | ---: | ---: |
| DrDoS_SSDP → DrDoS_UDP | 1.140 / 1.728 | 65,9722% |
| DrDoS_UDP → DrDoS_SSDP | 567 / 1.920 | 29,5313% |
| DrDoS_DNS → DrDoS_LDAP | 695 / 2.432 | 28,5773% |
| UDP-lag → Syn | 209 / 640 | 32,6563% |

SSDP có recall chỉ 0,3397, dù A2 có Macro-F1 tổng thể cao nhất. Khi gộp mọi nhãn tấn công thành một nhóm, recall phát hiện tấn công A2 đạt 0,9998, nhưng Macro-F1 phân loại 12 lớp chỉ 0,8308: mô hình phát hiện phần lớn flow tấn công song còn nhầm loại. Hai mục tiêu này cần được báo riêng. WebDDoS đã loại khỏi phạm vi, không có metric của lớp này trong benchmark v2.

![Confusion matrix chuẩn hóa theo hàng của A2 trên test CICDDoS2019 12 lớp.](../artifacts/tcn/cicddos2019/tcn_comparison/FINAL/A2_tcn_attention/figures/test_confusion_normalized.png)

*Hình 3.10. Confusion matrix chuẩn hóa theo hàng của A2 trên test CICDDoS2019 12 lớp.*

## 3.8. Phân tích đối chiếu và chi phí thực nghiệm

### 3.8.1. Ảnh hưởng của weighting và attention

*Bảng 3.29. Chênh lệch Macro-F1 giữa các cấu hình TCN, đơn vị điểm phần trăm*

| Dataset | Đối chiếu | Δ validation (đpt) | Δ test (đpt) | Diễn giải |
| --- | --- | ---: | ---: | --- |
| CICIDS2017 | A1 − A0 | −0,2410 | −0,5902 | Weighted CE làm giảm Macro-F1 trong run này |
| CICIDS2017 | A2 − A1 | +0,1270 | +0,1018 | Attention/head nối cải thiện nhẹ so với A1 |
| CICIDS2017 | A2 − A0 | −0,1140 | −0,4884 | Phần mở rộng chưa vượt TCN CE cơ sở |
| CICDDoS2019 | A1 − A0 | −0,2463 | −0,3306 | Weighted CE riêng lẻ chưa cải thiện |
| CICDDoS2019 | A2 − A1 | +1,5515 | +1,0694 | Attention/head nối cải thiện so với cùng weighted loss |
| CICDDoS2019 | A2 − A0 | +1,3052 | +0,7388 | Cấu hình kết hợp tốt hơn mốc A0 |

Weighted CE làm giảm Macro-F1 ở cả hai dataset trong các run hiện tại. FPR tăng từ 1,8971% lên 2,7923% ở CICIDS2017 và từ 0,7990% lên 2,5436% ở CICDDoS2019 khi chuyển A0 → A1. Ví dụ Bot CICIDS2017 có recall tăng từ 0,9589 lên 0,9658 nhưng precision giảm từ 0,9302 xuống 0,8571, khiến F1 giảm. Tăng ưu tiên lớp ít mẫu chưa bảo đảm tăng F1.

A2 cải thiện so với A1 trên cả validation/test của hai bộ, rõ hơn ở CICDDoS2019. Tuy nhiên, A2 chỉ vượt A0 trên CICDDoS2019, còn CICIDS2017 thấp hơn A0 0,4884 điểm phần trăm test. Kết luận về attention vì vậy phụ thuộc dataset và mốc đối chiếu. Cần thêm attention + CE không weight, nhiều seed và đối chứng head để tách tác động loss/readout/số tham số; chênh lệch hiện tại chưa có bằng chứng ý nghĩa thống kê.

### 3.8.2. Ảnh hưởng của độ dài history

*Bảng 3.30. Macro-F1 của hai nhóm độ dài history ở đầu và cuối dải 1–16 trên test*

| Dataset / mô hình | Target có history = 1 | Macro-F1 nhóm history = 1 | Target có history = 16 | Macro-F1 nhóm history = 16 |
| --- | ---: | ---: | ---: | ---: |
| CICIDS2017 / A0 | 1.461 | 0,8575 | 19.987 | 0,9920 |
| CICIDS2017 / A2 | 1.461 | 0,8409 | 19.987 | 0,9893 |
| CICDDoS2019 / A0 | 1.471 | 0,6621 | 19.047 | 0,8285 |
| CICDDoS2019 / A2 | 1.471 | 0,6546 | 19.047 | 0,8383 |

Các nhóm trên chỉ gồm valid length 1 và 16, chưa bao gồm toàn test; chúng không thiếu lớp trong mapping. Macro-F1 nhóm một flow thấp hơn nhóm đủ lịch sử, nhưng đây là các target khác nhau với phân bố khác nhau. Kết quả chưa chứng minh thêm history sẽ cải thiện cùng một target. Các nhóm test dùng phân tích sau đánh giá, không dùng chọn lại model hoặc độ dài cửa sổ.

### 3.8.3. Thời gian, kích thước và tài nguyên

Baseline đo thời gian fit của trial được chọn; predict time gồm dự đoán theo batch và ghép kết quả, không gồm đọc dữ liệu/tính metrics. TCN đo train + validation và các công việc trong khoảng đo; evaluate test gồm dựng window, chuyển thiết bị, inference và tính loss, không gồm tải split hay các metrics tính sau đó. Batch dự đoán baseline là 4.096, riêng KNN 1.024; TCN 256.

*Bảng 3.31. Chi phí của trial baseline được chọn và file best_model.joblib*

| Dataset | Mô hình | Fit trial chọn (giây) | Predict test (giây) | Target/giây | File (KiB) |
| --- | --- | ---: | ---: | ---: | ---: |
| CICIDS2017 | Decision Tree | 1,382 | 0,015 | 2.006.580 | 26,54 |
| CICIDS2017 | Random Forest | 13,211 | 0,771 | 38.754 | 3392,41 |
| CICIDS2017 | XGBoost | 84,399 | 1,177 | 25.383 | 1833,14 |
| CICIDS2017 | LinearSVC | 15,773 | 0,032 | 945.447 | 3,55 |
| CICIDS2017 | KNN | 0,145 | 11,926 | 2.506 | 2364,90 |
| CICDDoS2019 | Decision Tree | 1,242 | 0,017 | 1.733.094 | 240,20 |
| CICDDoS2019 | Random Forest | 17,743 | 1,223 | 24.516 | 35727,10 |
| CICDDoS2019 | XGBoost | 50,605 | 0,506 | 59.263 | 836,17 |
| CICDDoS2019 | LinearSVC | 59,041 | 0,036 | 826.495 | 3,83 |
| CICDDoS2019 | KNN | 0,110 | 12,997 | 2.306 | 2200,05 |

*Bảng 3.32. Số tham số, checkpoint và tài nguyên TCN đã ghi nhận*

| Dataset | Model | Số tham số | Checkpoint (KiB) | Train + val (giây) | Evaluate test (giây) | Target/giây | Peak CUDA allocated (MiB) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CICIDS2017 | A0 | 75.850 | 308,95 | 1465,14 | 1,528 | 19.559 | 88,66 |
| CICIDS2017 | A1 | 75.850 | 308,95 | 1117,18 | 1,397 | 21.399 | 88,66 |
| CICIDS2017 | A2 | 80.715 | 329,15 | 1499,64 | 2,041 | 14.643 | 91,08 |
| CICDDoS2019 | A0 | 19.564 | 88,64 | 765,12 | 1,280 | 23.412 | 205,64 |
| CICDDoS2019 | A1 | 19.564 | 88,64 | 385,82 | 1,282 | 23.376 | 205,64 |
| CICDDoS2019 | A2 | 21.037 | 95,59 | 799,73 | 1,368 | 21.908 | 205,66 |

KiB = 1.024 byte, MiB = 1.024² byte. KNN fit nhanh nhưng predict test mất khoảng 12–13 giây, nên chi phí học thấp không đồng nghĩa suy luận thấp. A2 tăng 4.865 tham số so với A1 ở CICIDS2017, khoảng 6,4%, và 1.473 ở CICDDoS2019, khoảng 7,5%. A1 có tổng thời gian thấp hơn đi kèm dừng sớm hơn, chưa chứng minh mỗi epoch nhanh hơn.

Checkpoint A2 khoảng 329,15 KiB ở CICIDS2017 và 95,59 KiB ở CICDDoS2019, chưa gồm scaler/schema/mapping của run cha, runtime và history buffer. Peak CUDA allocated là bộ nhớ PyTorch ghi nhận, không phải toàn VRAM tiến trình; peak CPU RAM chưa đo. Throughput trong bảng là target/giây ngoại tuyến trong phạm vi đo, chưa phải thông lượng packet hoặc end-to-end realtime. Phần cứng, batch và phạm vi đo khác nhau nên chưa kết luận mức tăng tốc công bằng giữa các model.

## 3.9. Kết quả triển khai trên Linux

Ứng dụng đã hoàn thành luồng packet thật → flow → feature → preprocessing/scaler → history/mask → TCN → kết quả web/CSV trên Kali Linux trong VMware. Phần này cập nhật đến ngày 22/11/2026 từ tài liệu kiểm thử của gói và log/summary do người triển khai cung cấp. Phiên Linux thật xác nhận CICIDS2017/A2; không suy rộng thành nghiệm thu capture thật cho mọi dataset/model hoặc mọi máy Linux. Cờ `deployment_ready=false` trong artifact benchmark phản ánh trạng thái kiểm chứng dữ liệu lúc tạo artifact, được giữ nguyên; không dùng cờ đó để phủ nhận chức năng Live đã chạy hoặc đổi thành chứng nhận độ chính xác thực tế.

### 3.9.1. Môi trường Linux và phiên bản extractor

*Bảng 3.33. Môi trường triển khai Kali Linux đã ghi nhận*

| Thành phần | Giá trị |
| --- | --- |
| Hệ điều hành và nền tảng | Kali GNU/Linux Rolling 2026.2, x86_64, máy ảo VMware |
| Python | 3.13.12, 64 bit, virtual environment riêng của ứng dụng |
| Thư viện model | PyTorch 2.11.0+cpu; NumPy 2.5.4; pandas 3.0.6; SciPy 1.18.1; scikit-learn 1.9.1; joblib 1.6.0 |
| Capture | libpcap 1.11.0, TPACKET_V3; gọi qua ctypes |
| Interface được chọn | eth0, IPv4 192.168.142.129 |
| Quyền | CAP_NET_RAW cấp tạm cho tiến trình qua setpriv, chạy dưới UID/GID người dùng Kali |
| Model của phiên thật | CICIDS2017, A2_tcn_attention, CPU |
| Feature contract | legacy-captured-tail-v1 |

Ứng dụng nạp libpcap và liệt kê được interface khi chưa có quyền capture, nhưng preflight trả `permission_denied` nếu thiếu CAP_NET_RAW. Sau khi người vận hành chạy bằng quyền tạm, probe trả `ready_to_check`; quyền mở handle và link type chỉ được xác nhận khi Start, không suy từ việc liệt kê interface. Giao diện VMware eth0 quan sát lưu lượng liên quan máy ảo, không đại diện toàn bộ lưu lượng máy Windows chủ hoặc toàn mạng LAN.

### 3.9.2. Kết quả kiểm chứng tương thích đặc trưng

Trong phạm vi môn học, CSV train và bundle đã khóa được xem là dữ liệu tham chiếu, chấp nhận sai khác trích xuất khi chạy Live. Không thực hiện chiến dịch đối chiếu đầy đủ PCAP–CSV và không đặt yêu cầu parity làm điều kiện chạy demo. Các kiểm thử parser/flow, fixture và streaming xác nhận hành vi chương trình theo contract hiện tại; số chiều hoặc tên cột giống nhau không chứng minh byte/length và lifecycle hoàn toàn tương đương nguồn train.

Phiên Kali ghi nhận 36 packet lớn và 86 packet có byte đuôi ngoài chiều dài IP, tổng 492 byte đuôi. Các bộ đếm mô tả đặc điểm packet quan sát được, chưa xác định nguyên nhân hoặc lượng sai số feature. Không tự cộng padding, đổi contract hoặc chỉnh adapter để làm số liệu khớp. Cả 44 flow trong phiên đều qua kiểm tra đầu vào và được dự đoán, nhưng điều này chưa đo được độ chính xác nhãn trên mạng thật.

### 3.9.3. Kết quả đóng gói và đối chiếu suy luận Windows Linux

Gói portable có hai bundle, tổng cộng sáu checkpoint A0/A1/A2, được kiểm tra file theo SHA256 và sử dụng đường dẫn tương đối với vị trí ứng dụng. Không cần đọc notebook, dữ liệu train hoặc artifact gốc khi chạy. Hướng dẫn cài Python, thư viện CPU, libpcap và quyền capture nằm tại [hướng dẫn Linux](../model_depoy/docs/LINUX.md); kết quả kiểm thử trước đó tại [báo cáo kiểm thử ứng dụng](../model_depoy/docs/VALIDATION.md).

*Bảng 3.34. Phạm vi kiểm thử chức năng và suy luận khi triển khai*

| Môi trường | Bằng chứng | Phạm vi kết luận |
| --- | --- | --- |
| Windows, regression hỗ trợ Linux | 76 bài: 75 đạt, 1 bỏ qua do quyền tạo symlink | CSV/HTTP, streaming, bundle, portable và các chức năng liên quan; không thay cho capture Linux |
| Kali WSL2, Python 3.14.7 | 12 bài chức năng và 25 bài HTTP/lịch sử đạt | Parser, quyền, pipeline/engine mô phỏng và lịch sử; không phải suy luận model thật trong VMware |
| Kali VMware, Python 3.13.12 | Worker nạp hai bundle và dự đoán 5 dòng cho mỗi model, cả sáu cấu hình | Smoke CPU đạt trong lần kiểm tra được cung cấp; đã từng có worker lỗi native ở lần chạy khác |
| Windows/Npcap, A2 hai dataset | Phiên chính 180 giây và phiên mở lại 3 giây đều completed | Capture thật, tiếp tục khi dữ liệu lỗi, dự đoán trước Stop và lưu CSV |
| Kali VMware/libpcap, CICIDS2017/A2 | Phiên thật 337 packet, 44 dự đoán, completed | Toàn luồng Live hoạt động trên cấu hình được ghi nhận |

Trên Windows, phiên chính CICIDS2017 nhận 75.960 packet, trích 217 flow, dự đoán 208 và loại 9 flow; backend báo 1.767 drops nhưng phiên tiếp tục, có 57 dự đoán trước Stop. CICDDoS2019 nhận 17.963 packet, trích 217 flow, dự đoán 212, loại 5 flow và có 33 dự đoán trước Stop; drops báo bằng 0. Cả hai kết thúc `completed/degraded`; phiên mở lại cũng hoàn thành. Đây là bằng chứng giữ chức năng khi dữ liệu không đầy đủ.

Chưa có phép đối chiếu cùng đầu vào trên hai OS với logits/history/mask được thu và so trực tiếp. Không dùng smoke test hoặc nhãn trùng để tuyên bố logits Windows–Linux tương đương theo tolerance. Capture thật Linux với CICDDoS2019 và A0/A1 chưa được xác nhận trong các log được cung cấp.

### 3.9.4. Kịch bản replay PCAP

Chưa thực hiện replay PCAP có ground truth để nghiệm thu. Phần triển khai hiện phục vụ đọc CSV và capture live; kết quả live dưới đây không được xem là kết quả replay hoặc phép kiểm chứng parity với CSV train.

### 3.9.5. Kịch bản lưu lượng bình thường trong lab

Phiên `20261121-4d6e529f87f2` chạy CICIDS2017/A2 trên eth0, từ 12:19:41,966 đến 12:24:44,491 UTC ngày 21/11/2026, tương ứng khoảng 19:19–19:24 giờ Việt Nam, dài khoảng 302,524 giây. Log HTTP do người triển khai cung cấp cho thấy cursor kết quả tăng trong lúc capture, trước Stop; summary là số liệu cuối phiên, gồm cả phần xử lý khi Stop.

*Bảng 3.35. Kết quả phiên Live CICIDS2017/A2 trên Kali Linux*

| Chỉ tiêu | Giá trị |
| --- | ---: |
| Packet nhận / parse thành công | 337 / 337 |
| Flow trích xuất / dự đoán thành công | 44 / 44 |
| Flow bị bỏ | 0 |
| Drops backend báo | 0 |
| Nhãn BENIGN / DoS Hulk do model dự đoán | 42 / 2 |
| Flow đang mở / chờ xử lý sau Stop | 0 / 0 |
| Queue/reorder sau Stop | 0 byte |
| Queue lớn nhất được ghi nhận | 58.881 byte |
| Trạng thái / chất lượng | completed / no_reported_loss |

Summary ghi `complete=true`, `error=null`, `stop_requested=true` và lý do đã đóng capture, drain queue, flush flow. Các dấu hiệu này xác nhận kết thúc sạch theo bộ đếm ứng dụng. Drops bằng 0 chỉ phản ánh thống kê backend báo được, không chứng minh tuyệt đối không mất packet. Phiên là lưu lượng thông thường khi demo, chưa có bộ nhãn độc lập để coi toàn bộ 44 flow là ground truth BENIGN.

### 3.9.6. Kịch bản tấn công trong lab

Chưa có phiên tấn công lab được gắn nhãn và đối soát trong bằng chứng Linux hiện tại. Hai kết quả DoS Hulk là nhãn model phát ra, không xác nhận có tấn công thật; cũng chưa đủ cơ sở tính false positive. Chưa báo cáo precision, recall, Macro-F1 hoặc FPR của Live từ phiên này.

### 3.9.7. Độ trễ và tỷ lệ cảnh báo nhầm trong vận hành

*Bảng 3.36. Độ trễ và tài nguyên ghi nhận trong phiên Kali Linux*

| Chỉ tiêu | p50 | p95 | Phạm vi đo |
| --- | ---: | ---: | --- |
| Prediction latency | 121,308 giây | 122,461 giây | 44 mẫu, từ thời điểm cuối flow đến phát kết quả |
| End-to-end latency | 121,400 giây | 174,307 giây | 44 mẫu, từ thời điểm bắt đầu flow đến phát kết quả |
| Thời gian batch suy luận | 179,062 ms | 513,861 ms | 22 batch |

Độ trễ khoảng hai phút phù hợp watermark 121 giây, không phải thời gian model tính toán đơn thuần. Ở snapshot cuối, queue lag là 0,951 ms; CPU là 24,471% theo quy ước một logical CPU bằng 100%; RSS hiện tại 477.147.136 byte, khoảng 455,04 MiB. Đây là các giá trị lấy mẫu cuối, không phải CPU/RAM trung bình hoặc đỉnh cả phiên. Chưa có p99, benchmark tải dài hạn hoặc FPR có ground truth.

Trong quá trình chuyển máy, từng xuất hiện worker exit -4; chưa xác định nguyên nhân gốc. Một máy Kali khác gặp exit -8 (shell 136, SIGFPE), với traceback ở phép Conv1d khi smoke test TCN. Thử tắt `torch.backends.mkldnn.enabled` trong tiến trình worker cho mã thoát 0; chạy preflight thông thường vẫn lỗi vì worker mới không kế thừa thiết lập Python trong tiến trình trước. Đã hướng dẫn đặt `torch.backends.mkldnn.enabled = False` sau import torch trong model.py để áp dụng cho đường nạp model, nhưng chưa có xác nhận preflight đầy đủ và Live trên máy này sau sửa. Đây là hướng khắc phục theo kết quả chẩn đoán, chưa kết luận nguyên nhân nội bộ MKLDNN hoặc khả năng tương thích mọi CPU/VM. Cảnh báo NNPACK unsupported hardware từng xuất hiện ở phiên chạy được; cần phân biệt cảnh báo đó với lỗi native làm worker dừng.
## 3.10. Đánh giá tổng hợp và hạn chế

Hai benchmark cung cấp common targets, mapping và split thống nhất cho tám mô hình trên mỗi dataset. Đối chiếu hash nguồn dữ liệu trong báo cáo Train xác nhận năm baseline và TCN cùng tham chiếu benchmark tương ứng. So sánh vẫn khác lượng thông tin: baseline dùng một flow, TCN có thêm history; ngân sách tìm kiếm, regularization và phần cứng cũng khác. Vì vậy, kết quả là chất lượng các cấu hình đã chạy, chưa chứng minh ưu thế tuyệt đối của một họ thuật toán.

Nếu chọn bằng validation Macro-F1, ứng viên là XGBoost cho CICIDS2017 và A2 cho CICDDoS2019. RF CICDDoS2019 là đối chứng đáng giữ khi ưu tiên giảm cảnh báo giả. A1 không cải thiện A0 trong các run hiện tại; A2 cải thiện A1 trên cả hai bộ nhưng chỉ vượt A0 ở CICDDoS2019. Kết quả không hỗ trợ tuyên bố attention vượt mọi baseline trên cả hai dataset.

Phạm vi 10/12 lớp không bao gồm các nhãn đã loại; không so Macro-F1 với benchmark cũ để kết luận mô hình tiến bộ. Quota thay prevalence nhãn, group split trong capture chưa đo tổng quát sang ngày/host/sự kiện mới. Bot và UDP-lag vẫn có ít component đánh giá. Mỗi cấu hình có một seed; CICIDS2017 còn khác seed baseline/TCN, chưa có trung bình nhiều lần, độ lệch chuẩn hoặc khoảng tin cậy.

Thời gian CSV được chấp nhận xấp xỉ; feature validation còn provisional. Softmax chưa calibration, attention weight chưa phải bằng chứng nhân quả hoặc lời giải thích bảo đảm đúng. Live đã hoạt động và có latency p50/p95 cho một phiên Kali CICIDS2017/A2, nhưng chưa có p99, peak CPU/RAM toàn phiên, benchmark tải dài hạn hoặc độ chính xác Live có ground truth. Phần triển khai đáp ứng demo môn học, chưa đủ bằng chứng cho hệ thống phát hiện sẵn sàng vận hành thực tế trên mọi máy và mạng.

## 3.11. Kết chương

EDA làm rõ phân bố lớp, chất lượng và độ dư thừa đặc trưng của hai nguồn; preprocess chuyển thành hai benchmark 200.061 và 200.047 target với 10/12 lớp, chung dữ liệu giữa baseline và TCN, đầy đủ mask/history và các kiểm tra chia tập. Huấn luyện hoàn tất năm baseline và ba TCN trên mỗi bộ. XGBoost dẫn đầu CICIDS2017, A2 dẫn đầu CICDDoS2019; tác động của weighting/attention cần được đọc theo từng đối chiếu cùng FPR và support, trong phạm vi đánh giá ngoại tuyến đã công bố.

Ứng dụng triển khai bổ sung dự đoán CSV, capture/predict liên tục, bộ lọc và đọc lại lịch sử. Capture thật A2 đã hoàn thành cho hai dataset trên Windows và CICIDS2017 trên Kali Linux; phiên Linux có 44 dự đoán, Stop sạch. Đây là kết quả hoàn thành chức năng, chưa chuyển các metric benchmark thành độ chính xác trên mạng thật.

# KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN

## 1. Kết quả đạt được

Đề tài xây dựng quy trình khảo sát và tiền xử lý hai nguồn CSV với quy mô khác nhau, phân biệt record rỗng/thiếu nhãn với lỗi feature, xử lý giá trị không hữu hạn và metadata không hợp lệ, đồng thời xác định phạm vi nhãn có thể đánh giá. Hai benchmark mới có 200.061 target CICIDS2017 10 lớp và 200.047 target CICDDoS2019 12 lớp, với common targets, history, mask, schema và kiểm tra cách ly split.

Trên các benchmark này, năm baseline và ba cấu hình TCN được huấn luyện, đánh giá cho mỗi dataset. Đóng góp thực hiện gồm dựng chuỗi theo block/host đích, giữ target thiếu history, readout attention nối last state và hệ thống artifact truy vết. Các thuật toán nền và nguyên lý TCN được kế thừa; việc sử dụng chúng không được xem là một thuật toán hoàn toàn mới.

XGBoost dẫn đầu CICIDS2017 với test Macro-F1 0,9941; TCN A2 đạt 0,9815 và chưa vượt baseline mạnh nhất. Trên CICDDoS2019, A2 dẫn đầu với Macro-F1 0,8308, hơn XGBoost 6,1398 điểm phần trăm, nhưng RF có FPR thấp hơn. A1 giảm Macro-F1 so với A0 trên cả hai bộ; A2 cải thiện A1 ở cả hai, chỉ vượt A0 trên CICDDoS2019. Các kết quả xác định lợi ích và giới hạn của thiết kế trong những run đã thực hiện.

Gói model_depoy triển khai CPU với hai bundle và sáu lựa chọn model, hỗ trợ CSV, Live và lịch sử qua web localhost. Windows/Npcap đã xác nhận A2 cho cả hai dataset và tiếp tục chạy khi drops/flow lỗi; Kali VMware/libpcap đã xác nhận CICIDS2017/A2 với 337 packet và 44 dự đoán, kết thúc completed/no_reported_loss. Kết quả được lưu CSV và summary để xem lại; gói ZIP không chứa runtime hoặc môi trường ảo của máy phát triển.

## 2. Những hạn chế còn tồn tại

Mỗi cấu hình chốt mới có một seed, chưa đo độ biến thiên qua nhiều lần chạy; baseline và TCN CICIDS2017 dùng seed khác nhau. Phạm vi đã thu hẹp còn 10/12 lớp, không chứng minh khả năng nhận diện các nhãn bị loại. Một số lớp còn ít component đánh giá; quota và group split trong capture chưa đại diện phân bố tự nhiên hoặc khả năng tổng quát sang mạng, ngày, host và sự kiện mới.

Thứ tự thời gian còn xấp xỉ; byte/length semantics và extractor parity chưa hoàn tất kiểm chứng, được chấp nhận là giới hạn của demo môn học. Có số liệu vận hành và latency p50/p95 cho một phiên Linux, nhưng chưa có ground truth Live, p99, peak CPU/RAM toàn phiên hoặc benchmark thông lượng. Capture Linux chưa xác nhận đủ hai dataset/sáu model trên mạng thật. Một máy Kali khác gặp SIGFPE tại Conv1d; tắt MKLDNN đã giúp worker thử nghiệm thoát 0 nhưng chưa xác nhận lại toàn luồng sau cấu hình. Vì vậy không bảo đảm chạy trên mọi CPU/VM hoặc độ chính xác trên mạng mới.

## 3. Kiến nghị và hướng phát triển

### 3.1. Hoàn thiện kiểm chứng extractor trên hai dataset

Nếu mở rộng ngoài phạm vi môn học, bổ sung mẫu PCAP–CSV có nguồn rõ ràng để đo sai khác byte/length và lifecycle; hiện không lấy công việc này làm điều kiện sử dụng demo.

### 3.2. Đóng gói và triển khai detector trên Linux

Gói và hướng dẫn Linux đã có; bước tiếp theo là xác nhận lại máy gặp lỗi MKLDNN và capture thật CICDDoS2019, A0/A1 trên Linux. Ghi riêng cấu hình CPU/VM, phiên bản thư viện, log và kết quả Stop/mở lại; không suy rộng từ smoke test sang nghiệm thu Live.

### 3.3. Đánh giá replay và các kịch bản lab

Bổ sung traffic bình thường và tấn công có ground truth để tính FPR/recall Live, đồng thời đo p99, peak RAM/CPU và khả năng chịu tải trên cùng cấu hình.

### 3.4. Đánh giá nhiều seed và độ bất định của kết quả

### 3.5. Thử nghiệm tổng quát hóa sang capture hoặc sự kiện mới

### 3.6. Điều chỉnh tối ưu hóa và phân tích sâu các lớp dễ nhầm

Bổ sung attention + CE không weight, đối chứng không history và thí nghiệm độ dài cửa sổ được chọn bằng validation. Ưu tiên lỗi SSDP–UDP, DNS–LDAP và UDP-lag–Syn trên CICDDoS2019; lặp nhiều seed trên cùng benchmark trước khi kết luận mức cải thiện nhỏ. Đánh giá cùng phần cứng và phạm vi đo khi so chi phí vận hành; nếu tiếp tục điều chỉnh sau khi xem test hiện tại, cần công bố và dùng tập kiểm định mới cho kết luận cuối.

# TÀI LIỆU THAM KHẢO

[1] Canadian Institute for Cybersecurity, University of New Brunswick. *Intrusion detection evaluation dataset CIC IDS2017*. [nguồn](https://www.unb.ca/cic/datasets/ids-2017.html). Truy cập ngày 13/11/2026.

[2] Canadian Institute for Cybersecurity, University of New Brunswick. *DDoS evaluation dataset CIC DDoS2019*. [nguồn](https://www.unb.ca/cic/datasets/ddos-2019.html). Truy cập ngày 13/11/2026.

[3] Bai, S., Kolter, J. Z., và Koltun, V. (2018). *An Empirical Evaluation of Generic Convolutional and Recurrent Networks for Sequence Modeling*. arXiv:1803.01271. [nguồn](https://arxiv.org/abs/1803.01271).

[4] scikit-learn developers. *Metrics and scoring quantifying the quality of predictions*. [nguồn](https://scikit-learn.org/stable/modules/model_evaluation.html). Truy cập ngày 13/11/2026.

[5] Tài liệu và kết quả thực nghiệm của dự án. [Báo cáo EDA](reports/EDA.md), [báo cáo tiền xử lý](reports/preprocess.md), [báo cáo huấn luyện và đánh giá](reports/Train.md), benchmark `current/` và các run `FINAL`, cập nhật ngày 19/11/2026.

# PHỤ LỤC

## Phụ lục A Danh sách đặc trưng và phạm vi nhãn

### A.1. Đặc trưng đầu vào

| STT | Đặc trưng | Nhóm thông tin |
| --- | --- | --- |
| 1 | Flow Duration | Thời gian tồn tại flow |
| 2 | Source Port | Cổng nguồn |
| 3 | Destination Port | Cổng đích |
| 4 | Total Fwd Packets | Số packet chiều đi |
| 5 | Total Backward Packets | Số packet chiều về |
| 6 | Total Length of Fwd Packets | Tổng byte chiều đi theo CSV nguồn |
| 7 | Total Length of Bwd Packets | Tổng byte chiều về theo CSV nguồn |
| 8 | Fwd Packet Length Mean | Độ dài packet trung bình chiều đi |
| 9 | Bwd Packet Length Mean | Độ dài packet trung bình chiều về |
| 10 | Flow IAT Mean | Trung bình khoảng cách thời gian giữa packet |
| 11 | Flow IAT Std | Độ lệch chuẩn khoảng cách thời gian |
| 12 | Flow Bytes/s | Tốc độ byte |
| 13 | Flow Packets/s | Tốc độ packet |
| 14 | Protocol_value:0 | Mã hóa Protocol giá trị 0 |
| 15 | Protocol_value:17 | Mã hóa Protocol giá trị 17 |
| 16 | Protocol_value:6 | Mã hóa Protocol giá trị 6 |

### A.2. Phạm vi nhãn benchmark chính

CICIDS2017 giữ BENIGN, Bot, DDoS, DoS GoldenEye, DoS Hulk, DoS Slowhttptest, DoS slowloris, FTP-Patator, PortScan và SSH-Patator. Năm lớp bị loại là Heartbleed (11 dòng EDA), Web Attack - Sql Injection (21), Infiltration (36), Web Attack - XSS (652) và Web Attack - Brute Force (1.507), tổng 2.227 dòng nguồn.

CICDDoS2019 giữ BENIGN, DrDoS_DNS, DrDoS_LDAP, DrDoS_MSSQL, DrDoS_NetBIOS, DrDoS_NTP, DrDoS_SNMP, DrDoS_SSDP, DrDoS_UDP, Syn, TFTP và UDP-lag; loại WebDDoS với 439 dòng nguồn. Lý do support/nhóm được trình bày ở mục 3.3.1, đối chiếu label_scope.json cùng run; không relabel nhãn loại sang BENIGN/OTHER.

## Phụ lục B Chỉ mục dữ liệu và kết quả

### B.1. Benchmark sử dụng

| Dataset | Source run | Dữ liệu đang sử dụng |
| --- | --- | --- |
| CICIDS2017 | `20261118T171644-28c13510` | [current](../data/processed/cicids2017/current/) |
| CICDDoS2019 | `20261117T200149-24f34b6d` | [current](../data/processed/cicddos2019/current/) |

### B.2. Notebook và run FINAL

| Mô hình | Notebook 2017 | Notebook 2019 | FINAL 2017 | FINAL 2019 |
| --- | --- | --- | --- | --- |
| DT | [notebook](../notebooks/baseline/01_decision_tree_cicids2017.ipynb) | [notebook](../notebooks/baseline/01_decision_tree_cicddos2019.ipynb) | [artifact](../artifacts/baseline/cicids2017/decision_tree/FINAL/) | [artifact](../artifacts/baseline/cicddos2019/decision_tree/FINAL/) |
| RF | [notebook](../notebooks/baseline/02_random_forest_cicids2017.ipynb) | [notebook](../notebooks/baseline/02_random_forest_cicddos2019.ipynb) | [artifact](../artifacts/baseline/cicids2017/random_forest/FINAL/) | [artifact](../artifacts/baseline/cicddos2019/random_forest/FINAL/) |
| XGBoost | [notebook](../notebooks/baseline/03_xgboost_cicids2017.ipynb) | [notebook](../notebooks/baseline/03_xgboost_cicddos2019.ipynb) | [artifact](../artifacts/baseline/cicids2017/xgboost/FINAL/) | [artifact](../artifacts/baseline/cicddos2019/xgboost/FINAL/) |
| Linear SVM | [notebook](../notebooks/baseline/04_svm_cicids2017.ipynb) | [notebook](../notebooks/baseline/04_svm_cicddos2019.ipynb) | [artifact](../artifacts/baseline/cicids2017/svm/FINAL/) | [artifact](../artifacts/baseline/cicddos2019/svm/FINAL/) |
| KNN | [notebook](../notebooks/baseline/05_knn_cicids2017.ipynb) | [notebook](../notebooks/baseline/05_knn_cicddos2019.ipynb) | [artifact](../artifacts/baseline/cicids2017/knn/FINAL/) | [artifact](../artifacts/baseline/cicddos2019/knn/FINAL/) |
| TCN A0/A1/A2 | [notebook](../notebooks/TCN/TCN-cicids2017.ipynb) | [notebook](../notebooks/TCN/TCN-cicddos2019.ipynb) | [artifact](../artifacts/tcn/cicids2017/tcn_comparison/FINAL/) | [artifact](../artifacts/tcn/cicddos2019/tcn_comparison/FINAL/) |

### B.3. Thành phần bằng chứng

Các báo cáo nguồn là [EDA](reports/EDA.md), [tiền xử lý](reports/preprocess.md) và [huấn luyện](reports/Train.md). Chỉ mục artifact và checksum trong các tài liệu này dùng để truy vết số liệu; bản v2 không tạo một lần thực nghiệm mới.

`config.json` và `trials.csv` mô tả cấu hình cùng các lần thử; `best_metadata.json` cho biết trial hoặc epoch được chọn. `data_reference.json` xác định nguồn dữ liệu và checksum. `*_metrics.json`, `*_per_class.csv`, `*_confusion_counts.csv` và `*_predictions.csv` lần lượt lưu metric, chi tiết lớp, confusion matrix và dự đoán từng target. TCN có thêm `epochs.csv`, `resources.json`, `class_weights.csv` và `*_by_valid_length.csv`.

Theo trạng thái được mô tả trong báo cáo Train, các bảng comparison.csv TCN còn ghi test_status=not_evaluated khi tổng hợp, trong khi từng A0/A1/A2 đã có test_metrics, predictions, test_protocol và run_status ghi đủ ba tested_models, test_completed=true. Vì vậy, kết quả được lấy trực tiếp trong từng thư mục model và gắn với best checkpoint; bảng tổng hợp chưa cập nhật không được dùng để kết luận chưa test. Đây là trạng thái được ghi trong tài liệu nguồn, không phải xác nhận lại trạng thái hiện tại của từng file trong lần biên soạn v2.

## Phụ lục C Hướng dẫn tái lập tiền xử lý và huấn luyện

### C.1. Lệnh tạo benchmark

Hai lệnh dưới là lệnh tương đương các tham số chính của snapshot preprocess, không phải bản ghi nguyên văn lệnh lịch sử; lần biên soạn v2 không chạy lại các lệnh này. Seed sampling/split là 30 cho CICIDS2017 và 42 cho CICDDoS2019. Khi tái lập cần sử dụng đúng raw, cấu hình và phạm vi nhãn tương ứng với source run đã ghi.

```powershell
.\.venv\Scripts\python.exe src\preprocess.py --mode benchmark-200k --dataset cicids2017 --config configs\preprocessing\cicids2017-200k.json --all-rows --total-samples 200000 --chunk 25000 --seed 30 --max-fit-gib 4

.\.venv\Scripts\python.exe src\preprocess.py --mode benchmark-200k --dataset cicddos2019 --config configs\preprocessing\cicddos2019-200k.json --all-rows --total-samples 200000 --chunk 25000 --seed 42 --max-fit-gib 4
```

### C.2. Trình tự chạy notebook

Sau khi benchmark được đưa vào `current/`, người thực hiện đặt đường dẫn DATA_DIR, HELPER_DIR và ARTIFACTS_DIR trong cell cấu hình. Baseline đọc feature target và chạy các trial; TCN kiểm tra metadata, chuẩn bị scaler, dựng chuỗi rồi chạy lần lượt các cell A0, A1 và A2. Các cell đánh giá dùng checkpoint được chọn từ validation. Lần chạy mới cần một run ID riêng để bảo toàn kết quả cũ.

## Phụ lục D Bằng chứng triển khai Linux

### D.1. Phiên bản và cấu hình extractor

Nguồn môi trường là output uname, os-release, phiên bản Python/thư viện và preflight do người triển khai cung cấp: Kali Rolling 2026.2 x86_64 trong VMware, Python 3.13.12, PyTorch 2.11.0+cpu và libpcap 1.11.0. Interface eth0 có IPv4 192.168.142.129; contract legacy-captured-tail-v1. Timeout flow 120 giây, reorder packet 1 giây, watermark flow 121 giây, không lưu payload/PCAP. Hướng dẫn lệnh vận hành nằm tại [LINUX.md](../model_depoy/docs/LINUX.md).

### D.2. Kết quả đối chiếu flow và đặc trưng

Chưa có báo cáo parity PCAP–CSV hoặc đối chiếu logits cùng đầu vào Windows–Linux. Worker smoke đã trả ready=true với hai bundle, mỗi bundle xác minh 13 file theo manifest và dự đoán mẫu cho A0/A1/A2. Kết quả này kiểm tra khả năng nạp và suy luận, không chứng minh ngữ nghĩa feature Live tương đương dữ liệu train. Hai bundle là hai pipeline độc lập; mỗi phiên chọn một dataset/model.

### D.3. Cấu hình detector và kịch bản lab

Phiên thật dùng CICIDS2017/A2, eth0, libpcap và quyền CAP_NET_RAW tạm thời cho tiến trình dưới người dùng Kali. Không chạy toàn bộ ứng dụng dưới root và không thay capability lâu dài của Python. Web nghe localhost:8765. Người vận hành Start, theo dõi kết quả tăng trước Stop và kết thúc phiên; chưa có nhãn tấn công lab độc lập.

### D.4. Log cảnh báo và số liệu vận hành

Summary do người triển khai cung cấp được đọc tại `runtime/live/20261121-4d6e529f87f2/summary.json` trên máy Kali. Các trường chính được trích để truy vết bảng 3.35–3.36:

```json
{
  "id": "20261121-4d6e529f87f2",
  "dataset": "cicids2017",
  "model": "A2_tcn_attention",
  "backend": "libpcap",
  "platform": "Linux",
  "mode": "predict_experimental",
  "feature_contract": "legacy-captured-tail-v1",
  "started_at": "2026-11-21T12:19:41.966369+00:00",
  "ended_at": "2026-11-21T12:24:44.490713+00:00",
  "status": "completed",
  "session_quality": "no_reported_loss",
  "complete": true,
  "packet_count": 337,
  "parsed_packets": 337,
  "flow_count": 44,
  "prediction_count": 44,
  "skipped_flows": 0,
  "drops": 0,
  "distribution": {"DoS Hulk": 2, "BENIGN": 42},
  "pending_flows": 0,
  "active_flows": 0,
  "queue_bytes": 0,
  "max_queue_bytes": 58881,
  "queue_lag_ms": 0.951,
  "cpu_percent": 24.471,
  "rss_bytes": 477147136,
  "rss_kind": "current",
  "prediction_latency_ms": {"samples": 44, "p50": 121307.676, "p95": 122460.518},
  "end_to_end_latency_ms": {"samples": 44, "p50": 121400.125, "p95": 174307.29},
  "inference_batch_ms": {"samples": 22, "p50": 179.062, "p95": 513.861},
  "error": null
}
```

Đây là trích đoạn từ summary đã cung cấp, không phải một phiên mới được chạy khi cập nhật báo cáo. File runtime của máy Kali không được nhập vào repository hoặc ZIP. Log chẩn đoán trên máy Kali khác là model-worker-debug.log (SIGFPE ở Conv1d) và model-worker-no-mkldnn.log (người triển khai báo mã thoát 0); chưa có kết quả Live thành công trên máy này sau sửa. Mục 3.9 phân biệt các máy và mức bằng chứng để tránh coi một lần chẩn đoán đạt là nghiệm thu toàn bộ triển khai.
