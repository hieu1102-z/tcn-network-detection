# Báo cáo EDA - `DrDoS_MSSQL.csv`

## 1. Kích thước dữ liệu

- File: `data\raw\DrDoS_MSSQL.csv`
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
   Unnamed: 0                               Flow ID   Source IP  Source Port Destination IP  Destination Port  Protocol                   Timestamp  Flow Duration  Total Fwd Packets  Total Backward Packets  Total Length of Fwd Packets  Total Length of Bwd Packets  Fwd Packet Length Max  Fwd Packet Length Min  Fwd Packet Length Mean  Fwd Packet Length Std  Bwd Packet Length Max  Bwd Packet Length Min  Bwd Packet Length Mean  Bwd Packet Length Std  Flow Bytes/s  Flow Packets/s  Flow IAT Mean  Flow IAT Std  Flow IAT Max  Flow IAT Min  Fwd IAT Total  Fwd IAT Mean   Fwd IAT Std  Fwd IAT Max  Fwd IAT Min  Bwd IAT Total   Bwd IAT Mean    Bwd IAT Std  Bwd IAT Max  Bwd IAT Min  Fwd PSH Flags  Bwd PSH Flags  Fwd URG Flags  Bwd URG Flags  Fwd Header Length  Bwd Header Length  Fwd Packets/s  Bwd Packets/s  Min Packet Length  Max Packet Length  Packet Length Mean  Packet Length Std  Packet Length Variance  FIN Flag Count  SYN Flag Count  RST Flag Count  PSH Flag Count  ACK Flag Count  URG Flag Count  CWE Flag Count  ECE Flag Count  Down/Up Ratio  Average Packet Size  Avg Fwd Segment Size  Avg Bwd Segment Size  Fwd Header Length.1  Fwd Avg Bytes/Bulk  Fwd Avg Packets/Bulk  Fwd Avg Bulk Rate  Bwd Avg Bytes/Bulk  Bwd Avg Packets/Bulk  Bwd Avg Bulk Rate  Subflow Fwd Packets  Subflow Fwd Bytes  Subflow Bwd Packets  Subflow Bwd Bytes  Init_Win_bytes_forward  Init_Win_bytes_backward  act_data_pkt_fwd  min_seg_size_forward  Active Mean    Active Std  Active Max  Active Min  Idle Mean   Idle Std   Idle Max   Idle Min SimillarHTTP  Inbound        Label
