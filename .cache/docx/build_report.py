from pathlib import Path
import json
import re
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(r'D:\tcn-network-detection')
OUT = ROOT / 'reports/exports/Bao_cao_TCN_T02_T06_2026-10-22.docx'
audit = json.loads((ROOT/'reports/tcn_data/inventory.json').read_text(encoding='utf-8'))
data = json.loads((ROOT/'reports/tcn_data/dataset_summary.json').read_text(encoding='utf-8'))
fmt = lambda n: f'{n:,}'.replace(',', '.')
doc = Document()
s = doc.sections[0]
s.page_width, s.page_height = Inches(8.5), Inches(11)
s.top_margin = s.bottom_margin = Inches(.65)
s.left_margin = s.right_margin = Inches(.75)
s.footer_distance = Inches(.3)
for name in ['Normal','Title','Subtitle','Heading 1','Heading 2','List Bullet']:
    st = doc.styles[name]
    st.font.name = 'Arial'
    st.font.color.rgb = RGBColor(0,0,0)
    st.element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'),'Arial')
    st.paragraph_format.space_after = Pt(6)
    st.paragraph_format.line_spacing = 1.1
    st.paragraph_format.widow_control = True
doc.styles['Normal'].font.size = Pt(11)
doc.styles['Title'].font.size = Pt(21)
doc.styles['Title'].font.bold = True
doc.styles['Subtitle'].font.size = Pt(12)
for name, size in [('Heading 1',15),('Heading 2',12)]:
    doc.styles[name].font.size=Pt(size)
    doc.styles[name].font.bold=True
    doc.styles[name].paragraph_format.space_before=Pt(9)
    doc.styles[name].paragraph_format.keep_with_next=True
doc.core_properties.title = 'Báo cáo chuẩn bị dữ liệu cho mô hình TCN mở rộng'
doc.core_properties.subject = 'Kết quả thực hiện T02 đến T06 ngày 22 tháng 10 năm 2026'
doc.core_properties.author = ''

def p(text, style=None):
    return doc.add_paragraph(text, style=style)
def h(text,level=1):
    return doc.add_heading(re.sub(r'^\d+\.\d+\s+', '', text),level)
def b(text):
    return p(text,'List Bullet')
def page():
    doc.add_page_break()
def table(headers,rows,widths,numeric=()):
    t=doc.add_table(rows=1,cols=len(headers))
    t.alignment=WD_TABLE_ALIGNMENT.CENTER
    t.autofit=False
    for c,w in zip(t.columns,widths): c.width=Inches(w)
    borders=OxmlElement('w:tblBorders')
    for side in ['top','left','bottom','right','insideH','insideV']:
        e=OxmlElement('w:'+side)
        for k,v in [('val','single'),('sz','4'),('color','D9D9D9')]:e.set(qn('w:'+k),v)
        borders.append(e)
    t._tbl.tblPr.append(borders)
    margins=OxmlElement('w:tblCellMar')
    for side,size in [('top','65'),('bottom','65'),('left','85'),('right','85')]:
        e=OxmlElement('w:'+side);e.set(qn('w:w'),size);e.set(qn('w:type'),'dxa');margins.append(e)
    t._tbl.tblPr.append(margins)
    for i,values in enumerate([headers]+list(rows)):
        row=t.rows[0] if i==0 else t.add_row()
        row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
        if i==0: row._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
        for j,value in enumerate(values):
            cell=row.cells[j];cell.width=Inches(widths[j]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'DCE6F1' if i==0 else ('F5F8FB' if i%2==0 else 'FFFFFF'));cell._tc.get_or_add_tcPr().append(shade)
            para=cell.paragraphs[0];para.paragraph_format.space_after=Pt(0);para.paragraph_format.line_spacing=1.05
            para.alignment=WD_ALIGN_PARAGRAPH.CENTER if j in numeric else WD_ALIGN_PARAGRAPH.LEFT
            r=para.add_run(str(value));r.font.name='Arial';r.font.size=Pt(10);r.bold=i==0
    p('')

footer=s.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT
r=footer.add_run('Trang ');r.font.name='Arial';r.font.size=Pt(9)
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)

