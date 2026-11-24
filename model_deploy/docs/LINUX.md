# Cài đặt và chạy trên Linux

Hướng dẫn cho **Ubuntu, Debian và Kali Linux x86_64**, chạy CPU, hỗ trợ CSV, Live predict và Lịch sử Live, cả hai dataset và A0/A1/A2. Các bản Linux khác cần đổi lệnh quản lý package tương ứng.

Bạn chủ động thực hiện các lệnh cài đặt bên dưới trên máy Linux, cần Internet và sudo tại các bước ghi rõ. Ứng dụng/launcher không tự cài đặt hoặc cấp quyền. Không cần GPU, CUDA, Docker, Flask, Scapy hoặc Node.js.

## 1. Giải nén gói

Giải nén model_depoy-portable.zip bằng trình quản lý file. Không mang .venv Windows sang Linux. Thay đường dẫn ví dụ bên dưới bằng vị trí thực tế của thư mục model_depoy:

```sh
cd "$HOME/tcn/model_depoy"
APP_DIR="$(pwd -P)"
uname -m
cat /etc/os-release
mkdir -p runtime
```

Kiến trúc cần là x86_64; chưa mở Live cho ARM/aarch64. Dùng cùng terminal cho các bước sau. Khi mở terminal mới, thực hiện lại cd và đặt APP_DIR.

## 2. Cài Python 3.13

Ứng dụng hiện yêu cầu **Python 3.13.x**. Python 3.12/3.14 sẽ bị báo unverified_versions khi dự đoán. Không thay Python hệ thống hoặc đổi /usr/bin/python3 để chạy dự án.

### Cách A: Python 3.13 đã có hoặc cài được từ kho hệ điều hành

```sh
command -v python3.13
python3.13 --version
```

Nếu đã có Python 3.13 và tạo venv được ở bước 3 thì không cần cài lại. Nếu chưa có, kiểm tra kho:

```sh
sudo apt update
apt-cache policy python3.13 python3.13-venv
```

Nếu cả hai có Candidate hợp lệ, cài và chọn Python:

```sh
sudo apt install python3.13 python3.13-venv
BASE_PY="$(command -v python3.13)"
"$BASE_PY" --version
```

Nếu đã có Python từ trước, chỉ cần đặt BASE_PY như trên. Nếu báo không tìm thấy package hoặc Candidate: (none), dùng cách B. Không trộn kho Ubuntu/PPA vào Kali để tìm Python.

### Cách B: Kho không có 3.13 — biên dịch Python riêng trong dự án

Cách này cài Python vào .python, source/build vào .python-build, không ghi đè Python hệ thống. Chỉ cần làm một lần. Cài các công cụ/thư viện biên dịch:

```sh
sudo apt update
sudo apt install build-essential pkg-config curl ca-certificates xz-utils \
  libssl-dev zlib1g-dev libbz2-dev libreadline-dev libsqlite3-dev \
  libffi-dev liblzma-dev libncurses-dev libgdbm-dev uuid-dev
```

Tải source Python 3.13.18 từ python.org và kiểm tra SHA256:

```sh
cd "$APP_DIR"
mkdir -p .python-build
cd .python-build
curl --fail --location --output Python-3.13.18.tgz \
  https://www.python.org/ftp/python/3.13.18/Python-3.13.18.tgz
printf '%s  %s\n' \
  '99dbc847fb6a3fb26358370fb4c591215864116ebb584f2b89ab0b74c51dfa2a' \
  'Python-3.13.18.tgz' | sha256sum -c -
```

Chỉ tiếp tục nếu checksum báo OK. Nếu tải/checksum lỗi, dừng và gửi thông báo lỗi. Sau đó biên dịch, cài bằng tài khoản thường:

```sh
tar -xzf Python-3.13.18.tgz
cd Python-3.13.18
./configure --prefix="$APP_DIR/.python" --with-ensurepip=install
make -j2
make altinstall
cd "$APP_DIR"
BASE_PY="$APP_DIR/.python/bin/python3.13"
"$BASE_PY" --version
"$BASE_PY" -c 'import ssl,sqlite3,bz2,lzma,ctypes,venv; print("Python modules: OK")'
```