0         139         172.16.0.5-192.168.50.1-0-0-0  172.16.0.5            0   192.168.50.1                 0         0  2018-12-01 11:32:32.915441      119151083              60959                     462                          0.0                          0.0                    0.0                    0.0                     0.0                    0.0                    0.0                    0.0                     0.0                    0.0  0.000000e+00    5.154884e+02    1939.939482  65221.682111     5975622.0           0.0    119151083.0   1954.642262  65471.192742    5975749.0          0.0    114024380.0  247341.388286  747004.839439    5975722.0          0.0              0              0              0              0                  0                  0   5.116110e+02        3.87743                0.0                0.0                 0.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0                  0.0                   0.0                   0.0                    0                   0                     0                  0                   0                     0                  0                60959                  0                  462                  0                      -1                       -1                 0                     0   16786536.6  2.853681e+07  67834732.0   4024278.0  5975510.0  98.183502  5975622.0  5975358.0            0        1  DrDoS_MSSQL
1       38385  172.16.0.5-192.168.50.1-850-20345-17  172.16.0.5          850   192.168.50.1             20345        17  2018-12-01 11:32:32.915442              1                  2                       0                       2944.0                          0.0                 1472.0                 1472.0                  1472.0                    0.0                    0.0                    0.0                     0.0                    0.0  2.944000e+09    2.000000e+06       1.000000      0.000000           1.0           1.0            1.0      1.000000      0.000000          1.0          1.0            0.0       0.000000       0.000000          0.0          0.0              0              0              0              0                 -2                  0   2.000000e+06        0.00000             1472.0             1472.0              1472.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0               2208.0                1472.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2               2944                    0                  0                      -1                       -1                 1                    -1          0.0  0.000000e+00         0.0         0.0        0.0   0.000000        0.0        0.0            0        1  DrDoS_MSSQL
2       27033  172.16.0.5-192.168.50.1-851-21631-17  172.16.0.5          851   192.168.50.1             21631        17  2018-12-01 11:32:32.915578              1                  2                       0                       2944.0                          0.0                 1472.0                 1472.0                  1472.0                    0.0                    0.0                    0.0                     0.0                    0.0  2.944000e+09    2.000000e+06       1.000000      0.000000           1.0           1.0            1.0      1.000000      0.000000          1.0          1.0            0.0       0.000000       0.000000          0.0          0.0              0              0              0              0                 -2                  0   2.000000e+06        0.00000             1472.0             1472.0              1472.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0               2208.0                1472.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2               2944                    0                  0                      -1                       -1                 1                    -1          0.0  0.000000e+00         0.0         0.0        0.0   0.000000        0.0        0.0            0        1  DrDoS_MSSQL
3       34348  172.16.0.5-192.168.50.1-852-15332-17  172.16.0.5          852   192.168.50.1             15332        17  2018-12-01 11:32:32.915773              2                  2                       0                       2944.0                          0.0                 1472.0                 1472.0                  1472.0                    0.0                    0.0                    0.0                     0.0                    0.0  1.472000e+09    1.000000e+06       2.000000      0.000000           2.0           2.0            2.0      2.000000      0.000000          2.0          2.0            0.0       0.000000       0.000000          0.0          0.0              0              0              0              0                 -2                  0   1.000000e+06        0.00000             1472.0             1472.0              1472.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0               2208.0                1472.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2               2944                    0                  0                      -1                       -1                 1                    -1          0.0  0.000000e+00         0.0         0.0        0.0   0.000000        0.0        0.0            0        1  DrDoS_MSSQL
4       19225  172.16.0.5-192.168.50.1-853-41853-17  172.16.0.5          853   192.168.50.1             41853        17  2018-12-01 11:32:32.916114              2                  2                       0                       2848.0                          0.0                 1424.0                 1424.0                  1424.0                    0.0                    0.0                    0.0                     0.0                    0.0  1.424000e+09    1.000000e+06       2.000000      0.000000           2.0           2.0            2.0      2.000000      0.000000          2.0          2.0            0.0       0.000000       0.000000          0.0          0.0              0              0              0              0                 -2                  0   1.000000e+06        0.00000             1424.0             1424.0              1424.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0               2136.0                1424.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2               2848                    0                  0                      -1                       -1                 1                    -1          0.0  0.000000e+00         0.0         0.0        0.0   0.000000        0.0        0.0            0        1  DrDoS_MSSQL
```

## 5. Giá trị thiếu

```text
Flow Bytes/s    3
```

## 6. Dòng trùng lặp

- Số dòng trùng: **0**

## 7. Phân bố nhãn

Cột nhãn: `Label`

```text
Label
DrDoS_MSSQL    499154
BENIGN            846
```

## 8. Tỷ lệ nhãn

```text
Label
DrDoS_MSSQL    99.83
BENIGN          0.17
```

## 9. Thống kê đặc trưng số

```text
                                count          mean           std           min           25%          50%           75%           max