# Page 1
p('Báo cáo chuẩn bị dữ liệu\ncho mô hình TCN mở rộng','Title')
p('Đề tài Phát hiện tấn công mạng dựa mô hình TCN mở rộng','Subtitle')
p('Phạm vi T02 đến T06    |    Ngày 22 tháng 10 năm 2026')
p('Phiên làm việc đã xây dựng và chạy pipeline chuẩn bị dữ liệu chuỗi trên toàn bộ 11 CSV CIC-DDoS2019. Dataset cuối gồm 2.622.290 cửa sổ, mỗi mẫu có tối đa 32 flow và 22 đặc trưng, làm nền tảng cho baseline và TCN ở giai đoạn tiếp theo.')
p('Kiểm tra cấu trúc đã đạt, nhưng validation/test còn thiếu hai lớp tấn công và việc đối chiếu bộ trích xuất với PCAP gốc chưa được xác minh. Báo cáo trình bày riêng mục tiêu mong muốn, ý tưởng, công việc đã thực hiện và kết quả thực tế.')
h('1 Kết quả đầu ra mong muốn')
h('1.1 Mục tiêu của toàn đề tài',2)
b('Phát hiện traffic bình thường hoặc tấn công và phân loại các kiểu tấn công có dữ liệu phù hợp.')
b('Xây dựng TCN chuẩn, mở rộng kiến trúc và chứng minh đóng góp bằng baseline, ablation và đánh giá trên tập giữ riêng.')
b('Triển khai pipeline từ PCAP đến cảnh báo trên Linux; đo báo động giả, độ trễ toàn hệ thống và năng lực xử lý.')
h('1.2 Đầu ra của phiên T02 đến T06',2)
table(['Task','Đầu ra cần có'],[
('T02','Bản kiểm kê toàn bộ CSV về nhãn, thời gian, chất lượng và nguồn dữ liệu.'),
('T03','Đặc tả đặc trưng và prototype trích xuất PCAP được kiểm thử.'),
('T04','Quy tắc nhóm flow và tạo chuỗi theo thông tin đã quan sát.'),
('T05','Train/validation/test cách ly cửa sổ; kiểm tra giao nhau và độ phủ lớp.'),
('T06','Dataset chuẩn hóa, pipeline fit train, nhãn, class weight, mask và bộ đọc.')],[.65,6.35])

# Page 2
page();h('2 Ý tưởng thực hiện')
h('2.1 Biểu diễn lịch sử traffic thành chuỗi',2)
p('TCN mở rộng là mô hình trọng tâm; đề tài CNN được tham khảo về quy trình nghiên cứu. Mỗi bước thời gian là một flow đã có đủ đặc trưng. Mục tiêu mặc định là nhãn flow cuối, dựa trên flow đó và lịch sử trước nó trong cùng đơn vị giám sát.')
p('Một mẫu tối đa 32 flow được đọc ra theo dạng [đặc trưng, thời gian], tức [22, 32]; khi ghép batch là [batch, 22, 32]. Một bước TCN là một flow, không phải một giây cố định. Khoảng cách giữa các sự kiện được biểu diễn thêm bằng History Gap/s.')
h('2.2 Tôn trọng thời điểm thông tin khả dụng',2)
p('CSV không có thời điểm bộ trích xuất thực sự phát hành từng flow. Pipeline dùng proxy bảo thủ: thời điểm bắt đầu cộng thời lượng flow cộng idle timeout 15 giây. Giả định này cần được kiểm tra bằng PCAP gốc trước triển khai chính thức.')
p('Toàn bộ flow của từng file được sắp xếp trước khi lấy mẫu. Các đoạn hoàn chỉnh theo thứ tự sự kiện được chọn và giữ ranh giới riêng. Nhãn không được dùng để tạo nhóm hoặc sắp chuỗi.')
table(['Thiết lập','Giá trị','Ý nghĩa'],[
('Lấy mẫu','Tối đa 32 block × 8.192 flow mỗi file','Giữ các đoạn liên tiếp và giới hạn tài nguyên.'),
('Cửa sổ và stride','32 flow và stride 1','Mỗi flow được giữ làm một mục tiêu dự đoán.'),
('Ngắt lịch sử','Gap trên 30 giây','Tránh nối giai đoạn rời rạc.'),
('Ranh giới tập','70/15/15 trong nguồn; embargo 1 giây','Giữ thứ tự thời gian, loại flow cắt ranh giới.'),
('Thiếu lịch sử','Pad 0 sau chuẩn hóa và mask','Giữ mục tiêu đầu segment, gồm cả lớp hiếm.')],[1.35,2.55,3.1])
h('2.3 Lưu dữ liệu và định hướng mô hình',2)
p('Dataset lưu từng flow cùng chỉ số cửa sổ và điểm bắt đầu segment. Bộ đọc memory map dựng tensor khi cần, tránh sao chép một flow nhiều lần trên đĩa. Các thống kê điền thiếu và chuẩn hóa chỉ học từ train.')
p('TCN đa tỉ lệ kết hợp attention là hướng mở rộng đã đề xuất. Phiên này mới chuẩn bị dữ liệu và kiểm chứng pipeline; chưa cài đặt, huấn luyện hoặc công bố độ chính xác của kiến trúc này.')

