# Báo cáo EDA - `DrDoS_NetBIOS.csv`

## 1. Kích thước dữ liệu

- File: `data\raw\DrDoS_NetBIOS.csv`
- Số dòng: **500,000**
- Số cột: **88**
- Số dòng đọc tối đa: `500000`

## 2. Danh sách cột

```text
['Unnamed: 0', 'Flow ID', 'Source IP', 'Source Port', 'Destination IP', 'Destination Port', 'Protocol', 'Timestamp', 'Flow Duration', 'Total Fwd Packets', 'Total Backward Packets', 'Total Length of Fwd Packets', 'Total Length of Bwd Packets', 'Fwd Packet Length Max', 'Fwd Packet Length Min', 'Fwd Packet Length Mean', 'Fwd Packet Length Std', 'Bwd Packet Length Max', 'Bwd Packet Length Min', 'Bwd Packet Length Mean', 'Bwd Packet Length Std', 'Flow Bytes/s', 'Flow Packets/s', 'Flow IAT Mean', 'Flow IAT Std', 'Flow IAT Max', 'Flow IAT Min', 'Fwd IAT Total', 'Fwd IAT Mean', 'Fwd IAT Std', 'Fwd IAT Max', 'Fwd IAT Min', 'Bwd IAT Total', 'Bwd IAT Mean', 'Bwd IAT Std', 'Bwd IAT Max', 'Bwd IAT Min', 'Fwd PSH Flags', 'Bwd PSH Flags', 'Fwd URG Flags', 'Bwd URG Flags', 'Fwd Header Length', 'Bwd Header Length', 'Fwd Packets/s', 'Bwd Packets/s', 'Min Packet Length', 'Max Packet Length', 'Packet Length Mean', 'Packet Length Std', 'Packet Length Variance', 'FIN Flag Count', 'SYN Flag Count', 'RST Flag Count', 'PSH Flag Count', 'ACK Flag Count', 'URG Flag Count', 'CWE Flag Count', 'ECE Flag Count', 'Down/Up Ratio', 'Average Packet Size', 'Avg Fwd Segment Size', 'Avg Bwd Segment Size', 'Fwd Header Length.1', 'Fwd Avg Bytes/Bulk', 'Fwd Avg Packets/Bulk', 'Fwd Avg Bulk Rate', 'Bwd Avg Bytes/Bulk', 'Bwd Avg Packets/Bulk', 'Bwd Avg Bulk Rate', 'Subflow Fwd Packets', 'Subflow Fwd Bytes', 'Subflow Bwd Packets', 'Subflow Bwd Bytes', 'Init_Win_bytes_forward', 'Init_Win_bytes_backward', 'act_data_pkt_fwd', 'min_seg_size_forward', 'Active Mean', 'Active Std', 'Active Max', 'Active Min', 'Idle Mean', 'Idle Std', 'Idle Max', 'Idle Min', 'SimillarHTTP', 'Inbound', 'Label']
```

## 3. Kiểu dữ liệu

