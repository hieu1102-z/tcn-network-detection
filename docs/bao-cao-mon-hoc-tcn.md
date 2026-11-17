# PHÁT HIỆN TẤN CÔNG MẠNG BẰNG TCN KẾT HỢP ATTENTION POOLING

## THÔNG TIN BÁO CÁO

### Tên môn học

### Sinh viên thực hiện và mã sinh viên

### Nhóm học phần

### Giảng viên hướng dẫn

## MỤC LỤC

- Mở đầu
- Chương 1. Cơ sở lý thuyết
- Chương 2. Phân tích và thiết kế hệ thống
- Chương 3. Triển khai và đánh giá kết quả
- Kết luận và hướng phát triển
- Tài liệu tham khảo
- Phụ lục

## DANH SÁCH HÌNH ẢNH

- Hình 3.1. Diễn biến loss và validation Macro-F1 của A2 trên CICIDS2017.
- Hình 3.2. Diễn biến loss và validation Macro-F1 của A2 trên CICDDoS2019.
- Hình 3.3. Confusion matrix chuẩn hóa của A2 trên CICIDS2017.
- Hình 3.4. Confusion matrix chuẩn hóa của A2 trên CICDDoS2019.

## DANH SÁCH BẢNG BIỂU

- Bảng 2.1. Không gian cấu hình của năm baseline.
- Bảng 2.2. Các thành phần chương trình phục vụ thực nghiệm.
- Bảng 3.1. Kết quả kiểm tra và lọc record nguồn.
- Bảng 3.2. Các vấn đề ở đặc trưng tốc độ và duration.
- Bảng 3.3. Số lớp trước và sau quyết định phạm vi nhãn.
- Bảng 3.4. Phân bố nhãn trước tiền xử lý của CICIDS2017.
- Bảng 3.5. Phân bố nhãn trước tiền xử lý của CICDDoS2019.
- Bảng 3.6. Căn cứ loại ba nhãn CICIDS2017.
- Bảng 3.7. Các đặc trưng số được giữ trong benchmark.
- Bảng 3.8. Số flow theo tập sau tiền xử lý.
- Bảng 3.9. Phân bố lớp của benchmark CICIDS2017.
- Bảng 3.10. Phân bố lớp của benchmark CICDDoS2019.
- Bảng 3.11. Trial baseline được chọn theo validation.
- Bảng 3.12. Số tham số và checkpoint của ba cấu hình TCN.
- Bảng 3.13. Kết quả tổng hợp trên CICIDS2017 theo phần trăm.
- Bảng 3.14. F1 từng lớp trên test CICIDS2017.
- Bảng 3.15. Kết quả tổng hợp trên CICDDoS2019 theo phần trăm.
- Bảng 3.16. F1 từng lớp trên test CICDDoS2019.
- Bảng 3.17. Chênh lệch Macro F1 giữa các cấu hình TCN.
- Bảng 3.18. Thời gian và kích thước checkpoint đã ghi nhận.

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

Trên nền dữ liệu đó, đề tài thiết kế TCN sử dụng attention pooling có mask kết hợp trạng thái cuối, rồi so sánh với các baseline và các cấu hình TCN đối chứng. Mục tiêu cải thiện được đánh giá chủ yếu bằng Macro-F1, kết hợp độ chính xác, kết quả từng lớp và tỷ lệ cảnh báo nhầm. Phần triển khai hướng đến bộ phát hiện chạy trên Linux sau khi kiểm chứng tính tương thích của quá trình trích xuất đặc trưng.

### 2.2. Ý nghĩa

Về phương pháp, đề tài làm rõ mối quan hệ giữa dữ liệu flow riêng lẻ và dữ liệu chuỗi flow trong cùng một bài toán đánh giá. Việc giữ chung tập mẫu đích giúp tránh so sánh các mô hình trên những tập kiểm tra khác nhau. Các cấu hình đối chứng còn cho phép nhận diện phần cải thiện gắn với hàm mất mát và phần thay đổi gắn với attention.

Về thực hành, quy trình tạo ra dữ liệu có thể truy vết, các notebook huấn luyện và bộ kết quả lưu kèm cấu hình. Những thành phần này hỗ trợ việc tái lập thực nghiệm và chuẩn bị chuyển mô hình sang môi trường phát hiện. Kết quả cũng giúp xác định các hạn chế cần giải quyết, đặc biệt là sai khác đặc trưng giữa CSV huấn luyện và extractor trên Linux.

## 3. Đối tượng và phạm vi nghiên cứu

Đối tượng nghiên cứu là các mô hình phân loại có giám sát trên đặc trưng flow và chuỗi flow. Mỗi dataset được thu gọn còn khoảng 200.000 flow, bao gồm train, validation và test. CICIDS2017 được đánh giá trên 12 lớp sau khi loại ba nhãn có quá ít dữ liệu; CICDDoS2019 giữ 13 lớp quan sát được trong nguồn CSV cục bộ.

Phạm vi kết quả đã hoàn thành là phân loại đa lớp ngoại tuyến trên hai benchmark. Chuỗi được xây dựng từ dữ liệu CSV có thời gian xấp xỉ và kết thúc tại flow cần dự đoán. Thời điểm sử dụng đặc trưng là sau khi flow hoàn tất. Các kết quả trong báo cáo không được diễn giải thành khả năng phát hiện sớm giữa flow hoặc hiệu quả giám sát trực tiếp trên mạng chưa được kiểm thử.

## 4. Phương pháp thực hiện

Quá trình nghiên cứu được thực hiện theo các bước: khảo sát toàn bộ CSV để nhận diện vấn đề chất lượng; xác định phạm vi nhãn và đặc trưng; xây dựng benchmark có các nhóm flow liên tục; chia tập và fit bộ tiền xử lý chỉ trên train; huấn luyện các baseline; huấn luyện ba cấu hình TCN; cuối cùng tổng hợp và phân tích kết quả đã lưu. Mọi lựa chọn trial và checkpoint đều dựa trên validation. Test được sử dụng để đánh giá cấu hình sau bước lựa chọn.

Nguồn số liệu thực nghiệm là các run FINAL và hai bộ dữ liệu đã hoàn tất tiền xử lý của dự án. Báo cáo trình bày kết quả của một seed chính bằng 42; các kết luận được giới hạn theo thiết kế này.

## 5. Bố cục báo cáo

Chương 1 trình bày cơ sở lý thuyết về dữ liệu lưu lượng, các thuật toán phân loại, TCN và thang đo đánh giá. Chương 2 mô tả bài toán, kiến trúc xử lý dữ liệu và thiết kế các mô hình. Chương 3 trình bày môi trường, quá trình huấn luyện, kết quả trên từng dataset và các phân tích so sánh. Phần cuối tổng hợp kết quả đạt được, hạn chế và các nội dung triển khai cần hoàn thiện.

# CHƯƠNG 1 CƠ SỞ LÝ THUYẾT

## 1.1. Bài toán phát hiện tấn công mạng

Trong bài toán phân loại lưu lượng có giám sát, mỗi mẫu được biểu diễn bởi một vector đặc trưng và một nhãn. Nhãn có thể cho biết mẫu thuộc lưu lượng bình thường hoặc một loại tấn công cụ thể. Phân loại đa lớp yêu cầu mô hình không chỉ nhận biết có tấn công mà còn phân biệt được các nhóm hành vi trong phạm vi nhãn đã xác định.

Trong nghiên cứu này, BENIGN đại diện cho lưu lượng bình thường. Các lớp còn lại là các nhãn tấn công của từng dataset. Phạm vi lớp giữa hai bộ khác nhau, vì vậy mô hình và kết quả được xây dựng riêng cho từng bộ. Không lấy điểm số của một bài toán 12 lớp để so trực tiếp với điểm số của bài toán 13 lớp như hai lần đo trên cùng phân bố dữ liệu.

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

CICIDS2017 loại Heartbleed, Web Attack - Sql Injection và Infiltration trước quá trình chọn mẫu. Ba nhãn có lần lượt 11, 21 và 36 dòng trong EDA. Support quá thấp hoặc không phân bổ được qua ba split khi giữ nguyên nhóm khiến việc đánh giá chính thiếu độ tin cậy. Quyết định được thực hiện theo khả năng đánh giá dữ liệu, không dựa trên điểm dự đoán của mô hình.