# Page 3
page();h('3 Chi tiết quá trình làm việc')
h('3.1 Kiểm tra dự án và môi trường',2)
p('Đã đọc context.md, báo cáo EDA và mã nguồn hiện có. Pipeline cũ mặc định xử lý 100.000 dòng DNS độc lập; processed chưa có dataset đầu ra. Các CSV gốc và pipeline 81 đặc trưng cũ được giữ nguyên.')
p('Python hiện có NumPy nhưng thiếu pandas và scikit-learn; cài bổ sung bị chặn kết nối mạng. Pipeline mới được viết bằng NumPy và thư viện chuẩn, kiểm kê với ba tiến trình song song và cache để không phải đọc lại toàn bộ CSV khi tạo lại chuỗi.')
h('3.2 Kiểm kê toàn bộ CSV cho T02',2)
p('Đã đọc toàn bộ 50.063.112 dòng, tổng 22,311 GB. Kiểm tra numeric trên toàn bộ dòng cho 19 đại lượng được chọn và hai cột rate gốc; ghi nhận NaN, vô cực, giá trị âm, nhãn, thời gian và đảo thứ tự timestamp. Chưa audit số toàn bộ 81 đặc trưng cũ.')
table(['File CSV','Tổng flow','BENIGN'],[(r['file'],fmt(r['rows']),fmt(r['labels'].get('BENIGN',0))) for r in audit['files']],[3.55,1.85,1.6],(1,2))
p('Có 13 nhãn; BENIGN gồm 56.863 mẫu, khoảng 0,1136% dữ liệu gốc. WebDDoS có 439 mẫu và nằm trong UDPLag.csv. Vì vậy không thể suy nhãn chỉ từ tên file.')
p('Timestamp CSV mang ngày 2018-12-01. Pipeline giữ nguyên ISO để sắp thứ tự trong fragment, không tự sửa ngày hoặc gán timezone chưa xác minh. Dữ liệu hỏng khóa, nhãn, thời gian hay duration được kiểm tra trước khi lưu cache.')

# Page 4
page();h('3.3 Đặc trưng và prototype PCAP cho T03',2)
p('Đã chọn 19 đại lượng: thời lượng flow, số packet và tổng payload hai chiều, thống kê payload forward/backward, IAT giữa packet và payload nhỏ/lớn nhất. Thêm ba cột one-hot protocol và History Gap/s thành 23 ứng viên. Protocol Other hằng trên train bị loại, còn 22 cột thực tế.')
p('IP, port, timestamp tuyệt đối, tên file, Flow ID, Inbound, SimillarHTTP và nhãn không nằm trong tensor. Metadata vẫn giữ thông tin cần cho nhóm, thời gian, nguồn gốc và kiểm chứng.')
p('Đã viết prototype classic PCAP hỗ trợ Ethernet/VLAN và IPv4 TCP/UDP không phân mảnh. Bộ trích xuất gom hai chiều theo endpoints và protocol, tính thống kê payload/IAT bằng bộ nhớ hằng theo flow, với idle timeout 15 giây và active timeout 120 giây.')
p('Fixture PCAP gồm 5 packet được trích thành 2 flow; số packet, byte, duration, độ lệch chuẩn và IAT được đối chiếu giá trị kỳ vọng. Cả hai flow qua preprocessor đã fit từ train thật và cho 22 đặc trưng hữu hạn.')
p('Prototype chưa hỗ trợ pcapng, IPv6, tái lắp phân mảnh. Policy timeout và FIN/RST chưa được đối chiếu phiên bản CICFlowMeter đã sinh CSV. PCAP tổng hợp xác minh logic prototype, chưa xác minh tương đương PCAP gốc.')
h('3.4 Tạo chuỗi cho T04',2)
b('Sắp toàn bộ TCP/UDP theo availability proxy; chọn tối đa 32 block cách đều theo hạng sự kiện, không lấy mẫu theo nhãn.')
b('Giữ riêng fragment nguồn, block, ngày, Destination IP và Protocol; fragment là ranh giới cách ly, chưa chứng minh phiên thu độc lập.')
b('Trong nhóm, sắp theo availability và chỉ số dòng khi trùng thời điểm; gap trên 30 giây bắt đầu segment mới. Destination giữ theo hướng gói đầu.')
b('Dự đoán nhãn flow cuối; có nhãn đa lớp và nhị phân. Lịch sử ngắn được pad 0 sau scaling và trả mask xác định bước thật.')
h('3.5 Chia tập cho T05',2)
p('Chia theo thời gian trong từng nguồn với cutoff dự kiến 70/15/15. Validation/test chỉ nhận flow bắt đầu sau cutoff trước cộng embargo 1 giây. Đã purge 211.396 flow cắt ranh giới, nên tỷ lệ cuối thay đổi. Chuỗi không vượt ranh giới tập, block hoặc nhóm.')
p('Fingerprint ngữ nghĩa 128 bit dùng timestamp, endpoints, protocol và 19 trị số gốc, bỏ tên file, chỉ mục và nhãn. Giao fingerprint giữa các tập bằng 0. Mâu thuẫn nhãn ở flow trùng làm pipeline dừng.')

