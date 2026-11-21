# Capture Live cho đồ án môn học

Dữ liệu dùng để train, schema, preprocessing/scaler và checkpoint trong bundle là chuẩn của đồ án. Chấp nhận sai lệch khi trích feature trên máy thực. Điều kiện sử dụng Live dựa trên khả năng vận hành, không cần tìm PCAP–CSV tương ứng hoặc làm chứng nhận dữ liệu.

## Luồng xử lý

**Npcap/libpcap → packet → flow → 13 feature số + Protocol → preprocessing/scaler → history + mask → TCN → web/CSV.**

- Windows x64/Npcap hoặc Linux x86_64/libpcap có sẵn / CICIDS2017 hoặc CICDDoS2019; mặc định A2, hỗ trợ A0/A1. Preprocessing/scaler, checkpoint và mapping lấy từ bundle riêng của dataset được chọn.
- Một interface được chọn rõ ràng; không promiscuous/monitor mode. Chỉ Ethernet IPv4 TCP/UDP liên quan IPv4 của interface.
- Không hỗ trợ IPv6, ICMP, fragment, loopback hoặc link type khác. Packet ngoài phạm vi/thiếu dữ liệu được bỏ và đếm.
- Contract `legacy-captured-tail-v1`: byte sau transport header gồm phần đuôi frame đã capture; không tự cộng padding. Packet lớn và byte đuôi được đếm.
- Timeout 120 giây, lifecycle FIN/RST và bỏ singleton giữ nguyên. Stop flush giữ `close_reason=stop`.
- History nhóm ngày UTC/host đích, L=16, gap=120 giây, horizon=600 giây, block=64; duy trì xuyên suốt phiên.
- Bộ đệm sắp packet tối đa 1 giây và watermark flow 121 giây giữ thứ tự suy luận. Stop xử lý phần còn lại.

## Các kiểm tra vẫn giữ

Model phải nạp được, bundle đúng hash, chạy thử CPU đạt; backend có sẵn, quyền hiện tại phù hợp, runtime ghi được. Cấu hình khóa khi đang chạy. Packet/flow lỗi hoặc muộn được bỏ riêng; queue/state đầy thì bỏ dữ liệu mới cần thêm chỗ. Drops tạo cảnh báo, giữ flow còn dùng được và history hiện có. Phiên tiếp tục chạy với chất lượng `degraded`. Lỗi đọc capture, model/preprocessing, đĩa hoặc lỗi nội bộ không xác định vẫn dừng có kiểm soát.

Flow Live phải đủ feature hữu hạn, port/protocol/count/duration đúng miền và metadata hợp lệ; không impute flow lỗi. Flow bị bỏ không đi vào history. Lịch sử ngắn vẫn dùng mask, không cần chờ đủ 16 flow. Báo cáo `rejected_flows.csv` ghi lý do theo flow ID; file dự đoán giữ các flow chạy model thành công. Mọi CSV có chất lượng cuối phiên và giữ nguyên nhãn/score đã phát.

Fixture nhỏ dùng địa chỉ tài liệu kiểm tra parser, công thức feature, timer và Start/Stop. Kiểm tra CSV–stream dùng cùng feature tổng hợp để phát hiện lỗi phần mềm. Không có test đọc PCAP nghiên cứu, notebook hoặc dữ liệu train ngoài gói.

## Sử dụng và kết quả

Chọn card mạng trong tab **Capture Live**, bắt đầu, chờ kết quả hoặc bấm **Dừng phiên**, sau đó tải CSV. Nhãn và score xuất từ model; score là softmax. Accuracy và confusion matrix chỉ có khi CSV tải lên có nhãn.

Chương trình không lưu payload hoặc PCAP live, không gửi dữ liệu Internet và không đổi cấu hình mạng. Output IP, thời gian, feature và dự đoán nằm trong runtime, không kèm ZIP.

Xem [vận hành](DEPLOYMENT.md) và [kết quả kiểm thử chức năng](VALIDATION.md).