```text
Unnamed: 0                       int64
Flow ID                            str
Source IP                          str
Source Port                      int64
Destination IP                     str
Destination Port                 int64
Protocol                         int64
Timestamp                          str
Flow Duration                    int64
Total Fwd Packets                int64
Total Backward Packets           int64
Total Length of Fwd Packets    float64
Total Length of Bwd Packets    float64
Fwd Packet Length Max          float64
Fwd Packet Length Min          float64
Fwd Packet Length Mean         float64
Fwd Packet Length Std          float64
Bwd Packet Length Max          float64
Bwd Packet Length Min          float64
Bwd Packet Length Mean         float64
Bwd Packet Length Std          float64
Flow Bytes/s                   float64
Flow Packets/s                 float64
Flow IAT Mean                  float64
Flow IAT Std                   float64
Flow IAT Max                   float64
Flow IAT Min                   float64
Fwd IAT Total                  float64
Fwd IAT Mean                   float64
Fwd IAT Std                    float64
Fwd IAT Max                    float64
Fwd IAT Min                    float64
Bwd IAT Total                  float64
Bwd IAT Mean                   float64
Bwd IAT Std                    float64
Bwd IAT Max                    float64
Bwd IAT Min                    float64
Fwd PSH Flags                    int64
Bwd PSH Flags                    int64
Fwd URG Flags                    int64
Bwd URG Flags                    int64
Fwd Header Length                int64
Bwd Header Length                int64
Fwd Packets/s                  float64
Bwd Packets/s                  float64
Min Packet Length              float64
Max Packet Length              float64
Packet Length Mean             float64
Packet Length Std              float64
Packet Length Variance         float64
FIN Flag Count                   int64
SYN Flag Count                   int64
RST Flag Count                   int64
PSH Flag Count                   int64
ACK Flag Count                   int64
URG Flag Count                   int64
CWE Flag Count                   int64
ECE Flag Count                   int64
Down/Up Ratio                  float64
Average Packet Size            float64
Avg Fwd Segment Size           float64
Avg Bwd Segment Size           float64
Fwd Header Length.1              int64
Fwd Avg Bytes/Bulk               int64
Fwd Avg Packets/Bulk             int64
Fwd Avg Bulk Rate                int64
Bwd Avg Bytes/Bulk               int64
Bwd Avg Packets/Bulk             int64
Bwd Avg Bulk Rate                int64
Subflow Fwd Packets              int64
Subflow Fwd Bytes                int64
Subflow Bwd Packets              int64
Subflow Bwd Bytes                int64
Init_Win_bytes_forward           int64
Init_Win_bytes_backward          int64
act_data_pkt_fwd                 int64
min_seg_size_forward             int64
Active Mean                    float64
Active Std                     float64
Active Max                     float64
Active Min                     float64
Idle Mean                      float64
Idle Std                       float64
Idle Max                       float64
Idle Min                       float64
SimillarHTTP                       str
Inbound                          int64
Label                           string
```

## 4. Năm dòng đầu tiên