# Page 5
page();h('3.6 Tiền xử lý và lưu dữ liệu cho T06',2)
b('Chuyển giá trị âm hoặc không hữu hạn thành missing; duration không hợp lệ bị loại ở bước cache.')
b('Áp dụng log1p cho đại lượng độ lớn và History Gap/s; protocol giữ one-hot.')
b('Fit median, bỏ cột hằng hoặc thiếu toàn bộ, tính mean và population standard deviation trên train flow trước khi mở rộng cửa sổ.')
b('Vocabulary học từ train; cơ chế chung giữ y=-1 cho lớp chưa học. Lần chạy thật có đủ cả 13 lớp trong train.')
b('Class weight đa lớp và nhị phân tính từ target train; không resample validation/test hoặc SMOTE dòng trước tạo chuỗi.')
b('Lưu X, nhãn, chỉ số cửa sổ/segment, metadata và cấu hình JSON; bộ đọc lazy có mask và đóng memory map rõ ràng trên Windows.')
h('3.7 Kiểm thử và sửa lỗi phát hiện',2)
p('Kiểm thử đã phát hiện memory map chưa đóng trước khi dọn thư mục tạm trên Windows. Đã bổ sung close/context manager rồi chạy lại kiểm tra. Kết quả cuối đạt 9 trên 9 bài kiểm thử hồi quy.')
table(['Nhóm','Nội dung đã kiểm chứng'],[
('Fit train','Dữ liệu đánh giá không làm đổi median hay cột giữ lại.'),
('Thời gian và nhãn','CSV đảo thứ tự, nhãn chưa thấy, padding/mask và tạo lại ổn định.'),
('Trùng dữ liệu','Phát hiện flow trùng; dừng khi cùng flow có nhãn mâu thuẫn.'),
('Ranh giới','Purge flow dài; loại protocol không hỗ trợ; weight theo target và stride.'),
('PCAP','Thống kê hai chiều; timeout five-tuple tái dùng; từ chối file hỏng hoặc thời gian lùi.')],[1.3,5.7])
p('Validator độc lập kiểm tra toàn bộ tensor hữu hạn, mapping nhãn, binary target, nhóm/gap, availability, interval embargo và fingerprint. Nội dung cửa sổ cùng padding/mask được đối chiếu trên 20 cửa sổ mỗi tập.')
p('Chẩn đoán gần trùng dùng trị số log1p làm tròn 0,001 và protocol, bỏ danh tính, thời gian và gap. Có 10.372 chữ ký hành vi chung train/validation, 10.754 train/test và 7.066 validation/test. Hành vi lặp lại không đồng nghĩa sao chép flow và không bị tự ý loại để đổi kết quả.')