Không chạy sudo make install. Nếu configure/make/import lỗi thì dừng, không tiếp tục bằng Python khác. Bản vá 3.13.18 đáp ứng kiểm tra major/minor 3.13, nhưng vẫn cần preflight sau khi cài thư viện. Nguồn: [Python Unix](https://docs.python.org/3.13/using/unix.html), [source/checksum Python 3.13.18](https://www.python.org/downloads/release/python-31318/).

## 3. Tạo môi trường ảo

Sau cách A hoặc B, BASE_PY phải trỏ tới Python 3.13 đã chọn. Nếu .venv đã tồn tại từ Windows hoặc Python khác, giải nén gói vào thư mục mới rồi tạo venv tại đó, không trộn hai môi trường.

```sh
cd "$APP_DIR"
"$BASE_PY" -m venv .venv
PY="$APP_DIR/.venv/bin/python"
"$PY" -c 'import sys,struct; print(sys.executable); print(sys.version); print("bits:",struct.calcsize("P")*8); assert sys.version_info[:2] == (3,13); assert struct.calcsize("P") == 8'
"$PY" -m pip install --upgrade pip
```

Không cần activate vì các lệnh đều dùng "$PY". Không dùng sudo pip, pip --user hoặc --break-system-packages. Venv tránh lỗi externally-managed-environment trên Kali/Debian/Ubuntu. Xem [Python venv](https://docs.python.org/3.13/library/venv.html) và [Kali Python packages](https://www.kali.org/docs/general-use/python3-external-packages/).

## 4. Cài thư viện Python

Cài torch bản CPU trước, sau đó cài toàn bộ requirements.txt:

```sh
"$PY" -m pip install --only-binary=:all: 'torch==2.11.0' \
  --index-url https://download.pytorch.org/whl/cpu
"$PY" -m pip install --only-binary=:all: -r requirements.txt
"$PY" -m pip check
```

Lệnh thứ hai dùng bản torch CPU đã cài nếu đáp ứng pin, cùng các thư viện còn lại từ PyPI. Không cần torchvision/torchaudio. Cách chọn CPU index theo [tài liệu PyTorch](https://pytorch.org/get-started/previous-versions/#v2-11-0).

| Thư viện | Phiên bản |
|---|---|
| torch | 2.11.0, có thể có hậu tố +cpu |
| numpy | 2.5.4 |
| pandas | 3.0.6 |
| scipy | 1.18.1 |
| scikit-learn | 1.9.1 |
| joblib | 1.6.0 |

Nếu pip báo No matching distribution found, gửi lỗi và kết quả kiểm tra Python ở bước 3; không tự xóa pin hoặc thay phiên bản mới nhất. --only-binary=:all: yêu cầu wheel có sẵn, không tự biên dịch các thư viện model lớn.

```sh
"$PY" -c 'import torch,numpy,pandas,scipy,sklearn,joblib; print("torch",torch.__version__); print("numpy",numpy.__version__); print("pandas",pandas.__version__); print("scipy",scipy.__version__); print("sklearn",sklearn.__version__); print("joblib",joblib.__version__)'
"$PY" -m pip freeze > runtime/linux-installed-packages.txt
```

## 5. Cài libpcap cho Live

Đây là thư viện hệ thống, không nằm trong pip requirements. CSV/lịch sử không cần libpcap.

```sh
sudo apt update
if apt-cache show libpcap0.8t64 >/dev/null 2>&1; then
  sudo apt install libpcap0.8t64
else
  sudo apt install libpcap0.8
fi
"$PY" -X utf8 -B -c 'from capture_backend import CaptureBackend; b=CaptureBackend(); print(b.probe()); print(b.interfaces())'
```

Tên package phụ thuộc bản Linux, ví dụ [Debian trixie dùng libpcap0.8t64](https://packages.debian.org/trixie/libpcap0.8t64). Nếu cả hai không có candidate, gửi lỗi apt và tên bản phân phối. Không tải file .so từ nguồn khác.

Cần thấy backend=libpcap, available=True. permission=denied là thiếu quyền, không phải thiếu thư viện; xem bước 8. Liệt kê interface chưa mở capture và chưa chứng minh đọc được packet thật.

## 6. Kiểm tra model và môi trường

```sh
"$PY" -X utf8 -B preflight.py --port 8765 \
  > runtime/linux-preflight.json 2> runtime/linux-preflight-error.log
cat runtime/linux-preflight.json
```

| Trường | Điều kiện |
|---|---|
| model.ready=true | Bundle/preprocessing nạp được, smoke CPU cả sáu model đạt |
| capture.available=true | Nạp được libpcap |
| capture.permission=not_restricted | Tiến trình hiện có CAP_NET_RAW; Start vẫn kiểm tra mở handle thật |
| writable=true | Ghi được runtime |
| port.available=true | Cổng dự kiến đang trống |
| interfaces | Chọn interface IPv4 riêng, supported=true |

unverified_versions: Python/package chưa khớp tham chiếu. smoke_failed: nạp/chạy model chưa đạt, xem model.reason. Không sửa tested_environment.json/manifest/bundle để bỏ kiểm tra. Preflight có thể trả mã lỗi khi model/cổng chưa đạt; vẫn đọc JSON/log để biết nguyên nhân.

## 7. Chạy CSV và xem lịch sử bằng tài khoản thường

```sh
sh ./start.sh --python "$PY" --port 8765 \
  > runtime/linux-server.log 2>&1
```

Giữ terminal này mở. Mở **http://127.0.0.1:8765** trên máy Linux. Terminal khác có thể chạy tail -f runtime/linux-server.log để xem log. Cổng bận thì đổi --port 8766 và mở địa chỉ tương ứng.

- CSV: khi model.ready=true, chọn dataset/model, dùng CSV mẫu rồi phân tích; mẫu chỉ kiểm tra đường xử lý.
- Lịch sử Live: chọn phiên đã lưu, lọc toàn bộ file và phân trang 25/50/100 hàng; không giới hạn tổng 2.000 dòng. Không cần model sẵn sàng để xem lịch sử.
- Thiếu quyền capture chỉ khóa Live; không khóa CSV/lịch sử nếu đủ điều kiện riêng.

Server chỉ nghe localhost. Với Linux không có màn hình, có thể SSH forwarding từ máy cá nhân nếu đã được phép: ssh -L 8765:127.0.0.1:8765 user@may-linux, rồi mở localhost:8765 trên máy cá nhân. Không cần public cổng server.

## 8. Chuẩn bị quyền và chạy Live

Linux cần CAP_NET_RAW để tạo packet socket: [Linux packet(7)](https://man7.org/linux/man-pages/man7/packet.7.html). Cài libpcap không tự cấp quyền. Nếu đã có not_restricted, dùng server ở bước 7. Nếu denied, cần quyền do quản trị viên cho phép.

### Tùy chọn quản trị: quyền capture chỉ trong phiên chạy

Chỉ dùng khi bạn được phép capture trên máy/mạng đó và có sudo. Dừng server cũ bằng Ctrl+C. Thực hiện từ **tài khoản thường**, id -u khác 0. Không chạy pip dưới root hoặc setcap lên Python hệ thống. Cài công cụ nếu thiếu:

```sh
sudo apt install util-linux
command -v setpriv
id -u
```

Lệnh sau dùng sudo để khởi tạo, rồi chạy bằng UID/GID của bạn và chỉ giữ capability net_raw, không sửa filecap Python. Đọc [setpriv(1)](https://man7.org/linux/man-pages/man1/setpriv.1.html) về các tùy chọn capability.

```sh
PY="$APP_DIR/.venv/bin/python"
sudo setpriv --reuid="$(id -u)" --regid="$(id -g)" --init-groups \
  --inh-caps=-all,+net_raw --ambient-caps=-all,+net_raw \
  --bounding-set=-all,+net_raw \
  "$PY" -X utf8 -B "$APP_DIR/preflight.py" --port 8765 \
  > runtime/linux-preflight-live.json 2> runtime/linux-preflight-live-error.log
cat runtime/linux-preflight-live.json
```

Nếu đạt, mở server với cùng quyền tạm:

```sh
sudo setpriv --reuid="$(id -u)" --regid="$(id -g)" --init-groups \
  --inh-caps=-all,+net_raw --ambient-caps=-all,+net_raw \
  --bounding-set=-all,+net_raw \
  "$PY" -X utf8 -B "$APP_DIR/server.py" --port 8765 \
  > runtime/linux-server.log 2>&1
```

Quyền tồn tại trong tiến trình/tiến trình con và hết khi chúng dừng. Nếu Operation not permitted hoặc vẫn thiếu CAP_NET_RAW, gửi lỗi; WSL/container/chính sách máy có thể không cho cấp capability. Không đổi cấu hình hệ thống để ép chạy.

### Chạy một phiên Live

1. Chọn dataset và A2 mặc định hoặc A0/A1.
2. Chọn interface IPv4 riêng như eth0/enp3s0/wlan0, supported=true. Không chọn any, lo hoặc monitor mode.
3. Bấm Bắt đầu Live predict; dùng traffic bình thường trên máy Linux. VM/WSL/container chỉ thấy traffic của interface trong môi trường đó, không mặc định thấy toàn bộ traffic Windows.
4. Packet cập nhật trước; dự đoán đợi flow hoàn tất và watermark khoảng 121 giây sau cuối flow. Chờ vài phút, bấm Dừng phiên để xử lý phần còn lại.
5. Tải dự đoán/feature/báo cáo lỗi. File ở runtime/live/<id>; CSV upload ở runtime/jobs/<id>.

Live tiếp tục khi mất/bỏ dữ liệu còn xử lý được và giữ cảnh báo chất lượng. Không lưu payload/PCAP. ZIP không chứa runtime; muốn mang lịch sử sang máy khác cần giữ riêng các thư mục phiên.

## 9. Kiểm thử chức năng và gửi lỗi

Chạy kiểm thử chức năng tự động, không mở card mạng thật:

```sh
"$PY" -X utf8 -B -m unittest discover -s tests -p 'test_*.py' -v \
  > runtime/linux-functional-tests.log 2>&1
```

Để kiểm tra capture thật qua CLI/HTTP, dừng server cũ, dùng quyền CAP_NET_RAW như bước 8. Ví dụ khi tiến trình đã có quyền, thay eth0 bằng interface đã chọn:

```sh
"$PY" -X utf8 -B validate_live.py --dataset cicids2017 \
  --model A2_tcn_attention --interface eth0 --seconds 180 \
  > runtime/linux-live-check.log 2>&1
```

Nếu cần quyền tạm, đặt phần sudo setpriv ở bước 8 trước "$PY" trong lệnh này. Validator tự mở cổng localhost tạm, kiểm tra dự đoán trước Stop, tải file, Stop/mở lại phiên; không tự tạo traffic Internet. Đổi dataset thành cicddos2019 nếu cần.

Dừng server bằng Ctrl+C và đợi đóng capture/socket. Khi báo lỗi, gửi:

- Tên bản Linux, uname -m và kết quả Python ở bước 3.
- Lỗi apt/build/pip nếu cài thất bại; linux-installed-packages.txt nếu đã cài xong.
- Các file preflight JSON/error log, kể cả preflight-live nếu dùng quyền tạm.
- tail -n 80 runtime/linux-server.log. Lỗi Live cần thêm mã phiên/summary.json; nếu dùng validator thì thêm linux-live-check.log/native-smoke-*.json.

Có thể che IP/thông tin cá nhân trước khi gửi log. Không cần gửi payload/PCAP. Cài xong vẫn cần kiểm tra model và capture thật trên máy đích; các lỗi thực tế sẽ được xử lý theo báo cáo của bạn.
