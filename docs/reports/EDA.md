# Báo cáo tổng hợp EDA: CICDDoS2019 và CICIDS2017

**Ngày tổng hợp:** 19/11/2026 (Asia/Saigon).  
**Phạm vi:** kết quả EDA đã lưu trong hai thư mục `reports/cicddos2019/eda/all/` và `reports/cicids2017/eda/all/`.  
**Mục đích:** mô tả cấu trúc, phân bố nhãn, đặc trưng và chất lượng dữ liệu; so sánh hai tập; xác định hệ quả đối với tiền xử lý, thiết kế benchmark và mô hình phát hiện tấn công mạng.

Báo cáo tổng hợp trực tiếp từ hai báo cáo EDA, các bảng CSV, biểu đồ PNG và `quality_decisions.md`. Một số phép tính bổ sung như tỷ lệ trên phần có nhãn, mức mất cân bằng và mốc dự đoán lớp lớn nhất được tính lại từ các bảng nguồn. **Không chạy lại EDA trên raw, không sửa dữ liệu và không huấn luyện mô hình trong lần tổng hợp này.** Ngày trên là ngày viết tài liệu, không phải ngày thu thập traffic hay ngày chạy EDA.

## Mục lục

1. [Cơ sở số liệu và phương pháp đọc kết quả](#1-cơ-sở-số-liệu-và-phương-pháp-đọc-kết-quả)
2. [Tổng quan so sánh hai tập dữ liệu](#2-tổng-quan-so-sánh-hai-tập-dữ-liệu)
3. [Phân tích chi tiết CICDDoS2019](#3-phân-tích-chi-tiết-cicddos2019)
4. [Phân tích chi tiết CICIDS2017](#4-phân-tích-chi-tiết-cicids2017)
5. [So sánh và nhận xét tổng hợp](#5-so-sánh-và-nhận-xét-tổng-hợp)
6. [Hệ quả đối với tiền xử lý và xây dựng mô hình](#6-hệ-quả-đối-với-tiền-xử-lý-và-xây-dựng-mô-hình)
7. [Giới hạn và các phân tích cần bổ sung](#7-giới-hạn-và-các-phân-tích-cần-bổ-sung)
8. [Kết luận](#8-kết-luận)
9. [Phụ lục A — Thống kê đầy đủ các trường số](#phụ-lục-a--thống-kê-đầy-đủ-các-trường-số)
10. [Phụ lục B — Chỉ mục bằng chứng và biểu đồ](#phụ-lục-b--chỉ-mục-bằng-chứng-và-biểu-đồ)

## 1. Cơ sở số liệu và phương pháp đọc kết quả

### 1.1. Tài liệu nguồn

- [Báo cáo EDA CICDDoS2019](../../reports/cicddos2019/eda/all/eda_report.md) và [đề xuất xử lý chất lượng CICDDoS2019](../../reports/cicddos2019/eda/all/quality_decisions.md).
- [Báo cáo EDA CICIDS2017](../../reports/cicids2017/eda/all/eda_report.md) và [đề xuất xử lý chất lượng CICIDS2017](../../reports/cicids2017/eda/all/quality_decisions.md).
- Mỗi tập có 13 bảng CSV: kiểm kê file, schema, nhãn, chất lượng, dữ liệu trùng, thống kê mô tả, thống kê phi số, tương quan, ngoại lai, cột hằng và các thống kê theo nhãn. Chỉ mục đầy đủ ở Phụ lục B.
- Khi cần giải thích cách tính, đối chiếu [script CICDDoS2019](../../src/eda-cicddos2019.py), [script CICIDS2017](../../src/eda-cicids2017.py) và [phân tích theo nhãn](../../src/eda_labels.py). Mô tả cấu hình của lần chạy lấy từ báo cáo đã lưu, không suy từ giá trị mặc định của script hiện tại.

Các kết quả chỉ đại diện cho **các CSV cục bộ đã được quét**. Tên dataset không đủ để khẳng định thư mục hiện có bao phủ mọi ngày, mọi capture hay toàn bộ bản phát hành gốc.

### 1.2. Phân biệt thống kê toàn bộ và thống kê trên mẫu

Cả hai báo cáo chạy chế độ `all`, giới hạn dòng mỗi CSV là toàn bộ, seed tổng quan bằng 42. CICDDoS2019 đọc theo chunk 100.000 dòng; CICIDS2017 theo chunk 50.000 dòng. Mỗi tập giữ mẫu ngẫu nhiên tổng quan tối đa 200.000 dòng và mẫu phân tầng tối đa 2.000 dòng/nhãn. Theo triển khai hiện tại, mẫu theo nhãn dùng luồng số ngẫu nhiên riêng với seed bằng seed tổng quan cộng 1.

| Nhóm kết quả | Phạm vi thực tế | Cách sử dụng trong báo cáo này |
| --- | --- | --- |
| Số file, số dòng, phân bố nhãn | Toàn bộ record đã quét | Đối soát quy mô và tỷ lệ lớp |
| Missing, +inf, −inf, giá trị âm và chất lượng theo nhãn | Toàn bộ record đã quét; giá trị âm chỉ tính giá trị hữu hạn | Xác định lỗi, sentinel và sự khác biệt giữa lớp |
| Count hữu hạn, mean, std, min, max | Tổng hợp streaming trên toàn bộ dữ liệu đã quét | Mô tả vị trí, độ phân tán và miền giá trị |
| Median, p1, p5, p25, p75, p95, p99 tổng quan | Mẫu ngẫu nhiên 200.000 dòng, bỏ giá trị không hữu hạn theo cột | Ước lượng hình dạng phân bố; không gọi là phân vị chính xác của toàn bộ raw |
| Thống kê phi số, histogram, boxplot, Pearson và ngoại lai | Mẫu tổng quan | Mô tả cấu trúc quan sát được trên mẫu |
| Scatter và pairplot | Tối đa 10.000 dòng lấy ngẫu nhiên từ mẫu tổng quan trong lần chạy đã lưu | Khảo sát hình học; lớp hiếm có thể vắng |
| p25, median, p75, p95 theo nhãn; hình `by_label_*` | Mẫu phân tầng tối đa 2.000 dòng mỗi nhãn | So sánh các lớp với support được ghi rõ |
| Cột hằng | Min = max trên các giá trị hữu hạn của toàn bộ dữ liệu quét | Danh sách cần xác minh trên train trước khi loại |
| Dòng trùng | Fingerprint trên đĩa, xuyên chunk; so sánh toàn bộ cột trừ index `Unnamed:*` và nguồn file | Mô tả trùng theo đúng tiêu chí của EDA; chưa thay thế kiểm tra trùng predictor giữa split |

Có ba lưu ý quan trọng. Thứ nhất, `count` trong thống kê số là số giá trị hữu hạn, có thể nhỏ hơn số record; std là độ lệch chuẩn mẫu với `ddof=1`. Thứ hai, bộ nhớ DataFrame 199,20 MiB và 183,74 MiB trong hai báo cáo là bộ nhớ của mẫu, không phải RAM cần để nạp toàn bộ raw. Thứ ba, tổng số ô lỗi không phải số dòng lỗi: nhiều cột có thể cùng lỗi trên một dòng.

### 1.3. Quy ước trình bày và mức độ kết luận

Trong phần diễn giải, số nguyên dùng dấu chấm phân cách hàng nghìn và số thập phân dùng dấu phẩy. Tên cột, tên file và nhãn giữ nguyên cách viết trong artifact. Ký hiệu **—** nghĩa là không có giá trị hoặc không áp dụng. `<MISSING>` là nhóm thiếu nhãn, **không phải một lớp tấn công**.

Các nhận xét được phân biệt theo căn cứ:

- **Quan sát:** giá trị trực tiếp trong bảng hoặc hình đã lưu.
- **Tính bổ sung:** phép tính từ số đếm, có nêu mẫu số hoặc công thức.
- **Diễn giải/giả thuyết:** cách giải thích phù hợp với số liệu nhưng còn cần kiểm chứng ngữ nghĩa extractor hoặc nguồn CSV.
- **Đề xuất:** hướng xử lý ở giai đoạn tiếp theo; không có nghĩa EDA đã thực hiện thao tác đó.

Tên trường gợi ý các nhóm duration/IAT, số packet, tổng độ dài packet và tốc độ. Khi quy đổi thời gian minh họa sang giây, báo cáo dùng **giả định đơn vị microsecond của các trường thời gian kiểu CICFlowMeter**; cần đối chiếu đúng phiên bản extractor trước khi đưa thành hợp đồng dữ liệu. Tổng độ dài packet cũng cần xác minh có tính header hay chỉ phần dữ liệu, tránh đồng nhất với byte trên đường truyền.

## 2. Tổng quan so sánh hai tập dữ liệu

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

Nguồn: [CICDDoS2019/files](../../reports/cicddos2019/eda/all/tables/files.csv); [CICIDS2017/files](../../reports/cicids2017/eda/all/tables/files.csv) · [CICDDoS2019/schema](../../reports/cicddos2019/eda/all/tables/schema.csv); [CICIDS2017/schema](../../reports/cicids2017/eda/all/tables/schema.csv) · [CICDDoS2019/labels](../../reports/cicddos2019/eda/all/tables/labels.csv); [CICIDS2017/labels](../../reports/cicids2017/eda/all/tables/labels.csv) · [CICDDoS2019/missing_and_infinity](../../reports/cicddos2019/eda/all/tables/missing_and_infinity.csv); [CICIDS2017/missing_and_infinity](../../reports/cicids2017/eda/all/tables/missing_and_infinity.csv) · [CICDDoS2019/sample_support](../../reports/cicddos2019/eda/all/tables/sample_support.csv); [CICIDS2017/sample_support](../../reports/cicids2017/eda/all/tables/sample_support.csv) · [CICDDoS2019/label_quality](../../reports/cicddos2019/eda/all/tables/label_quality.csv); [CICIDS2017/label_quality](../../reports/cicids2017/eda/all/tables/label_quality.csv).

**Nhận xét tổng quan:** CICDDoS2019 lớn hơn khoảng 16,05 lần về số record và bị chi phối bởi traffic gắn nhãn tấn công. CICIDS2017 có nhiều loại hành vi hơn trong hệ nhãn đang quan sát, BENIGN chiếm đa số, đồng thời có một khối record thiếu nhãn và thiếu feature cần xử lý trước khi tạo dữ liệu học có giám sát. Cả hai có phân bố lệch, cột dư thừa và giá trị ngoài miền cần kiểm toán; dữ liệu lớn không tự đồng nghĩa với nhiều tình huống mạng độc lập.

## 3. Phân tích chi tiết CICDDoS2019

### 3.1. Quy mô và phạm vi file

Toàn bộ 11 CSV có cùng 88 cột trong kiểm kê đã lưu. Phân bố kích thước file không đồng đều: TFTP chiếm khoảng 40,16% số record nguồn. Vì một file có thể chứa BENIGN và nhiều nhãn, số dòng file không đồng nhất với số dòng của lớp mang tên file.

| File | Record | Tỷ lệ record toàn tập | Dung lượng (GiB) |
| --- | --- | --- | --- |
| DrDoS_DNS.csv | 5.074.413 | 10,1360% | 1,987 |
| DrDoS_LDAP.csv | 2.181.542 | 4,3576% | 0,854 |
| DrDoS_MSSQL.csv | 4.524.498 | 9,0376% | 1,759 |
| DrDoS_NetBIOS.csv | 4.094.986 | 8,1796% | 1,581 |
| DrDoS_NTP.csv | 1.217.007 | 2,4309% | 0,601 |
| DrDoS_SNMP.csv | 5.161.377 | 10,3097% | 2,023 |
| DrDoS_SSDP.csv | 2.611.374 | 5,2162% | 1,167 |
| DrDoS_UDP.csv | 3.136.802 | 6,2657% | 1,403 |
| Syn.csv | 1.582.681 | 3,1614% | 0,594 |
| TFTP.csv | 20.107.827 | 40,1650% | 8,663 |
| UDPLag.csv | 370.605 | 0,7403% | 0,147 |

Nguồn: [files](../../reports/cicddos2019/eda/all/tables/files.csv). Ví dụ, `TFTP.csv` có 20.107.827 dòng, còn lớp `TFTP` có 20.082.580 dòng. Tương tự, tên file `UDPLag.csv` và nhãn `UDP-lag` không giống hệt nhau; mapping cần dựa trên nhãn thực tế và alias đã kiểm chứng.

### 3.2. Cấu trúc cột và vai trò dữ liệu

Schema ghi nhận 82 cột numeric, 5 cột string và `SimillarHTTP` có kiểu numeric/string giữa các chunk. Trong 82 cột numeric có `Unnamed: 0`, là index nguồn; sau khi loại index, ID và nhãn khỏi thống kê feature, bảng số còn 81 trường. **88 cột schema không phải 88 predictor cho mô hình.**

| Nhóm | Các trường tiêu biểu | Nhận xét |
| --- | --- | --- |
| Index/định danh | Unnamed: 0; Flow ID | Phục vụ truy vết; tránh đưa vào vector học |
| Metadata mạng/thời gian | Source IP; Destination IP; Timestamp | Dùng để kiểm toán, nhóm, sắp thứ tự; cần kiểm chứng thời gian |
| Cổng và giao thức | Source Port; Destination Port; Protocol | Có thể chứa tín hiệu dịch vụ và bối cảnh kịch bản; cần ablation |
| Thời lượng và IAT | Flow Duration; Flow IAT/Fwd IAT/Bwd IAT | Lệch mạnh; có thể suy ra tốc độ lớn do duration rất nhỏ |
| Packet, byte và kích thước | Total Fwd/Backward Packets; Total Length; Packet Length | Mô tả cường độ và bất đối xứng hai chiều |
| Cờ, header và cửa sổ khởi tạo | Flag Count; Header Length; Init_Win_bytes_* | Có cột hằng, giá trị âm và khả năng sentinel |
| Active/Idle, bulk, subflow | Active *; Idle *; * Bulk *; Subflow * | Một số cột hằng hoặc tương quan gần hoàn hảo |
| Trường đặc thù | SimillarHTTP; Inbound | Cần kiểm tra ngữ nghĩa, độ sẵn có khi triển khai và liên hệ với testbed |
| Mục tiêu | Label | Giữ nguyên nhãn gốc trong EDA; tách khỏi X |

Nguồn: [schema](../../reports/cicddos2019/eda/all/tables/schema.csv) và [descriptive_statistics](../../reports/cicddos2019/eda/all/tables/descriptive_statistics.csv). Kiểu hỗn hợp của `SimillarHTTP` không có nghĩa đây là feature số hợp lệ để ép kiểu rồi impute tự động.

### 3.3. Phân bố nhãn và mức mất cân bằng

Tập đã quét có 13 nhãn có giá trị, không có dòng thiếu nhãn. Bảng dưới dùng toàn bộ 50.063.112 record làm mẫu số.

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

Nguồn: [labels](../../reports/cicddos2019/eda/all/tables/labels.csv).

![Phân bố nhãn CICDDoS2019 trên toàn bộ record quét](../../reports/cicddos2019/eda/all/figures/labels.png)

Ba lớp TFTP, DrDoS_SNMP và DrDoS_DNS chiếm **60,5505%** toàn tập. TFTP lớn gấp khoảng **45.746 lần** WebDDoS và khoảng **353,17 lần** BENIGN. Nếu gộp nhị phân, ATTACK có 50.006.249 dòng, lớn gấp khoảng **879,42 lần** BENIGN.

Điều này tạo hai bài toán mất cân bằng khác nhau. Trong phân loại nhị phân, BENIGN là lớp hiếm; mô hình bỏ qua traffic bình thường vẫn có thể đạt Accuracy rất cao. Trong phân loại nhiều lớp, các loại tấn công lớn che lấp WebDDoS, UDP-lag và cả BENIGN. Không nên hiểu “phát hiện tấn công tốt” chỉ từ metric gộp theo số lượng.

**Mốc đối chiếu tính từ phân bố, không phải kết quả huấn luyện:**

| Cách dự đoán cố định | Accuracy | Hạn chế |
| --- | --- | --- |
| Nhị phân: luôn dự đoán ATTACK | 99,8864% | Recall_BENIGN = 0; FPR trên BENIGN = 100%; balanced accuracy = 50% |
| Nhiều lớp: luôn dự đoán TFTP | 40,1145% | Recall của 12 lớp còn lại bằng 0; Macro-F1 khoảng 0,0440 khi tính đủ 13 lớp |

Với quy ước ATTACK là positive, FPR là tỷ lệ BENIGN bị báo thành ATTACK. Ví dụ trên cho thấy Accuracy nhị phân gần 100% vẫn có thể đi cùng một hệ thống báo động mọi flow bình thường. Precision/Recall/F1 theo từng lớp, Macro-F1 và confusion matrix cần được ưu tiên.

### 3.4. Mẫu tổng quan có đủ để nhìn thấy lớp hiếm không?

Mẫu tổng quan chiếm khoảng 0,3995% raw. Dù 200.000 dòng đủ lớn để quan sát hình dạng của nhiều lớp phổ biến, support thực tế của BENIGN chỉ 204 và WebDDoS chỉ 3 dòng. Mẫu phân tầng giúp đọc phân bố từng lớp rõ hơn.

| Nhãn | Toàn bộ | Mẫu tổng quan | Mẫu phân tầng | Tỷ lệ lấy mẫu phân tầng trong lớp |
| --- | --- | --- | --- | --- |
| DrDoS_DNS | 5.071.011 | 20.316 | 2.000 | 0,0394% |
| BENIGN | 56.863 | 204 | 2.000 | 3,5172% |
| DrDoS_LDAP | 2.179.930 | 8.666 | 2.000 | 0,0917% |
| DrDoS_MSSQL | 4.522.492 | 18.124 | 2.000 | 0,0442% |
| DrDoS_NetBIOS | 4.093.279 | 16.270 | 2.000 | 0,0489% |
| DrDoS_NTP | 1.202.642 | 4.701 | 2.000 | 0,1663% |
| DrDoS_SNMP | 5.159.870 | 20.576 | 2.000 | 0,0388% |
| DrDoS_SSDP | 2.610.611 | 10.354 | 2.000 | 0,0766% |
| DrDoS_UDP | 3.134.645 | 12.530 | 2.000 | 0,0638% |
| Syn | 1.582.289 | 6.244 | 2.000 | 0,1264% |
| TFTP | 20.082.580 | 80.554 | 2.000 | 0,0100% |
| UDP-lag | 366.461 | 1.458 | 2.000 | 0,5458% |
| WebDDoS | 439 | 3 | 439 | 100,0000% |

Nguồn: [sample_support](../../reports/cicddos2019/eda/all/tables/sample_support.csv). Tổng mẫu phân tầng là 24.439, gồm 2.000 dòng cho mỗi lớp trừ WebDDoS giữ đủ 439 dòng. Đây là mẫu để mô tả theo lớp, không phải benchmark train/validation/test.

Nếu lấy ngẫu nhiên đơn 10.000 dòng trực tiếp từ raw, số WebDDoS kỳ vọng chỉ khoảng 0,088 dòng. Đây là phép tính kỳ vọng `10.000 × 439 / 50.063.112`, không phải support thực tế của hình. Trong pairplot đã lưu, chú giải không có WebDDoS; không thể kết luận lớp này “không tồn tại” từ hình.

Biểu đồ `by_label_*` gộp tất cả mẫu tấn công thành ATTACK, trong khi các lớp tấn công được lấy với tỷ lệ khác nhau so với raw. Vì vậy, boxplot ATTACK gộp là **hỗn hợp được tạo bởi thiết kế lấy mẫu phân tầng**, không phải phân bố tấn công tự nhiên 50 triệu dòng. Các bảng median theo từng nhãn có ý nghĩa hơn khi phân tích cơ chế.

### 3.5. Giá trị thiếu và vô cực

Chỉ `Flow Bytes/s` có missing trực tiếp: 249.024 ô, tương ứng khoảng 0,4974% record. Tuy nhiên, missing trực tiếp chỉ là một phần chất lượng của các biến tốc độ.

| Feature | Missing | +inf | −inf | Count hữu hạn | Tỷ lệ missing hoặc inf theo cột |
| --- | --- | --- | --- | --- | --- |
| Flow Bytes/s | 249.024 | 1.114.212 | 0 | 48.699.876 | 2,7230% |
| Flow Packets/s | 0 | 1.363.236 | 0 | 48.699.876 | 2,7230% |

Nguồn: [missing_and_infinity](../../reports/cicddos2019/eda/all/tables/missing_and_infinity.csv). Tổng cộng 2.477.448 ô +inf trong hai cột; không ghi nhận −inf. Hai cột đều có 48.699.876 giá trị hữu hạn.

#### Chất lượng các trường tốc độ theo nhãn

Các count dưới đây lấy từ toàn bộ record của từng nhãn, không lấy từ mẫu. Tỷ lệ cuối là (missing + inf) của Flow Bytes/s chia cho số dòng của lớp.

| Nhãn | Missing Bytes/s | Inf Bytes/s | Inf Packets/s | Bytes/s không hữu hạn |
| --- | --- | --- | --- | --- |
| DrDoS_DNS | 9 | 162.337 | 162.346 | 3,2015% |
| BENIGN | 113 | 325 | 438 | 0,7703% |
| DrDoS_LDAP | 2 | 38.628 | 38.630 | 1,7721% |
| DrDoS_MSSQL | 3 | 126.443 | 126.446 | 2,7959% |
| DrDoS_NetBIOS | 6 | 129.827 | 129.833 | 3,1719% |
| DrDoS_NTP | 3 | 6.949 | 6.952 | 0,5781% |
| DrDoS_SNMP | 7 | 10.602 | 10.609 | 0,2056% |
| DrDoS_SSDP | 1 | 42.041 | 42.042 | 1,6104% |
| DrDoS_UDP | 2 | 40.641 | 40.643 | 1,2966% |
| Syn | 202.274 | 32 | 202.306 | 12,7857% |
| TFTP | 10.472 | 556.137 | 566.609 | 2,8214% |
| UDP-lag | 36.132 | 250 | 36.382 | 9,9279% |
| WebDDoS | 0 | 0 | 0 | 0,0000% |

Nguồn: [label_quality](../../reports/cicddos2019/eda/all/tables/label_quality.csv).

Syn có missing `Flow Bytes/s` là 202.274 dòng, tương đương **12,7836%** lớp; UDP-lag là 36.132 dòng, tương đương **9,8597%** lớp. Nếu cộng inf ở cùng cột, tỷ lệ không hữu hạn lần lượt thành 12,7857% và 9,9279%. BENIGN có tỷ lệ tương ứng 0,7703%. Chất lượng dữ liệu khác nhau theo nhãn, nên việc xóa mọi dòng có missing có thể làm thay đổi phân bố lớp.

Các số đếm cho thấy, trong từng nhãn, số inf của `Flow Packets/s` bằng tổng missing và inf của `Flow Bytes/s`. Điều này phù hợp với giả thuyết hai trường tốc độ cùng chịu ảnh hưởng bởi duration bằng 0, còn kết quả Bytes/s phụ thuộc tử số. Tuy nhiên, **số đếm bằng nhau không chứng minh các tập dòng lỗi trùng hoàn toàn**. Cần đối chiếu theo row ID và duration trước khi khẳng định nguyên nhân hay tính số dòng lỗi duy nhất.

Đề xuất là đổi inf thành NaN, phân biệt lỗi số học với sentinel và fit imputer trên train. Không thay inf bằng một số cực lớn tùy ý: điều đó vừa làm méo scale, vừa có thể tạo dấu hiệu nhân tạo để mô hình nhận nhãn.

### 3.6. Giá trị âm: sentinel và lỗi miền có bản chất khác nhau

Báo cáo chất lượng đếm **122.301.922 ô âm hữu hạn trên 6 cột**. Số ô này lớn hơn số dòng do nhiều cột cùng có giá trị âm trên một flow.

| Feature | Số ô âm | Tỷ lệ trên 50.063.112 dòng | Min toàn bộ |
| --- | --- | --- | --- |
| Fwd Header Length | 7.343.100 | 14,6677% | -252.927.116.050 |
| Fwd Header Length.1 | 7.343.100 | 14,6677% | -252.927.116.050 |
| Init_Win_bytes_backward | 49.748.607 | 99,3718% | -1 |
| Init_Win_bytes_forward | 47.963.383 | 95,8058% | -1 |
| min_seg_size_forward | 9.903.535 | 19,7821% | -1.408.237.563 |
| Bwd Header Length | 197 | 0,0004% | -2.125.437.950 |

Nguồn: [label_quality](../../reports/cicddos2019/eda/all/tables/label_quality.csv) và [descriptive_statistics](../../reports/cicddos2019/eda/all/tables/descriptive_statistics.csv).

`Init_Win_bytes_backward` âm ở 99,3718% dòng và `Init_Win_bytes_forward` âm ở 95,8058%; min đều là −1. Đây là bằng chứng mạnh rằng thao tác “xóa mọi dòng có bất kỳ số âm nào” sẽ gần như xóa hết tập. Diễn giải hợp lý cần kiểm chứng là −1 biểu diễn trường không áp dụng/không quan sát được cho một số giao thức hoặc flow, thay vì số byte vật lý âm.

Ngược lại, `Fwd Header Length` và `min_seg_size_forward` có độ lớn âm rất lớn, khó phù hợp với độ dài vật lý. Có thể liên quan lỗi xuất, tràn số hoặc khác biệt extractor; EDA không xác định được nguyên nhân. Không tự sửa bằng trị tuyệt đối, không đồng nhất các số âm lớn này với sentinel −1.

Hai cột `Fwd Header Length` và `Fwd Header Length.1` có cùng số âm và min, đồng thời tương quan bằng 1 trên mẫu. Đây là ứng viên cột lặp cần kiểm tra equality, chưa phải bằng chứng rằng có thể loại một cột chỉ từ tên.

### 3.7. Dòng trùng và cột hằng

EDA không phát hiện dòng lặp sau lần xuất hiện đầu trong CICDDoS2019. Kết luận chính xác là **0 dòng trùng theo toàn bộ trường được dùng trong fingerprint của EDA**, không phải “không có flow gần giống nhau” hoặc “không thể có leakage”. Flow ID, IP, timestamp và Label vẫn nằm trong khóa so sánh; hai flow có predictor giống nhau nhưng timestamp khác sẽ không bị xem là trùng theo tiêu chí này.

Fingerprint dùng hai hash 64-bit ghép lại, lưu SQLite; việc so sánh dựa trên biểu diễn chuỗi sau chuẩn hóa header/nhãn. Chẳng hạn `1` và `1.0` có thể khác nhau. Cũng cần kiểm tra xung đột nhãn bằng một khóa không chứa Label, vì phép so sánh đang có Label không phát hiện trực tiếp “cùng đầu vào nhưng khác nhãn”.

Có 12 cột hằng trên các giá trị hữu hạn, đều bằng 0:

| Feature | Giá trị hằng |
| --- | --- |
| Bwd Avg Bulk Rate | 0 |
| Bwd Avg Bytes/Bulk | 0 |
| Bwd Avg Packets/Bulk | 0 |
| Bwd PSH Flags | 0 |
| Bwd URG Flags | 0 |
| ECE Flag Count | 0 |
| FIN Flag Count | 0 |
| Fwd Avg Bulk Rate | 0 |
| Fwd Avg Bytes/Bulk | 0 |
| Fwd Avg Packets/Bulk | 0 |
| Fwd URG Flags | 0 |
| PSH Flag Count | 0 |

Nguồn: [constant_features](../../reports/cicddos2019/eda/all/tables/constant_features.csv). Với tập này các cột trên không có missing/inf trong bảng chất lượng tổng quan, nên không mang biến thiên quan sát được trên nguồn đã quét. Vẫn cần ghi quyết định loại trong pipeline và xác nhận trên train, tránh làm thay đổi contract đầu vào một cách ngầm định.

### 3.8. Phân bố đơn biến của các đặc trưng chính

Trong bảng sau, count/mean/std/min/max dùng toàn bộ giá trị hữu hạn; p25/median/p75/p99 dùng mẫu tổng quan. Các giá trị được làm tròn để dễ đọc, không dùng làm ngưỡng xử lý.

| Feature | Count hữu hạn | Mean | Std | Min | p25 (mẫu) | Median (mẫu) | p75 (mẫu) | p99 (mẫu) | Max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Flow Duration | 50.063.112 | 1.123.535,399 | 5.506.999,602 | 0 | 1 | 2 | 108.233 | 9.007.786,59 | 120.000.000 |
| Total Fwd Packets | 50.063.112 | 4,987 | 244,426 | 1 | 2 | 2 | 4 | 50 | 100.148 |
| Total Backward Packets | 50.063.112 | 0,022 | 1,497 | 0 | 0 | 0 | 0 | 0 | 4.602 |
| Total Length of Fwd Packets | 50.063.112 | 2.394,542 | 6.685,97 | 0 | 1.032 | 1.896 | 2.928 | 22.000 | 15.266.416 |
| Total Length of Bwd Packets | 50.063.112 | 5,961 | 3.990,884 | 0 | 0 | 0 | 0 | 0 | 10.993.758 |
| Flow Bytes/s | 48.699.876 | 810.304.653,981 | 928.160.603,117 | 0 | 1.030,817 | 516.000.000 | 1.032.000.000 | 2.944.000.000 | 2.944.000.000 |
| Flow Packets/s | 48.699.876 | 1.095.652,284 | 910.592,212 | 0,031 | 36,711 | 1.000.000 | 2.000.000 | 2.000.000 | 4.000.000 |
| Flow IAT Mean | 50.063.112 | 247.865,61 | 621.000,932 | 0 | 1 | 2 | 36.050,083 | 1.287.328,434 | 65.536.145 |

Nguồn: [descriptive_statistics](../../reports/cicddos2019/eda/all/tables/descriptive_statistics.csv).

![Histogram và boxplot Flow Duration CICDDoS2019 trên mẫu tổng quan](../../reports/cicddos2019/eda/all/figures/univariate_0.png)

Có bốn đặc điểm chính.

**Thời lượng có khối lượng rất lớn ở vùng cực nhỏ nhưng đuôi phải kéo dài.** Median Flow Duration bằng 2, trong khi mean khoảng 1.123.535 và max 120.000.000. Nếu đơn vị là microsecond, median tương đương 2 µs và max 120 s. Histogram tuyến tính dồn phần lớn điểm gần 0; boxplot ẩn fliers làm phần đuôi khó thấy hơn. Không nên suy rằng flow gần như đồng nhất chỉ vì hộp bị ép sát trục.

**Hai chiều truyền không cân xứng.** Total Backward Packets và Total Length of Bwd Packets có p25, median, p75, p95 và p99 đều bằng 0 trên mẫu tổng quan, nhưng max toàn bộ lần lượt là 4.602 packet và 10.993.758 đơn vị độ dài. Mean packet chiều ngược chỉ khoảng 0,022 so với 4,987 chiều thuận. Đặc điểm này phù hợp với một tập chủ yếu chứa traffic một chiều trong quan sát; chưa đủ để kết luận mọi tấn công đều một chiều hay không có phản hồi mạng.

**Tốc độ lớn có thể đến từ mẫu số thời gian rất nhỏ.** Median Flow Packets/s bằng 1.000.000, median Flow Bytes/s bằng 516.000.000. Các con số này không chứng minh đường truyền đã duy trì cùng thông lượng trong một giây: đó là giá trị tốc độ tính từ từng flow, nhiều flow có duration rất ngắn. Không dùng chúng trực tiếp để suy ra băng thông tổng mạng.

**Các feature có scale khác nhau nhiều bậc độ lớn.** Packet count, duration, byte rate và các cờ không thể được xem như những đại lượng có cùng đơn vị. Với mô hình khoảng cách, tuyến tính hoặc mạng nơ-ron, cần đánh giá biến đổi/scaling trên train; với mô hình cây, việc xử lý inf, lỗi miền và rò rỉ vẫn cần thiết.

### 3.9. Đặc trưng theo từng lớp

Bảng sau là **median trên mẫu phân tầng**. Mỗi lớp có 2.000 dòng mẫu, riêng WebDDoS có toàn bộ 439 dòng; từng median chỉ sử dụng giá trị hữu hạn của cột đó. Các cột thời gian giữ nguyên đơn vị CSV.

| Nhãn | Duration | Fwd packets | Bwd packets | Fwd length | Bwd length | Bytes/s | Packets/s | IAT mean |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DrDoS_DNS | 1 | 2 | 0 | 2.944 | 0 | 2.944.000.000 | 2.000.000 | 1 |
| BENIGN | 20.851,5 | 2 | 2 | 64 | 92 | 3.470,62 | 191,985 | 6.941 |
| DrDoS_LDAP | 1 | 2 | 0 | 2.944 | 0 | 2.944.000.000 | 2.000.000 | 1 |
| DrDoS_MSSQL | 1 | 2 | 0 | 970 | 0 | 918.000.000 | 2.000.000 | 1 |
| DrDoS_NetBIOS | 1 | 2 | 0 | 458 | 0 | 458.000.000 | 2.000.000 | 1 |
| DrDoS_NTP | 999 | 40 | 0 | 17.384 | 0 | 17.894.626,031 | 42.289,91 | 24,468 |
| DrDoS_SNMP | 2 | 2 | 0 | 2.944 | 0 | 1.472.000.000 | 1.000.000 | 2 |
| DrDoS_SSDP | 50 | 3 | 0 | 1.398 | 0 | 14.705.882,353 | 39.215,686 | 49 |
| DrDoS_UDP | 462,5 | 4 | 0 | 1.398 | 0 | 1.531.966,224 | 4.101,162 | 92,5 |
| Syn | 1 | 2 | 0 | 0 | 0 | 0 | 2.000.000 | 1 |
| TFTP | 2.997.872 | 4 | 0 | 2.064 | 0 | 688,386 | 1,334 | 998.806,833 |
| UDP-lag | 1 | 2 | 0 | 0 | 0 | 0 | 2.000.000 | 1 |
| WebDDoS | 173 | 1 | 2 | 0 | 0 | 0 | 11.904,762 | 166 |

Nguồn: [feature_stats_by_label](../../reports/cicddos2019/eda/all/tables/feature_stats_by_label.csv) và [sample_support](../../reports/cicddos2019/eda/all/tables/sample_support.csv). Thứ tự cột số trong bảng là Duration, Fwd packets, Bwd packets, Fwd length, Bwd length, Bytes/s, Packets/s, IAT mean.

![Flow Duration CICDDoS2019 theo nhãn, thang symlog và mẫu phân tầng](../../reports/cicddos2019/eda/all/figures/by_label_1.png)

![Flow Bytes/s CICDDoS2019 theo nhãn, mẫu phân tầng](../../reports/cicddos2019/eda/all/figures/by_label_6.png)

- **DrDoS_DNS và DrDoS_LDAP có median giống nhau ở cả tám feature đang xét:** duration 1, 2 packet thuận, 0 packet ngược, tổng độ dài thuận 2.944, tốc độ 2.944.000.000 và 2.000.000 packet/s. Vì vậy, không nên giả định tám biến này riêng lẻ đã đủ phân biệt hai lớp. Cần xem phân vị, cổng/giao thức và khả năng nhầm lẫn sau huấn luyện.
- **DrDoS_MSSQL và DrDoS_NetBIOS** có duration median cũng bằng 1 nhưng khác median tổng độ dài thuận, lần lượt 970 và 458. Kích thước packet có thể bổ sung tín hiệu khi duration và số packet tương tự nhau.
- **DrDoS_NTP** nổi bật về số packet thuận: median 40, tổng độ dài thuận 17.384 và duration 999. Đây là mẫu khác biệt so với nhiều lớp có median 2 packet.
- **TFTP** có duration median 2.997.872 và Flow IAT Mean median 998.806,833; tốc độ packet median chỉ 1,334. Trong cùng tập, không thể đồng nhất mọi lớp tấn công với “flow ngắn, tốc độ rất cao”.
- **Syn và UDP-lag** cùng có median tổng độ dài thuận/ngược bằng 0 và tốc độ Bytes/s bằng 0, trong khi median Packets/s bằng 2.000.000. Hai thông tin này không mâu thuẫn nếu độ dài ghi nhận bằng 0 nhưng vẫn có packet; cần xác minh định nghĩa các trường độ dài.
- **BENIGN** có median 2 packet ngược và tổng độ dài ngược 92, khác nhiều lớp tấn công có hai median bằng 0. Đây là tín hiệu đáng khảo sát nhưng có thể phản ánh kịch bản/công cụ thu thập, chưa bảo đảm tính phổ quát.
- **WebDDoS** chỉ có 439 dòng, dù không bị cảnh báo dưới ngưỡng 30 dòng trong EDA. Có đủ vài trăm flow để vẽ phân bố không đồng nghĩa đủ nhiều capture hoặc nhóm độc lập để chia ba tập đáng tin cậy.

Median của các cột được tính riêng nên **không lấy median byte chia median duration để khôi phục median Bytes/s**. Một ví dụ rõ là DrDoS_MSSQL: median tổng độ dài thuận và median tốc độ không cần thỏa cùng một tỷ số, vì chúng có thể đến từ những record khác nhau.

### 3.10. Tương quan và dư thừa thông tin

Ma trận Pearson có 69 trường sau khi bỏ cột hằng trên mẫu; khi tính lại từ bảng đã lưu, có **62 cặp không trùng thứ tự với |r| ≥ 0,95**. Các cặp thiếu/inf được bỏ theo từng cặp. Đây là tương quan giữa feature, không phải tương quan với nhãn.

| Feature A | Feature B | Pearson r trên mẫu |
| --- | --- | --- |
| Total Fwd Packets | Subflow Fwd Packets | 1 |
| Total Backward Packets | Subflow Bwd Packets | 1 |
| Total Length of Fwd Packets | Subflow Fwd Bytes | 1 |
| Total Length of Bwd Packets | Subflow Bwd Bytes | 1 |
| Fwd Packet Length Mean | Avg Fwd Segment Size | 1 |
| Bwd Packet Length Mean | Avg Bwd Segment Size | 1 |
| Fwd PSH Flags | RST Flag Count | 1 |
| Fwd Header Length | Fwd Header Length.1 | 1 |
| Fwd Packet Length Min | Min Packet Length | 0,999999989 |
| Flow IAT Min | Fwd IAT Min | 0,999995783 |
| Flow Packets/s | Fwd Packets/s | 0,999994803 |
| Flow Duration | Fwd IAT Total | 0,999952054 |
| Fwd Packet Length Mean | Packet Length Mean | 0,999932489 |
| Packet Length Mean | Avg Fwd Segment Size | 0,999932489 |
| Flow IAT Max | Fwd IAT Max | 0,999862923 |

Nguồn: [correlation_pearson](../../reports/cicddos2019/eda/all/tables/correlation_pearson.csv). Giá trị làm tròn sát 1 không được xem như equality đã kiểm chứng.

Heatmap chỉ hiển thị tối đa 30 trường biến thiên đầu tiên; số 69 trường và 62 cặp tương quan cao ở trên được tính từ ma trận CSV đầy đủ.

![Heatmap tương quan Pearson CICDDoS2019 trên mẫu](../../reports/cicddos2019/eda/all/figures/correlation_heatmap.png)

Có các nhóm dư thừa hợp lý về mặt tên gọi: tổng packet và subflow packet; tổng độ dài và subflow byte; trung bình độ dài packet và trung bình segment. Một số quan hệ về cờ cần kiểm chứng sâu hơn: Fwd PSH Flags tương quan 1 với RST Flag Count trong tập này. Không được suy quan hệ cờ này là quy luật giao thức tổng quát.

Do gần như toàn bộ traffic nhiều lớp thiếu chiều ngược, Flow Packets/s và Fwd Packets/s có r ≈ 0,999995. Tương quan cao có thể phụ thuộc mạnh vào thành phần lớp, cách trích xuất và các điểm cực trị. Nếu cần loại feature hoặc dùng PCA, phải xác nhận trên train và đánh giá tác động bằng validation.

![Pairplot CICDDoS2019 trên tối đa 10.000 dòng mẫu](../../reports/cicddos2019/eda/all/figures/pairplot.png)

Pairplot cho thấy nhiều điểm dồn gần gốc, một nhóm DrDoS_NTP tạo quan hệ gần đường thẳng giữa số packet thuận và tổng độ dài thuận, và một số nhóm duration dài tách khỏi vùng dày đặc. Thang tuyến tính che phần lớn biến thiên ở vùng nhỏ. Hình này chỉ hỗ trợ giả thuyết về cấu trúc; không chứng minh biên phân loại tách hoàn toàn.

### 3.11. Ngoại lai

IQR dùng ngưỡng Q1 − 1,5×IQR và Q3 + 1,5×IQR; Z-score dùng |z| > 3 với mean/std của mẫu hữu hạn. Bảng dưới là các feature đầu bảng ngoại lai IQR đã lưu; mỗi tỷ lệ dùng count hữu hạn của chính feature làm mẫu số.

| Feature | N hữu hạn (mẫu) | IQR | Số gắn cờ IQR | IQR % | Z-score % |
| --- | --- | --- | --- | --- | --- |
| Fwd IAT Min | 200.000 | 0 | 60.711 | 30,3555% | 0,0005% |
| Flow IAT Min | 200.000 | 0 | 60.703 | 30,3515% | 0,0005% |
| Packet Length Mean | 200.000 | 312 | 48.000 | 24,0000% | 0,0000% |
| Avg Fwd Segment Size | 200.000 | 311,727 | 47.999 | 23,9995% | 0,0000% |
| Fwd Packet Length Mean | 200.000 | 311,727 | 47.999 | 23,9995% | 0,0000% |
| Fwd Packet Length Min | 200.000 | 318 | 47.919 | 23,9595% | 0,0000% |
| Min Packet Length | 200.000 | 318 | 47.919 | 23,9595% | 0,0000% |
| Max Packet Length | 200.000 | 316 | 47.915 | 23,9575% | 0,0110% |
| Fwd Packet Length Max | 200.000 | 315 | 47.909 | 23,9545% | 0,0020% |
| Average Packet Size | 200.000 | 504 | 47.716 | 23,8580% | 0,0000% |
| Flow Duration | 200.000 | 108.232 | 43.831 | 21,9155% | 0,4905% |
| Fwd IAT Total | 200.000 | 108.223,5 | 43.822 | 21,9110% | 0,4900% |

Nguồn: [outliers](../../reports/cicddos2019/eda/all/tables/outliers.csv).

Fwd IAT Min và Flow IAT Min có Q1 = Q3 = 1, nên IQR = 0; mọi giá trị khác 1 bị gắn cờ. Tỷ lệ gắn cờ khoảng 30,35% ở hai cột này **không có nghĩa 30,35% dữ liệu sai**. Với Packet Length Mean, IQR gắn cờ 24% nhưng Z-score không gắn cờ giá trị nào trên mẫu, minh họa hai quy tắc phản ứng khác nhau với phân bố nhiều cụm và đuôi.

Nếu loại mọi flow bị gắn cờ trên bất kỳ feature nào, có thể xóa các lớp tấn công hợp lệ hoặc những mode phân bố khác với lớp chiếm đa số. Chỉ áp quy tắc miền có cơ sở; clipping thống kê, nếu cần, phải học trên train và đánh giá mất support từng lớp.

### 3.12. Metadata, giao thức và nguy cơ học thuộc testbed

Thống kê phi số trên mẫu ghi nhận 32 Source IP và 67 Destination IP khác nhau. Source IP phổ biến nhất `172.16.0.5` xuất hiện 199.741/200.000 dòng, và Destination IP phổ biến nhất `192.168.50.1` cũng có số đếm 199.741. Mỗi cột riêng có giá trị phổ biến chiếm **99,8705% mẫu**; các thống kê biên không chứng minh đây là cùng một cặp IP trên mọi dòng.

Flow ID có 199.035 giá trị khác nhau trong 200.000 dòng, trong khi Timestamp có 200.000 chuỗi khác nhau. Metadata có độ phân biệt cao nên rất dễ tạo khả năng ghi nhớ khi đưa trực tiếp vào mô hình. Hình giao thức cho thấy mã 17 chiếm phần lớn mẫu, tiếp đến 6, và có mã 0 với số lượng nhỏ. Mã giao thức nên được xử lý như categorical, không như một thang đo liên tục.

![Các giá trị Protocol CICDDoS2019 trên mẫu tổng quan](../../reports/cicddos2019/eda/all/figures/categorical_6.png)

Nguồn: [categorical_statistics](../../reports/cicddos2019/eda/all/tables/categorical_statistics.csv); hình Protocol. Bảng phi số có một chuỗi Timestamp mẫu `2018-12-01 13:48:44.025110`. Không lấy tên dataset CICDDoS2019 để tự sửa năm hoặc đảo ngày/tháng; cần đối chiếu raw, cách xuất timestamp và provenance. Việc chuỗi có sáu chữ số thập phân không tự chứng minh độ chính xác đồng hồ ở mức microsecond.

**Đánh giá riêng CICDDoS2019:** nguồn rất lớn, nhiều lớp tấn công và có tín hiệu khác biệt rõ ở một số đặc trưng. Hạn chế chính là BENIGN cực hiếm, traffic tập trung vào rất ít địa chỉ, nhiều trường sentinel/header cần kiểm toán và một số lớp có phân bố rất giống nhau. Giá trị nghiên cứu nằm ở thiết kế đánh giá có kiểm soát, không ở việc chỉ đạt Accuracy cao.

## 4. Phân tích chi tiết CICIDS2017

### 4.1. Quy mô và phạm vi file

Có 8 CSV, cùng 85 cột theo kiểm kê, tổng 3.119.345 record và khoảng 1,120 GiB. Encoding lần chạy được ghi rõ là cp1252. Các cột trùng tên được giữ riêng bằng hậu tố, chẳng hạn Fwd Header Length.1; cần giữ dấu vết nguồn trước khi quyết định gộp hoặc loại.

| File | Record | Tỷ lệ raw | Dòng lặp được ghi nhận ở file |
| --- | --- | --- | --- |
| Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv | 225.745 | 7,2369% | 2 |
| Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv | 286.467 | 9,1836% | 1 |
| Friday-WorkingHours-Morning.pcap_ISCX.csv | 191.033 | 6,1241% | 2 |
| Monday-WorkingHours.pcap_ISCX.csv | 529.918 | 16,9881% | 34 |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv | 288.602 | 9,2520% | 142 |
| Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv | 458.968 | 14,7136% | 288.602 |
| Tuesday-WorkingHours.pcap_ISCX.csv | 445.909 | 14,2950% | 4 |
| Wednesday-workingHours.pcap_ISCX.csv | 692.703 | 22,2067% | 17 |

Nguồn: [files](../../reports/cicids2017/eda/all/tables/files.csv) và [duplicates_by_file](../../reports/cicids2017/eda/all/tables/duplicates_by_file.csv). Lặp ghi tại mỗi file theo thứ tự quét; báo cáo tổng thể xác nhận số lặp bổ sung do gộp file bằng 0. Vì thế, ở lần chạy này tổng lặp toàn bộ cũng bằng tổng lặp nội bộ từng file.

### 4.2. Schema và phạm vi bài toán

Schema ghi 80 cột numeric và 5 cột numeric/string: Flow ID, Source IP, Destination IP, Timestamp, Label. Về vai trò, năm cột sau là metadata/nhãn dạng chuỗi. Kiểu numeric/string là kết quả suy kiểu qua các chunk; một chunk toàn missing có thể được ghi nhận là numeric, không chứng minh IP hay Label có ý nghĩa số. Khác CICDDoS2019, không có `Unnamed: 0`, `SimillarHTTP` hoặc `Inbound`. Hai tập có 85 tên cột chung theo schema đã lưu; các trường bổ sung của CICDDoS2019 giải thích chênh lệch 88 so với 85 cột.

CICIDS2017 có hệ nhãn IDS nhiều loại: DDoS, nhiều lớp DoS, PortScan, Bot, brute-force và các lớp Web Attack, Infiltration, Heartbleed. Nếu tạo mục tiêu nhị phân BENIGN/ATTACK, có thể gộp các nhãn tấn công đã được xác minh. Tuy nhiên, không gọi tất cả chúng là DDoS, vì như vậy đổi nghĩa bài toán và làm sai cách diễn giải kết quả.

Ký tự `–` trong các nhãn Web Attack được giữ theo artifact. Chuẩn hóa alias sang dấu gạch khác chỉ được thực hiện bằng mapping rõ ràng, có lưu nhãn gốc và số đếm trước/sau. EDA chưa xác nhận một allowlist nhãn hợp lệ bên ngoài, do đó “không có nhãn sai” là kết luận vượt quá bằng chứng.

Nguồn: [schema CICIDS2017](../../reports/cicids2017/eda/all/tables/schema.csv) và [labels CICIDS2017](../../reports/cicids2017/eda/all/tables/labels.csv).

### 4.3. Phân bố nhãn: cần hai mẫu số

Phân bố raw gồm 15 nhãn có giá trị và một nhóm thiếu nhãn. Để mô tả nguồn, tỷ lệ dùng 3.119.345 record. Để mô tả phần có thể xem xét cho học có giám sát, mẫu số ban đầu là **2.830.743 record có nhãn**, trước lọc miền, duplicate hoặc lựa chọn phạm vi lớp.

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

Nguồn: [labels](../../reports/cicids2017/eda/all/tables/labels.csv). Cột cuối được tính lại; không có thao tác relabel nhóm thiếu nhãn.

![Phân bố nhãn và nhóm thiếu nhãn CICIDS2017 trên toàn bộ record](../../reports/cicids2017/eda/all/figures/labels.png)

BENIGN chiếm 72,8710% raw nhưng **80,3004% phần có nhãn**; ATTACK có 557.646 dòng, tương ứng 19,6996% phần có nhãn. Nếu báo tỷ lệ 72,87% mà bỏ qua 9,25% thiếu nhãn, người đọc có thể hiểu nhầm phần còn lại đều là tấn công.

Ba lớp BENIGN, DoS Hulk và PortScan chiếm **94,0778% phần có nhãn**. Tỷ số BENIGN/Heartbleed khoảng 206.645,18 lần, lớn hơn tỷ số lớp lớn nhất/nhỏ nhất của CICDDoS2019, dù bài toán nhị phân của CICIDS2017 ít lệch hơn.

**Mốc đối chiếu tính từ phân bố có nhãn:**

| Cách dự đoán cố định | Accuracy | Hạn chế |
| --- | --- | --- |
| Nhị phân: luôn BENIGN | 80,3004% | Recall_ATTACK = 0; balanced accuracy = 50% |
| 15 lớp: luôn BENIGN | 80,3004% | Recall của 14 lớp tấn công bằng 0; Macro-F1 khoảng 0,0594 |

Các mốc trên áp dụng cho tập có nhãn trước những quyết định lọc tiếp theo, không phải Accuracy của benchmark đã tiền xử lý. Không tính Accuracy supervised bằng cách xem `<MISSING>` là nhãn thứ 16.

### 4.4. Khối thiếu nhãn và dữ liệu thiếu có cấu trúc

Đây là vấn đề chất lượng quan trọng nhất của CICIDS2017 trong phạm vi artifact:

- Có 288.602 record thiếu Label, tương đương **9,2520%** raw.
- Trong `label_quality.csv`, nhóm `<MISSING>` có missing_count = 288.602 và finite_count = 0 ở **tất cả 80 trường số**.
- Tổng số ô thiếu của 80 trường số là **23.089.518**.
- Tổng số ô thiếu trên toàn bộ 85 cột, tính từ `missing_and_infinity.csv`, là **24.532.528**.

Hai tổng số ô thiếu không mâu thuẫn. `quality_decisions.md` tổng hợp từ bảng chất lượng feature số nên không bao gồm năm cột phi số. Phần chênh lệch là **1.443.010 = 5 × 288.602** ô thuộc năm cột đó. Đây là lý do cần ghi rõ phạm vi khi trích số liệu.

Trong nhóm thiếu nhãn, số ô thiếu ở trường số bằng:

`288.602 × 80 = 23.088.160` ô.

Phần thiếu số còn lại chỉ là:

`23.089.518 − 23.088.160 = 1.358` ô.

Đối chiếu theo nhãn, 1.358 ô còn lại đều ở Flow Bytes/s: BENIGN có 409, DoS Hulk có 949. Như vậy, tỷ lệ missing khoảng 9,25% trên hầu hết cột chủ yếu đến từ **cùng nhóm record không có nhãn và không có dữ liệu số**, không phải 80 vấn đề missing ngẫu nhiên độc lập.

| Nhóm/cột | Số missing | Mẫu số phù hợp | Ý nghĩa |
| --- | --- | --- | --- |
| Label | 288.602 | 3.119.345 raw | Chưa có ground truth |
| Mỗi trường số trong nhóm thiếu nhãn | 288.602 | 288.602 record thiếu nhãn | 100% không có giá trị số |
| Flow Bytes/s, toàn raw | 289.960 | 3.119.345 raw | Gồm khối thiếu nhãn và 1.358 ô thiếu trong phần có nhãn |
| Flow Bytes/s, chỉ phần có nhãn | 1.358 | 2.830.743 có nhãn | Khoảng 0,0480% |
| Các trường số khác, chỉ phần có nhãn | 0 missing trực tiếp | 2.830.743 có nhãn | Vẫn có thể chứa inf, giá trị âm hoặc sai miền |

Nguồn: [missing_and_infinity](../../reports/cicids2017/eda/all/tables/missing_and_infinity.csv), [label_quality](../../reports/cicids2017/eda/all/tables/label_quality.csv) và [quality_decisions](../../reports/cicids2017/eda/all/quality_decisions.md).

**Nhận xét:** không nên impute khối thiếu nhãn để biến thành dữ liệu huấn luyện, vì vừa không có target, vừa không có feature số gốc. Nên quarantine và kiểm tra cách đọc/xuất CSV, dấu phân cách, record rỗng hoặc record lỗi. Artifact hiện tại chứng minh cấu trúc thiếu theo nhãn ở các trường số; chưa có kiểm toán record-level để xác định nguyên nhân phát sinh, vị trí cụ thể trong file hay số dòng rỗng hoàn toàn trên mọi trường.

Đặc biệt, không suy ra nhóm thiếu nhãn nằm trong file Infilteration chỉ vì số dòng của file đó cũng là 288.602. `files.csv` là thống kê theo file, `label_quality.csv` là thống kê theo nhãn; không có bảng giao file × missing để nối hai số này.

### 4.5. Dòng trùng: số lượng lớn nhưng chưa được cộng với missing

Tổng cộng có **288.804 dòng lặp sau lần xuất hiện đầu**, khoảng 9,2585% raw. Tổng lặp nội bộ từng file cũng là 288.804; số lặp bổ sung khi gộp file bằng 0. File Thursday-WorkingHours-Morning-WebAttacks ghi nhận 288.602 dòng lặp, chiếm khoảng 99,9301% tổng dòng lặp của tập. Các file khác cộng lại có 202 dòng lặp.

Tuy nhiên, con số 288.602 dòng lặp của một file bằng số dòng thiếu nhãn toàn tập **không chứng minh hai tập record trùng nhau hoàn toàn**. Các bảng được cung cấp không có giao giữa cờ duplicate và cờ missing theo row ID. Vì vậy:

1. Không cộng `288.602 + 288.804` để tuyên bố phải loại 577.406 dòng.
2. Không gọi 202 là số duplicate chắc chắn còn lại sau khi bỏ thiếu nhãn.
3. Không lấy số dòng raw trừ hai số trên để công bố “số dòng sạch cuối cùng”.
4. Cần xuất bảng giao missing/duplicate theo file, nhãn và row ID; làm sạch và đối soát lại sau từng bước.

Tiêu chí fingerprint của EDA còn chứa metadata và Label, nên cần bổ sung kiểm tra predictor fingerprint và xung đột nhãn. Giá trị 0 trùng bổ sung giữa file không bảo đảm mọi cặp gần trùng, flow chung sự kiện hoặc cửa sổ TCN sẽ được tách độc lập khi chia tập.

Nguồn: [duplicates_by_file](../../reports/cicids2017/eda/all/tables/duplicates_by_file.csv) và mục 3 của [báo cáo nguồn CICIDS2017](../../reports/cicids2017/eda/all/eda_report.md).

### 4.6. Giá trị vô cực và lỗi số học còn lại

Trong raw, hai cột tốc độ có số liệu như sau. Tỷ lệ không hữu hạn ở cột cuối tính trên toàn raw, gồm cả khối thiếu nhãn.

| Feature | Missing raw | +inf | −inf | Count hữu hạn | Không hữu hạn (% raw) |
| --- | --- | --- | --- | --- | --- |
| Flow Bytes/s | 289.960 | 1.509 | 0 | 2.827.876 | 9,3439% |
| Flow Packets/s | 288.602 | 2.867 | 0 | 2.827.876 | 9,3439% |

Tổng cộng có 4.376 ô +inf và không ghi nhận −inf. Trong phần có nhãn, mỗi cột tốc độ đều còn 2.867 giá trị không hữu hạn, tương đương khoảng 0,1013% trên 2.830.743 record: Flow Bytes/s có 1.358 missing + 1.509 inf; Flow Packets/s có 2.867 inf. Count hữu hạn của mỗi cột là 2.827.876.

| Nhãn | Missing Bytes/s | Inf Bytes/s | Inf Packets/s | Bytes/s không hữu hạn trong lớp |
| --- | --- | --- | --- | --- |
| BENIGN | 409 | 1.368 | 1.777 | 0,0782% |
| DDoS | 0 | 2 | 2 | 0,0016% |
| PortScan | 0 | 126 | 126 | 0,0793% |
| Bot | 0 | 10 | 10 | 0,5086% |
| FTP-Patator | 0 | 3 | 3 | 0,0378% |
| DoS Hulk | 949 | 0 | 949 | 0,4107% |

Các lớp có số lỗi bằng 0 không đưa vào bảng rút gọn. Nguồn: [missing_and_infinity](../../reports/cicids2017/eda/all/tables/missing_and_infinity.csv) và [label_quality](../../reports/cicids2017/eda/all/tables/label_quality.csv). Bot có tỷ lệ không hữu hạn Bytes/s khoảng 0,5086%, DoS Hulk khoảng 0,4107%, cao hơn BENIGN khoảng 0,0782%. Dù số lỗi toàn tập nhỏ, mất dữ liệu theo lớp vẫn cần được theo dõi. Sự bằng nhau về số count lỗi giữa hai cột chưa chứng minh overlap từng dòng.

### 4.7. Giá trị âm và sai miền

Có 2.446.321 ô âm hữu hạn trên 13 feature. Tỷ lệ dưới đây lấy 2.830.743 record có nhãn làm mẫu số, vì nhóm thiếu nhãn không có giá trị số hữu hạn.

| Feature | Số ô âm | % phần có nhãn | Min toàn bộ |
| --- | --- | --- | --- |
| Bwd Header Length | 22 | 0,000777% | -1.073.741.320 |
| Flow Bytes/s | 85 | 0,003003% | -261.000.000 |
| Flow Duration | 115 | 0,004063% | -13 |
| Flow IAT Max | 115 | 0,004063% | -13 |
| Flow IAT Mean | 115 | 0,004063% | -13 |
| Flow IAT Min | 2.891 | 0,102129% | -14 |
| Flow Packets/s | 115 | 0,004063% | -2.000.000 |
| Fwd Header Length | 35 | 0,001236% | -32.212.234.632 |
| Fwd Header Length.1 | 35 | 0,001236% | -32.212.234.632 |
| Init_Win_bytes_backward | 1.441.552 | 50,924863% | -1 |
| Init_Win_bytes_forward | 1.001.189 | 35,368417% | -1 |
| min_seg_size_forward | 35 | 0,001236% | -536.870.661 |
| Fwd IAT Min | 17 | 0,000601% | -12 |

Nguồn: [label_quality](../../reports/cicids2017/eda/all/tables/label_quality.csv) và [descriptive_statistics](../../reports/cicids2017/eda/all/tables/descriptive_statistics.csv).

Cần phân biệt ba trường hợp.

**Sentinel có tần suất lớn:** Init_Win_bytes_backward có 1.441.552 giá trị âm, tương đương 50,9249% phần có nhãn; Init_Win_bytes_forward có 1.001.189, tương đương 35,3684%. Min đều là −1. Nếu loại mọi dòng chứa số âm, chỉ riêng cột backward đã khiến hơn một nửa phần có nhãn bị loại; quy tắc này không phù hợp nếu −1 là giá trị không áp dụng theo extractor.

**Vi phạm miền thời gian/tốc độ:** Flow Duration âm ở 115 dòng, min −13; Flow IAT Min âm ở 2.891 dòng, min −14; hai trường tốc độ cũng có giá trị âm. Các giá trị này cần kiểm tra thời gian và phép tính tốc độ. Không biến tất cả thành số dương bằng trị tuyệt đối vì có thể che lỗi nguồn và thay đổi quan hệ giữa feature.

**Độ dài âm rất lớn:** Fwd Header Length có min −32.212.234.632; Bwd Header Length có min −1.073.741.320; min_seg_size_forward có min −536.870.661. Đây là ứng viên lỗi miền hoặc lỗi biểu diễn, cần đối chiếu công cụ trích xuất. EDA không đủ để xác nhận một nguyên nhân cụ thể.

Số ô âm ở nhiều feature thời gian cùng bằng 115 có thể gợi ý cùng tập flow bất thường, nhưng không dùng sự bằng nhau về count để tính giao hoặc số dòng duy nhất bị ảnh hưởng.

### 4.8. Cột hằng

CICIDS2017 có 8 cột hằng bằng 0 trên các giá trị hữu hạn. Đây cũng là 8 cột hằng chung với CICDDoS2019.

| Feature | Giá trị hằng |
| --- | --- |
| Bwd Avg Bulk Rate | 0 |
| Bwd Avg Bytes/Bulk | 0 |
| Bwd Avg Packets/Bulk | 0 |
| Bwd PSH Flags | 0 |
| Bwd URG Flags | 0 |
| Fwd Avg Bulk Rate | 0 |
| Fwd Avg Bytes/Bulk | 0 |
| Fwd Avg Packets/Bulk | 0 |

Nguồn: [constant_features](../../reports/cicids2017/eda/all/tables/constant_features.csv). Các cột này vẫn missing ở khối thiếu nhãn, nên “hằng trên giá trị hữu hạn” không có nghĩa không có missing. Bốn cột FIN Flag Count, PSH Flag Count, ECE Flag Count và Fwd URG Flags hằng ở CICDDoS2019 nhưng không nằm trong danh sách hằng CICIDS2017; do đó không dùng một danh sách bỏ cột cố định mà thiếu kiểm tra từng dataset.

### 4.9. Phân bố đơn biến

Count/mean/std/min/max lấy trên toàn bộ giá trị hữu hạn; p25/median/p75/p99 lấy trên mẫu tổng quan. Mẫu gốc có 200.000 dòng nhưng 18.439 dòng thuộc nhóm thiếu nhãn không có feature số; Flow Duration còn 181.561 giá trị hữu hạn. Hai trường tốc độ còn 181.407.

| Feature | Count hữu hạn | Mean | Std | Min | p25 (mẫu) | Median (mẫu) | p75 (mẫu) | p99 (mẫu) | Max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Flow Duration | 2.830.743 | 14.785.663,93 | 33.653.744,086 | -13 | 155 | 31.359 | 3.018.229 | 117.734.889 | 119.999.998 |
| Total Fwd Packets | 2.830.743 | 9,361 | 749,673 | 1 | 2 | 2 | 5 | 48 | 219.759 |
| Total Backward Packets | 2.830.743 | 10,394 | 997,388 | 0 | 1 | 2 | 4 | 56 | 291.922 |
| Total Length of Fwd Packets | 2.830.743 | 549,302 | 9.993,589 | 0 | 12 | 62 | 187 | 11.595 | 12.900.000 |
| Total Length of Bwd Packets | 2.830.743 | 16.162,643 | 2.263.088,052 | 0 | 2 | 122 | 476 | 70.943 | 655.453.030 |
| Flow Bytes/s | 2.827.876 | 1.491.719,064 | 25.940.155,67 | -261.000.000 | 119,216 | 4.592,348 | 163.265,306 | 12.333.333,333 | 2.071.000.000 |
| Flow Packets/s | 2.827.876 | 70.854,233 | 254.415,438 | -2.000.000 | 3,608 | 106,474 | 23.255,814 | 2.000.000 | 4.000.000 |
| Flow IAT Mean | 2.830.743 | 1.298.448,709 | 4.507.944,174 | -13 | 63,667 | 11.782,647 | 325.103,571 | 22.000.000 | 120.000.000 |

Nguồn: [descriptive_statistics](../../reports/cicids2017/eda/all/tables/descriptive_statistics.csv).

![Histogram và boxplot Flow Duration CICIDS2017 trên mẫu tổng quan](../../reports/cicids2017/eda/all/figures/univariate_0.png)

Flow Duration có median 31.359 nhưng mean khoảng 14.785.664, max gần 120 triệu; khoảng cách lớn giữa mean và median cho thấy đuôi phải mạnh. Nếu đơn vị microsecond được xác minh, các giá trị tương ứng khoảng 0,031 s, 14,786 s và 120 s. Histogram còn có các cụm gần vùng duration lớn; có thể chịu ảnh hưởng thời gian kết nối hoặc timeout của extractor, nhưng EDA chưa xác nhận nguyên nhân.

Hai chiều traffic rõ hơn CICDDoS2019. Median Total Backward Packets bằng 2, median tổng độ dài ngược 122; mean packet ngược khoảng 10,394. Một số flow rất lớn kéo std và mean lên: max packet ngược 291.922, max tổng độ dài ngược 655.453.030, trong khi p99 trên mẫu chỉ khoảng 56 packet và 70.943 đơn vị độ dài.

Flow Bytes/s có median khoảng 4.592,348 và mean khoảng 1.491.719. Tỷ lệ mean/median lớn cho thấy dùng mean làm “flow điển hình” sẽ gây hiểu nhầm. Với giá trị âm và đuôi dài, không áp log thông thường trước khi xác định chính sách miền. Thang signed-log/symlog trong hình theo nhãn chỉ phục vụ trực quan.

### 4.10. Support mẫu của các lớp hiếm

| Nhãn/nhóm | Toàn bộ | Mẫu tổng quan | Mẫu phân tầng | Cảnh báo < 30 dòng mẫu |
| --- | --- | --- | --- | --- |
| BENIGN | 2.273.097 | 145.776 | 2.000 | Không |
| DDoS | 128.027 | 8.084 | 2.000 | Không |
| PortScan | 158.930 | 10.274 | 2.000 | Không |
| Bot | 1.966 | 122 | 1.966 | Không |
| Infiltration | 36 | 1 | 36 | Không |
| Web Attack – Brute Force | 1.507 | 89 | 1.507 | Không |
| Web Attack – XSS | 652 | 44 | 652 | Không |
| Web Attack – Sql Injection | 21 | 0 | 21 | Có |
| `<MISSING>` | 288.602 | 18.439 | 2.000 | Không |
| FTP-Patator | 7.938 | 505 | 2.000 | Không |
| SSH-Patator | 5.897 | 398 | 2.000 | Không |
| DoS slowloris | 5.796 | 382 | 2.000 | Không |
| DoS Slowhttptest | 5.499 | 344 | 2.000 | Không |
| DoS Hulk | 231.073 | 14.867 | 2.000 | Không |
| DoS GoldenEye | 10.293 | 675 | 2.000 | Không |
| Heartbleed | 11 | 0 | 11 | Có |

Nguồn: [sample_support](../../reports/cicids2017/eda/all/tables/sample_support.csv). Tổng mẫu phân tầng 24.193 gồm 2.000 dòng thiếu nhãn; phần có nhãn là 22.193. Không nhầm các cỡ mẫu EDA này với số target benchmark.

Heartbleed và Web Attack – Sql Injection đều vắng trong mẫu tổng quan 200.000 dòng, dù toàn raw có lần lượt 11 và 21 record. Infiltration chỉ có một dòng trong mẫu tổng quan. Vì vậy:

- Histogram/heatmap/pairplot tổng quan không đủ mô tả riêng các lớp này.
- Mẫu phân tầng giữ đủ 11 Heartbleed, 21 Sql Injection và 36 Infiltration, nhưng vẫn không tạo thêm thông tin mới.
- Có 36 dòng Infiltration nên không bị cờ “< 30”, song ngưỡng 30 chỉ là cảnh báo mô tả của script; không bảo đảm đánh giá ổn định hay có đủ nhóm độc lập.
- Chia 70/15/15 theo dòng một cách lý tưởng chỉ cho kỳ vọng khoảng 1,65 Heartbleed và 3,15 Sql Injection ở mỗi split 15%; đây là kỳ vọng số học, không phải support đạt được khi chia nhóm.
- Oversampling lớp hiếm không tạo thêm capture độc lập và không khắc phục việc test chỉ có vài quan sát thật.

Nếu muốn giữ các lớp hiếm để báo cáo đầy đủ nguồn, vẫn giữ chúng trong EDA. Nếu giới hạn phạm vi benchmark, phải ghi rõ lý do, số lớp, count loại và metric chỉ áp dụng cho phạm vi giữ lại; không xóa chúng khỏi lịch sử mô tả dataset.

### 4.11. Phân bố theo lớp

Bảng sau là median trên mẫu phân tầng có nhãn. Các lớp lớn có tối đa 2.000 dòng; lớp ít hơn giữ toàn bộ, với support tại mục 4.10. Nhóm thiếu nhãn không đưa vào bảng vì không có giá trị số hữu hạn.

| Nhãn | Duration | Fwd packets | Bwd packets | Fwd length | Bwd length | Bytes/s | Packets/s | IAT mean |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BENIGN | 31.031,5 | 2 | 2 | 68 | 131 | 5.129,238 | 123,864 | 10.640 |
| DDoS | 1.879.587 | 4 | 4 | 26 | 11.601 | 162,493 | 2,549 | 490.488,25 |
| PortScan | 48 | 1 | 1 | 2 | 6 | 139.534,884 | 41.666,667 | 48 |
| Bot | 70.755,5 | 3 | 3 | 6 | 18 | 5.021,954 | 101,341 | 11.460,833 |
| Infiltration | 93.188.869 | 26 | 26 | 7.020 | 174 | 173,351 | 0,998 | 1.016.159,19 |
| Web Attack – Brute Force | 5.552.319 | 3 | 1 | 0 | 0 | 0 | 0,739 | 1.804.073 |
| Web Attack – XSS | 5.398.909,5 | 3 | 1 | 0 | 0 | 0 | 0,745 | 1.789.284,167 |
| Web Attack – Sql Injection | 5.006.127 | 4 | 3 | 460 | 530 | 210,22 | 1,993 | 557.417,667 |
| FTP-Patator | 7.951.247 | 9 | 15 | 94 | 188 | 37,525 | 3,01 | 346.488,913 |
| SSH-Patator | 8.436.134,5 | 18,5 | 22,5 | 1.656 | 2.441 | 328,193 | 5,467 | 186.235,31 |
| DoS slowloris | 97.086.103 | 3 | 2 | 16 | 0 | 0,16 | 0,18 | 5.868.987,722 |
| DoS Slowhttptest | 63.116.593,5 | 7 | 0 | 0 | 0 | 0 | 0,111 | 10.500.000 |
| DoS Hulk | 85.010.170 | 6 | 6 | 334 | 11.595 | 121,167 | 0,161 | 6.633.328,131 |
| DoS GoldenEye | 11.579.729,5 | 7 | 4 | 370 | 3.525 | 653,58 | 0,98 | 1.127.220,709 |
| Heartbleed | 119.261.118 | 2.792 | 2.069 | 12.264 | 7.878.135 | 66.172,232 | 40,835 | 24.493,533 |

Nguồn: [feature_stats_by_label](../../reports/cicids2017/eda/all/tables/feature_stats_by_label.csv). Median tính riêng từng cột; không ghép các median thành một flow giả hoặc suy ra tỷ số tốc độ từ tỷ số median.

![Flow Duration CICIDS2017 theo nhãn trên mẫu phân tầng](../../reports/cicids2017/eda/all/figures/by_label_1.png)

![Flow Bytes/s CICIDS2017 theo nhãn trên mẫu phân tầng](../../reports/cicids2017/eda/all/figures/by_label_6.png)

**PortScan là nhóm flow rất ngắn trong tám biến đang xét.** Duration median 48, mỗi chiều median 1 packet, tổng độ dài thuận 2 và ngược 6. Median tốc độ packet cao khoảng 41.666,667. Đây là ứng viên phân biệt với các lớp giữ kết nối lâu, song việc nhận scan còn cần kiểm tra mẫu nhiều đích/cổng trong thời gian, không chỉ một flow đơn.

**Nhiều lớp DoS có duration dài và tốc độ packet trên flow thấp.** DoS slowloris có duration median 97.086.103 và 0,180 packet/s; DoS Slowhttptest khoảng 63.116.593 và 0,111 packet/s; DoS Hulk khoảng 85.010.170 và 0,161 packet/s. Khi giả định đơn vị microsecond, các median duration tương ứng khoảng 97,1 s, 63,1 s và 85,0 s. Những số liệu này trực tiếp bác bỏ cách mô tả giản lược rằng mọi DoS đều là flow ngắn có tốc độ cao.

**DDoS trong CICIDS2017 khác đáng kể nhiều nhãn DrDoS của CICDDoS2019.** DDoS có duration median 1.879.587, tốc độ 2,549 packet/s và tổng độ dài ngược median 11.601. Không thể dùng tên gần nhau để mặc định hai nhóm cùng phân bố hoặc chuyển nguyên ngưỡng từ tập này sang tập kia.

**FTP-Patator và SSH-Patator có trao đổi hai chiều.** Median số packet thuận/ngược là 9/15 với FTP và 18,5/22,5 với SSH. Các thông tin kích thước và IAT bổ sung cho thời lượng trong việc mô tả hành vi.

**Bot có nhiều median gần BENIGN.** Bytes/s median của Bot khoảng 5.021,954, BENIGN khoảng 5.129,238; Flow IAT Mean của Bot khoảng 11.460,833, BENIGN 10.640. Điều này gợi ý không nên kỳ vọng phát hiện Bot chỉ bằng ngưỡng tốc độ. Mối liên hệ theo host, tính định kỳ hoặc graph là hướng khảo sát thêm; EDA này chưa chứng minh beaconing hoặc topology C2.

**Hai lớp Web Attack – Brute Force và XSS có median bằng 0 ở tổng độ dài hai chiều và Bytes/s**, dù vẫn có packet. Không suy “không có traffic” từ độ dài 0; cần kiểm tra ngữ nghĩa extractor và đối chiếu PCAP nếu có.

**Heartbleed có giá trị rất lớn ở một số trường:** median packet thuận 2.792, ngược 2.069, tổng độ dài ngược 7.878.135. Đây là quan sát từ toàn bộ 11 record của lớp trong mẫu phân tầng, không đủ để khái quát đến mọi tình huống Heartbleed.

**Infiltration có duration median khoảng 93 triệu** nhưng chỉ 36 record. Phân vị của lớp hiếm có thể rất nhạy với từng quan sát và cấu trúc cùng sự kiện; cần trình bày support cùng mọi kết luận.

### 4.12. Tương quan giữa các đặc trưng

Ma trận Pearson có 72 trường sau loại cột hằng trên mẫu, với **39 cặp không trùng thứ tự có |r| ≥ 0,95** khi tính lại từ CSV.

| Feature A | Feature B | Pearson r trên mẫu |
| --- | --- | --- |
| Total Fwd Packets | Subflow Fwd Packets | 1 |
| Total Backward Packets | Subflow Bwd Packets | 1 |
| Total Length of Fwd Packets | Subflow Fwd Bytes | 1 |
| Fwd Packet Length Mean | Avg Fwd Segment Size | 1 |
| Bwd Packet Length Mean | Avg Bwd Segment Size | 1 |
| Fwd PSH Flags | SYN Flag Count | 1 |
| Fwd URG Flags | CWE Flag Count | 1 |
| Fwd Header Length | Fwd Header Length.1 | 1 |
| RST Flag Count | ECE Flag Count | 1 |
| Total Length of Bwd Packets | Subflow Bwd Bytes | 0,999999873 |
| Total Fwd Packets | Total Backward Packets | 0,999750195 |
| Total Fwd Packets | Subflow Bwd Packets | 0,999750195 |
| Total Backward Packets | Subflow Fwd Packets | 0,999750195 |
| Subflow Fwd Packets | Subflow Bwd Packets | 0,999750195 |
| Flow Duration | Fwd IAT Total | 0,998514902 |
| Flow IAT Max | Fwd IAT Max | 0,998056152 |
| Packet Length Mean | Average Packet Size | 0,997739465 |

Nguồn: [correlation_pearson](../../reports/cicids2017/eda/all/tables/correlation_pearson.csv).

Heatmap chỉ hiển thị tối đa 30 trường biến thiên đầu tiên; số 72 trường và 39 cặp tương quan cao ở trên lấy từ ma trận CSV đầy đủ.

![Heatmap Pearson CICIDS2017 trên mẫu tổng quan](../../reports/cicids2017/eda/all/figures/correlation_heatmap.png)

Các quan hệ total/subflow và mean packet/mean segment xuất hiện ở cả hai tập. Riêng Total Length of Bwd Packets và Subflow Bwd Bytes ở CICIDS2017 có r ≈ 0,999999873, rất cao nhưng chưa phải equality. Fwd PSH Flags tương quan 1 với SYN Flag Count ở CICIDS2017, trong khi ở CICDDoS2019 cặp tương quan 1 được ghi nhận là Fwd PSH Flags/RST Flag Count. Sự khác nhau cho thấy cần đối chiếu phiên bản extractor, quy ước cờ và thành phần dữ liệu trước khi hợp nhất feature.

Pearson có thể bị chi phối bởi các flow rất lớn. Tương quan packet thuận/ngược khoảng 0,99975 trên mẫu không có nghĩa mọi flow có số packet hai chiều gần bằng nhau. Cần xem thêm scatter, tương quan theo lớp và Spearman trên train nếu muốn lựa chọn feature.

![Pairplot CICIDS2017 trên tối đa 10.000 dòng mẫu](../../reports/cicids2017/eda/all/figures/pairplot.png)

Pairplot bị chi phối bởi BENIGN và các điểm lớn ở vùng đuôi; nhiều lớp tấn công có ít hoặc không có điểm để quan sát. Chú giải có thể còn nhóm thiếu nhãn dù giá trị số thiếu khiến không có điểm hữu hạn tương ứng; chú giải không thay thế bảng support.

### 4.13. Ngoại lai

Bảng dưới dùng mẫu hữu hạn của từng feature. Mẫu số phần lớn là 181.561, sau khi bỏ nhóm không có giá trị số.

| Feature | N hữu hạn (mẫu) | IQR | Số gắn cờ IQR | IQR % | Z-score % |
| --- | --- | --- | --- | --- | --- |
| Fwd IAT Mean | 181.561 | 187.053,6 | 43.283 | 23,8394% | 1,5036% |
| Fwd IAT Total | 181.561 | 1.126.337 | 42.882 | 23,6185% | 4,0020% |
| Fwd IAT Max | 181.561 | 812.042 | 42.834 | 23,5921% | 5,8542% |
| Fwd Packet Length Max | 181.561 | 75 | 42.544 | 23,4323% | 1,3411% |
| Fwd Packet Length Std | 181.561 | 26,163 | 42.531 | 23,4252% | 1,1743% |
| Fwd IAT Std | 181.561 | 60.794,406 | 42.370 | 23,3365% | 4,9647% |
| Packet Length Variance | 181.561 | 29.016,3 | 41.915 | 23,0859% | 2,3931% |
| Bwd Packet Length Std | 181.561 | 76,368 | 41.775 | 23,0088% | 2,9357% |
| Bwd Packet Length Max | 181.561 | 268 | 40.740 | 22,4387% | 3,0001% |
| Destination Port | 181.561 | 390 | 40.328 | 22,2118% | 0,6428% |
| Max Packet Length | 181.561 | 511 | 39.926 | 21,9904% | 3,3245% |
| Subflow Bwd Bytes | 181.561 | 474 | 39.624 | 21,8241% | 0,0088% |

Nguồn: [outliers](../../reports/cicids2017/eda/all/tables/outliers.csv). Fwd IAT Mean có khoảng 23,8394% giá trị bị IQR gắn cờ nhưng chỉ khoảng 1,5036% theo Z-score; Subflow Bwd Bytes có khoảng 21,8241% theo IQR nhưng chỉ 0,0088% theo Z-score. Các tỷ lệ khác nhau không chứng minh thuật toán nào đúng hơn; chúng phản ánh những giả định khác nhau về độ phân tán và đuôi.

Destination Port có khoảng 22,2118% bị IQR gắn cờ. Cổng là mã dịch vụ/kết nối rời rạc, nên cổng lớn hơn ngưỡng IQR không tự là lỗi hoặc tấn công. Không cắt cổng hợp lệ chỉ vì nằm trong phần đuôi số học. Không cộng tỷ lệ ngoại lai của nhiều feature để ước lượng số flow cần loại.

### 4.14. Metadata và thông tin thời gian

Trên 181.561 giá trị phi thiếu của mẫu, thống kê ghi nhận 6.477 Source IP, 9.671 Destination IP và 145.577 Flow ID khác nhau. Source IP phổ biến nhất có 35.911 lần xuất hiện, Destination IP phổ biến nhất 43.722 lần; các tỷ lệ khoảng 19,779% và 24,081% trên phần có giá trị, không phải trên toàn raw. Mức tập trung theo cột thấp hơn CICDDoS2019 nhưng vẫn cần kiểm soát host/testbed leakage.

Timestamp có 14.887 chuỗi khác nhau trên 181.561 giá trị; chuỗi phổ biến nhất `7/7/2017 2:55` xuất hiện 2.959 lần. Nhiều timestamp trùng và cách biểu diễn thiếu phần giây ở các ví dụ yêu cầu kiểm tra độ phân giải và thứ tự. Không tự thêm giây, không tự gán múi giờ, cũng không suy thời gian thật từ vị trí record hoặc tên Monday/Tuesday trong file.

![Protocol CICIDS2017 trên mẫu, gồm cả nhóm thiếu giá trị](../../reports/cicids2017/eda/all/figures/categorical_5.png)

Nguồn: [categorical_statistics](../../reports/cicids2017/eda/all/tables/categorical_statistics.csv) và hình Protocol. Mẫu chủ yếu có mã 6, tiếp đến 17; đồng thời có mã 0 và nhóm thiếu giá trị. Độ phân giải timestamp, format ngày/tháng, AM/PM, tính đơn điệu theo file và ý nghĩa mã 0 chưa được EDA này kiểm chứng.

**Đánh giá riêng CICIDS2017:** phù hợp để mô tả IDS nhiều loại hành vi, gồm cả tấn công có tốc độ thấp hoặc gần BENIGN trong một số feature. Hạn chế nổi bật là khối thiếu nhãn/feature, lượng duplicate lớn, nhiều lớp rất hiếm và metadata thời gian cần xác minh. Sau khi xử lý nguồn, thiết kế split và support theo nhóm mới quyết định phạm vi đánh giá thực tế.

## 5. So sánh và nhận xét tổng hợp

### 5.1. Hai tập bổ sung cho nhau về loại hành vi

CICDDoS2019 trong phạm vi đang có tập trung vào các nhãn DDoS/DrDoS với số lượng lớn và BENIGN rất ít. CICIDS2017 có hệ nhãn rộng hơn về loại hành vi IDS, có cả DoS chậm, scan, brute-force và Bot. Vì vậy, hai tập có thể hỗ trợ hai góc đánh giá: phân biệt các dạng flood/DrDoS và phân biệt nhiều hành vi mạng có đặc trưng khác nhau.

Tuy nhiên, đây là nhận xét về **nhãn và phân bố quan sát được**, không phải kết luận rằng một tập khó hơn trong mọi cấu hình. Độ khó còn phụ thuộc subset, feature, cách chia nhóm và metric. Số lớp nhiều hơn hoặc số dòng lớn hơn không đủ để xếp hạng độ khó.

### 5.2. Cùng tên feature nhưng khác phân bố rất mạnh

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

Nguồn: bảng descriptive_statistics của [CICDDoS2019](../../reports/cicddos2019/eda/all/tables/descriptive_statistics.csv) và [CICIDS2017](../../reports/cicids2017/eda/all/tables/descriptive_statistics.csv). Đây là median trên mẫu tổng quan, không phải median từ từng nhãn và không phải kiểm định thống kê độ dịch chuyển.

Hai yếu tố cần tách khi giải thích: **khác thành phần nhãn** và **khác phân bố trong cùng loại hành vi**. Ví dụ, raw CICDDoS2019 gần như toàn ATTACK trong khi phần có nhãn CICIDS2017 chủ yếu BENIGN; khác biệt median toàn tập có thể bị chi phối bởi tỷ trọng này. Muốn kiểm tra domain shift nghiêm túc cần so BENIGN với BENIGN, xác minh mapping các lớp tấn công và kiểm tra extractor tương thích.

### 5.3. Mất cân bằng nhị phân và nhiều lớp không cùng một thứ

| Góc nhìn | CICDDoS2019 | CICIDS2017 |
| --- | --- | --- |
| Nhị phân, phần có nhãn | ATTACK 99,8864%; BENIGN 0,1136% | BENIGN 80,3004%; ATTACK 19,6996% |
| Lớp hiếm quan trọng | BENIGN và WebDDoS | Heartbleed, Sql Injection, Infiltration và các lớp nhỏ khác |
| Rủi ro metric | Accuracy rất cao dù báo mọi BENIGN thành ATTACK | Accuracy khá cao dù không phát hiện một tấn công nào |
| Tỷ số lớp lớn nhất/nhỏ nhất | Khoảng 45,7 nghìn lần | Khoảng 206,6 nghìn lần |
| Vấn đề khi lấy mẫu tổng quan | BENIGN rất ít; WebDDoS chỉ 3 mẫu | Heartbleed và Sql Injection vắng; Infiltration chỉ 1 mẫu |

CICIDS2017 bớt lệch ở nhị phân nhưng lệch hơn theo tỷ số lớp lớn nhất/nhỏ nhất. Vì vậy, không nên kết luận chung “tập A cân bằng hơn tập B” mà không nêu hệ nhãn và mẫu số.

### 5.4. Chất lượng dữ liệu cần chính sách riêng theo nguồn

| Vấn đề | CICDDoS2019 | CICIDS2017 | Hệ quả chung |
| --- | --- | --- | --- |
| Thiếu nhãn | Không ghi nhận | 288.602 record, thiếu cả 80 trường số | Quarantine trước học có giám sát |
| Missing feature trực tiếp | Tập trung Flow Bytes/s, mạnh ở Syn/UDP-lag | Chủ yếu khối thiếu nhãn; còn 1.358 ô trong phần có nhãn | Phân tích theo nhóm trước imputation |
| Inf | 2.477.448 ô | 4.376 ô | Thống nhất inf → NaN và kiểm tra phép tính |
| Âm ở cửa sổ khởi tạo | Trên 95% hoặc 99% theo cột | Khoảng 35% và 51% phần có nhãn | Sentinel không xử lý như lỗi miền thông thường |
| Âm ở thời gian/tốc độ | Không ghi nhận trong các trường thời gian/tốc độ được thống kê | Có, gồm Duration và IAT | Kiểm tra quy tắc miền từng cột |
| Trùng theo toàn record | 0 | 288.804 | Vẫn cần kiểm tra fingerprint predictor giữa split ở cả hai |
| Cột hằng | 12 | 8 | Danh sách loại cần xét từng dataset |
| Metadata IP | Rất tập trung trên mẫu | Phân tán hơn nhưng vẫn có host trội | Tách khỏi predictor, dùng làm khóa |

Tỷ lệ missing toàn schema của CICIDS2017 nhìn lớn hơn nhiều, nhưng phần lớn liên quan một khối record không có dữ liệu số. Ngược lại, lỗi tốc độ không hữu hạn trong CICDDoS2019 nằm trong các lớp có nhãn hợp lệ và ảnh hưởng mạnh tới một số lớp. Hai vấn đề cần cách xử lý khác nhau; một lệnh dropna chung không phản ánh bản chất nguồn.

### 5.5. Các hình “đẹp” chưa phải bằng chứng phân loại tốt

Boxplot theo nhãn cho thấy nhiều median khác nhau, song vùng phân bố vẫn chồng lấn; median giống nhau cũng không chứng minh hai lớp không thể phân biệt bằng tổ hợp feature. Pearson cao chỉ nói về phụ thuộc tuyến tính trên mẫu, không nói feature dự báo nhãn tốt. Pairplot với bốn feature và tối đa 10.000 dòng không đại diện đầy đủ các lớp hiếm.

Ngoài ra, hình theo nhãn dùng mẫu phân tầng, ẩn fliers và có trục symlog; histogram gộp ATTACK dùng signed-log để hiển thị. Cần đọc chú thích trước khi so diện tích, độ rộng hoặc mật độ. Không lấy đường biểu diễn trên hình làm ngưỡng triển khai.

### 5.6. Không nên gộp thẳng hai nguồn để chia ngẫu nhiên

Hai tập có 85 tên cột chung, nhưng các quan hệ cờ, miền số, timestamp và phân bố lớp khác nhau. Một mô hình có thể nhận biết nguồn dataset thông qua các khác biệt đó rồi suy nhãn theo tỷ lệ nguồn, thay vì học hành vi tổng quát.

Đề xuất đánh giá độc lập từng dataset trước. Thử nghiệm chuyển miền, nếu thực hiện, phải định nghĩa feature chung tương thích, mapping nhãn, split theo nguồn và cách fit transformer. Không gọi việc trộn raw rồi chia ngẫu nhiên là bằng chứng tổng quát sang một mạng hoặc một dataset mới.

## 6. Hệ quả đối với tiền xử lý và xây dựng mô hình

Các nội dung dưới đây là khuyến nghị từ EDA. Các bước đã thực hiện trong benchmark riêng được mô tả tại [báo cáo preprocess](preprocess.md); không dùng kết quả EDA để tự tuyên bố đã hoàn thành các bước đó.

### 6.1. Quy trình làm sạch có thể kiểm toán

| Thứ tự logic | Thao tác | Số liệu cần ghi trước/sau |
| --- | --- | --- |
| 1 | Khóa danh sách file và provenance | Đường dẫn, hash nội dung, encoding, số record, schema |
| 2 | Gán row ID ổn định trước lọc/sort | Row ID, source file/hash, raw record index |
| 3 | Chuẩn hóa header và alias nhãn có kiểm tra | Cột trùng, mapping, nhãn raw/canonical, count từng nhãn |
| 4 | Cách ly record thiếu nhãn hoặc không có dữ liệu đầu vào | Count theo file/nhãn/lý do; giữ dấu vết, không impute target |
| 5 | Định nghĩa miền feature và xử lý lỗi xác định | Count NaN/inf/âm/sentinel theo cột, lớp và dòng duy nhất |
| 6 | Tạo fingerprint phù hợp và kiểm tra xung đột nhãn | Trùng toàn record, trùng predictor, nhãn mâu thuẫn; không gộp các loại trùng |
| 7 | Dựng nhóm, khóa split và kiểm tra giao | Group/component, class support, không overlap row/fingerprint/history |
| 8 | Fit imputer/scaler/encoder hoặc chọn feature trên train | Tham số đã fit, schema đầu vào/đầu ra, unknown category |
| 9 | Cân bằng/weighting nếu cần, chỉ trên train | Count/weight trước và sau, không thay phân bố test vì từng mô hình |
| 10 | Xuất dữ liệu và báo cáo kiểm toán | Raw → đủ nhãn → đúng phạm vi → hợp lệ → được chọn → từng split |

Đây là thứ tự logic, có thể triển khai streaming để tránh đọc lại raw nhiều lần. Các quy tắc xác định độc lập với phân bố như chuẩn hóa header hoặc đổi inf thành NaN có thể dùng nhất quán; các tham số học từ phân bố phải fit sau khi khóa split.

Không thể tính số dòng sạch cuối cùng chỉ bằng cộng/trừ các count ô hoặc count duplicate của EDA. Cần mask record-level, lý do loại có thứ tự hoặc giao các lý do, và báo cả số loại theo từng bước lẫn số record duy nhất bị ảnh hưởng.

### 6.2. Chính sách đề xuất cho từng nhóm cột

| Nhóm cột | Hướng xử lý | Căn cứ và giới hạn |
| --- | --- | --- |
| Label | Tách khỏi X; mapping có phiên bản; quarantine thiếu/lạ | CICIDS2017 có 288.602 record thiếu nhãn |
| Unnamed/index, Flow ID, tên file, record index | Giữ trong metadata truy vết | Định danh có thể cho phép ghi nhớ nguồn |
| Source/Destination IP, Timestamp | Giữ làm khóa nhóm, audit và thứ tự | Cần kiểm chứng provenance và thời gian; tránh đưa trực tiếp vào predictor |
| Source/Destination Port | Xem như mã rời rạc có ý nghĩa dịch vụ; kiểm tra miền | Số lớn không phải ngoại lai cần cắt; cần đánh giá shortcut theo dịch vụ |
| Protocol | Categorical; encoder fit trên train, có xử lý giá trị chưa gặp | Hai nguồn có mã 0/6/17 và cấu trúc missing khác nhau |
| Duration/IAT | Kiểm tra miền, đơn vị, độ chính xác; xử lý âm theo quy tắc | CICIDS2017 có thời gian âm; nhiều flow của CICDDoS2019 cực ngắn |
| Packet/length/rate | Kiểm tra hữu hạn; biến đổi/scaling theo train | Đuôi dài, scale lớn và tốc độ nhạy với duration |
| Init_Win_bytes_* | Xác minh −1 có phải sentinel; giữ dấu chỉ báo nếu phù hợp | Không loại mọi giá trị âm; phần lớn dữ liệu có thể bị mất |
| Header/min_seg_size | Kiểm chứng số âm lớn, extractor và ý nghĩa | Không tự lấy trị tuyệt đối hoặc “sửa” tràn số bằng giả định |
| Cột hằng/bulk | Xác minh trên train rồi loại có ghi nhận | 8 cột hằng chung, 4 cột hằng bổ sung ở CICDDoS2019 |
| Cột tương quan cao | Kiểm tra equality, ngữ nghĩa và ablation trên validation | Pearson = 1 trên mẫu không tự chứng minh cột trùng toàn raw |
| SimillarHTTP/Inbound | Kiểm tra loại dữ liệu, ngữ nghĩa và sẵn có khi triển khai | Đặc thù CICDDoS2019, có thể phản ánh bối cảnh thu thập |

Nếu cần chọn tập feature gọn để so sánh baseline/TCN, ưu tiên những trường có ngữ nghĩa và cách trích xuất tái lập được. EDA cung cấp căn cứ kiểm toán, chưa chứng minh một tập feature tối ưu. Các lựa chọn đã được chốt trong pipeline phải giữ theo contract của run tương ứng, không sửa từ test sau khi thấy kết quả.

### 6.3. Biến đổi phân bố và chuẩn hóa

Từ đuôi dài và chênh scale quan sát được, có thể xem xét log1p cho feature không âm, RobustScaler hoặc StandardScaler sau xử lý miền. Không có đủ bằng chứng trong EDA để chọn chắc một phương án thắng cho mọi mô hình.

Nguyên tắc thực hiện:

1. Xác định giá trị nào có nghĩa vật lý, giá trị nào là sentinel và giá trị nào là lỗi.
2. Thay hoặc cách ly lỗi theo quy tắc rõ ràng; fit imputer chỉ trên train.
3. Với log1p, chỉ dùng khi miền đã phù hợp; nếu dùng signed-log thì phải giải thích ý nghĩa và xác minh lợi ích.
4. Fit scaler trên train, áp nguyên tham số cho validation/test/inference.
5. Đánh giá xem biến đổi có làm mất tín hiệu của lớp hiếm hay đuôi tấn công hay không.
6. Lưu thứ tự cột, dtype, đơn vị và tham số để tránh lệch offline/online.

Đối với Gaussian anomaly detection dùng nhiều feature, cột hằng và các nhóm tương quan gần hoàn hảo có thể làm ma trận hiệp phương sai suy biến hoặc kém điều kiện. Cần kiểm tra sau lựa chọn feature và cân nhắc regularization trên train. Phân bố nhiều mode và lệch mạnh cũng khiến giả định Gaussian đơn giản cần được kiểm chứng, không suy từ một histogram toàn tập.

### 6.4. Cân bằng lớp và đánh giá đúng phân bố mục tiêu

CICDDoS2019 có quá ít BENIGN so với ATTACK, còn CICIDS2017 có một số lớp chỉ vài chục hoặc vài record. Trước khi cân bằng, cần xác định mục tiêu là mô tả phân bố raw, xây dựng benchmark có kiểm soát hay ước lượng hiệu năng ở môi trường triển khai.

- Undersampling có thể giảm chi phí nhưng cần giữ đa dạng file, thời gian và nhóm; lấy ngẫu nhiên theo nhãn chưa bảo đảm giữ các tình huống hiếm trong cùng lớp.
- Class weight có thể hỗ trợ lớp nhỏ, nhưng phải fit/tính từ train và kiểm tra validation; không đồng nhất việc tăng weight với thêm bằng chứng dữ liệu.
- Oversampling hoặc tạo mẫu tổng hợp chỉ thực hiện trong train; không nhân bản dữ liệu vào validation/test, không tạo “tình huống mạng độc lập” từ bản sao.
- Nếu benchmark được lấy mẫu phân tầng, tỷ lệ validation/test là tỷ lệ benchmark đã khóa. Không gọi đó là phân bố traffic tự nhiên.
- Threshold nhị phân, calibration và cách chọn mô hình dùng validation. Test dùng cho đánh giá cuối theo protocol đã khóa.

Cần báo cả hai khả năng lỗi: bỏ sót tấn công và báo động giả trên BENIGN. Với CICDDoS2019, việc giữ đủ BENIGN ở test quan trọng hơn nhiều so với chỉ tăng thêm hàng triệu dòng của lớp đã rất lớn.

### 6.5. Metric đề xuất và cách diễn giải

| Góc đánh giá | Metric/bảng cần có | Lý do từ EDA |
| --- | --- | --- |
| Nhiều lớp | Macro-F1; Precision/Recall/F1/support từng lớp | Các lớp nhỏ bị che trong metric theo tần suất |
| Nhiều lớp, bổ sung | Weighted-F1, micro-F1/Accuracy, balanced accuracy | Mô tả góc nhìn theo volume và độ cân bằng; không thay Macro-F1 |
| Confusion matrix | Count, chuẩn hóa theo nhãn thật; có thể thêm theo nhãn dự đoán | Phát hiện nhầm giữa các lớp gần nhau và BENIGN/ATTACK |
| Nhị phân | Precision/Recall/F1_ATTACK, Recall_BENIGN, FPR, PR-AUC | CICDDoS2019 dễ có Accuracy gần 100% khi luôn dự đoán ATTACK |
| Độ tin cậy | Support theo flow và theo nhóm; khoảng bất định phù hợp | 11 flow có thể thuộc ít sự kiện; flow không mặc nhiên độc lập |
| Theo nguồn | Metric theo file/capture/nhóm và miền giá trị | Giúp phát hiện shortcut do kịch bản, missing hoặc host |
| Triển khai | Chi phí xử lý, thời gian chờ hoàn tất flow/history | Feature thống kê hoàn chỉnh không có ngay khi flow bắt đầu |

Nếu ATTACK là positive, PR-AUC trên CICDDoS2019 cần so với prevalence ATTACK ≈ 0,998864; giá trị cao có thể chịu tác động mạnh của lớp positive quá phổ biến. Nên bổ sung đánh giá theo BENIGN hoặc theo từng lớp, FPR và confusion matrix. ROC-AUC cũng không thay được yêu cầu chọn operating point có tỷ lệ báo động giả phù hợp.

Đối với lớp chỉ vài record test, một dự đoán đúng/sai có thể đổi Recall rất lớn. Khi không có support cho một lớp trong split, ghi rõ không ước lượng được metric của lớp đó; không diễn giải số 0 do quy ước thư viện như một phép đo đầy đủ.

### 6.6. Leakage và thiết kế split

Từ EDA có ít nhất sáu nguồn cần kiểm soát:

1. **Định danh nguồn:** IP, Flow ID, timestamp, tên file và index có thể mã hóa host, thời điểm hoặc kịch bản.
2. **Bản ghi trùng/gần trùng:** tiêu chí so sánh toàn record của EDA chưa thay thế fingerprint chỉ trên predictor.
3. **Nhãn mâu thuẫn:** cần khóa so sánh không chứa Label để phát hiện cùng đầu vào nhưng target khác.
4. **Nhóm cùng sự kiện:** các flow cùng capture/đợt tấn công có thể rất giống nhau dù không trùng chính xác.
5. **Transformer fit toàn dữ liệu:** imputer, scaler, feature selection hoặc resampling trước split làm thông tin test ảnh hưởng train.
6. **History chồng giữa split:** cửa sổ TCN có thể chứa cùng flow hoặc dữ liệu thuộc split khác nếu chia sau khi dựng cửa sổ tùy tiện.

Giữ nguyên nhãn từng lớp khi lập thống kê support theo file/capture/host/block. Chỉ chọn split temporal nếu timestamp được xác minh và mọi lớp cần đánh giá có độ phủ phù hợp. Chia theo file có thể biến bài toán thành “test lớp chưa từng thấy” nếu một lớp chỉ xuất hiện trong một file; phải đo support trước, không mặc định split theo file luôn tốt hơn.

Group split trong capture đánh giá sự cách ly giữa nhóm trong phạm vi capture đó. Nó chưa chứng minh tổng quát sang ngày mới, host mới hay mạng mới. Cần ghi đúng câu hỏi đánh giá mà protocol thực hiện.

### 6.7. Điều kiện để dùng TCN trên chuỗi flow

EDA hiện tại mô tả **flow**, chưa chứng minh tính đúng đắn của **chuỗi flow**. TCN nhận ma trận có chiều thời gian không tự làm thứ tự đó trở thành thời gian mạng hợp lệ.

Trước khi dựng cửa sổ, cần:

- Parse timestamp bằng format rõ ràng, giữ chuỗi gốc và thống kê parse fail; xác minh timezone, độ phân giải và thứ tự.
- Xác định mốc khả dụng của target. Nếu dùng feature tổng hợp toàn flow, bài toán hiện tại là dự đoán khi flow hoàn tất; cần xem thời điểm kết thúc hoặc thứ tự khả dụng tương ứng.
- Chọn khóa nhóm có ý nghĩa, ví dụ capture kết hợp host đích theo mục tiêu phát hiện; không nối hai capture chỉ vì có cùng IP.
- Giới hạn gap/span, ngăn nối các flow cách xa nhau thành một chuỗi tùy ý.
- Dựng history không nhìn vào tương lai, không vượt split và không cắt nhóm theo nhãn để tạo chuỗi “thuần lớp” nhân tạo.
- Với history ngắn, định nghĩa padding và mask rõ; không tính flow padding là dữ liệu thật.
- Báo số nhóm, số target mỗi lớp, valid_length, tỷ lệ singleton, số lần đổi nhãn trong cửa sổ và thời gian history.
- So baseline và TCN trên cùng target IDs/split để khác biệt phản ánh cách dùng history thay vì khác tập đánh giá.

Với timestamp có nhiều giá trị bằng nhau như CICIDS2017, cần tie-break xác định và mô tả giới hạn thứ tự. Không thêm khoảng cách thời gian giả để khiến dữ liệu trông liên tục. Với CICDDoS2019, chuỗi timestamp nhiều chữ số thập phân vẫn cần audit thực tế trước khi dùng làm căn cứ temporal.

**Nhận xét về lợi ích TCN:** sự khác nhau giữa các lớp ở duration, packet count hoặc rate chỉ cho thấy tín hiệu ở từng flow. EDA chưa đo tự tương quan, phụ thuộc theo history hoặc cải thiện khi thêm context; do đó chưa thể kết luận TCN tốt hơn baseline từ EDA.

### 6.8. Liên hệ với phạm vi benchmark của dự án

Báo cáo này giữ toàn bộ nhãn quan sát được của nguồn: **13 lớp có nhãn ở CICDDoS2019, 15 lớp có nhãn ở CICIDS2017**, và mô tả riêng nhóm thiếu nhãn. Đây là phạm vi EDA raw.

[Báo cáo preprocess](preprocess.md) mô tả benchmark chính đã thu hẹp còn 12 lớp CICDDoS2019 và 10 lớp CICIDS2017 theo các quyết định riêng về support và nhóm. Hai phạm vi không mâu thuẫn: các lớp không nằm trong benchmark vẫn là một phần dữ liệu nguồn và cần xuất hiện trong EDA. Đặc biệt, “chưa bị cảnh báo dưới 30 dòng mẫu” trong EDA không có nghĩa một lớp chắc chắn đủ điều kiện chia benchmark.

Không dùng số dòng mẫu EDA 200.000 làm số target đã tiền xử lý, dù hai con số có thể gần nhau. Số record sạch, số được chọn, số target và support từng split phải lấy từ artifact của run preprocess tương ứng. Kết quả huấn luyện thuộc [báo cáo Train](Train.md); không trộn metric mô hình vào bằng chứng EDA để chọn lại quy tắc bằng test.

## 7. Giới hạn và các phân tích cần bổ sung

### 7.1. Những gì EDA hiện có đã cung cấp

Hai bộ artifact cho phép kiểm kê toàn bộ record được đọc, đối soát nhãn, count missing/inf/âm, phát hiện dòng trùng theo tiêu chí đã nêu, xác định cột hằng và mô tả nhiều đặc trưng qua cả mẫu tổng quan lẫn mẫu phân tầng. Đây là nền tảng tốt cho quyết định chất lượng và phạm vi benchmark.

Tuy nhiên, full scan không đồng nghĩa mọi phép phân tích đều chính xác trên toàn raw. Phân vị, Pearson, ngoại lai và hình vẫn dựa trên mẫu; bộ artifact cũng chưa có đầy đủ kiểm toán thời gian, cấu trúc nhóm hoặc overlap giữa các lỗi.

### 7.2. Ma trận khoảng trống và việc cần làm

| Ưu tiên | Nội dung chưa đủ bằng chứng trong EDA này | Việc cần bổ sung | Quyết định được hỗ trợ |
| --- | --- | --- | --- |
| P0 | Provenance và khả năng khớp đúng raw hiện tại | Manifest/hash file, phiên bản reader/script, cấu hình chạy, lỗi parse | Biết artifact có áp dụng cho nguồn hiện tại hay không |
| P0 | Nguồn gốc 288.602 record thiếu nhãn CICIDS2017 | Audit record-level theo file, mẫu raw và lý do parse/thiếu | Quarantine đúng nhóm, không sửa nhãn bằng suy đoán |
| P0 | Overlap missing/duplicate/âm/inf | Bảng giao lý do theo row ID, file và nhãn | Tính số dòng ảnh hưởng duy nhất, dòng còn lại sau cleaning |
| P0 | Ý nghĩa sentinel và số âm lớn | Đối chiếu schema/extractor và một số flow/PCAP nếu có | Giữ, đánh dấu, chuyển missing hoặc loại có căn cứ |
| P0 | Timestamp parse, đơn vị và độ sẵn có | Format, timezone, precision, duration, start/end, đảo thứ tự | Có đủ điều kiện dựng history đúng thời gian |
| P0 | Predictor trùng và xung đột nhãn giữa split | Fingerprint trên feature canonical, kiểm tra row/group/history | Ngăn leakage trong benchmark |
| P0 | Đủ support sau lọc/chia nhóm | Count theo lớp × file × group/component × split | Chọn phạm vi lớp và diễn giải metric |
| P1 | Tương quan và phân bố ổn định theo mẫu | So một vài seed/cỡ mẫu, theo lớp và capture; Spearman trên train nếu cần | Tránh chọn feature do một mẫu hoặc vài điểm cực trị |
| P1 | Shortcut theo cổng/giao thức/host/missing | Bảng chéo nhãn, ablation và đánh giá theo nguồn | Phân biệt tín hiệu hành vi với dấu vết kịch bản |
| P1 | Giá trị của history cho TCN | Group sizes, gap/span, tự tương quan, context ablation, valid_length | Xác định mô hình có dùng thông tin chuỗi hữu ích |
| P1 | Tương thích extractor offline/online | Contract feature, đơn vị, cờ, sentinel, đối soát cùng PCAP | Tránh lệch dữ liệu triển khai |
| P2 | Chuyển miền giữa hai nguồn hoặc sang mạng mới | Feature chung đã xác minh, split theo miền, mapping nhãn | Đánh giá khả năng tổng quát đúng nghĩa |

P0 là các điểm ảnh hưởng trực tiếp đến tính hợp lệ của dữ liệu/split; P1 giúp hiểu hành vi và khả năng tổng quát; P2 là mở rộng nghiên cứu. Đây là mức ưu tiên đề xuất từ EDA, không phải xác nhận rằng các phần khác của dự án chưa có artifact tương ứng. Nếu tái sử dụng kết quả từ giai đoạn khác, cần liên kết đúng run và đối chiếu source hash.

### 7.3. Giới hạn thống kê và suy luận

**Đơn vị quan sát không chắc độc lập.** Nhiều flow có thể cùng một host, đợt tấn công hoặc capture. Hàng triệu record không mặc nhiên tương đương hàng triệu thử nghiệm độc lập. Khoảng tin cậy hoặc bootstrap cho đánh giá mô hình cần cân nhắc đơn vị nhóm/sự kiện thay vì chỉ resample từng dòng.

**Không có bảo đảm sai số cho mọi phân vị.** Mẫu 200.000 dòng có tỷ lệ khác nhau giữa hai tập và khác support giữa các lớp. Tỷ lệ mẫu 0,4% không tự là quá nhỏ, và 6,4% không tự là đủ; độ phù hợp phụ thuộc mục tiêu phân tích, phân bố và lớp cần quan sát. Không có kiểm tra nhiều seed hay sai số p99 trong artifact hiện tại.

**Không suy nhân quả từ Pearson.** Hai feature cùng tăng có thể là dẫn xuất của cùng công thức hoặc bị các flow lớn chi phối. Tương quan cao giữa feature không chứng minh feature dự báo nhãn tốt hoặc cơ chế tấn công.

**Không xác nhận miền vật lý chỉ từ min/max.** Port, protocol, độ dài và duration cần kiểm tra định nghĩa; một miền nhìn hợp lệ không bảo đảm extractor đã ghi đúng, còn sentinel âm chưa chắc là dữ liệu hỏng.

**Không khẳng định độ đầy đủ của bản phát hành gốc.** Báo cáo chỉ biết các file đã quét. Muốn kết luận đầy đủ theo ngày, kịch bản hoặc nguồn tải cần manifest/provenance riêng.

**Không kết luận khả năng phát hiện sớm/realtime từ feature full-flow.** Thời điểm feature sẵn có và chi phí trích xuất chưa được đo trong EDA. Dự đoán khi flow hoàn tất và dự đoán khi flow mới bắt đầu là hai yêu cầu dữ liệu khác nhau.

**Không kết luận botnet hoặc C2 từ nhãn Bot.** Tập có nhãn Bot và một số median gần BENIGN, nhưng artifact chưa có phân tích inter-connection interval, periodicity, graph hoặc xác minh các cạnh C2.

## 8. Kết luận

### 8.1. Kết luận cho CICDDoS2019

CICDDoS2019 cục bộ gồm 11 CSV, 50.063.112 record và 13 nhãn có giá trị. Điểm nổi bật là quy mô lớn, nhiều lớp tấn công với phân bố đặc trưng khác nhau; tuy nhiên BENIGN chỉ chiếm 0,1136%, TFTP chiếm 40,1145% và một số lớp hiếm gần như vắng trên mẫu tổng quan.

Chất lượng cần tập trung vào inf/missing của các trường tốc độ, sentinel ở các trường cửa sổ khởi tạo, số âm lớn ở header/min_seg và nguy cơ ghi nhớ testbed do IP rất tập trung. Không ghi nhận trùng theo toàn record không loại bỏ yêu cầu kiểm tra predictor và nhóm giữa split. Metric ưu tiên phải làm rõ khả năng phân biệt BENIGN, lớp hiếm và các cặp tấn công có thống kê gần nhau.

### 8.2. Kết luận cho CICIDS2017

CICIDS2017 cục bộ gồm 8 CSV, 3.119.345 record; sau khi chỉ tách nhóm thiếu nhãn về mặt số đếm, còn 2.830.743 record có nhãn với 15 lớp. BENIGN chiếm 80,3004% phần có nhãn. Đây là hệ nhãn IDS đa dạng, có cả hành vi tốc độ thấp và các lớp có một số feature gần BENIGN.

Vấn đề phải giải quyết trước là 288.602 record thiếu nhãn và thiếu toàn bộ trường số, cùng 288.804 dòng trùng theo EDA. Không cộng hai lượng này để suy số dòng cần loại. Một số lớp chỉ có 11, 21 hoặc 36 flow; cần xét support và nhóm độc lập khi chọn phạm vi benchmark. Các giá trị thời gian âm, header âm lớn và timestamp cần được audit trước khi dùng cho TCN.

### 8.3. Kết luận chung cho hướng nghiên cứu

Hai nguồn có giá trị bổ sung nhưng không nên được trộn hoặc áp chung ngưỡng một cách cơ học. Kết quả EDA ủng hộ quy trình **kiểm toán nguồn → xử lý miền/nhãn có căn cứ → khóa nhóm/split → fit transformer trên train → đánh giá từng lớp và theo nhóm**. Nó chưa chứng minh mô hình nào tốt nhất hoặc history mang lại lợi ích.

Kết quả nghiên cứu đáng tin cậy cần thể hiện được dữ liệu nào thật sự đã vào benchmark, số mẫu và nhóm của từng lớp, mức báo động giả trên BENIGN, khả năng phát hiện các lớp nhỏ và giới hạn tổng quát hóa. Đây là các tiêu chí quan trọng hơn việc báo một Accuracy tổng hợp rất cao trên nguồn mất cân bằng.

## Phụ lục A — Thống kê đầy đủ các trường số

Các bảng dưới giữ toàn bộ 81 trường số CICDDoS2019 và 80 trường số CICIDS2017 có trong descriptive_statistics. Chúng là các trường được thống kê, **không phải danh sách predictor đã chọn**.

Count, mean, std, min, max dùng toàn bộ giá trị hữu hạn; median và p99 dùng mẫu tổng quan. Số liệu hiển thị được làm tròn tối đa 3 chữ số thập phân; CSV nguồn giữ độ chính xác cao hơn, kèm p1/p5/p25/p75/p95 và quantile_sample_count. Giá trị 0 sau làm tròn không khẳng định trị số gốc bằng 0 tuyệt đối.

### A.1. CICDDoS2019

| Feature | Count hữu hạn | Mean | Std | Min | Median (mẫu) | p99 (mẫu) | Max |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Source Port | 50.063.112 | 32.664,168 | 27.460,77 | 0 | 38.502 | 64.278,01 | 65.534 |
| Destination Port | 50.063.112 | 32.832,332 | 18.906,398 | 0 | 32.927 | 64.875 | 65.535 |
| Protocol | 50.063.112 | 16,538 | 2,208 | 0 | 17 | 17 | 17 |
| Flow Duration | 50.063.112 | 1.123.535,399 | 5.506.999,602 | 0 | 2 | 9.007.786,59 | 120.000.000 |
| Total Fwd Packets | 50.063.112 | 4,987 | 244,426 | 1 | 2 | 50 | 100.148 |
| Total Backward Packets | 50.063.112 | 0,022 | 1,497 | 0 | 0 | 0 | 4.602 |
| Total Length of Fwd Packets | 50.063.112 | 2.394,542 | 6.685,97 | 0 | 1.896 | 22.000 | 15.266.416 |
| Total Length of Bwd Packets | 50.063.112 | 5,961 | 3.990,884 | 0 | 0 | 0 | 10.993.758 |
| Fwd Packet Length Max | 50.063.112 | 679,328 | 456,354 | 0 | 516 | 1.472 | 32.120 |
| Fwd Packet Length Min | 50.063.112 | 673,776 | 460,318 | 0 | 516 | 1.472 | 2.021 |
| Fwd Packet Length Mean | 50.063.112 | 677,115 | 457,68 | 0 | 516 | 1.472 | 3.015,291 |
| Fwd Packet Length Std | 50.063.112 | 2,421 | 11,515 | 0 | 0 | 35,088 | 2.221,556 |
| Bwd Packet Length Max | 50.063.112 | 0,442 | 39,123 | 0 | 0 | 0 | 37.960 |
| Bwd Packet Length Min | 50.063.112 | 0,045 | 2,703 | 0 | 0 | 0 | 1.460 |
| Bwd Packet Length Mean | 50.063.112 | 0,139 | 9,212 | 0 | 0 | 0 | 5.011,06 |
| Bwd Packet Length Std | 50.063.112 | 0,127 | 10,133 | 0 | 0 | 0 | 7.045,095 |
| Flow Bytes/s | 48.699.876 | 810.304.653,981 | 928.160.603,117 | 0 | 516.000.000 | 2.944.000.000 | 2.944.000.000 |
| Flow Packets/s | 48.699.876 | 1.095.652,284 | 910.592,212 | 0,031 | 1.000.000 | 2.000.000 | 4.000.000 |
| Flow IAT Mean | 50.063.112 | 247.865,61 | 621.000,932 | 0 | 2 | 1.287.328,434 | 65.536.145 |
| Flow IAT Std | 50.063.112 | 401.486,39 | 958.470,883 | 0 | 0 | 1.797.942,631 | 68.082.925,446 |
| Flow IAT Max | 50.063.112 | 737.570,97 | 2.083.126,773 | 0 | 2 | 3.128.309,17 | 119.954.412 |
| Flow IAT Min | 50.063.112 | 36,165 | 24.792,651 | 0 | 1 | 49 | 65.536.145 |
| Fwd IAT Total | 50.063.112 | 1.123.033,355 | 5.506.278,391 | 0 | 2 | 9.007.646,41 | 120.000.000 |
| Fwd IAT Mean | 50.063.112 | 250.413,899 | 646.669,589 | 0 | 2 | 1.287.351,117 | 65.536.145 |
| Fwd IAT Std | 50.063.112 | 402.751,991 | 972.557,172 | 0 | 0 | 1.797.942,631 | 67.368.953,896 |
| Fwd IAT Max | 50.063.112 | 737.255,008 | 2.082.163,956 | 0 | 2 | 3.128.133,04 | 119.954.412 |
| Fwd IAT Min | 50.063.112 | 35,109 | 24.861,708 | 0 | 1 | 49 | 65.536.145 |
| Bwd IAT Total | 50.063.112 | 27.897,272 | 1.424.356,318 | 0 | 0 | 0 | 119.999.989 |
| Bwd IAT Mean | 50.063.112 | 5.965,6 | 320.394,045 | 0 | 0 | 0 | 58.961.594 |
| Bwd IAT Std | 50.063.112 | 10.570,487 | 558.334,965 | 0 | 0 | 0 | 83.384.281,651 |
| Bwd IAT Max | 50.063.112 | 21.088,157 | 1.074.716,431 | 0 | 0 | 0 | 119.744.177 |
| Bwd IAT Min | 50.063.112 | 0,028 | 1,022 | 0 | 0 | 0 | 258 |
| Fwd PSH Flags | 50.063.112 | 0 | 0,013 | 0 | 0 | 0 | 1 |
| Bwd PSH Flags | 50.063.112 | 0 | 0 | 0 | 0 | 0 | 0 |
| Fwd URG Flags | 50.063.112 | 0 | 0 | 0 | 0 | 0 | 0 |
| Bwd URG Flags | 50.063.112 | 0 | 0 | 0 | 0 | 0 | 0 |
| Fwd Header Length | 50.063.112 | -108.978.779,434 | 1.504.416.903,463 | -252.927.116.050 | 40 | 2.944 | 155.938 |
| Bwd Header Length | 50.063.112 | -7.323,052 | 3.942.469,841 | -2.125.437.950 | 0 | 0 | 147.280 |
| Fwd Packets/s | 50.063.112 | 1.065.711,891 | 915.746,149 | 0 | 1.000.000 | 2.000.000 | 4.000.000 |
| Bwd Packets/s | 50.063.112 | 105,399 | 3.431,649 | 0 | 0 | 0 | 2.000.000 |
| Min Packet Length | 50.063.112 | 673,77 | 460,315 | 0 | 516 | 1.472 | 1.472 |
| Max Packet Length | 50.063.112 | 679,604 | 457,452 | 0 | 516 | 1.472 | 37.960 |
| Packet Length Mean | 50.063.112 | 676,93 | 457,805 | 0 | 516 | 1.472 | 4.023,945 |
| Packet Length Std | 50.063.112 | 2,395 | 13,473 | 0 | 0 | 33,618 | 6.616,562 |
| Packet Length Variance | 50.063.112 | 187,265 | 18.415,136 | 0 | 0 | 1.130,143 | 43.778.893,573 |
| FIN Flag Count | 50.063.112 | 0 | 0 | 0 | 0 | 0 | 0 |
| SYN Flag Count | 50.063.112 | 0 | 0,004 | 0 | 0 | 0 | 1 |
| RST Flag Count | 50.063.112 | 0 | 0,013 | 0 | 0 | 0 | 1 |
| PSH Flag Count | 50.063.112 | 0 | 0 | 0 | 0 | 0 | 0 |
| ACK Flag Count | 50.063.112 | 0,041 | 0,199 | 0 | 0 | 1 | 1 |
| URG Flag Count | 50.063.112 | 0,001 | 0,026 | 0 | 0 | 0 | 1 |
| CWE Flag Count | 50.063.112 | 0 | 0,02 | 0 | 0 | 0 | 1 |
| ECE Flag Count | 50.063.112 | 0 | 0 | 0 | 0 | 0 | 0 |
| Down/Up Ratio | 50.063.112 | 0,005 | 0,081 | 0 | 0 | 0 | 23 |
| Average Packet Size | 50.063.112 | 975,32 | 706,341 | 0 | 649,5 | 2.208 | 4.025,779 |
| Avg Fwd Segment Size | 50.063.112 | 677,115 | 457,68 | 0 | 516 | 1.472 | 3.015,291 |
| Avg Bwd Segment Size | 50.063.112 | 0,139 | 9,212 | 0 | 0 | 0 | 5.011,06 |
| Fwd Header Length.1 | 50.063.112 | -108.978.779,434 | 1.504.416.903,463 | -252.927.116.050 | 40 | 2.944 | 155.938 |
| Fwd Avg Bytes/Bulk | 50.063.112 | 0 | 0 | 0 | 0 | 0 | 0 |
| Fwd Avg Packets/Bulk | 50.063.112 | 0 | 0 | 0 | 0 | 0 | 0 |
| Fwd Avg Bulk Rate | 50.063.112 | 0 | 0 | 0 | 0 | 0 | 0 |
| Bwd Avg Bytes/Bulk | 50.063.112 | 0 | 0 | 0 | 0 | 0 | 0 |
| Bwd Avg Packets/Bulk | 50.063.112 | 0 | 0 | 0 | 0 | 0 | 0 |
| Bwd Avg Bulk Rate | 50.063.112 | 0 | 0 | 0 | 0 | 0 | 0 |
| Subflow Fwd Packets | 50.063.112 | 4,987 | 244,426 | 1 | 2 | 50 | 100.148 |
| Subflow Fwd Bytes | 50.063.112 | 2.394,542 | 6.685,97 | 0 | 1.896 | 22.000 | 15.266.416 |
| Subflow Bwd Packets | 50.063.112 | 0,022 | 1,497 | 0 | 0 | 0 | 4.602 |
| Subflow Bwd Bytes | 50.063.112 | 5,961 | 3.990,884 | 0 | 0 | 0 | 10.993.758 |
| Init_Win_bytes_forward | 50.063.112 | 252,413 | 1.431,296 | -1 | -1 | 5.840 | 65.535 |
| Init_Win_bytes_backward | 50.063.112 | 3,647 | 404,769 | -1 | -1 | -1 | 65.535 |
| act_data_pkt_fwd | 50.063.112 | 3,269 | 14,047 | 0 | 1 | 49 | 5.043 |
| min_seg_size_forward | 50.063.112 | -44.832.637,799 | 213.626.765,444 | -1.408.237.563 | 8 | 1.472 | 1.480 |
| Active Mean | 50.063.112 | 613,237 | 62.305,422 | 0 | 0 | 0 | 61.512.893 |
| Active Std | 50.063.112 | 221,136 | 24.359,634 | 0 | 0 | 0 | 48.680.467,952 |
| Active Max | 50.063.112 | 955,46 | 80.771,552 | 0 | 0 | 0 | 72.868.426 |
| Active Min | 50.063.112 | 491,009 | 58.708,547 | 0 | 0 | 0 | 61.512.893 |
| Idle Mean | 50.063.112 | 78.286,543 | 1.274.560,453 | 0 | 0 | 0 | 119.219.447 |
| Idle Std | 50.063.112 | 20.509,107 | 420.233,138 | 0 | 0 | 0 | 66.002.917,44 |
| Idle Max | 50.063.112 | 105.849,272 | 1.728.602,052 | 0 | 0 | 0 | 119.219.447 |
| Idle Min | 50.063.112 | 58.754,986 | 1.020.584,83 | 0 | 0 | 0 | 119.219.447 |
| Inbound | 50.063.112 | 0,999 | 0,036 | 0 | 1 | 1 | 1 |

Nguồn: [descriptive_statistics](../../reports/cicddos2019/eda/all/tables/descriptive_statistics.csv).

### A.2. CICIDS2017

| Feature | Count hữu hạn | Mean | Std | Min | Median (mẫu) | p99 (mẫu) | Max |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Source Port | 2.830.743 | 41.128,856 | 22.294,938 | 0 | 50.948 | 64.883 | 65.535 |
| Destination Port | 2.830.743 | 8.071,483 | 18.283,632 | 0 | 80 | 61.709,4 | 65.535 |
| Protocol | 2.830.743 | 9,88 | 5,262 | 0 | 6 | 17 | 17 |
| Flow Duration | 2.830.743 | 14.785.663,93 | 33.653.744,086 | -13 | 31.359 | 117.734.889 | 119.999.998 |
| Total Fwd Packets | 2.830.743 | 9,361 | 749,673 | 1 | 2 | 48 | 219.759 |
| Total Backward Packets | 2.830.743 | 10,394 | 997,388 | 0 | 2 | 56 | 291.922 |
| Total Length of Fwd Packets | 2.830.743 | 549,302 | 9.993,589 | 0 | 62 | 11.595 | 12.900.000 |
| Total Length of Bwd Packets | 2.830.743 | 16.162,643 | 2.263.088,052 | 0 | 122 | 70.943 | 655.453.030 |
| Fwd Packet Length Max | 2.830.743 | 207,6 | 717,185 | 0 | 37 | 2.937,4 | 24.820 |
| Fwd Packet Length Min | 2.830.743 | 18,714 | 60,339 | 0 | 2 | 78 | 2.325 |
| Fwd Packet Length Mean | 2.830.743 | 58,202 | 186,091 | 0 | 34 | 1.048,941 | 5.940,857 |
| Fwd Packet Length Std | 2.830.743 | 68,91 | 281,187 | 0 | 0 | 1.109,111 | 7.125,597 |
| Bwd Packet Length Max | 2.830.743 | 870,849 | 1.946,367 | 0 | 79 | 8.760 | 19.530 |
| Bwd Packet Length Min | 2.830.743 | 41,05 | 68,863 | 0 | 0 | 250 | 2.896 |
| Bwd Packet Length Mean | 2.830.743 | 305,949 | 605,257 | 0 | 72 | 2.321,4 | 5.800,5 |
| Bwd Packet Length Std | 2.830.743 | 335,326 | 839,693 | 0 | 0 | 4.128,319 | 8.194,66 |
| Flow Bytes/s | 2.827.876 | 1.491.719,064 | 25.940.155,67 | -261.000.000 | 4.592,348 | 12.333.333,333 | 2.071.000.000 |
| Flow Packets/s | 2.827.876 | 70.854,233 | 254.415,438 | -2.000.000 | 106,474 | 2.000.000 | 4.000.000 |
| Flow IAT Mean | 2.830.743 | 1.298.448,709 | 4.507.944,174 | -13 | 11.782,647 | 22.000.000 | 120.000.000 |
| Flow IAT Std | 2.830.743 | 2.919.270,919 | 8.045.869,78 | 0 | 133,368 | 33.540.000 | 84.800.261,566 |
| Flow IAT Max | 2.830.743 | 9.182.475,317 | 24.459.539,251 | -13 | 30.880 | 99.900.000 | 120.000.000 |
| Flow IAT Min | 2.830.743 | 162.379,562 | 2.950.281,777 | -14 | 4 | 600.044,4 | 120.000.000 |
| Fwd IAT Total | 2.830.743 | 14.482.961,734 | 33.575.811,646 | 0 | 34 | 118.000.000 | 120.000.000 |
| Fwd IAT Mean | 2.830.743 | 2.610.192,974 | 9.525.722,485 | 0 | 24 | 57.540.000 | 120.000.000 |
| Fwd IAT Std | 2.830.743 | 3.266.957,222 | 9.639.055,4 | 0 | 0 | 44.400.000 | 84.602.929,277 |
| Fwd IAT Max | 2.830.743 | 9.042.938,559 | 24.529.157,4 | 0 | 32 | 99.900.000 | 120.000.000 |
| Fwd IAT Min | 2.830.743 | 1.021.892,905 | 8.591.436,339 | -12 | 3 | 56.940.000 | 120.000.000 |
| Bwd IAT Total | 2.830.743 | 9.893.830,35 | 28.736.614,199 | 0 | 3 | 117.000.000 | 120.000.000 |
| Bwd IAT Mean | 2.830.743 | 1.805.783,767 | 8.887.197,079 | 0 | 3 | 54.900.000 | 120.000.000 |
| Bwd IAT Std | 2.830.743 | 1.485.973,347 | 6.278.468,565 | 0 | 0 | 40.000.000 | 84.418.013,783 |
| Bwd IAT Max | 2.830.743 | 4.684.692,428 | 17.160.950,059 | 0 | 3 | 98.700.000 | 120.000.000 |
| Bwd IAT Min | 2.830.743 | 967.261,371 | 8.308.983,091 | 0 | 1 | 53.020.000 | 120.000.000 |
| Fwd PSH Flags | 2.830.743 | 0,046 | 0,21 | 0 | 0 | 1 | 1 |
| Bwd PSH Flags | 2.830.743 | 0 | 0 | 0 | 0 | 0 | 0 |
| Fwd URG Flags | 2.830.743 | 0 | 0,011 | 0 | 0 | 0 | 1 |
| Bwd URG Flags | 2.830.743 | 0 | 0 | 0 | 0 | 0 | 0 |
| Fwd Header Length | 2.830.743 | -25.997,392 | 21.052.857,873 | -32.212.234.632 | 64 | 1.328 | 4.644.908 |
| Bwd Header Length | 2.830.743 | -2.273,275 | 1.452.208,94 | -1.073.741.320 | 40 | 1.512 | 5.838.440 |
| Fwd Packets/s | 2.830.743 | 63.865,346 | 247.537,13 | 0 | 60,72 | 1.500.000 | 3.000.000 |
| Bwd Packets/s | 2.830.743 | 6.995,192 | 38.151,698 | 0 | 19,847 | 71.428,571 | 2.000.000 |
| Min Packet Length | 2.830.743 | 16,435 | 25,238 | 0 | 2 | 74 | 1.448 |
| Max Packet Length | 2.830.743 | 950,402 | 2.028,229 | 0 | 87 | 10.135 | 24.820 |
| Packet Length Mean | 2.830.743 | 171,944 | 305,491 | 0 | 57,2 | 1.292,556 | 3.337,143 |
| Packet Length Std | 2.830.743 | 294,976 | 631,8 | 0 | 25,981 | 2.931,43 | 4.731,522 |
| Packet Length Variance | 2.830.743 | 486.154,794 | 1.647.489,865 | 0 | 675 | 8.593.279,278 | 22.400.000 |
| FIN Flag Count | 2.830.743 | 0,035 | 0,185 | 0 | 0 | 1 | 1 |
| SYN Flag Count | 2.830.743 | 0,046 | 0,21 | 0 | 0 | 1 | 1 |
| RST Flag Count | 2.830.743 | 0 | 0,016 | 0 | 0 | 0 | 1 |
| PSH Flag Count | 2.830.743 | 0,298 | 0,457 | 0 | 0 | 1 | 1 |
| ACK Flag Count | 2.830.743 | 0,316 | 0,465 | 0 | 0 | 1 | 1 |
| URG Flag Count | 2.830.743 | 0,095 | 0,293 | 0 | 0 | 1 | 1 |
| CWE Flag Count | 2.830.743 | 0 | 0,011 | 0 | 0 | 0 | 1 |
| ECE Flag Count | 2.830.743 | 0 | 0,016 | 0 | 0 | 0 | 1 |
| Down/Up Ratio | 2.830.743 | 0,684 | 0,68 | 0 | 1 | 2 | 156 |
| Average Packet Size | 2.830.743 | 191,984 | 331,86 | 0 | 72,25 | 1.454,125 | 3.893,333 |
| Avg Fwd Segment Size | 2.830.743 | 58,202 | 186,091 | 0 | 34 | 1.048,941 | 5.940,857 |
| Avg Bwd Segment Size | 2.830.743 | 305,949 | 605,257 | 0 | 72 | 2.321,4 | 5.800,5 |
| Fwd Header Length.1 | 2.830.743 | -25.997,392 | 21.052.857,873 | -32.212.234.632 | 64 | 1.328 | 4.644.908 |
| Fwd Avg Bytes/Bulk | 2.830.743 | 0 | 0 | 0 | 0 | 0 | 0 |
| Fwd Avg Packets/Bulk | 2.830.743 | 0 | 0 | 0 | 0 | 0 | 0 |
| Fwd Avg Bulk Rate | 2.830.743 | 0 | 0 | 0 | 0 | 0 | 0 |
| Bwd Avg Bytes/Bulk | 2.830.743 | 0 | 0 | 0 | 0 | 0 | 0 |
| Bwd Avg Packets/Bulk | 2.830.743 | 0 | 0 | 0 | 0 | 0 | 0 |
| Bwd Avg Bulk Rate | 2.830.743 | 0 | 0 | 0 | 0 | 0 | 0 |
| Subflow Fwd Packets | 2.830.743 | 9,361 | 749,673 | 1 | 2 | 48 | 219.759 |
| Subflow Fwd Bytes | 2.830.743 | 549,292 | 9.980,07 | 0 | 62 | 11.595 | 12.870.338 |
| Subflow Bwd Packets | 2.830.743 | 10,394 | 997,388 | 0 | 2 | 56 | 291.922 |
| Subflow Bwd Bytes | 2.830.743 | 16.162,302 | 2.263.057,284 | 0 | 122 | 70.943 | 655.453.030 |
| Init_Win_bytes_forward | 2.830.743 | 6.989,837 | 14.338,726 | -1 | 251 | 65.535 | 65.535 |
| Init_Win_bytes_backward | 2.830.743 | 1.989,433 | 8.456,883 | -1 | -1 | 42.408 | 65.535 |
| act_data_pkt_fwd | 2.830.743 | 5,418 | 636,426 | 0 | 1 | 26 | 213.557 |
| min_seg_size_forward | 2.830.743 | -2.741,688 | 1.084.989,384 | -536.870.661 | 24 | 40 | 138 |
| Active Mean | 2.830.743 | 81.551,321 | 648.599,937 | 0 | 0 | 2.017.204,2 | 110.000.000 |
| Active Std | 2.830.743 | 41.134,117 | 393.381,515 | 0 | 0 | 1.065.100,491 | 74.200.000 |
| Active Max | 2.830.743 | 153.182,521 | 1.025.824,975 | 0 | 0 | 4.014.303,6 | 110.000.000 |
| Active Min | 2.830.743 | 58.295,818 | 577.092,282 | 0 | 0 | 1.259.396,2 | 110.000.000 |
| Idle Mean | 2.830.743 | 8.316.036,627 | 23.630.078,578 | 0 | 0 | 99.700.000 | 120.000.000 |
| Idle Std | 2.830.743 | 503.843,95 | 4.602.984,481 | 0 | 0 | 18.800.000 | 76.900.000 |
| Idle Max | 2.830.743 | 8.695.751,985 | 24.366.888,329 | 0 | 0 | 99.800.000 | 120.000.000 |
| Idle Min | 2.830.743 | 7.920.031,015 | 23.363.418,927 | 0 | 0 | 99.700.000 | 120.000.000 |

Nguồn: [descriptive_statistics](../../reports/cicids2017/eda/all/tables/descriptive_statistics.csv).

## Phụ lục B — Chỉ mục bằng chứng và biểu đồ

### B.1. Các bảng nguồn

Mỗi liên kết dưới trỏ đến artifact gốc tương ứng, tính tương đối từ vị trí của báo cáo để tài liệu và hình có thể được đọc trong repository.

| Bảng | Ý nghĩa | CICDDoS2019 | CICIDS2017 |
| --- | --- | --- | --- |
| files | Kiểm kê tên file, byte trên đĩa, record và số cột | [Mở bảng](../../reports/cicddos2019/eda/all/tables/files.csv) | [Mở bảng](../../reports/cicids2017/eda/all/tables/files.csv) |
| schema | Tên cột, kiểu suy ra qua chunk và non-null | [Mở bảng](../../reports/cicddos2019/eda/all/tables/schema.csv) | [Mở bảng](../../reports/cicids2017/eda/all/tables/schema.csv) |
| labels | Count và tỷ lệ nhãn toàn bộ record | [Mở bảng](../../reports/cicddos2019/eda/all/tables/labels.csv) | [Mở bảng](../../reports/cicids2017/eda/all/tables/labels.csv) |
| missing_and_infinity | Missing/+inf/−inf theo cột trên toàn bộ record | [Mở bảng](../../reports/cicddos2019/eda/all/tables/missing_and_infinity.csv) | [Mở bảng](../../reports/cicids2017/eda/all/tables/missing_and_infinity.csv) |
| duplicates_by_file | Số dòng lặp được ghi nhận tại từng file | [Mở bảng](../../reports/cicddos2019/eda/all/tables/duplicates_by_file.csv) | [Mở bảng](../../reports/cicids2017/eda/all/tables/duplicates_by_file.csv) |
| descriptive_statistics | Count/mean/std/min/max toàn bộ; quantile từ mẫu tổng quan | [Mở bảng](../../reports/cicddos2019/eda/all/tables/descriptive_statistics.csv) | [Mở bảng](../../reports/cicids2017/eda/all/tables/descriptive_statistics.csv) |
| categorical_statistics | Count/unique/top/freq trên mẫu các cột phi số | [Mở bảng](../../reports/cicddos2019/eda/all/tables/categorical_statistics.csv) | [Mở bảng](../../reports/cicids2017/eda/all/tables/categorical_statistics.csv) |
| constant_features | Cột hằng trên giá trị hữu hạn toàn nguồn quét | [Mở bảng](../../reports/cicddos2019/eda/all/tables/constant_features.csv) | [Mở bảng](../../reports/cicids2017/eda/all/tables/constant_features.csv) |
| correlation_pearson | Ma trận Pearson từ mẫu tổng quan, bỏ thiếu theo cặp | [Mở bảng](../../reports/cicddos2019/eda/all/tables/correlation_pearson.csv) | [Mở bảng](../../reports/cicids2017/eda/all/tables/correlation_pearson.csv) |
| outliers | Ngưỡng IQR/Z-score, count và tỷ lệ ngoại lai trên mẫu | [Mở bảng](../../reports/cicddos2019/eda/all/tables/outliers.csv) | [Mở bảng](../../reports/cicids2017/eda/all/tables/outliers.csv) |
| label_quality | Chất lượng từng feature theo từng nhãn trên toàn bộ record | [Mở bảng](../../reports/cicddos2019/eda/all/tables/label_quality.csv) | [Mở bảng](../../reports/cicids2017/eda/all/tables/label_quality.csv) |
| feature_stats_by_label | p25/median/p75/p95 theo nhãn từ mẫu phân tầng | [Mở bảng](../../reports/cicddos2019/eda/all/tables/feature_stats_by_label.csv) | [Mở bảng](../../reports/cicids2017/eda/all/tables/feature_stats_by_label.csv) |
| sample_support | Count toàn bộ, support mẫu tổng quan và phân tầng theo nhãn | [Mở bảng](../../reports/cicddos2019/eda/all/tables/sample_support.csv) | [Mở bảng](../../reports/cicids2017/eda/all/tables/sample_support.csv) |

### B.2. Báo cáo và quyết định chất lượng

| Artifact | CICDDoS2019 | CICIDS2017 |
| --- | --- | --- |
| EDA tự sinh | [eda_report.md](../../reports/cicddos2019/eda/all/eda_report.md) | [eda_report.md](../../reports/cicids2017/eda/all/eda_report.md) |
| Đề xuất xử lý chất lượng | [quality_decisions.md](../../reports/cicddos2019/eda/all/quality_decisions.md) | [quality_decisions.md](../../reports/cicids2017/eda/all/quality_decisions.md) |

Các đề xuất trong quality_decisions chưa tự thực hiện lọc dòng, sửa nhãn hoặc fit transformer. Với CICIDS2017, tổng missing tại file đó chỉ tính feature số; tổng toàn schema cần lấy từ missing_and_infinity như giải thích ở mục 4.4.

### B.3. Danh mục biểu đồ dùng chung

Hình nhãn lấy full counts. Hình univariate, correlation và outliers dùng mẫu tổng quan; scatter/pairplot lấy tối đa 10.000 dòng từ mẫu đó. Hình by_label dùng mẫu phân tầng. Thang symlog/signed-log chỉ là cách hiển thị, chưa phải phép biến đổi đầu vào mô hình.

| Tên hình | Nội dung | CICDDoS2019 | CICIDS2017 |
| --- | --- | --- | --- |
| labels | Phân bố nhãn dạng cột | [Xem hình](../../reports/cicddos2019/eda/all/figures/labels.png) | [Xem hình](../../reports/cicids2017/eda/all/figures/labels.png) |
| labels_pie | Tỷ lệ nhãn dạng tròn | [Xem hình](../../reports/cicddos2019/eda/all/figures/labels_pie.png) | [Xem hình](../../reports/cicids2017/eda/all/figures/labels_pie.png) |
| correlation_heatmap | Heatmap Pearson, tối đa 30 trường biến thiên đầu tiên | [Xem hình](../../reports/cicddos2019/eda/all/figures/correlation_heatmap.png) | [Xem hình](../../reports/cicids2017/eda/all/figures/correlation_heatmap.png) |
| scatter | Quan hệ hai feature trên mẫu con | [Xem hình](../../reports/cicddos2019/eda/all/figures/scatter.png) | [Xem hình](../../reports/cicids2017/eda/all/figures/scatter.png) |
| pairplot | Quan hệ tối đa bốn feature trên mẫu con | [Xem hình](../../reports/cicddos2019/eda/all/figures/pairplot.png) | [Xem hình](../../reports/cicids2017/eda/all/figures/pairplot.png) |
| outliers | Top feature theo tỷ lệ gắn cờ IQR | [Xem hình](../../reports/cicddos2019/eda/all/figures/outliers.png) | [Xem hình](../../reports/cicids2017/eda/all/figures/outliers.png) |
| univariate_0 | Histogram/boxplot: Flow Duration | [Xem hình](../../reports/cicddos2019/eda/all/figures/univariate_0.png) | [Xem hình](../../reports/cicids2017/eda/all/figures/univariate_0.png) |
| univariate_1 | Histogram/boxplot: Total Fwd Packets | [Xem hình](../../reports/cicddos2019/eda/all/figures/univariate_1.png) | [Xem hình](../../reports/cicids2017/eda/all/figures/univariate_1.png) |
| univariate_2 | Histogram/boxplot: Total Backward Packets | [Xem hình](../../reports/cicddos2019/eda/all/figures/univariate_2.png) | [Xem hình](../../reports/cicids2017/eda/all/figures/univariate_2.png) |
| univariate_3 | Histogram/boxplot: Total Length of Fwd Packets | [Xem hình](../../reports/cicddos2019/eda/all/figures/univariate_3.png) | [Xem hình](../../reports/cicids2017/eda/all/figures/univariate_3.png) |
| univariate_4 | Histogram/boxplot: Total Length of Bwd Packets | [Xem hình](../../reports/cicddos2019/eda/all/figures/univariate_4.png) | [Xem hình](../../reports/cicids2017/eda/all/figures/univariate_4.png) |
| univariate_5 | Histogram/boxplot: Flow Bytes/s | [Xem hình](../../reports/cicddos2019/eda/all/figures/univariate_5.png) | [Xem hình](../../reports/cicids2017/eda/all/figures/univariate_5.png) |
| univariate_6 | Histogram/boxplot: Flow Packets/s | [Xem hình](../../reports/cicddos2019/eda/all/figures/univariate_6.png) | [Xem hình](../../reports/cicids2017/eda/all/figures/univariate_6.png) |
| univariate_7 | Histogram/boxplot: Flow IAT Mean | [Xem hình](../../reports/cicddos2019/eda/all/figures/univariate_7.png) | [Xem hình](../../reports/cicids2017/eda/all/figures/univariate_7.png) |
| by_label_1 | Phân bố theo nhãn: Flow Duration | [Xem hình](../../reports/cicddos2019/eda/all/figures/by_label_1.png) | [Xem hình](../../reports/cicids2017/eda/all/figures/by_label_1.png) |
| by_label_2 | Phân bố theo nhãn: Total Fwd Packets | [Xem hình](../../reports/cicddos2019/eda/all/figures/by_label_2.png) | [Xem hình](../../reports/cicids2017/eda/all/figures/by_label_2.png) |
| by_label_3 | Phân bố theo nhãn: Total Backward Packets | [Xem hình](../../reports/cicddos2019/eda/all/figures/by_label_3.png) | [Xem hình](../../reports/cicids2017/eda/all/figures/by_label_3.png) |
| by_label_4 | Phân bố theo nhãn: Total Length of Fwd Packets | [Xem hình](../../reports/cicddos2019/eda/all/figures/by_label_4.png) | [Xem hình](../../reports/cicids2017/eda/all/figures/by_label_4.png) |
| by_label_5 | Phân bố theo nhãn: Total Length of Bwd Packets | [Xem hình](../../reports/cicddos2019/eda/all/figures/by_label_5.png) | [Xem hình](../../reports/cicids2017/eda/all/figures/by_label_5.png) |
| by_label_6 | Phân bố theo nhãn: Flow Bytes/s | [Xem hình](../../reports/cicddos2019/eda/all/figures/by_label_6.png) | [Xem hình](../../reports/cicids2017/eda/all/figures/by_label_6.png) |
| by_label_7 | Phân bố theo nhãn: Flow Packets/s | [Xem hình](../../reports/cicddos2019/eda/all/figures/by_label_7.png) | [Xem hình](../../reports/cicids2017/eda/all/figures/by_label_7.png) |
| by_label_8 | Phân bố theo nhãn: Flow IAT Mean | [Xem hình](../../reports/cicddos2019/eda/all/figures/by_label_8.png) | [Xem hình](../../reports/cicids2017/eda/all/figures/by_label_8.png) |

### B.4. Biểu đồ phân loại/các giá trị phổ biến

Chỉ số categorical_* theo thứ tự cột của từng nguồn, không mang cùng ý nghĩa giữa hai dataset. Cần đọc tên trục trong hình.

| Dataset | Artifact |
| --- | --- |
| CICDDoS2019 | [categorical_3](../../reports/cicddos2019/eda/all/figures/categorical_3.png); [categorical_5](../../reports/cicddos2019/eda/all/figures/categorical_5.png); [categorical_6](../../reports/cicddos2019/eda/all/figures/categorical_6.png) |
| CICIDS2017 | [categorical_0](../../reports/cicids2017/eda/all/figures/categorical_0.png); [categorical_2](../../reports/cicids2017/eda/all/figures/categorical_2.png); [categorical_4](../../reports/cicids2017/eda/all/figures/categorical_4.png); [categorical_5](../../reports/cicids2017/eda/all/figures/categorical_5.png) |

### B.5. Tài liệu liên quan trong dự án

- [Quy trình EDA và yêu cầu kiểm toán](../02_eda.md).
- [Báo cáo tiền xử lý](preprocess.md): phạm vi benchmark, cleaning, chọn mẫu, nhóm và chia tập.
- [Báo cáo huấn luyện](Train.md): kết quả mô hình sau tiền xử lý.
- [Ghi chú về cỡ mẫu EDA](../../notes/kich-thuoc-mau-eda.md): phân biệt cỡ mẫu và mục tiêu thống kê.
- [Hướng dẫn chạy EDA](../../notes/huong-dan-chay-eda.md): CLI và cách đọc artifact.

Báo cáo này dùng số liệu đã lưu làm bằng chứng; các liên kết hướng dẫn phục vụ truy vết phương pháp, không bổ sung những kết quả chưa được đo trong EDA.