Tổng 68 flow bị loại khỏi phạm vi; raw được giữ nguyên. Nhãn loại không được chuyển thành BENIGN hay gộp vào một lớp khác. CICIDS2017 trong báo cáo vì vậy là tập con 12 lớp. Web Attack - XSS được giữ do có 652 flow trong benchmark và có support ở cả ba split. CICDDoS2019 giữ toàn bộ 13 lớp quan sát, gồm WebDDoS; hạn chế support của lớp này được nêu trong phân tích kết quả.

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

Block được tạo từ các flow cùng capture và máy đích. Một block kết thúc khi có quá 64 flow, gap giữa hai flow vượt 120 giây hoặc span vượt 600 giây. Nhãn không được dùng để cắt block. Nhờ vậy chuỗi vẫn biểu diễn một đoạn hoạt động liên tục theo quy tắc dữ liệu đã công bố.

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
| RF | 200 cây; max_depth 20 hoặc 10; min_samples_leaf 5; max_features sqrt | Không scale; balanced_subsample |
| XGBoost | Tối đa 1.000 round; max_depth 6 hoặc 3; learning_rate 0,05 | Không scale; sample weight balanced từ train |
| Linear SVM | C 0,1; max_iter 20.000; tol 0,001 | StandardScaler; class_weight balanced |
| KNN | k bằng 5 hoặc 11; trọng số distance; p bằng 2 | StandardScaler; tìm kiếm brute |

Với XGBoost, subsample và colsample_bytree cùng bằng 0,7; min_child_weight bằng 5 và reg_lambda bằng 5. Mô hình chạy hist trên CPU, sử dụng mục tiêu multi:softprob. Early stopping theo validation mlogloss không trọng số, chờ 50 round. Sau bước chọn round, các trial được đối chiếu bằng Macro-F1. Vì vậy, booster được giữ không nhất thiết là round có Macro-F1 cao nhất trong toàn quá trình.

### 2.5.3. Lưu kết quả

Mỗi run lưu cấu hình, các trial, metadata của mô hình chọn, môi trường, tham chiếu dữ liệu và trạng thái hoàn tất. Kết quả validation/test gồm metric tổng hợp, metric từng lớp, confusion matrix và dự đoán từng target. Cấu trúc lưu thống nhất giúp việc tổng hợp dựa trên artifact thay vì ghi lại thủ công các số trên màn hình notebook.

## 2.6. Thiết kế ba cấu hình TCN

### 2.6.1. Backbone và đầu vào

TCN nhận tensor theo thứ tự batch × feature × timestep, tương ứng B × 16 × 16, cùng mask B × 16. Projection Conv1d 1×1 chuyển 16 feature sang 32 channel. Ba residual block tiếp theo có dilation lần lượt 1, 2 và 4; mỗi block gồm hai causal convolution kernel 3, ReLU và dropout 0,2.

Với hai convolution mỗi block, vùng tiếp nhận lý thuyết là 1 + 2 × (3 − 1) × (1 + 2 + 4) = 29 timestep, bao phủ cửa sổ 16 flow. Mask được áp sau projection và trong các block để ngăn giá trị tại padding truyền thành tín hiệu giả qua bias hoặc residual.

### 2.6.2. A0 sử dụng last state và CE

A0 lấy hidden state 32 chiều tại timestep cuối, đưa qua tầng tuyến tính để tạo logits cho K lớp. Hàm mất mát CE không dùng trọng số lớp. Đây là cấu hình TCN cơ sở của thực nghiệm, giúp xác định kết quả khi chưa bổ sung weighting và attention pooling.

### 2.6.3. A1 sử dụng last state và weighted CE

A1 giữ nguyên backbone và readout của A0, thay CE bằng weighted CE. Trọng số của lớp c được tính bằng nghịch đảo căn bậc hai số target train của lớp đó, chuẩn hóa theo trung bình trọng số và giới hạn trên bằng 10. Trong mỗi batch, tổng loss có trọng số được chia cho tổng trọng số của các nhãn xuất hiện.

Việc chỉ thay cơ chế loss giữa A0 và A1 tạo đối chiếu cho ảnh hưởng của weighting trong thiết kế hiện tại. Trọng số không được tính lại theo validation hoặc test.

### 2.6.4. A2 kết hợp masked attention pooling và last state

A2 dùng weighted CE giống A1. Hidden states đi qua Conv1d 1×1, Tanh và Conv1d 1×1 để tạo một điểm số cho mỗi timestep. Trước softmax, điểm của padding được gán âm vô cực. Tổng hidden state theo trọng số attention tạo vector pooled 32 chiều.

Vector pooled được nối với last state thành vector 64 chiều, sau đó qua tầng tuyến tính phân loại. Thay đổi này tăng số tham số so với A1. Đối chiếu A2 với A1 vì vậy đánh giá toàn bộ phần readout attention và head nối, không tách được riêng tác động của pooling khỏi tác động tăng kích thước head.

### 2.6.5. Huấn luyện và chọn checkpoint

Cả ba cấu hình dùng AdamW với learning rate 0,001, weight decay 0,0001, batch size 256 và gradient clipping norm 1,0. Giới hạn là 20 epoch, patience 6; mỗi variant được khởi tạo lại seed 42. Thứ tự target train được shuffle nhưng thứ tự timestep trong mỗi cửa sổ được giữ.

Sau mỗi epoch, mô hình được đánh giá ở chế độ eval trên validation. Checkpoint được thay thế khi Macro-F1 tăng. Khi không cải thiện trong 6 epoch liên tiếp, hoặc đạt giới hạn tối đa, trainer nạp lại checkpoint tốt nhất. Chỉ sau khi cả ba cấu hình hoàn thành validation, test mới được tải để đánh giá từng checkpoint.

### 2.6.6. Thiết kế phân tích đối chứng

Ba đối chiếu được sử dụng là A1−A0 cho weighting, A2−A1 cho attention pooling kết hợp head và A2−A0 cho tổng thay đổi. Các cấu hình dùng chung dữ liệu, scaler, backbone và ngân sách epoch tối đa. Thời gian thực chạy có thể khác do dừng sớm. Kết quả đối chiếu được báo riêng cho validation và test để tránh đồng nhất cải thiện trên validation với cải thiện trên tập đánh giá cuối.

## 2.7. Thiết kế detector trên Linux

### 2.7.1. Kiểm chứng extractor và hợp đồng đặc trưng

### 2.7.2. Đóng gói model và các thành phần tiền xử lý

### 2.7.3. Quản lý lịch sử flow và trạng thái host

### 2.7.4. Suy luận và ghi log cảnh báo

### 2.7.5. Xử lý lỗi và giám sát tài nguyên

## 2.8. Tổ chức chương trình đã xây dựng

Mã chương trình được chia theo nhiệm vụ để tách xử lý dữ liệu khỏi huấn luyện. Điểm vào preprocess nằm tại `src/preprocess.py`; các thành phần xử lý benchmark nằm trong `src/preprocessing/`. Hai nhóm notebook baseline và TCN đọc cùng dữ liệu đã xuất nhưng tạo representation phù hợp với từng mô hình.

*Bảng 2.2. Các thành phần chương trình phục vụ thực nghiệm*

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

Mỗi dataset có notebook TCN riêng, trong đó ba cấu hình được huấn luyện bằng ba cell độc lập và dùng chung các hàm xử lý. Notebook không phụ thuộc những script ghi chú trong thư mục riêng của dự án để thực hiện huấn luyện.

## 2.9. Kết chương

Thiết kế được xây dựng quanh một benchmark duy nhất cho mỗi dataset và một tập target chung giữa các mô hình. Các lựa chọn về block, component, history và mask phục vụ đồng thời việc bảo toàn ngữ cảnh và kiểm soát các dạng giao nhau đã xác định giữa split. Ba cấu hình TCN giữ phần lớn thành phần chung để hỗ trợ phân tích ảnh hưởng của loss và readout trong kết quả thực nghiệm.

# CHƯƠNG 3 TRIỂN KHAI VÀ ĐÁNH GIÁ KẾT QUẢ

## 3.1. Môi trường thực nghiệm

Các run được thực hiện trên Windows 11 x64, CPU Intel64 Family 6 Model 154 với 12 logical CPU và khoảng 15,65 GiB RAM. Baseline chạy trên CPU; TCN sử dụng NVIDIA GeForce RTX 2050. Môi trường ghi trong artifact gồm Python 3.13.14, NumPy 2.5.4, pandas 3.0.6, scikit-learn 1.9.1 và XGBoost 3.4.1. PyTorch dùng bản 2.11.0+cu128 với CUDA runtime 12.8.