```text
   Unnamed: 0                                 Flow ID   Source IP  Source Port Destination IP  Destination Port  Protocol                   Timestamp  Flow Duration  Total Fwd Packets  Total Backward Packets  Total Length of Fwd Packets  Total Length of Bwd Packets  Fwd Packet Length Max  Fwd Packet Length Min  Fwd Packet Length Mean  Fwd Packet Length Std  Bwd Packet Length Max  Bwd Packet Length Min  Bwd Packet Length Mean  Bwd Packet Length Std  Flow Bytes/s  Flow Packets/s  Flow IAT Mean  Flow IAT Std  Flow IAT Max  Flow IAT Min  Fwd IAT Total  Fwd IAT Mean  Fwd IAT Std  Fwd IAT Max  Fwd IAT Min  Bwd IAT Total  Bwd IAT Mean  Bwd IAT Std  Bwd IAT Max  Bwd IAT Min  Fwd PSH Flags  Bwd PSH Flags  Fwd URG Flags  Bwd URG Flags  Fwd Header Length  Bwd Header Length  Fwd Packets/s  Bwd Packets/s  Min Packet Length  Max Packet Length  Packet Length Mean  Packet Length Std  Packet Length Variance  FIN Flag Count  SYN Flag Count  RST Flag Count  PSH Flag Count  ACK Flag Count  URG Flag Count  CWE Flag Count  ECE Flag Count  Down/Up Ratio  Average Packet Size  Avg Fwd Segment Size  Avg Bwd Segment Size  Fwd Header Length.1  Fwd Avg Bytes/Bulk  Fwd Avg Packets/Bulk  Fwd Avg Bulk Rate  Bwd Avg Bytes/Bulk  Bwd Avg Packets/Bulk  Bwd Avg Bulk Rate  Subflow Fwd Packets  Subflow Fwd Bytes  Subflow Bwd Packets  Subflow Bwd Bytes  Init_Win_bytes_forward  Init_Win_bytes_backward  act_data_pkt_fwd  min_seg_size_forward  Active Mean  Active Std  Active Max  Active Min  Idle Mean  Idle Std  Idle Max  Idle Min SimillarHTTP  Inbound          Label
0      256565   172.16.0.5-192.168.50.1-34012-2334-17  172.16.0.5        34012   192.168.50.1              2334        17  2018-12-01 11:47:08.463789              1                  2                       0                        884.0                          0.0                  442.0                  442.0                   442.0                    0.0                    0.0                    0.0                     0.0                    0.0  8.840000e+08       2000000.0            1.0           0.0           1.0           1.0            1.0           1.0          0.0          1.0          1.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 -2                  0      2000000.0            0.0              442.0              442.0               442.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0                663.0                 442.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2                884                    0                  0                      -1                       -1                 1                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_NetBIOS
1      252918  172.16.0.5-192.168.50.1-34013-50170-17  172.16.0.5        34013   192.168.50.1             50170        17  2018-12-01 11:47:08.464316              1                  2                       0                       2346.0                          0.0                 1173.0                 1173.0                  1173.0                    0.0                    0.0                    0.0                     0.0                    0.0  2.346000e+09       2000000.0            1.0           0.0           1.0           1.0            1.0           1.0          0.0          1.0          1.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 -2                  0      2000000.0            0.0             1173.0             1173.0              1173.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0               1759.5                1173.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2               2346                    0                  0                      -1                       -1                 1                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_NetBIOS
2      174257  172.16.0.5-192.168.50.1-34014-61534-17  172.16.0.5        34014   192.168.50.1             61534        17  2018-12-01 11:47:08.464472              1                  2                       0                        942.0                          0.0                  471.0                  471.0                   471.0                    0.0                    0.0                    0.0                     0.0                    0.0  9.420000e+08       2000000.0            1.0           0.0           1.0           1.0            1.0           1.0          0.0          1.0          1.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 -2                  0      2000000.0            0.0              471.0              471.0               471.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0                706.5                 471.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2                942                    0                  0                      -1                       -1                 1                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_NetBIOS
3      185193   172.16.0.5-192.168.50.1-34015-8930-17  172.16.0.5        34015   192.168.50.1              8930        17  2018-12-01 11:47:08.464520              1                  2                       0                       1020.0                          0.0                  510.0                  510.0                   510.0                    0.0                    0.0                    0.0                     0.0                    0.0  1.020000e+09       2000000.0            1.0           0.0           1.0           1.0            1.0           1.0          0.0          1.0          1.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 -2                  0      2000000.0            0.0              510.0              510.0               510.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0                765.0                 510.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2               1020                    0                  0                      -1                       -1                 1                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_NetBIOS
4      198671  172.16.0.5-192.168.50.1-34016-33040-17  172.16.0.5        34016   192.168.50.1             33040        17  2018-12-01 11:47:08.464925              2                  2                       0                       1002.0                          0.0                  501.0                  501.0                   501.0                    0.0                    0.0                    0.0                     0.0                    0.0  5.010000e+08       1000000.0            2.0           0.0           2.0           2.0            2.0           2.0          0.0          2.0          2.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 -2                  0      1000000.0            0.0              501.0              501.0               501.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0                751.5                 501.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2               1002                    0                  0                      -1                       -1                 1                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_NetBIOS
```

## 5. Giá trị thiếu

```text
Flow Bytes/s    1
```

## 6. Dòng trùng lặp

- Số dòng trùng: **0**

## 7. Phân bố nhãn

Cột nhãn: `Label`

```text
Label
DrDoS_NetBIOS    499266
BENIGN              734
```

## 8. Tỷ lệ nhãn

```text
Label
DrDoS_NetBIOS    99.85
BENIGN            0.15
```

## 9. Thống kê đặc trưng số

