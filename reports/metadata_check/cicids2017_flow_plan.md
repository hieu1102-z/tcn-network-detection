# CICIDS2017 flow CSV: kiểm tra và kế hoạch triển khai

Ngày kiểm tra: 11/11/2026. Báo cáo này thay thế kết luận thiếu metadata của CICIDS2017 trong README/sample_metadata.json cũ; các artifact cũ giữ làm lịch sử, không dùng mô tả raw hiện tại.

## 1. Kết quả kiểm tra toàn bộ bản mới

Đã đọc toàn bộ 8 CSV trong data/raw/cicids2017 bằng scripts/check_flow_metadata.ps1. Parser xử lý dấu phẩy được quote và escaped quotes; dừng nếu gặp quoted multiline chưa hỗ trợ. Lần quét hoàn tất, không có dòng sai số cột. JSON: cicids2017_flow_check.json. Đây là kiểm tra metadata, chưa phải EDA feature đầy đủ hoặc nghiệm thu windows.

- 85 cột/file; có Flow ID, Source/Destination IP, Source/Destination Port, Protocol, Timestamp, Flow Duration và Label.
- 3.119.345 bản ghi vật lý sau header; 288.602 bản ghi toàn ô rỗng trong file WebAttacks; còn 2.830.743 flow không rỗng.
- 15 nhãn; IP nguồn/đích hợp lệ và timestamp parse được theo định dạng đã khai báo trên tất cả flow không rỗng. Parse thành công không đồng nghĩa thời gian chính xác.
- 115 flow duration âm: phải quarantine, không abs hoặc ép về 0. Cần kiểm tra feature đầy đủ trước tính counts cuối.
- Các lớp hiếm: Heartbleed 11, Sql Injection 21, Infiltration 36 flow. Không suy số này thành số cửa sổ đủ điều kiện hoặc support heldout.
- Header có Fwd Header Length trùng. Pipeline pandas có cơ chế suffix nhưng cần kiểm tra schema sau normalize và giữ chính sách bỏ cột hiện tại.
- Nhãn Web Attack có ký tự thay thế: mapping hiện tại đã có alias; giữ raw label và kiểm tra encoding từ nguồn, không tự sửa mọi chuỗi gần giống.
- Archive D:/_Code/ATTT/DATASET/GeneratedLabelledFlows.zip có MD5 5ca3f8f69e3514950681615824149973, khớp file GeneratedLabelledFlows.md5 cục bộ. Chưa xác minh checksum đó qua kênh độc lập; chưa so hash từng CSV đã copy với archive. Triển khai cần source manifest SHA-256 từng raw CSV.

## 2. Điều kiện đã đạt và phần còn thiếu

**Đã đủ schema để bắt đầu triển khai CSV → chuỗi flow. Chưa đủ bằng chứng để khóa thời gian, split và train chính thức.**

Timestamp Monday có giây; các file khác quan sát chủ yếu tới phút. Ví dụ Friday DDoS ghi 7/7/2017 3:30, PortScan ghi 7/7/2017 1:00, thiếu AM/PM. Nếu parse trực tiếp thành giờ 03/01 thì mâu thuẫn ngữ cảnh capture ban ngày. Monday/Tuesday/Wednesday còn có giờ 1..5 và nhiều lần giảm timestamp. Không coi mọi lần giảm là dữ liệu sai, vì CSV có thể không được sắp; cũng không tự cộng 12 giờ chỉ theo label.

Nguồn chính thức: https://www.unb.ca/cic/datasets/ids-2017.html mô tả capture 03–07/07/2017, lịch tấn công và phân biệt GeneratedLabelledFlows với MachineLearningCSV. Lịch công bố là bằng chứng kiểm tra, không dùng label mỗi dòng để suy ra timestamp.

Phải xác minh quy tắc biểu diễn 12 giờ theo nguồn/capture và ghi quy tắc có thể tái lập, độc lập label. Timestamp bị mất giây không thể khôi phục thứ tự thực bằng row_id: row_id chỉ tie-break xác định. Cộng duration vào timestamp bị làm tròn phút không khôi phục thời điểm hoàn tất chính xác. Nếu không khôi phục được, dùng protocol thời gian thô có khai báo giới hạn hoặc đổi sang cửa sổ thời gian với aggregate; đây là thay đổi thiết kế cần ghi rõ, không gọi tương đương thứ tự flow chính xác.

Các trường hostCountUpperBoundWindows32 trong JSON chỉ đếm ứng viên theo số flow/host trong từng file, chưa xét thứ tự chuẩn, H/G, split, duplicate hay feature cleaning. Trường hostCountUpperBoundLabels32 là thống kê ứng viên theo thứ tự đọc file, không phải coverage thực hoặc cận trên theo lớp.

CICDDoS2019 vẫn cần xác minh ngày/đơn vị/semantics đã ghi trong báo cáo trước; bổ sung CICIDS2017 không tự giải quyết điều kiện đó.

## 3. Kế hoạch CSV → chuỗi flow

### M1 — Khóa nguồn và thời gian