RF và XGBoost sử dụng 4 worker/thread, KNN dùng 2 worker; DT và SVM ghi nhận 1 worker/thread trong cấu hình run. TCN sử dụng 2 CPU thread cùng GPU. Sự khác nhau về thiết bị và cách đo thời gian được giữ khi diễn giải kết quả tài nguyên; không dùng các số đo này để kết luận một benchmark tốc độ đồng nhất giữa mọi mô hình.

## 3.2. Kết quả EDA và tiền xử lý

### 3.2.1. Chất lượng dữ liệu nguồn

Quá trình EDA đọc 3.119.345 record CICIDS2017 và 50.063.112 record CICDDoS2019. CICIDS2017 có 288.602 record rỗng, giải thích phần lớn số thiếu nhãn ghi nhận ở khảo sát. Những record này được phân biệt với flow có metadata hợp lệ để tránh diễn giải thành số lượng giao tiếp mạng bị loại.

*Bảng 3.1. Kết quả kiểm tra và lọc record nguồn*

| Nội dung | CICIDS2017 | CICDDoS2019 |
| --- | ---: | ---: |
| CSV được quét | 8 | 11 |
| Record nguồn | 3.119.345 | 50.063.112 |
| Record rỗng bị bỏ | 288.602 | 0 |
| Flow loại theo phạm vi nhãn | 68 | 0 |
| Dòng cách ly do duration không hợp lệ | 115 | 0 |
| Flow đủ điều kiện vào index | 2.830.560 | 50.063.112 |

Ở CICIDS2017, tổng số record rỗng, flow ngoài phạm vi nhãn, dòng duration không hợp lệ và flow đủ điều kiện bằng đúng số record đọc ban đầu. CICDDoS2019 không có dòng bị cách ly theo các metadata rule hiện hành, nhưng vẫn có nhiều ô feature phải chuyển thành missing và điền thiếu.

*Bảng 3.2. Các vấn đề ở đặc trưng tốc độ và duration*

| Vấn đề trên nguồn sau lọc phạm vi nhãn | CICIDS2017 | CICDDoS2019 |
| --- | ---: | ---: |
| Flow Bytes/s thiếu dữ liệu | 1.358 | 249.024 |
| Flow Bytes/s vô cực | 1.509 | 1.114.212 |
| Flow Packets/s vô cực | 2.867 | 1.363.236 |
| Flow Duration bằng 0 | 2.867 | 1.363.236 |

Các số này mô tả lỗi ở ô dữ liệu trên nguồn đã quét, không phải số dòng bị loại hay số ô được điền trong benchmark 200.000. Nhiều vấn đề có thể xảy ra trên cùng một dòng. Quy tắc giữ duration bằng 0 và điền thiếu feature tốc độ giúp tránh loại hàng loạt flow chỉ do phép chia không xác định.

### 3.2.2. Số lớp và phân bố nhãn trước tiền xử lý

Trước khi áp dụng bộ lọc phạm vi nhãn, EDA ghi nhận 15 nhãn hợp lệ ở CICIDS2017 và 13 nhãn ở CICDDoS2019. Các số lượng này bao gồm BENIGN. Ngoài 15 lớp của CICIDS2017 còn có 288.602 record không có nhãn; kiểm tra chất lượng xác định đây là record rỗng. Nhóm thiếu nhãn được thống kê riêng và không được tính như một lớp thứ 16.

*Bảng 3.3. Số lớp trước và sau quyết định phạm vi nhãn*

| Dataset | Lớp trước xử lý, gồm BENIGN | Lớp bị loại | Lớp giữ lại | Flow loại theo phạm vi |
| --- | ---: | ---: | ---: | ---: |
| CICIDS2017 | 15 | 3 | 12 | 68 |
| CICDDoS2019 | 13 | 0 | 13 | 0 |

Các bảng phân bố dưới đây lấy từ kết quả EDA quét toàn CSV, trước lọc nhãn và cleaning. Tỷ lệ được tính trên toàn record đã đọc của mỗi dataset: 3.119.345 đối với CICIDS2017 và 50.063.112 đối với CICDDoS2019. Vì mẫu số CICIDS2017 gồm record rỗng, tỷ lệ này cần được phân biệt với tỷ lệ chỉ tính trên những flow có nhãn hợp lệ. Tên nhãn Web Attack được giữ theo EDA; dấu gạch trong tên được chuẩn hóa khi tạo benchmark.

**CICIDS2017**

*Bảng 3.4. Phân bố nhãn trước tiền xử lý của CICIDS2017*

| Nhãn nguồn | Số record | Tỷ lệ trên toàn record (%) |
| --- | --- | --- |
| BENIGN | 2.273.097 | 72,870971 |
| Không có nhãn (record rỗng) | 288.602 | 9,252006 |
| DoS Hulk | 231.073 | 7,407741 |
| PortScan | 158.930 | 5,094980 |
| DDoS | 128.027 | 4,104291 |
| DoS GoldenEye | 10.293 | 0,329973 |
| FTP-Patator | 7.938 | 0,254477 |
| SSH-Patator | 5.897 | 0,189046 |
| DoS slowloris | 5.796 | 0,185808 |
| DoS Slowhttptest | 5.499 | 0,176287 |
| Bot | 1.966 | 0,063026 |
| Web Attack – Brute Force | 1.507 | 0,048311 |
| Web Attack – XSS | 652 | 0,020902 |
| Infiltration | 36 | 0,001154 |
| Web Attack – Sql Injection | 21 | 0,000673 |
| Heartbleed | 11 | 0,000353 |
| **Tổng** | **3.119.345** | **100,000000** |

**CICDDoS2019**

*Bảng 3.5. Phân bố nhãn trước tiền xử lý của CICDDoS2019*

| Nhãn nguồn | Số record | Tỷ lệ trên toàn record (%) |
| --- | --- | --- |
| TFTP | 20.082.580 | 40,114526 |
| DrDoS_SNMP | 5.159.870 | 10,306730 |
| DrDoS_DNS | 5.071.011 | 10,129236 |
| DrDoS_MSSQL | 4.522.492 | 9,033581 |
| DrDoS_NetBIOS | 4.093.279 | 8,176238 |
| DrDoS_UDP | 3.134.645 | 6,261387 |
| DrDoS_SSDP | 2.610.611 | 5,214640 |
| DrDoS_LDAP | 2.179.930 | 4,354364 |
| Syn | 1.582.289 | 3,160589 |
| DrDoS_NTP | 1.202.642 | 2,402252 |
| UDP-lag | 366.461 | 0,731998 |
| BENIGN | 56.863 | 0,113583 |
| WebDDoS | 439 | 0,000877 |
| **Tổng** | **50.063.112** | **100,000000** |

CICIDS2017 có BENIGN chiếm 72,870971% toàn record, trong khi các lớp Heartbleed, SQL Injection và Infiltration đều dưới 0,002%. Nếu chỉ tính trên 2.830.743 record có nhãn, BENIGN chiếm khoảng 80,300%. Ở CICDDoS2019, TFTP chiếm 40,114526% nhưng BENIGN chỉ 0,113583%; WebDDoS có 439 flow, tương đương 0,000877%. Hai nguồn có mức độ mất cân bằng và thành phần lớp khác nhau, do đó cần phân tích riêng thay vì gộp thành một bài toán chung.

Nguồn phân bố: [labels.csv của CICIDS2017](../reports/cicids2017/eda/all/tables/labels.csv) và [labels.csv của CICDDoS2019](../reports/cicddos2019/eda/all/tables/labels.csv). Đây là thống kê toàn nguồn cục bộ, không phải phân bố của mẫu EDA hay của benchmark thu gọn.

### 3.2.3. Các nhãn bị loại và căn cứ lựa chọn

CICIDS2017 loại ba lớp, tổng 68 flow. Việc loại được thực hiện sau chuẩn hóa nhãn và trước chọn block, chia tập hoặc huấn luyện. Căn cứ chính là số mẫu và khả năng đánh giá qua ba split trong điều kiện giữ nguyên nhóm. Các lớp không bị loại do mô hình dự đoán kém, và việc loại không nhằm điều chỉnh điểm test sau huấn luyện.

*Bảng 3.6. Căn cứ loại ba nhãn CICIDS2017*