Unnamed: 0                   500000.0  6.890146e+04  4.292753e+04  0.000000e+00  3.192175e+04      63845.0  1.058620e+05  1.489200e+05
Source Port                  500000.0  3.836787e+04  2.044671e+04  0.000000e+00  2.044400e+04      40082.0  6.059900e+04  6.553200e+04
Destination Port             500000.0  3.275515e+04  1.892680e+04  0.000000e+00  1.641900e+04      32724.5  4.914800e+04  6.553500e+04
Protocol                     500000.0  1.698597e+01  3.984741e-01  0.000000e+00  1.700000e+01         17.0  1.700000e+01  1.700000e+01
Flow Duration                500000.0  2.075828e+04  1.279044e+06  0.000000e+00  1.000000e+00          1.0  1.000000e+00  1.191691e+08
Total Fwd Packets            500000.0  2.204802e+00  9.047060e+01  1.000000e+00  2.000000e+00          2.0  2.000000e+00  6.095900e+04
Total Backward Packets       500000.0  1.231600e-02  1.042673e+00  0.000000e+00  0.000000e+00          0.0  0.000000e+00  4.620000e+02
Total Length of Fwd Packets  500000.0  1.228071e+03  6.010505e+02  0.000000e+00  8.780000e+02       1002.0  1.264000e+03  6.931000e+04
Total Length of Bwd Packets  500000.0  3.950940e+00  5.612213e+02  0.000000e+00  0.000000e+00          0.0  0.000000e+00  2.679200e+05
Fwd Packet Length Max        500000.0  6.129817e+02  2.910887e+02  0.000000e+00  4.390000e+02        501.0  6.320000e+02  3.421000e+03
Fwd Packet Length Min        500000.0  6.127177e+02  2.910760e+02  0.000000e+00  4.390000e+02        500.0  6.320000e+02  1.472000e+03
Fwd Packet Length Mean       500000.0  6.127723e+02  2.909868e+02  0.000000e+00  4.390000e+02        500.0  6.320000e+02  1.472000e+03
Fwd Packet Length Std        500000.0  9.124012e-02  6.022306e+00  0.000000e+00  0.000000e+00          0.0  0.000000e+00  1.094464e+03
Bwd Packet Length Max        500000.0  5.964220e-01  3.673532e+01  0.000000e+00  0.000000e+00          0.0  0.000000e+00  3.413000e+03
Bwd Packet Length Min        500000.0  6.477600e-02  2.736088e+00  0.000000e+00  0.000000e+00          0.0  0.000000e+00  3.150000e+02
Bwd Packet Length Mean       500000.0  1.907825e-01  1.043699e+01  0.000000e+00  0.000000e+00          0.0  0.000000e+00  1.946667e+03
Bwd Packet Length Std        500000.0  1.667078e-01  1.136561e+01  0.000000e+00  0.000000e+00          0.0  0.000000e+00  1.398644e+03
Flow Bytes/s                 499997.0           inf           NaN  0.000000e+00  8.320000e+08  944000000.0  1.250000e+09           inf
Flow Packets/s               500000.0           inf           NaN  4.377227e-02  2.000000e+06    2000000.0  2.000000e+06           inf
Flow IAT Mean                500000.0  2.313348e+03  1.076282e+05  0.000000e+00  1.000000e+00          1.0  1.000000e+00  3.046068e+07
Flow IAT Std                 500000.0  4.595612e+03  2.032395e+05  0.000000e+00  0.000000e+00          0.0  0.000000e+00  5.275945e+07
Flow IAT Max                 500000.0  1.195520e+04  6.256529e+05  0.000000e+00  1.000000e+00          1.0  1.000000e+00  9.138204e+07
Flow IAT Min                 500000.0  1.353814e+01  3.723132e+03  0.000000e+00  1.000000e+00          1.0  1.000000e+00  2.275869e+06
Fwd IAT Total                500000.0  2.035201e+04  1.277967e+06  0.000000e+00  1.000000e+00          1.0  1.000000e+00  1.191691e+08
Fwd IAT Mean                 500000.0  2.470802e+03  1.125788e+05  0.000000e+00  1.000000e+00          1.0  1.000000e+00  3.046068e+07
Fwd IAT Std                  500000.0  4.868532e+03  2.212331e+05  0.000000e+00  0.000000e+00          0.0  0.000000e+00  5.275945e+07
Fwd IAT Max                  500000.0  1.168698e+04  6.250895e+05  0.000000e+00  1.000000e+00          1.0  1.000000e+00  9.138204e+07
Fwd IAT Min                  500000.0  1.192748e+01  3.710765e+03  0.000000e+00  1.000000e+00          1.0  1.000000e+00  2.275869e+06
Bwd IAT Total                500000.0  1.257196e+04  1.152211e+06  0.000000e+00  0.000000e+00          0.0  0.000000e+00  1.190757e+08
Bwd IAT Mean                 500000.0  4.500662e+02  4.093193e+04  0.000000e+00  0.000000e+00          0.0  0.000000e+00  7.921726e+06
Bwd IAT Std                  500000.0  1.359792e+03  1.310100e+05  0.000000e+00  0.000000e+00          0.0  0.000000e+00  2.034943e+07
Bwd IAT Max                  500000.0  5.288752e+03  5.226068e+05  0.000000e+00  0.000000e+00          0.0  0.000000e+00  5.901989e+07
Bwd IAT Min                  500000.0  3.540000e-03  2.043320e-01  0.000000e+00  0.000000e+00          0.0  0.000000e+00  5.100000e+01
Fwd PSH Flags                500000.0  2.440000e-04  1.561861e-02  0.000000e+00  0.000000e+00          0.0  0.000000e+00  1.000000e+00
Bwd PSH Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0.0  0.000000e+00  0.000000e+00
Fwd URG Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0.0  0.000000e+00  0.000000e+00
Bwd URG Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0.0  0.000000e+00  0.000000e+00
Fwd Header Length            500000.0 -1.593631e+08  5.595750e+08 -4.250876e+09 -2.000000e+00          0.0  3.200000e+01  5.048000e+03
Bwd Header Length            500000.0 -1.275238e+04  5.206228e+06 -2.125438e+09  0.000000e+00          0.0  0.000000e+00  5.524000e+03
Fwd Packets/s                500000.0  1.668943e+06  6.634828e+05  0.000000e+00  2.000000e+06    2000000.0  2.000000e+06  3.000000e+06
Bwd Packets/s                500000.0  9.918216e+00  2.245346e+03  0.000000e+00  0.000000e+00          0.0  0.000000e+00  1.000000e+06
Min Packet Length            500000.0  6.127174e+02  2.910766e+02  0.000000e+00  4.390000e+02        500.0  6.320000e+02  1.472000e+03
Max Packet Length            500000.0  6.133541e+02  2.922384e+02  0.000000e+00  4.390000e+02        501.0  6.320000e+02  3.421000e+03
Packet Length Mean           500000.0  6.128334e+02  2.909220e+02  0.000000e+00  4.390000e+02        500.0  6.320000e+02  1.668571e+03
Packet Length Std            500000.0  1.803000e-01  1.002625e+01  0.000000e+00  0.000000e+00          0.0  0.000000e+00  1.193935e+03
Packet Length Variance       500000.0  1.005580e+02  7.980253e+03  0.000000e+00  0.000000e+00          0.0  0.000000e+00  1.425482e+06
FIN Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0.0  0.000000e+00  0.000000e+00
SYN Flag Count               500000.0  6.000000e-06  2.449485e-03  0.000000e+00  0.000000e+00          0.0  0.000000e+00  1.000000e+00
RST Flag Count               500000.0  2.440000e-04  1.561861e-02  0.000000e+00  0.000000e+00          0.0  0.000000e+00  1.000000e+00
PSH Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0.0  0.000000e+00  0.000000e+00
ACK Flag Count               500000.0  4.220000e-04  2.053832e-02  0.000000e+00  0.000000e+00          0.0  0.000000e+00  1.000000e+00
URG Flag Count               500000.0  7.820000e-04  2.795335e-02  0.000000e+00  0.000000e+00          0.0  0.000000e+00  1.000000e+00
CWE Flag Count               500000.0  4.320000e-04  2.078014e-02  0.000000e+00  0.000000e+00          0.0  0.000000e+00  1.000000e+00
ECE Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0.0  0.000000e+00  0.000000e+00
Down/Up Ratio                500000.0  1.848000e-03  5.953648e-02  0.000000e+00  0.000000e+00          0.0  0.000000e+00  8.000000e+00
Average Packet Size          500000.0  9.190298e+02  4.363670e+02  0.000000e+00  6.585000e+02        750.0  9.480000e+02  2.208000e+03
Avg Fwd Segment Size         500000.0  6.127723e+02  2.909868e+02  0.000000e+00  4.390000e+02        500.0  6.320000e+02  1.472000e+03
Avg Bwd Segment Size         500000.0  1.907825e-01  1.043699e+01  0.000000e+00  0.000000e+00          0.0  0.000000e+00  1.946667e+03
Fwd Header Length.1          500000.0 -1.593631e+08  5.595750e+08 -4.250876e+09 -2.000000e+00          0.0  3.200000e+01  5.048000e+03
Fwd Avg Bytes/Bulk           500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0.0  0.000000e+00  0.000000e+00
Fwd Avg Packets/Bulk         500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0.0  0.000000e+00  0.000000e+00
Fwd Avg Bulk Rate            500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0.0  0.000000e+00  0.000000e+00
Bwd Avg Bytes/Bulk           500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0.0  0.000000e+00  0.000000e+00
Bwd Avg Packets/Bulk         500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0.0  0.000000e+00  0.000000e+00
Bwd Avg Bulk Rate            500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0.0  0.000000e+00  0.000000e+00
Subflow Fwd Packets          500000.0  2.204802e+00  9.047060e+01  1.000000e+00  2.000000e+00          2.0  2.000000e+00  6.095900e+04
Subflow Fwd Bytes            500000.0  1.228071e+03  6.010505e+02  0.000000e+00  8.780000e+02       1002.0  1.264000e+03  6.931000e+04
Subflow Bwd Packets          500000.0  1.231600e-02  1.042673e+00  0.000000e+00  0.000000e+00          0.0  0.000000e+00  4.620000e+02
Subflow Bwd Bytes            500000.0  3.950940e+00  5.612213e+02  0.000000e+00  0.000000e+00          0.0  0.000000e+00  2.679200e+05
Init_Win_bytes_forward       500000.0  1.568176e+01  9.151811e+02 -1.000000e+00 -1.000000e+00         -1.0 -1.000000e+00  6.553500e+04
Init_Win_bytes_backward      500000.0  6.019926e+00  4.870854e+02 -1.000000e+00 -1.000000e+00         -1.0 -1.000000e+00  6.363900e+04
act_data_pkt_fwd             500000.0  1.004994e+00  3.105113e-01  0.000000e+00  1.000000e+00          1.0  1.000000e+00  8.600000e+01
min_seg_size_forward         500000.0 -7.985689e+07  2.801581e+08 -1.062719e+09 -1.000000e+00          0.0  1.400000e+01  1.480000e+03
Active Mean                  500000.0  1.568039e+02  3.343918e+04  0.000000e+00  0.000000e+00          0.0  0.000000e+00  1.678654e+07
Active Std                   500000.0  1.095712e+02  4.230913e+04  0.000000e+00  0.000000e+00          0.0  0.000000e+00  2.853681e+07
Active Max                   500000.0  3.288609e+02  1.048228e+05  0.000000e+00  0.000000e+00          0.0  0.000000e+00  6.783473e+07
Active Min                   500000.0  9.501484e+01  1.851513e+04  0.000000e+00  0.000000e+00          0.0  0.000000e+00  6.340354e+06
Idle Mean                    500000.0  1.003283e+04  6.002225e+05  0.000000e+00  0.000000e+00          0.0  0.000000e+00  9.138204e+07
Idle Std                     500000.0  2.435725e+02  7.615169e+04  0.000000e+00  0.000000e+00          0.0  0.000000e+00  4.209233e+07
Idle Max                     500000.0  1.027737e+04  6.193761e+05  0.000000e+00  0.000000e+00          0.0  0.000000e+00  9.138204e+07
Idle Min                     500000.0  9.811190e+03  5.905136e+05  0.000000e+00  0.000000e+00          0.0  0.000000e+00  9.138204e+07
Inbound                      500000.0  9.983200e-01  4.095340e-02  0.000000e+00  1.000000e+00          1.0  1.000000e+00  1.000000e+00
```

## 10. Giá trị không hợp lệ

- NaN trong cột số: **3**
- Giá trị vô cực: **32,022**

## 11. Biểu đồ

Biểu đồ phân bố nhãn: `reports\figures\DrDoS_MSSQL.png`