```text
                                count          mean           std           min          25%          50%           75%           max
Unnamed: 0                   500000.0  1.535966e+05  9.094290e+04  0.000000e+00      75839.0     151671.5  2.273852e+05  3.463450e+05
Source Port                  500000.0  5.725818e+03  1.556289e+04  0.000000e+00        648.0        759.0  9.260000e+02  6.553200e+04
Destination Port             500000.0  3.269942e+04  1.895561e+04  0.000000e+00      16301.0      32706.0  4.910600e+04  6.553500e+04
Protocol                     500000.0  1.698651e+01  3.883792e-01  0.000000e+00         17.0         17.0  1.700000e+01  1.700000e+01
Flow Duration                500000.0  2.719041e+04  1.435392e+06  0.000000e+00          1.0          1.0  2.000000e+00  1.197084e+08
Total Fwd Packets            500000.0  2.021024e+00  5.851809e+00  1.000000e+00          2.0          2.0  2.000000e+00  4.114000e+03
Total Backward Packets       500000.0  1.228600e-02  7.472912e-01  0.000000e+00          0.0          0.0  0.000000e+00  2.000000e+02
Total Length of Fwd Packets  500000.0  5.295350e+02  2.810966e+02  0.000000e+00        458.0        458.0  4.580000e+02  6.224200e+04
Total Length of Bwd Packets  500000.0  3.785058e+00  4.566315e+02  0.000000e+00          0.0          0.0  0.000000e+00  1.700820e+05
Fwd Packet Length Max        500000.0  2.640513e+02  1.280567e+02  0.000000e+00        229.0        229.0  2.290000e+02  3.029000e+03
Fwd Packet Length Min        500000.0  2.637820e+02  1.274015e+02  0.000000e+00        229.0        229.0  2.290000e+02  1.472000e+03
Fwd Packet Length Mean       500000.0  2.638344e+02  1.273451e+02  0.000000e+00        229.0        229.0  2.290000e+02  1.472000e+03
Fwd Packet Length Std        500000.0  9.042862e-02  5.694519e+00  0.000000e+00          0.0          0.0  0.000000e+00  1.019439e+03
Bwd Packet Length Max        500000.0  6.252080e-01  3.700350e+01  0.000000e+00          0.0          0.0  0.000000e+00  3.413000e+03
Bwd Packet Length Min        500000.0  5.320000e-02  2.550847e+00  0.000000e+00          0.0          0.0  0.000000e+00  3.150000e+02
Bwd Packet Length Mean       500000.0  1.805391e-01  1.020312e+01  0.000000e+00          0.0          0.0  0.000000e+00  1.821130e+03
Bwd Packet Length Std        500000.0  1.778750e-01  1.140376e+01  0.000000e+00          0.0          0.0  0.000000e+00  1.269332e+03
Flow Bytes/s                 499999.0           inf           NaN  0.000000e+00  247000000.0  458000000.0  4.580000e+08           inf
Flow Packets/s               500000.0           inf           NaN  8.482851e-02    1000000.0    2000000.0  2.000000e+06           inf
Flow IAT Mean                500000.0  3.417893e+03  2.043864e+05  0.000000e+00          1.0          1.0  2.000000e+00  1.571799e+07
Flow IAT Std                 500000.0  6.651563e+03  3.690140e+05  0.000000e+00          0.0          0.0  0.000000e+00  2.722435e+07
Flow IAT Max                 500000.0  1.609896e+04  8.320234e+05  0.000000e+00          1.0          1.0  2.000000e+00  5.893515e+07
Flow IAT Min                 500000.0  2.892508e+01  7.031654e+03  0.000000e+00          1.0          1.0  2.000000e+00  3.010079e+06
Fwd IAT Total                500000.0  2.646021e+04  1.432235e+06  0.000000e+00          1.0          1.0  2.000000e+00  1.197083e+08
Fwd IAT Mean                 500000.0  3.651319e+03  2.086084e+05  0.000000e+00          1.0          1.0  2.000000e+00  1.571799e+07
Fwd IAT Std                  500000.0  6.937689e+03  3.799788e+05  0.000000e+00          0.0          0.0  0.000000e+00  2.722435e+07
Fwd IAT Max                  500000.0  1.568589e+04  8.309060e+05  0.000000e+00          1.0          1.0  2.000000e+00  5.901496e+07
Fwd IAT Min                  500000.0  2.674346e+01  7.088246e+03  0.000000e+00          1.0          1.0  2.000000e+00  3.010079e+06
Bwd IAT Total                500000.0  1.507057e+04  1.195021e+06  0.000000e+00          0.0          0.0  0.000000e+00  1.195740e+08
Bwd IAT Mean                 500000.0  6.564234e+02  4.697821e+04  0.000000e+00          0.0          0.0  0.000000e+00  5.817809e+06
Bwd IAT Std                  500000.0  1.562792e+03  1.222580e+05  0.000000e+00          0.0          0.0  0.000000e+00  1.786475e+07
Bwd IAT Max                  500000.0  5.647229e+03  5.014555e+05  0.000000e+00          0.0          0.0  0.000000e+00  5.897597e+07
Bwd IAT Min                  500000.0  3.394000e-03  2.636942e-01  0.000000e+00          0.0          0.0  0.000000e+00  9.100000e+01
Fwd PSH Flags                500000.0  2.000000e-04  1.414074e-02  0.000000e+00          0.0          0.0  0.000000e+00  1.000000e+00
Bwd PSH Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00          0.0          0.0  0.000000e+00  0.000000e+00
Fwd URG Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00          0.0          0.0  0.000000e+00  0.000000e+00
Bwd URG Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00          0.0          0.0  0.000000e+00  0.000000e+00
Fwd Header Length            500000.0 -1.417135e+08  5.311472e+08 -8.501752e+09         16.0         40.0  4.000000e+01  2.944000e+03
Bwd Header Length            500000.0 -1.275233e+04  5.206228e+06 -2.125438e+09          0.0          0.0  0.000000e+00  3.084000e+03
Fwd Packets/s                500000.0  1.588006e+06  6.987223e+05  0.000000e+00    1000000.0    2000000.0  2.000000e+06  4.000000e+06
Bwd Packets/s                500000.0  3.771025e+00  2.417946e+02  0.000000e+00          0.0          0.0  0.000000e+00  3.225806e+04
Min Packet Length            500000.0  2.637805e+02  1.274020e+02  0.000000e+00        229.0        229.0  2.290000e+02  1.472000e+03
Max Packet Length            500000.0  2.644272e+02  1.315634e+02  0.000000e+00        229.0        229.0  2.290000e+02  3.413000e+03
Packet Length Mean           500000.0  2.638912e+02  1.273588e+02  0.000000e+00        229.0        229.0  2.290000e+02  1.501714e+03
Packet Length Std            500000.0  1.793736e-01  9.861414e+00  0.000000e+00          0.0          0.0  0.000000e+00  1.216794e+03
Packet Length Variance       500000.0  9.727947e+01  7.828514e+03  0.000000e+00          0.0          0.0  0.000000e+00  1.480589e+06
FIN Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00          0.0          0.0  0.000000e+00  0.000000e+00
SYN Flag Count               500000.0  4.000000e-06  1.999998e-03  0.000000e+00          0.0          0.0  0.000000e+00  1.000000e+00
RST Flag Count               500000.0  2.000000e-04  1.414074e-02  0.000000e+00          0.0          0.0  0.000000e+00  1.000000e+00
PSH Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00          0.0          0.0  0.000000e+00  0.000000e+00
ACK Flag Count               500000.0  4.300000e-04  2.073200e-02  0.000000e+00          0.0          0.0  0.000000e+00  1.000000e+00
URG Flag Count               500000.0  7.600000e-04  2.755765e-02  0.000000e+00          0.0          0.0  0.000000e+00  1.000000e+00
CWE Flag Count               500000.0  4.660000e-04  2.158202e-02  0.000000e+00          0.0          0.0  0.000000e+00  1.000000e+00
ECE Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00          0.0          0.0  0.000000e+00  0.000000e+00
Down/Up Ratio                500000.0  1.778000e-03  6.117881e-02  0.000000e+00          0.0          0.0  0.000000e+00  1.000000e+01
Average Packet Size          500000.0  3.957169e+02  1.910186e+02  0.000000e+00        343.5        343.5  3.435000e+02  2.208000e+03
Avg Fwd Segment Size         500000.0  2.638344e+02  1.273451e+02  0.000000e+00        229.0        229.0  2.290000e+02  1.472000e+03
Avg Bwd Segment Size         500000.0  1.805391e-01  1.020312e+01  0.000000e+00          0.0          0.0  0.000000e+00  1.821130e+03
Fwd Header Length.1          500000.0 -1.417135e+08  5.311472e+08 -8.501752e+09         16.0         40.0  4.000000e+01  2.944000e+03
Fwd Avg Bytes/Bulk           500000.0  0.000000e+00  0.000000e+00  0.000000e+00          0.0          0.0  0.000000e+00  0.000000e+00
Fwd Avg Packets/Bulk         500000.0  0.000000e+00  0.000000e+00  0.000000e+00          0.0          0.0  0.000000e+00  0.000000e+00
Fwd Avg Bulk Rate            500000.0  0.000000e+00  0.000000e+00  0.000000e+00          0.0          0.0  0.000000e+00  0.000000e+00
Bwd Avg Bytes/Bulk           500000.0  0.000000e+00  0.000000e+00  0.000000e+00          0.0          0.0  0.000000e+00  0.000000e+00
Bwd Avg Packets/Bulk         500000.0  0.000000e+00  0.000000e+00  0.000000e+00          0.0          0.0  0.000000e+00  0.000000e+00
Bwd Avg Bulk Rate            500000.0  0.000000e+00  0.000000e+00  0.000000e+00          0.0          0.0  0.000000e+00  0.000000e+00
Subflow Fwd Packets          500000.0  2.021024e+00  5.851809e+00  1.000000e+00          2.0          2.0  2.000000e+00  4.114000e+03
Subflow Fwd Bytes            500000.0  5.295350e+02  2.810966e+02  0.000000e+00        458.0        458.0  4.580000e+02  6.224200e+04
Subflow Bwd Packets          500000.0  1.228600e-02  7.472912e-01  0.000000e+00          0.0          0.0  0.000000e+00  2.000000e+02
Subflow Bwd Bytes            500000.0  3.785058e+00  4.566315e+02  0.000000e+00          0.0          0.0  0.000000e+00  1.700820e+05
Init_Win_bytes_forward       500000.0  1.407915e+01  7.912740e+02 -1.000000e+00         -1.0         -1.0 -1.000000e+00  6.553500e+04
Init_Win_bytes_backward      500000.0  6.387572e+00  5.417078e+02 -1.000000e+00         -1.0         -1.0 -1.000000e+00  6.553500e+04
act_data_pkt_fwd             500000.0  1.007486e+00  3.421318e-01  0.000000e+00          1.0          1.0  1.000000e+00  7.600000e+01
min_seg_size_forward         500000.0 -7.083445e+07  2.650656e+08 -1.062719e+09          8.0         20.0  2.000000e+01  1.472000e+03
Active Mean                  500000.0  2.363464e+02  3.578923e+04  0.000000e+00          0.0          0.0  0.000000e+00  1.310114e+07
Active Std                   500000.0  5.355240e+01  1.073988e+04  0.000000e+00          0.0          0.0  0.000000e+00  6.062742e+06
Active Max                   500000.0  3.272753e+02  4.640520e+04  0.000000e+00          0.0          0.0  0.000000e+00  1.451355e+07
Active Min                   500000.0  2.057374e+02  3.401770e+04  0.000000e+00          0.0          0.0  0.000000e+00  1.310114e+07
Idle Mean                    500000.0  1.509746e+04  8.203080e+05  0.000000e+00          0.0          0.0  0.000000e+00  5.892960e+07
Idle Std                     500000.0  1.950006e+02  5.368973e+04  0.000000e+00          0.0          0.0  0.000000e+00  2.296634e+07
Idle Max                     500000.0  1.531105e+04  8.299799e+05  0.000000e+00          0.0          0.0  0.000000e+00  5.893515e+07
Idle Min                     500000.0  1.491568e+04  8.163646e+05  0.000000e+00          0.0          0.0  0.000000e+00  5.892960e+07
Inbound                      500000.0  9.981660e-01  4.278598e-02  0.000000e+00          1.0          1.0  1.000000e+00  1.000000e+00
```

## 10. Giá trị không hợp lệ

- NaN trong cột số: **1**
- Giá trị vô cực: **19,516**

## 11. Biểu đồ

Biểu đồ phân bố nhãn: `reports\figures\DrDoS_NetBIOS.png`