| Nhãn | Flow nguồn | Bằng chứng về khả năng đánh giá | Lý do loại khỏi benchmark chính |
| --- | ---: | --- | --- |
| Heartbleed | 11 | Run trước có train/validation/test bằng 4/4/3 | Quá ít mẫu; metric thay đổi mạnh chỉ với một dự đoán |
| Web Attack - Sql Injection | 21 | Run trước có 15/6/0 mẫu; chỉ hai component mang lớp | Không phủ đủ ba split khi giữ nguyên component |
| Infiltration | 36 | Run trước có 25/6/5 mẫu | Validation và test quá ít mẫu để làm kết quả chính |
| **Tổng** | **68** | **3 lớp** | **Giữ lại 12 lớp trong CICIDS2017** |

Bằng chứng phân bổ nêu trên thuộc run thử trước khi chốt phạm vi, không phải support của benchmark FINAL. Số component phụ thuộc cách dựng block và fingerprint của pipeline, không tương đương số sự kiện tấn công độc lập trong toàn dataset. Quyết định thu hẹp phạm vi cũng không có nghĩa những nhãn này sai hoặc không có giá trị nghiên cứu.

CICDDoS2019 không loại lớp nào. WebDDoS được giữ với 439 flow nguồn, trong đó benchmark chọn 155 flow và phân bổ 109/16/30 vào train/validation/test. Lớp này có mặt ở cả ba split nhưng support nhỏ, nên kết quả vẫn được trình bày cùng giới hạn độ tin cậy. Web Attack - XSS của CICIDS2017 cũng được giữ; lớp có 652 flow trong benchmark và có support ở cả ba split.

Ba nhãn bị loại không được đổi thành BENIGN hay gộp vào lớp OTHER. Vì vậy, các kết quả CICIDS2017 trong báo cáo chỉ áp dụng cho tập con 12 lớp. Phạm vi được đối chiếu với [label_scope.json](../data/processed/cicids2017/current/label_scope.json) đã lưu cùng benchmark.

### 3.2.4. Đặc trưng nguồn và đặc trưng đưa vào mô hình

Schema hợp nhất nguồn có 85 cột ở CICIDS2017 và 88 cột ở CICDDoS2019, bao gồm nhãn và metadata; số cột này không đồng nghĩa số predictor của mô hình. Từ nguồn đó, benchmark giữ 13 đặc trưng số và Protocol. Protocol được mã hóa thành ba chiều, tạo tổng cộng 16 predictor giống nhau cho baseline và TCN. Khác biệt đầu vào là baseline nhìn một vector target, còn TCN nhìn chuỗi các vector 16 chiều.

*Bảng 3.7. Các đặc trưng số được giữ trong benchmark*

| Nhóm | Đặc trưng | Nội dung biểu diễn |
| --- | --- | --- |
| Thời gian flow | Flow Duration | Thời gian tồn tại theo đơn vị microsecond của CSV |
| Cổng giao tiếp | Source Port; Destination Port | Cổng nguồn và cổng đích |
| Số lượng packet | Total Fwd Packets; Total Backward Packets | Tổng packet theo hai chiều |
| Dung lượng | Total Length of Fwd Packets; Total Length of Bwd Packets | Tổng byte hai chiều theo ngữ nghĩa CSV nguồn |
| Độ dài packet | Fwd Packet Length Mean; Bwd Packet Length Mean | Độ dài packet trung bình hai chiều |
| Khoảng thời gian packet | Flow IAT Mean; Flow IAT Std | Trung bình và độ lệch chuẩn khoảng thời gian giữa packet |
| Tốc độ flow | Flow Bytes/s; Flow Packets/s | Tốc độ byte và packet trên giây |

Protocol được mã hóa thành các cột Protocol_value:0, Protocol_value:17 và Protocol_value:6. Giá trị 17 và 6 tương ứng UDP và TCP; giá trị 0 được giữ theo schema thực tế. Không diễn giải Protocol 0 thành một loại lưu lượng khác nếu chưa kiểm chứng nguồn. Danh sách và thứ tự 16 chiều được khóa bằng feature_schema.json, tránh việc các notebook tự chọn tập cột khác nhau.

Các trường Source IP, Destination IP, Flow ID và Timestamp được sử dụng để kiểm tra, dựng nhóm hoặc truy vết; Label là đầu ra cần dự đoán. Chúng không được đưa trực tiếp vào predictor. Chỉ số dòng phụ như Unnamed: 0 cũng không thuộc tập đặc trưng. SYN Flag Count và ACK Flag Count đã bị loại khỏi hợp đồng. Các cột khác ngoài allowlist không được sử dụng, thay vì mặc định dùng mọi cột số trong CSV.

Feature lưu theo float32, đã impute và encode nhưng chưa scale. Median imputation được fit trên train targets. SVM/KNN dùng StandardScaler fit trên train; TCN fit scaler trên các flow train duy nhất trước khi tạo history. Những ô missing hoặc Inf được xử lý theo policy, không thay bằng thông tin tính từ validation/test. Phần byte/length vẫn cần kiểm chứng tương thích extractor Linux; danh sách được giữ ở đây mô tả dữ liệu train thực tế, chưa xác nhận hợp đồng triển khai đã hoàn tất.

Nguồn kiểm chứng là [feature_schema CICIDS2017](../data/processed/cicids2017/current/feature_schema.json), [feature_schema CICDDoS2019](../data/processed/cicddos2019/current/feature_schema.json) và các bảng schema của EDA.

### 3.2.5. Kết quả thu gọn và chia tập

Hai benchmark hoàn tất có source run lần lượt là `20261112T220520-f58fea10` và `20261112T221858-5523ff88`. CICIDS2017 chọn 6.022 block, CICDDoS2019 chọn 6.145 block. Do giữ nguyên block/component, số mẫu cuối cùng lớn hơn mục tiêu một lượng nhỏ.

*Bảng 3.8. Số flow theo tập sau tiền xử lý*

| Dataset | Train | Validation | Test | Tổng |
| --- | ---: | ---: | ---: | ---: |
| CICIDS2017 | 140.010 | 30.103 | 29.926 | 200.039 |
| CICDDoS2019 | 139.934 | 30.026 | 30.089 | 200.049 |

Mức vượt mục tiêu là 39 flow ở CICIDS2017 và 49 flow ở CICDDoS2019, tương ứng 0,0195% và 0,0245%. Sai lệch nhỏ được chấp nhận để bảo toàn nhóm. Tất cả lớp thuộc phạm vi đã chọn đều có mẫu trong train, validation và test.

### 3.2.6. Phân bố lớp sau tiền xử lý

**CICIDS2017**

*Bảng 3.9. Phân bố lớp của benchmark CICIDS2017*

| Nhãn | Train | Validation | Test | Tổng | Component tổng |
| --- | ---: | ---: | ---: | ---: | ---: |
| BENIGN | 34892 | 7477 | 7477 | 49846 | 3947 |
| Bot | 1372 | 288 | 306 | 1966 | 86 |
| DDoS | 22610 | 4864 | 4864 | 32338 | 506 |
| DoS GoldenEye | 6453 | 1408 | 1344 | 9205 | 145 |
| DoS Hulk | 30355 | 6528 | 6528 | 43411 | 549 |
| DoS Slowhttptest | 3842 | 827 | 830 | 5499 | 90 |
| DoS slowloris | 4030 | 875 | 891 | 5796 | 79 |
| FTP-Patator | 5614 | 1154 | 1170 | 7938 | 134 |
| PortScan | 25168 | 5440 | 5376 | 35984 | 564 |
| SSH-Patator | 4121 | 917 | 859 | 5897 | 104 |
| Web Attack - Brute Force | 1084 | 210 | 213 | 1507 | 29 |
| Web Attack - XSS | 469 | 115 | 68 | 652 | 14 |

**CICDDoS2019**

*Bảng 3.10. Phân bố lớp của benchmark CICDDoS2019*

| Nhãn | Train | Validation | Test | Tổng | Component tổng |
| --- | ---: | ---: | ---: | ---: | ---: |
| BENIGN | 35000 | 7500 | 7500 | 50000 | 3748 |
| DrDoS_DNS | 11261 | 2432 | 2432 | 16125 | 244 |
| DrDoS_LDAP | 7358 | 1600 | 1600 | 10558 | 163 |
| DrDoS_MSSQL | 10623 | 2304 | 2304 | 15231 | 238 |
| DrDoS_NetBIOS | 10107 | 2176 | 2176 | 14459 | 223 |
| DrDoS_NTP | 5484 | 1152 | 1213 | 7849 | 123 |
| DrDoS_SNMP | 11392 | 2432 | 2432 | 16256 | 241 |
| DrDoS_SSDP | 8122 | 1728 | 1728 | 11578 | 180 |
| DrDoS_UDP | 8828 | 1920 | 1920 | 12668 | 198 |
| Syn | 6336 | 1344 | 1344 | 9024 | 141 |
| TFTP | 22223 | 4800 | 4736 | 31759 | 489 |
| UDP-lag | 3091 | 622 | 674 | 4387 | 70 |
| WebDDoS | 109 | 16 | 30 | 155 | 15 |

