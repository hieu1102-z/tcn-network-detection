# Chọn kích thước mẫu EDA cho CICDDoS2019

## 1. Một triệu dòng có đại diện cho hơn 50 triệu dòng không?

Với quy mô **50.063.112 dòng do người dùng cung cấp**, `--sample-size 1000000` là một mẫu lớn, phù hợp để khảo sát phân bố tổng thể nếu được lấy ngẫu nhiên đúng cách. Tuy nhiên, kích thước này không bảo đảm mô tả tốt mọi lớp hiếm, ngoại lai hoặc phân vị cực trị.

Không có một mức `--sample-size` tối thiểu chung cho mọi bài toán EDA. Cỡ mẫu phụ thuộc đại lượng muốn ước lượng, độ tin cậy, sai số chấp nhận được và thiết kế lấy mẫu. Đây là cách tiếp cận trong tài liệu [Sampling Theory — Penn State](https://online.stat.psu.edu/stat506/Lesson02).

Tỷ lệ lấy mẫu ở đây khoảng 2% dataset. Chỉ riêng tỷ lệ 2% không quyết định tính đại diện; cần xem cách lấy mẫu và số quan sát của các nhóm cần phân tích.

## 2. Cơ sở thống kê để chọn cỡ mẫu

Đối với ước lượng **một tỷ lệ**, công thức xấp xỉ bảo thủ ở mức tin cậy 95% là:

```text
n0 = 1.96² × 0.5 × (1 − 0.5) / e²
```

Trong đó:

- `n0`: cỡ mẫu ban đầu khi chưa hiệu chỉnh quy mô quần thể.
- `e`: biên sai số tuyệt đối, biểu diễn dưới dạng tỷ lệ; ví dụ 0,001 tương ứng 0,1 điểm phần trăm.
- `0.5`: giả định bảo thủ vì phương sai của tỷ lệ lớn nhất tại p = 0,5.

Với quần thể hữu hạn N, có thể hiệu chỉnh:

```text
n = n0 / (1 + (n0 − 1) / N)
```

Công thức cỡ mẫu và hiệu chỉnh quần thể hữu hạn được trình bày trong [Determining Sample Size — University of Florida](https://ask.ifas.ufl.edu/publication/PD006).

Ví dụ trước hiệu chỉnh: muốn biên sai số ±0,5 điểm phần trăm cần khoảng 38.416 quan sát; ±0,1 điểm phần trăm cần khoảng 960.400 quan sát. Đây là yêu cầu cho **một tỷ lệ theo giả định nêu trên**, không phải ngưỡng tối thiểu cho mọi phép phân tích EDA.

## 3. Sai số khi lấy mẫu từ 50.063.112 dòng

Với lấy mẫu ngẫu nhiên đơn không hoàn lại, biên sai số xấp xỉ bảo thủ ở mức tin cậy 95% được tính bằng:

```text
E = 1.96 × sqrt((0.25 / n) × ((N − n) / (N − 1)))
```

Bảng dưới được tính với N = 50.063.112; biên sai số đã đổi sang **điểm phần trăm**:

| Số dòng mẫu | Biên sai số xấp xỉ cho một tỷ lệ |
| ---: | ---: |
| 50.000 | ±0,438 điểm phần trăm |
| 100.000 | ±0,310 điểm phần trăm |
| 200.000 | ±0,219 điểm phần trăm |
| 1.000.000 | ±0,097 điểm phần trăm |

Ví dụ, với mẫu 1 triệu dòng, một tỷ lệ khoảng 50% có biên sai số xấp xỉ ±0,097 điểm phần trăm, tức khoảng 49,903% đến 50,097% theo phép tính này.

Các giá trị là phép tính từ công thức, không phải kết quả kiểm chứng độ đại diện của một lần chạy EDA cụ thể. Đây cũng không phải bảo đảm đồng thời cho tất cả feature, tất cả lớp hoặc tất cả biểu đồ.

## 4. Tại sao mẫu lớn vẫn có thể bỏ sót lớp hiếm?

Số dòng kỳ vọng của một lớp trong mẫu:

```text
Số dòng lớp kỳ vọng = sample-size × tỷ lệ lớp trong dataset
```

Với mẫu 1.000.000 dòng:

| Tỷ lệ lớp trong dataset | Số dòng lớp kỳ vọng trong mẫu |
| ---: | ---: |
| 1% | 10.000 |
| 0,1% | 1.000 |
| 0,01% | 100 |
| 0,001% | 10 |
| 0,0001% | 1 |

Đây là số lượng kỳ vọng, không phải số lượng được bảo đảm. Khi chỉ kỳ vọng một vài dòng, một lần lấy mẫu có thể không chứa dòng nào của lớp đó. Có mặt một dòng cũng chưa đủ để phân tích phân bố hoặc tương quan trong lớp.

Nếu mục tiêu là khảo sát từng loại tấn công, cần kiểm tra số dòng thực tế mỗi lớp trong mẫu và cân nhắc lấy mẫu phân tầng theo nhãn hoặc phân tích riêng lớp hiếm. Nếu lấy thêm lớp hiếm theo tỷ lệ khác phân bố gốc, phải ghi rõ thiết kế lấy mẫu; không dùng tỷ lệ lớp trong mẫu đã điều chỉnh để thay cho tỷ lệ tự nhiên toàn dataset.

## 5. Phạm vi áp dụng của lập luận thống kê

Bảng sai số ở trên áp dụng cho ước lượng một tỷ lệ bằng lấy mẫu ngẫu nhiên từ **dataset hữu hạn đang có**. Nó không tự bảo đảm:

- Độ chính xác của trung vị, p99/p99,9 hoặc các phân vị khác.
- Độ ổn định của tương quan giữa mọi cặp feature.
- Khả năng quan sát mọi ngoại lai hoặc mọi kịch bản tấn công.
- Khả năng tổng quát hóa sang ngày thu thập, mạng hoặc lưu lượng mới.

Các flow có thể cùng capture hoặc sự kiện tấn công. Mẫu ngẫu nhiên theo dòng có thể mô tả tốt dataset hiện có nhưng chưa đủ để suy luận tới các capture mới độc lập. Muốn đưa ra kết luận như vậy cần thiết kế đánh giá theo thời gian/nhóm phù hợp.

## 6. Đề xuất thực hành cho script hiện tại

Các mốc sau là đề xuất vận hành theo tài nguyên và mục tiêu phân tích, **không phải tiêu chuẩn tối thiểu của giới nghiên cứu**:

| Mục tiêu | Kích thước mẫu đề xuất ban đầu |
| --- | --- |
| Khảo sát tổng thể khi tài nguyên hạn chế | 200.000 dòng |
| Khảo sát tổng thể kỹ hơn, đủ RAM | 1.000.000 dòng |
| Phân tích lớp hiếm | Kiểm tra support thực tế, lấy mẫu phân tầng hoặc khảo sát riêng |

Lệnh ví dụ, chạy từ thư mục gốc dự án:

```powershell
.\.venv\Scripts\python.exe src/eda-cicddos2019.py --row 0 --chunk 100000 --sample-size 1000000 --plot-sample 10000 --all
```

- `--row 0`: quét hết các CSV trong thư mục đầu vào.
- `--chunk 100000`: đọc mỗi khối tối đa 100.000 dòng.
- `--sample-size 1000000`: giữ tối đa 1 triệu dòng mẫu cho báo cáo chung.
- `--plot-sample 10000`: lấy tối đa 10.000 dòng từ mẫu để vẽ scatter/pairplot.
- `--all`: tạo một báo cáo chung cho dataset.

Chunking không có nghĩa là RAM chỉ chứa một chunk. Script vẫn giữ mẫu và các bộ đệm; mẫu 1 triệu dòng có thể tiêu tốn vài GB RAM tùy kiểu dữ liệu và bước phân tích.

## 7. Mẫu ảnh hưởng phần nào của báo cáo?

Trong chế độ chunking của script hiện tại:

| Nội dung | Phạm vi tính |
| --- | --- |
| Số dòng, phân bố nhãn, missing/inf | Toàn bộ dòng đã quét |
| Count hữu hạn, mean, std, min/max của feature số | Tổng hợp trên toàn bộ dòng đã quét |
| Duplicate | Fingerprint lưu trên đĩa, xuyên chunk; xuyên file khi dùng `--all` |
| Trung vị và phân vị | Mẫu `--sample-size` |
| Histogram, boxplot, tương quan, ngoại lai | Mẫu `--sample-size` |
| Scatter/pairplot | Tối đa `--plot-sample` dòng lấy từ mẫu |

Do đó, không cần tăng `--sample-size` chỉ để biết chính xác tỷ lệ nhãn hoặc missing trên phần dữ liệu đã quét. Tăng mẫu chủ yếu phục vụ phân vị, biểu đồ, tương quan và ngoại lai.

Muốn kiểm tra tính ổn định, có thể đối chiếu các đại lượng quan trọng giữa một vài seed hoặc giữa mẫu 200.000 và 1.000.000 dòng. Xác định trước mức chênh lệch chấp nhận được theo mục tiêu nghiên cứu; không coi việc một biểu đồ nhìn giống nhau là bằng chứng đủ cho mọi lớp hiếm.

## 8. Tài liệu tham khảo

- [Penn State — Confidence Intervals and Sample Size](https://online.stat.psu.edu/stat506/Lesson02): nguyên tắc xác định cỡ mẫu theo độ tin cậy và độ chính xác mong muốn.
- [University of Florida — Determining Sample Size](https://ask.ifas.ufl.edu/publication/PD006): công thức cỡ mẫu, hiệu chỉnh quần thể hữu hạn và giới hạn theo mục tiêu ước lượng.
- [Hướng dẫn chạy EDA trong dự án](../notes/huong-dan-chay-eda.md): tham số CLI và cách đọc báo cáo.