# Page 6
page();h('4 Kết quả đầu ra cuối cùng trong phiên')
h('4.1 Dataset đã tạo',2)
table(['Tập','Flow và cửa sổ','Đặc trưng','Chiều dài tối đa'],[(k,fmt(data['splits'][k]['flows']),'22','32 flow') for k in ['train','validation','test']],[1.3,2.3,1.4,2],(1,2,3))
p('Tổng 2.622.290 cửa sổ, stride 1, lưu theo cơ chế lazy. Các tệp dataset chiếm khoảng 517,5 MB, không gồm raw CSV và cache. Dạng tensor khi đọc một mẫu là [22, 32].')
h('4.2 Phân bố nhãn mục tiêu',2)
table(['Nhãn','Train','Validation','Test'],[(label,*[fmt(data['splits'][k]['target_labels'].get(label,0)) for k in ['train','validation','test']]) for label in data['classes']],[2.35,1.55,1.55,1.55],(1,2,3))
p('Train có đủ 13 lớp, validation/test có 11 lớp. UDP-lag và WebDDoS thiếu mục tiêu đánh giá; validation chỉ có 56 BENIGN nên ước lượng báo động giả có độ hỗ trợ thấp.')
h('4.3 Trạng thái kiểm chứng',2)
p('Bộ kiểm thử đạt 9/9 và validator dữ liệu thật trả passed=true. Không có NaN/inf sau biến đổi và không có giao fingerprint flow giữa các tập. Đây là kiểm chứng tính toàn vẹn dữ liệu đã kiểm tra; chưa phải kết quả độ chính xác của mô hình.')

# Page 7
page();h('4.4 Mã nguồn và tài liệu bàn giao',2)
p('Các đường dẫn dưới đây tính từ D:\\tcn-network-detection.')
table(['Tệp hoặc thư mục','Chức năng'],[
('src/prepare_tcn.py','Kiểm kê, cache, lấy mẫu, chia tập và tiền xử lý.'),
('src/tcn_data.py','Feature contract, biến đổi và bộ đọc cửa sổ lazy.'),
('src/pcap_features.py','Prototype PCAP, fixture và dùng preprocessor đã fit.'),
('src/validate_tcn.py','Kiểm tra độc lập dataset đã lưu.'),
('tests/test_tcn_data.py','9 bài kiểm thử hồi quy dữ liệu và PCAP.'),
('data/processed/tcn/','Dataset, metadata.json và preprocessing.json.'),
('reports/tcn_data/','Inventory, dataset summary, validation và PCAP smoke.'),
('docs/ và context.md','Hướng dẫn pipeline, đặc tả feature và tiến độ cập nhật.')],[2.75,4.25])
h('4.5 Giới hạn và công việc tiếp theo',2)
b('T03 còn bước đối chiếu PCAP gốc và extractor xác định để kiểm tra trị số, ranh giới flow và emission time. Khi khác nhau, dùng extractor chuẩn hoặc tái trích train bằng cùng bộ trích xuất triển khai.')
b('Cần bổ sung phiên có UDP-lag/WebDDoS và nhiều BENIGN hơn, hoặc công bố rõ phạm vi lớp đánh giá. Dữ liệu hiện tại chưa cho phép kết luận đầy đủ 13 lớp.')
b('Đây là temporal holdout trong từng nguồn của cùng tập thu; chưa chứng minh tổng quát sang ngày, mạng hay chiến dịch độc lập. Exact hash không loại mọi phụ thuộc hành vi gần giống.')
b('Tiếp theo là metrics, baseline và TCN chuẩn ở T07 đến T09. TCN mở rộng, các module Gaussian/botnet theo đề cương và demo Linux thuộc giai đoạn sau.')
h('4.6 Lệnh tái lập',2)
for cmd in ['python src/prepare_tcn.py all --workers 3','python src/validate_tcn.py','python src/pcap_features.py --demo --preprocessing data/processed/tcn/preprocessing.json','python -m unittest discover -s tests -v']:
    para=p(cmd);para.paragraph_format.space_after=Pt(3);para.runs[0].font.size=Pt(9)
p('Bằng chứng số liệu: reports/tcn_data/inventory.json, dataset_summary.json, validation.json và pcap_smoke.json. Hướng dẫn chi tiết: docs/tcn-data-pipeline.md và docs/feature-contract.md.')
OUT.parent.mkdir(parents=True,exist_ok=True)
doc.save(OUT)
print(OUT)
print('paragraphs',len(doc.paragraphs),'tables',len(doc.tables),'bytes',OUT.stat().st_size)