XSS vẫn có support test tương đối nhỏ với 68 flow. WebDDoS chỉ có 16 flow validation và 30 flow test, thuộc lần lượt một và hai component mang lớp. Do đó, việc lớp có mặt ở mọi split chỉ xác nhận coverage, chưa đủ chứng minh kết quả lớp đó ổn định qua các sự kiện độc lập.

### 3.2.7. Lịch sử thực tế và kiểm tra tính nhất quán

Ở test CICIDS2017, 20.176/29.926 target có đủ 16 flow, tương ứng 67,42%; 1.429 target chỉ có một flow. CICDDoS2019 có 19.094/30.089 target đủ cửa sổ, tương ứng 63,46%, và 1.474 target chỉ có một flow. Các mẫu còn lại có độ dài thực từ 2 đến 15. Mask vì vậy là thành phần cần thiết của dữ liệu thực nghiệm, không chỉ là một trường hợp dự phòng.

Các kiểm tra của pipeline xác nhận mỗi stored flow có một target, không có fingerprint predictor hoặc component giao split, số dòng fit transformer khớp train targets và history đáp ứng ràng buộc block/split/thứ tự/gap/span. Hai bộ có marker hoàn tất ngoại tuyến. Khi tổng hợp FINAL, target IDs, nhãn và thứ tự dự đoán validation/test của cả tám mô hình trên mỗi dataset đã được đối chiếu với common targets. Sáu metric tính lại từ dự đoán khớp các JSON đã lưu trong sai số 10⁻¹².

Những kiểm tra trên cho thấy kết quả được tổng hợp trên cùng mẫu và theo đúng những ràng buộc đã thiết kế. Chúng không loại trừ mọi tương quan giữa các block cùng capture hoặc chứng minh khả năng tổng quát sang một hệ thống mạng khác.

## 3.3. Quá trình huấn luyện baseline

Năm baseline được huấn luyện bằng toàn bộ train của từng dataset. DT, RF, XGBoost và KNN mỗi mô hình chạy hai trial; Linear SVM chạy một trial. Mỗi run đều hoàn tất validation và test, lưu trạng thái completed. Cấu hình tối ưu được xác định từ validation Macro-F1 trước khi đọc kết quả test.

*Bảng 3.11. Trial baseline được chọn theo validation*

| Dataset | Mô hình | Trial chọn / tổng | Tham số được chọn | Val Macro-F1 (%) |
| --- | --- | --- | --- | --- |
| CICIDS2017 | DT | 1/2 | max_depth = 20 | 88,746 |
| CICIDS2017 | RF | 1/2 | max_depth = 20 | 93,297 |
| CICIDS2017 | XGBoost | 1/2 | max_depth = 6 | 90,761 |
| CICIDS2017 | Linear SVM | 1/1 | C = 0,1 | 60,752 |
| CICIDS2017 | KNN | 1/2 | k = 5 | 84,677 |
| CICDDoS2019 | DT | 1/2 | max_depth = 20 | 67,631 |
| CICDDoS2019 | RF | 1/2 | max_depth = 20 | 71,506 |
| CICDDoS2019 | XGBoost | 1/2 | max_depth = 6 | 71,672 |
| CICDDoS2019 | Linear SVM | 1/1 | C = 0,1 | 52,199 |
| CICDDoS2019 | KNN | 2/2 | k = 11 | 65,812 |

DT và RF đều chọn độ sâu 20 trên hai dataset. KNN chọn k bằng 5 cho CICIDS2017 và k bằng 11 cho CICDDoS2019, cho thấy cùng một lựa chọn khoảng cách vẫn có thể cần mức làm trơn khác nhau theo dữ liệu. SVM hội tụ với 299 iteration ở CICIDS2017 và 26 iteration ở CICDDoS2019; điểm thấp của SVM trong các bảng sau không xuất phát từ một run bị dừng do lỗi hội tụ.

Với XGBoost, trial độ sâu 6 được chọn ở cả hai dataset. CICIDS2017 đánh giá 563 round và giữ 513 round; CICDDoS2019 đánh giá 256 round và giữ 206 round. Ngân sách tìm kiếm còn nhỏ, vì vậy các kết quả được hiểu là hiệu quả của những cấu hình thực sự đã chạy, chưa phải điểm tốt nhất có thể đạt được của từng thuật toán.

## 3.4. Quá trình huấn luyện TCN

### 3.4.1. Epoch và checkpoint được lựa chọn

*Bảng 3.12. Số tham số và checkpoint của ba cấu hình TCN*

| Dataset | Cấu hình | Tham số | Epoch chạy | Best epoch | Val Macro-F1 (%) |
| --- | --- | --- | --- | --- | --- |
| CICIDS2017 | A0 | 19564 | 20 | 19 | 91,558 |
| CICIDS2017 | A1 | 19564 | 20 | 14 | 91,818 |
| CICIDS2017 | A2 | 21037 | 16 | 10 | 91,878 |
| CICDDoS2019 | A0 | 19597 | 20 | 18 | 78,766 |
| CICDDoS2019 | A1 | 19597 | 19 | 13 | 79,402 |
| CICDDoS2019 | A2 | 21102 | 12 | 6 | 80,389 |

Trên CICIDS2017, A0 đạt validation tốt nhất tại epoch 19 và chạy đủ giới hạn 20 epoch. A1 chọn epoch 14, kết thúc tại epoch 20, đồng thời đủ 6 epoch không cải thiện. A2 chọn epoch 10 và dừng tại epoch 16. Trên CICDDoS2019, best epoch của A0/A1/A2 lần lượt là 18/13/6; A1 và A2 dừng sớm tại epoch 19 và 12.

Sự khác nhau này cho thấy việc tăng giới hạn epoch không tự bảo đảm kết quả tốt hơn. Trainer đánh giá checkpoint tốt nhất theo validation thay vì sử dụng trọng số của epoch cuối. Các metric test dưới đây đều gắn với checkpoint được chọn theo quy tắc đó.

### 3.4.2. Diễn biến học của mô hình mở rộng

Ở epoch đầu, A2 đạt validation Macro-F1 khoảng 79,090% trên CICIDS2017 và 75,058% trên CICDDoS2019. Điểm tốt nhất tăng lên lần lượt 91,878% và 80,389%. Sau các epoch tốt nhất, những cập nhật tiếp theo không tạo thêm cải thiện đủ để thay checkpoint trước khi đạt patience.

![Đường cong huấn luyện A2 trên CICIDS2017](../artifacts/tcn/cicids2017/tcn_comparison/FINAL/A2_tcn_attention/figures/learning_curves.png)

*Hình 3.1. Diễn biến loss và validation Macro-F1 của A2 trên CICIDS2017.*

![Đường cong huấn luyện A2 trên CICDDoS2019](../artifacts/tcn/cicddos2019/tcn_comparison/FINAL/A2_tcn_attention/figures/learning_curves.png)

*Hình 3.2. Diễn biến loss và validation Macro-F1 của A2 trên CICDDoS2019.*

Train loss và validation loss cần được xem trong từng cấu hình vì A0 dùng CE còn A1/A2 dùng weighted CE. Chỉ số train_online_accuracy trong log được tích lũy khi model đang cập nhật theo batch và dropout hoạt động. Vì vậy, nó không được xem như accuracy đánh giá cố định của checkpoint trên toàn train ở chế độ eval.

## 3.5. Kết quả trên CICIDS2017

### 3.5.1. Kết quả tổng hợp

Các giá trị dưới đây được biểu diễn theo phần trăm. Macro-P và Macro-R lần lượt là precision và recall trung bình theo lớp. Balanced Accuracy trùng Macro-R trong thực nghiệm vì tất cả lớp đều có support.

*Bảng 3.13. Kết quả tổng hợp trên CICIDS2017 theo phần trăm*