- Manifest từng file: hash, capture/day/session có bằng chứng, encoding, schema và provenance nhãn. Giữ run/schema của baseline cũ riêng vì raw CICIDS2017 đã đổi.
- Ghi empty_record riêng trước validate label, quarantine duration âm và lỗi metadata; giữ row_id theo hash + raw record index, không đánh lại ID sau lọc.
- Parser ngày d/M/yyyy tường minh; xác minh AM/PM, độ phân giải, timezone và timestamp start/end. Xác minh duration microsecond bằng extractor/tài liệu phiên bản và đối soát rates; không chỉ suy từ độ lớn.
- Nếu timestamp start và duration đã xác minh, availability_time = start + duration; nếu chỉ tới phút, đánh giá độ bất định và khóa chính sách thứ tự trước tạo cửa sổ.
- Đầu ra: source manifest, metadata chuẩn hóa và time_quality_report, gồm nhóm timestamp trùng và mức độ nhạy khi đổi thứ tự trong nhóm trùng.

### M2 — Pilot chuỗi và kiểm tra khả thi split

- Kiểm tra trên toàn metadata trước, chưa lấy cap ngẫu nhiên theo lớp. Nhóm capture + destination host, tách session bằng G chọn trên phần train dự kiến; không nhóm theo Label hoặc coi mỗi tên file attack là session độc lập.
- Pilot L=32, stride=1, nhãn flow cuối; horizon H, không nối các capture/segment không liên quan. Đo coverage từng lớp và số block/sự kiện độc lập.
- Kiểm tra temporal train → validation → test theo toàn thời gian trước. Với các lớp nằm ở các ngày khác nhau, dự kiến không thể giữ đủ lớp trong mọi tập bằng một mốc toàn cục; cần xác nhận bằng counts trước train.
- Nếu không khả thi, chỉ dùng group holdout session độc lập khi thật sự đủ nhóm; hoặc thiết kế block holdout bên trong capture với purge/embargo, công bố đây là đánh giá trong capture/sự kiện, không phải tổng quát hóa tới ngày/sự kiện mới. Lựa chọn sau là phương án điều chỉnh, không tự mặc định thay protocol chính.
- Nếu lớp hiếm không có support độc lập, báo thiếu điều kiện cho bảng closed-set đầy đủ. Không chuyển cửa sổ chồng lấn qua split để đủ lớp hoặc âm thầm bỏ lớp.
- Chốt protocol trước tuning. Purge flow cắt biên, không raw row nào được dùng làm history/target ở nhiều split, kiểm tra duplicate giao cắt split.
- Đầu ra: báo cáo split feasibility + coverage, rồi mới freeze split/windows manifests.

### M3 — Preprocessing và dữ liệu chung

- Tái sử dụng cleaning, mapping, shard loader; thêm pipeline temporal riêng, không gọi group split bảng hiện tại rồi ghép cửa sổ.
- IP/time/ID chỉ là metadata. Fit imputer/scaler/schema trên các train rows thực dùng gồm target/history theo phạm vi công bố; không fit validation/test.
- Nếu cần giảm ngân sách, chọn đoạn train liên tục, khoảng 50.000 target windows khởi đầu; chưa lấy mẫu ngẫu nhiên raw trước dựng lịch sử. Không mặc định 50.000 đủ cho lớp hiếm.
- Window manifest giữ target_row_id, history offsets/IDs, segment, split, thời điểm và y. Không materialize tất cả tensor cửa sổ.
- Chốt target IDs chung: flow-only lấy x_last; history lấy x_last + mean/std/min/max và span cửa sổ; TCN lấy toàn chuỗi. Kiểm tra finite, thứ tự, không leakage, coverage và hash artifacts.

### M4 — Smoke rồi huấn luyện

- Smoke DT/RF và TCN gốc trên cùng pilot targets; kiểm tra forward/backward, causal, nhãn và alignment trước chạy dài.
- Năm baseline DT/RF/XGBoost/SVM/KNN trên flow-only và history; cùng dữ liệu/budget đã công bố, ghi timeout/OOM đúng thực tế.
- A0 TCN gốc + CE, A1 TCN gốc + weighted CE, A2 TCN attention pooling + last state + weighted CE.
- Backbone C=32, L=32, 4 block, dilation 1/2/4/8, hai conv kernel 3 mỗi block, dropout 0,2. AdamW lr=1e-3, batch 128, tối đa 30 epoch, patience 5 theo validation Macro-F1, clip norm 1. Khóa weight decay/head/normalization trong config trước chạy.
- Seed 42 chọn cấu hình; cuối ưu tiên 13/42/2026. Nếu thử lr=3e-4 áp ngân sách tương ứng cho A0–A2. Weight lấy từ train target labels.
- Python/.venv hiện chưa khởi chạy được trong phiên kiểm tra; cần sửa môi trường chạy và khóa dependencies trước smoke. Script PowerShell metadata không thay thế môi trường train.

### M5 — Đánh giá và nghiệm thu

- Chỉ mở test sau khóa kiến trúc/tuning. Báo Macro-F1, recall/F1/support từng lớp, confusion matrix, BENIGN FPR, thời gian/RAM/VRAM và parameter count.
- Đánh giá riêng hai dataset, cùng target IDs giữa model; baseline cũ ở track bảng là kết quả phụ riêng.
- Nếu A2 không thắng baseline hoặc lớp thiếu heldout support, báo đúng giới hạn/chưa đạt. Không có bảo đảm attention sẽ cải thiện.
- CSV flow hoàn tất chỉ chứng minh phân loại sau flow; realtime/PCAP replay là phần kiểm chứng riêng theo phạm vi thầy giao.

Ưu tiên tiếp theo là M1 và M2, chưa chạy lại toàn bộ baseline hoặc train TCN ngay.
