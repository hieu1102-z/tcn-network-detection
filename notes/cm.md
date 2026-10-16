## chạy môi trường ảo trước khi chạy các lệnh

# chạy bằng powershell

```powershell
.venv\Scripts\Activate.ps1
```

# *chạy lần đầu cài thư viện*

```
pip install -r requirements.txt
```

### EDA

# khảo sát một file (thay Syn.csv bằng tên file)

```
.\.venv\Scripts\python.exe src\stage1_eda.py Syn.csv
```

```
python.exe src\stage1_eda.py <tên file>
```

# khảo sát 1 fiel với số dòng giới hạn (thay tên file)

*mặc định là 100000 dòng*

```
.\.venv\Scripts\python.exe src\stage1_eda.py DrDos_UDP.csv --nrows 500000
```

```
python.exe src\stage1_eda.py DrDos_UDP.csv --nrows 500000
```

*--nrows 0 sẽ đọc toàn bộ file*

```
.\.venv\Scripts\python.exe src\stage1_eda.py Syn.csv --nrows 0
```

### preprocess

# chạy preprocess hết các file

```
python.exe src\preprocess.py --all-files --all-rows --chunksize 25000 --sample-rows 10000 --output data\processed
```

# chạy preprocess 1000 hàng mỗi file

```
python.exe src\preprocess.py --all-files --nrows 1000 --output data\processed_test
```