| Mô hình | Val Macro-F1 | Test Accuracy | Macro-P | Macro-R | Test Macro-F1 | Weighted-F1 | BENIGN FPR ↓ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DT | 88,746 | 98,333 | 86,639 | 90,248 | 88,035 | 98,470 | 4,494 |
| RF | 93,297 | 99,215 | 89,478 | 92,060 | 90,430 | 99,209 | 1,859 |
| XGBoost | 90,761 | 99,138 | 88,893 | 91,769 | 89,946 | 99,154 | 2,033 |
| Linear SVM | 60,752 | 78,019 | 60,528 | 64,117 | 60,364 | 80,090 | 43,935 |
| KNN | 84,677 | 95,967 | 84,513 | 86,471 | 85,415 | 95,938 | 11,061 |
| A0 | 91,558 | 97,678 | 86,295 | 86,588 | 86,031 | 97,557 | 4,146 |
| A1 | 91,818 | 96,879 | 87,912 | 91,557 | 89,464 | 96,890 | 8,118 |
| A2 | 91,878 | 96,725 | 87,954 | 92,837 | 90,090 | 96,740 | 9,014 |

Random Forest đạt test Macro-F1 cao nhất với 90,430%, đồng thời có Accuracy 99,215% và BENIGN FPR 1,859%. A2 đạt Macro-F1 90,090%, thấp hơn RF 0,340 điểm phần trăm. So với XGBoost, A2 cao hơn 0,144 điểm phần trăm về Macro-F1 nhưng Accuracy và Weighted-F1 thấp hơn.

A2 có Macro-Recall 92,837%, cao hơn RF 92,060%. Tuy nhiên, BENIGN FPR tăng lên 9,014%, tương ứng 674 flow bình thường bị gán thành attack trong 7.477 BENIGN test. RF có 139 trường hợp tương ứng. Kết quả thể hiện đánh đổi giữa tăng mức bao phủ lớp và tăng cảnh báo nhầm, thay vì một cải thiện đồng thời trên mọi chỉ số.

### 3.5.2. Kết quả từng lớp

*Bảng 3.14. F1 từng lớp trên test CICIDS2017*

| Lớp | Support test | RF F1 (%) | XGBoost F1 (%) | A0 F1 (%) | A1 F1 (%) | A2 F1 (%) |
| --- | --- | --- | --- | --- | --- | --- |
| BENIGN | 7477 | 98,995 | 98,906 | 96,812 | 95,192 | 94,763 |
| Bot | 306 | 100,000 | 99,010 | 77,992 | 87,179 | 87,171 |
| DDoS | 4864 | 99,959 | 99,979 | 99,959 | 99,703 | 99,784 |
| DoS GoldenEye | 1344 | 99,445 | 99,556 | 99,482 | 98,570 | 99,371 |
| DoS Hulk | 6528 | 99,480 | 99,449 | 98,477 | 98,123 | 98,687 |
| DoS Slowhttptest | 830 | 99,163 | 99,580 | 96,616 | 92,454 | 92,018 |
| DoS slowloris | 891 | 99,553 | 99,497 | 91,187 | 88,442 | 88,671 |
| FTP-Patator | 1170 | 100,000 | 100,000 | 97,904 | 96,652 | 96,007 |
| PortScan | 5376 | 100,000 | 99,954 | 99,348 | 99,196 | 98,252 |
| SSH-Patator | 859 | 99,767 | 99,768 | 95,549 | 94,543 | 92,725 |
| Web Attack - Brute Force | 213 | 79,626 | 76,757 | 79,042 | 80,159 | 82,966 |
| Web Attack - XSS | 68 | 9,174 | 6,897 | 0,000 | 43,357 | 50,667 |

RF phân loại tốt nhiều lớp có support lớn, nhưng F1 của Web Attack - XSS chỉ 9,174%. A0 không có F1 khác 0 ở lớp này; A1 và A2 tăng lên lần lượt 43,357% và 50,667%. Đây là thay đổi đáng chú ý ở một lớp khó của benchmark.

Tuy vậy, A2 giảm F1 so với RF ở BENIGN, Bot và nhiều lớp tấn công còn lại. Do Macro-F1 tính trung bình trên 12 lớp, cải thiện ở XSS chưa bù được toàn bộ suy giảm tại các lớp khác. Kết quả hiện tại vì vậy chưa đáp ứng mục tiêu vượt tất cả baseline trên CICIDS2017.

![Confusion matrix chuẩn hóa của A2 trên CICIDS2017](../artifacts/tcn/cicids2017/tcn_comparison/FINAL/A2_tcn_attention/figures/test_confusion_normalized.png)

*Hình 3.3. Confusion matrix chuẩn hóa theo hàng của A2 trên test CICIDS2017.*

## 3.6. Kết quả trên CICDDoS2019

### 3.6.1. Kết quả tổng hợp

*Bảng 3.15. Kết quả tổng hợp trên CICDDoS2019 theo phần trăm*

| Mô hình | Val Macro-F1 | Test Accuracy | Macro-P | Macro-R | Test Macro-F1 | Weighted-F1 | BENIGN FPR ↓ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DT | 67,631 | 83,133 | 71,763 | 71,398 | 70,216 | 82,152 | 0,720 |
| RF | 71,506 | 84,007 | 75,285 | 72,686 | 73,194 | 83,644 | 0,173 |
| XGBoost | 71,672 | 83,379 | 71,558 | 74,244 | 71,975 | 83,148 | 0,920 |
| Linear SVM | 52,199 | 64,841 | 53,671 | 56,312 | 51,297 | 64,465 | 20,480 |
| KNN | 65,812 | 80,754 | 74,372 | 66,921 | 67,752 | 80,123 | 0,440 |
| A0 | 78,766 | 89,641 | 85,420 | 82,163 | 82,225 | 88,730 | 0,733 |
| A1 | 79,402 | 89,165 | 85,047 | 84,587 | 83,741 | 88,884 | 0,707 |
| A2 | 80,389 | 88,315 | 83,949 | 83,083 | 82,795 | 88,327 | 0,840 |

Trên CICDDoS2019, A2 đạt test Macro-F1 82,795%, cao hơn cả năm baseline. Baseline có Macro-F1 test cao nhất là RF với 73,194%; khoảng tăng của A2 là 9,602 điểm phần trăm. XGBoost có validation Macro-F1 tốt nhất trong nhóm baseline, nhưng test Macro-F1 đạt 71,975%; A2 cao hơn 10,820 điểm phần trăm.

Trong nhóm TCN, A1 đạt test Macro-F1 cao nhất với 83,741%, còn A0 có Accuracy cao nhất là 89,641%. A2 được đánh giá tốt nhất trong ba cấu hình theo validation, nhưng kết quả test không giữ cùng thứ hạng. Quan sát này cho thấy cải thiện validation không bảo đảm cải thiện test trong một lượt thực nghiệm.

A2 có BENIGN FPR 0,840%, thấp hơn SVM và XGBoost nhưng cao hơn RF và KNN. So với RF, kết quả A2 tốt hơn về Macro-F1, Accuracy và Weighted-F1, đồng thời có mức cảnh báo nhầm lưu lượng bình thường cao hơn.

### 3.6.2. Kết quả từng lớp

*Bảng 3.16. F1 từng lớp trên test CICDDoS2019*

| Lớp | Support test | RF F1 (%) | XGBoost F1 (%) | A0 F1 (%) | A1 F1 (%) | A2 F1 (%) |
| --- | --- | --- | --- | --- | --- | --- |
| BENIGN | 7500 | 99,853 | 99,511 | 99,585 | 99,619 | 99,492 |
| DrDoS_DNS | 2432 | 61,290 | 60,159 | 84,957 | 80,621 | 80,259 |
| DrDoS_LDAP | 1600 | 49,114 | 49,389 | 77,478 | 74,782 | 75,875 |
| DrDoS_MSSQL | 2304 | 96,742 | 96,685 | 98,152 | 97,633 | 97,514 |
| DrDoS_NetBIOS | 2176 | 96,606 | 96,480 | 96,475 | 96,475 | 96,177 |
| DrDoS_NTP | 1213 | 96,835 | 97,103 | 97,573 | 97,713 | 95,218 |
| DrDoS_SNMP | 2432 | 79,175 | 78,879 | 93,045 | 92,594 | 92,548 |
| DrDoS_SSDP | 1728 | 39,128 | 38,880 | 21,821 | 37,103 | 50,574 |
| DrDoS_UDP | 1920 | 56,274 | 56,803 | 65,072 | 62,838 | 45,390 |
| Syn | 1344 | 85,607 | 80,271 | 93,273 | 93,148 | 92,676 |
| TFTP | 4736 | 99,736 | 99,852 | 99,600 | 99,516 | 99,431 |
| UDP-lag | 674 | 48,609 | 44,046 | 73,973 | 73,013 | 71,190 |
| WebDDoS | 30 | 42,553 | 37,624 | 67,925 | 83,582 | 80,000 |

A2 cải thiện rõ so với RF ở DrDoS_DNS, DrDoS_LDAP, DrDoS_SNMP và UDP-lag. Tuy nhiên, lớp DrDoS_UDP có F1 giảm từ 56,274% của RF xuống 45,390% ở A2. DrDoS_SSDP cũng còn khó với F1 50,574%. Đây là các nhóm cần phân tích nhầm lẫn sâu hơn trước khi khẳng định mô hình đã phân biệt tốt mọi dạng DDoS.

WebDDoS của A2 có precision 74,286%, recall 86,667% và F1 80,000%. Kết quả cao hơn RF, nhưng test chỉ gồm 30 flow. Một dự đoán thay đổi làm recall lớp này thay đổi khoảng 3,33 điểm phần trăm. Vì vậy, điểm số này là bằng chứng trong tập mẫu hiện có và chưa đủ để khẳng định tính ổn định trên các sự kiện WebDDoS mới.

![Confusion matrix chuẩn hóa của A2 trên CICDDoS2019](../artifacts/tcn/cicddos2019/tcn_comparison/FINAL/A2_tcn_attention/figures/test_confusion_normalized.png)

*Hình 3.4. Confusion matrix chuẩn hóa theo hàng của A2 trên test CICDDoS2019.*

## 3.7. Phân tích đối chiếu và chi phí thực nghiệm

### 3.7.1. Ảnh hưởng của weighting và attention

*Bảng 3.17. Chênh lệch Macro F1 giữa các cấu hình TCN*

| Đối chiếu | Δ Val 2017 | Δ Test 2017 | Δ Val 2019 | Δ Test 2019 |
| --- | --- | --- | --- | --- |
| A1 − A0 | +0,260 | +3,433 | +0,636 | +1,516 |
| A2 − A1 | +0,061 | +0,626 | +0,986 | -0,946 |
| A2 − A0 | +0,320 | +4,059 | +1,623 | +0,570 |

*Chênh lệch tính bằng điểm phần trăm Macro-F1.*

Weighted CE giúp A1 tăng test Macro-F1 so với A0 trên cả hai dataset: 3,433 điểm phần trăm ở CICIDS2017 và 1,516 điểm phần trăm ở CICDDoS2019. Trong phạm vi các run này, thay đổi loss tạo tác động nhất quán hơn so với bổ sung attention.

A2 tăng thêm 0,626 điểm phần trăm so với A1 ở CICIDS2017, nhưng giảm 0,946 điểm phần trăm ở CICDDoS2019. Trên validation, A2 lại cao hơn A1 ở cả hai bộ. Như vậy, thiết kế attention pooling kết hợp last state có kết quả tích cực ở một số đối chiếu, song chưa chứng minh cải thiện test nhất quán so với readout last state có cùng weighted CE.

Các so sánh được thực hiện với một seed. Chênh lệch nhỏ như A2 với RF/XGBoost trên CICIDS2017 chưa được kiểm định hoặc đo qua nhiều lần khởi tạo. Do đó, không diễn giải các mức chênh này thành một thứ hạng ổn định cho mọi lần train.

### 3.7.2. Ảnh hưởng của độ dài history

A2 trên CICIDS2017 có Accuracy 82,645% ở các target chỉ có một flow thật và 98,280% ở các target đủ 16 flow. Trên CICDDoS2019, hai tỷ lệ tương ứng là 90,638% và 86,446%. Hướng thay đổi trái nhau cho thấy độ dài history không thể được xem độc lập với phân bố lớp và ngữ cảnh của nhóm mẫu.

Đặc biệt, các nhóm độ dài 4–15 của test CICDDoS2019 không có WebDDoS. Macro-F1 trong báo cáo theo độ dài vẫn tính trên toàn mapping, do đó điểm giữa các nhóm còn chịu ảnh hưởng của lớp không có support. Những phân tích này phục vụ nhận diện tình huống thiếu lịch sử; chưa chứng minh quan hệ nhân quả rằng tăng số flow sẽ làm mọi dự đoán tốt hơn.

### 3.7.3. Thời gian và kích thước mô hình

*Bảng 3.18. Thời gian và kích thước checkpoint đã ghi nhận*

| Dataset | Mô hình | Fit hoặc train + validation (s) | Dự đoán hoặc đánh giá test (s) | Checkpoint (KiB) |
| --- | --- | --- | --- | --- |
| CICIDS2017 | DT | 1,240 | 0,016 | 42,014 |
| CICIDS2017 | RF | 14,957 | 0,533 | 9038,539 |
| CICIDS2017 | XGBoost | 161,694 | 1,715 | 2730,433 |
| CICIDS2017 | Linear SVM | 30,015 | 0,043 | 3,861 |
| CICIDS2017 | KNN | 0,129 | 11,930 | 2351,055 |
| CICIDS2017 | A0 | 304,673 | 1,296 | 88,888 |
| CICIDS2017 | A1 | 300,194 | 1,391 | 88,888 |
| CICIDS2017 | A2 | 274,245 | 1,381 | 95,841 |
| CICDDoS2019 | DT | 1,308 | 0,020 | 244,527 |
| CICDDoS2019 | RF | 16,231 | 0,549 | 37764,829 |
| CICDDoS2019 | XGBoost | 34,743 | 1,150 | 1947,354 |
| CICDDoS2019 | Linear SVM | 11,887 | 0,026 | 3,962 |
| CICDDoS2019 | KNN | 0,052 | 12,408 | 2201,170 |
| CICDDoS2019 | A0 | 315,610 | 1,723 | 88,638 |
| CICDDoS2019 | A1 | 313,723 | 1,602 | 88,700 |
| CICDDoS2019 | A2 | 213,789 | 1,628 | 95,716 |

Thời gian baseline trong bảng là fit của trial đã chọn; thời gian TCN bao gồm train và validation trong trainer. Các giá trị không có cùng phạm vi đo, và baseline chạy CPU còn TCN chạy GPU. Chúng phản ánh chi phí của run đã thực hiện, không được dùng để khẳng định mức tăng tốc suy luận giữa hai họ mô hình.

Checkpoint A2 khoảng 96 KiB, nhỏ hơn checkpoint RF/XGBoost đã lưu. Kích thước đó chưa gồm scaler, schema, runtime và bộ đệm history. Peak CUDA allocated của TCN khoảng 205,6–205,7 MiB; peak CPU RAM chưa được đo. KNN fit nhanh nhưng dự đoán toàn test mất xấp xỉ 12 giây, cho thấy cần tách chi phí fit khỏi chi phí sử dụng model.

## 3.8. Kết quả triển khai trên Linux

### 3.8.1. Môi trường Linux và phiên bản extractor

### 3.8.2. Kết quả kiểm chứng tương thích đặc trưng

### 3.8.3. Kết quả đóng gói và đối chiếu suy luận Windows Linux

### 3.8.4. Kịch bản replay PCAP

### 3.8.5. Kịch bản lưu lượng bình thường trong lab

### 3.8.6. Kịch bản tấn công trong lab

### 3.8.7. Độ trễ và tỷ lệ cảnh báo nhầm trong vận hành

## 3.9. Đánh giá tổng hợp và hạn chế

Hai benchmark đã đáp ứng yêu cầu chung tập mẫu đích cho các mô hình. Việc lưu prediction cùng target ID cho phép đối chiếu kết quả mà không thay đổi test set. Tuy nhiên, TCN tiếp cận thêm lịch sử so với baseline nhận một flow, đồng thời các mô hình có ngân sách tìm kiếm và thiết bị khác nhau. Vì vậy, chênh lệch giữa hai họ model chưa tách riêng được lợi ích kiến trúc với lợi ích thông tin đầu vào.

Mục tiêu cải thiện baseline đạt được ở mức test Macro-F1 của A2 trên CICDDoS2019 trong run đã thực hiện. Trên CICIDS2017, A2 chưa vượt RF. Kết quả không hỗ trợ tuyên bố mô hình attention vượt mọi baseline trên cả hai dataset, cũng chưa chứng minh attention tốt hơn last state có trọng số lớp một cách nhất quán.

Phạm vi dữ liệu thu gọn đã thay đổi tỷ lệ nhãn so với raw; các chỉ số không trực tiếp đại diện cho xác suất phát hiện và cảnh báo nhầm trên mạng thực. Cách chia trong capture cũng chưa đánh giá được khả năng tổng quát theo ngày, host hoặc sự kiện mới. Những lớp có ít support, đặc biệt XSS và WebDDoS, tạo thêm độ bất định cho Macro-F1 và phân tích từng lớp.

Phần thời gian CSV được chấp nhận như xấp xỉ, không phục hồi hoàn toàn chronology packet. Ngoài ra, hợp đồng feature vẫn ở trạng thái chưa kiểm chứng hoàn chỉnh cho Linux: CICIDS2017 còn sai khác byte/length với extractor, CICDDoS2019 chưa hoàn tất đối chiếu PCAP. Những hạn chế này chưa cản trở so sánh ngoại tuyến trên cùng benchmark, nhưng ngăn việc coi kết quả đó là bằng chứng detector đã hoạt động tương đương khi triển khai.

## 3.10. Kết chương

Thực nghiệm đã hoàn tất năm baseline và ba cấu hình TCN trên mỗi dataset. A2 đạt kết quả gần RF về Macro-F1 trên CICIDS2017 và vượt các baseline đã thử trên CICDDoS2019. Phân tích đối chứng cho thấy weighting có lợi trong cả hai run, trong khi hiệu quả bổ sung attention phụ thuộc dataset. Kết quả cảnh báo nhầm, support và giới hạn dữ liệu cần được xem cùng điểm số tổng hợp để đánh giá đúng mức độ đạt mục tiêu.

# KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN

## 1. Kết quả đạt được

Đề tài đã xây dựng được quy trình khảo sát và tiền xử lý hai nguồn CSV có quy mô khác nhau, xử lý dữ liệu thiếu/vô cực và metadata không hợp lệ, đồng thời xác định rõ phạm vi nhãn. Hai benchmark có 200.039 và 200.049 flow được xuất theo một hợp đồng dữ liệu thống nhất, có common targets, history và kiểm tra chia tập.

Trên hai benchmark đó, năm baseline cùng ba cấu hình TCN đã được huấn luyện và đánh giá. Đóng góp thực hiện của dự án gồm quy trình dựng chuỗi theo block/máy đích, cách bảo toàn target thiếu history bằng mask, thiết kế readout attention nối last state và hệ thống artifact phục vụ truy vết. Các thuật toán nền và nguyên lý TCN được kế thừa; báo cáo không xem việc sử dụng chúng là đề xuất một thuật toán hoàn toàn mới.

Về kết quả, A2 đạt test Macro-F1 90,090% trên CICIDS2017 và 82,795% trên CICDDoS2019. Mô hình vượt cả năm baseline về Macro-F1 trên CICDDoS2019, nhưng còn thấp hơn RF trên CICIDS2017. A1 tốt hơn A0 trên cả hai bộ, còn A2 chưa cải thiện nhất quán so với A1. Những kết quả này xác định được cả lợi ích lẫn giới hạn của thiết kế đã triển khai.

## 2. Những hạn chế còn tồn tại

Thực nghiệm mới sử dụng một seed và một cách chia benchmark, chưa đo độ biến thiên qua nhiều lần chạy. Phạm vi 12 lớp CICIDS2017 không bao gồm ba nhãn bị loại; một số lớp giữ lại vẫn có ít mẫu test. Kết quả trong capture chưa đủ đại diện cho mạng mới hoặc phân bố lưu lượng tự nhiên.

Kiểm chứng extractor và triển khai Linux chưa hoàn tất, vì vậy báo cáo chưa có metric replay/live, độ trễ phát hiện thực tế hay tỷ lệ cảnh báo theo giờ. Các checkpoint ngoại tuyến hiện chưa được xác nhận sẵn sàng triển khai với feature trích từ PCAP mới.

## 3. Kiến nghị và hướng phát triển

### 3.1. Hoàn thiện kiểm chứng extractor trên hai dataset

### 3.2. Đóng gói và triển khai detector trên Linux

### 3.3. Đánh giá replay và các kịch bản lab

### 3.4. Đánh giá nhiều seed và độ bất định của kết quả

### 3.5. Thử nghiệm tổng quát hóa sang capture hoặc sự kiện mới

### 3.6. Điều chỉnh tối ưu hóa và phân tích sâu các lớp dễ nhầm

# TÀI LIỆU THAM KHẢO

[1] Canadian Institute for Cybersecurity, University of New Brunswick. *Intrusion detection evaluation dataset CIC IDS2017*. https://www.unb.ca/cic/datasets/ids-2017.html. Truy cập ngày 13/11/2026.

[2] Canadian Institute for Cybersecurity, University of New Brunswick. *DDoS evaluation dataset CIC DDoS2019*. https://www.unb.ca/cic/datasets/ddos-2019.html. Truy cập ngày 13/11/2026.

[3] Bai, S., Kolter, J. Z., và Koltun, V. (2018). *An Empirical Evaluation of Generic Convolutional and Recurrent Networks for Sequence Modeling*. arXiv:1803.01271. https://arxiv.org/abs/1803.01271.

[4] scikit-learn developers. *Metrics and scoring quantifying the quality of predictions*. https://scikit-learn.org/stable/modules/model_evaluation.html. Truy cập ngày 13/11/2026.

[5] Tài liệu và kết quả thực nghiệm của dự án. [Báo cáo tổng hợp số liệu](report.md), benchmark `current/` và các run `FINAL` lưu trong kho dự án, ngày 13/11/2026.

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

### A.2. Nhãn loại của CICIDS2017

| Nhãn | Số dòng EDA | Căn cứ thu hẹp phạm vi |
| --- | ---: | --- |
| Heartbleed | 11 | Quá ít mẫu cho đánh giá qua ba split |
| Web Attack - Sql Injection | 21 | Support thấp và chỉ hai component trong run trước |
| Infiltration | 36 | Validation/test của run trước chỉ có 6/5 mẫu |

## Phụ lục B Chỉ mục dữ liệu và kết quả

### B.1. Benchmark sử dụng

| Dataset | Source run | Dữ liệu đang sử dụng |
| --- | --- | --- |
| CICIDS2017 | `20261112T220520-f58fea10` | [current](../data/processed/cicids2017/current/) |
| CICDDoS2019 | `20261112T221858-5523ff88` | [current](../data/processed/cicddos2019/current/) |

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

`config.json` và `trials.csv` mô tả cấu hình cùng các lần thử; `best_metadata.json` cho biết trial hoặc epoch được chọn. `data_reference.json` xác định nguồn dữ liệu và checksum. `*_metrics.json`, `*_per_class.csv`, `*_confusion_counts.csv` và `*_predictions.csv` lần lượt lưu metric, chi tiết lớp, confusion matrix và dự đoán từng target. TCN có thêm `epochs.csv`, `resources.json`, `class_weights.csv` và `*_by_valid_length.csv`.

## Phụ lục C Hướng dẫn tái lập tiền xử lý và huấn luyện

### C.1. Lệnh tạo benchmark

Hai lệnh dưới mô tả cấu hình chạy preprocess từ thư mục gốc dự án. Khi tái lập cần sử dụng đúng raw, cấu hình và phạm vi nhãn tương ứng với source run đã ghi.

```powershell
.\.venv\Scripts\python.exe src\preprocess.py --mode benchmark-200k --dataset cicids2017 --config configs\preprocessing\cicids2017-200k.json --all-rows --total-samples 200000 --chunk 25000 --max-fit-gib 4

.\.venv\Scripts\python.exe src\preprocess.py --mode benchmark-200k --dataset cicddos2019 --config configs\preprocessing\cicddos2019-200k.json --all-rows --total-samples 200000 --chunk 25000 --max-fit-gib 4
```

### C.2. Trình tự chạy notebook

Sau khi benchmark được đưa vào `current/`, người thực hiện đặt đường dẫn DATA_DIR, HELPER_DIR và ARTIFACTS_DIR trong cell cấu hình. Baseline đọc feature target và chạy các trial; TCN kiểm tra metadata, chuẩn bị scaler, dựng chuỗi rồi chạy lần lượt các cell A0, A1 và A2. Các cell đánh giá dùng checkpoint được chọn từ validation. Lần chạy mới cần một run ID riêng để bảo toàn kết quả cũ.

## Phụ lục D Bằng chứng triển khai Linux

### D.1. Phiên bản và cấu hình extractor

### D.2. Kết quả đối chiếu flow và đặc trưng

### D.3. Cấu hình detector và kịch bản lab

### D.4. Log cảnh báo và số liệu vận hành
