# Báo cáo EDA - `DrDoS_SNMP.csv`

## 1. Kích thước dữ liệu

- File: `data\raw\DrDoS_SNMP.csv`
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
   Unnamed: 0                               Flow ID   Source IP  Source Port Destination IP  Destination Port  Protocol                   Timestamp  Flow Duration  Total Fwd Packets  Total Backward Packets  Total Length of Fwd Packets  Total Length of Bwd Packets  Fwd Packet Length Max  Fwd Packet Length Min  Fwd Packet Length Mean  Fwd Packet Length Std  Bwd Packet Length Max  Bwd Packet Length Min  Bwd Packet Length Mean  Bwd Packet Length Std  Flow Bytes/s  Flow Packets/s  Flow IAT Mean  Flow IAT Std  Flow IAT Max  Flow IAT Min  Fwd IAT Total  Fwd IAT Mean  Fwd IAT Std  Fwd IAT Max  Fwd IAT Min  Bwd IAT Total  Bwd IAT Mean  Bwd IAT Std  Bwd IAT Max  Bwd IAT Min  Fwd PSH Flags  Bwd PSH Flags  Fwd URG Flags  Bwd URG Flags  Fwd Header Length  Bwd Header Length  Fwd Packets/s  Bwd Packets/s  Min Packet Length  Max Packet Length  Packet Length Mean  Packet Length Std  Packet Length Variance  FIN Flag Count  SYN Flag Count  RST Flag Count  PSH Flag Count  ACK Flag Count  URG Flag Count  CWE Flag Count  ECE Flag Count  Down/Up Ratio  Average Packet Size  Avg Fwd Segment Size  Avg Bwd Segment Size  Fwd Header Length.1  Fwd Avg Bytes/Bulk  Fwd Avg Packets/Bulk  Fwd Avg Bulk Rate  Bwd Avg Bytes/Bulk  Bwd Avg Packets/Bulk  Bwd Avg Bulk Rate  Subflow Fwd Packets  Subflow Fwd Bytes  Subflow Bwd Packets  Subflow Bwd Bytes  Init_Win_bytes_forward  Init_Win_bytes_backward  act_data_pkt_fwd  min_seg_size_forward  Active Mean  Active Std  Active Max  Active Min  Idle Mean  Idle Std  Idle Max  Idle Min SimillarHTTP  Inbound       Label
0      109857  172.16.0.5-192.168.50.1-528-47330-17  172.16.0.5          528   192.168.50.1             47330        17  2018-12-01 12:00:13.902782              2                  2                       0                        458.0                          0.0                  229.0                  229.0                   229.0                    0.0                    0.0                    0.0                     0.0                    0.0   229000000.0       1000000.0            2.0           0.0           2.0           2.0            2.0           2.0          0.0          2.0          2.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 -2                  0      1000000.0            0.0              229.0              229.0               229.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0                343.5                 229.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2                458                    0                  0                      -1                       -1                 1                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_SNMP
1      238192  172.16.0.5-192.168.50.1-529-26888-17  172.16.0.5          529   192.168.50.1             26888        17  2018-12-01 12:00:13.902785              1                  2                       0                        458.0                          0.0                  229.0                  229.0                   229.0                    0.0                    0.0                    0.0                     0.0                    0.0   458000000.0       2000000.0            1.0           0.0           1.0           1.0            1.0           1.0          0.0          1.0          1.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 -2                  0      2000000.0            0.0              229.0              229.0               229.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0                343.5                 229.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2                458                    0                  0                      -1                       -1                 1                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_SNMP
2       82963   172.16.0.5-192.168.50.1-530-3723-17  172.16.0.5          530   192.168.50.1              3723        17  2018-12-01 12:00:13.903230              1                  2                       0                        458.0                          0.0                  229.0                  229.0                   229.0                    0.0                    0.0                    0.0                     0.0                    0.0   458000000.0       2000000.0            1.0           0.0           1.0           1.0            1.0           1.0          0.0          1.0          1.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 -2                  0      2000000.0            0.0              229.0              229.0               229.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0                343.5                 229.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2                458                    0                  0                      -1                       -1                 1                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_SNMP
3      205787  172.16.0.5-192.168.50.1-531-38862-17  172.16.0.5          531   192.168.50.1             38862        17  2018-12-01 12:00:13.903311              1                  2                       0                        458.0                          0.0                  229.0                  229.0                   229.0                    0.0                    0.0                    0.0                     0.0                    0.0   458000000.0       2000000.0            1.0           0.0           1.0           1.0            1.0           1.0          0.0          1.0          1.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 -2                  0      2000000.0            0.0              229.0              229.0               229.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0                343.5                 229.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2                458                    0                  0                      -1                       -1                 1                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_SNMP
4       83411  172.16.0.5-192.168.50.1-532-35383-17  172.16.0.5          532   192.168.50.1             35383        17  2018-12-01 12:00:13.903490              1                  2                       0                        458.0                          0.0                  229.0                  229.0                   229.0                    0.0                    0.0                    0.0                     0.0                    0.0   458000000.0       2000000.0            1.0           0.0           1.0           1.0            1.0           1.0          0.0          1.0          1.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 -2                  0      2000000.0            0.0              229.0              229.0               229.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0                343.5                 229.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2                458                    0                  0                      -1                       -1                 1                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_SNMP
```

## 5. Giá trị thiếu

```text
Không phát hiện giá trị thiếu.
```

## 6. Dòng trùng lặp

- Số dòng trùng: **0**

## 7. Phân bố nhãn

Cột nhãn: `Label`

```text
Label
DrDoS_SNMP    499499
BENIGN           501
```

## 8. Tỷ lệ nhãn

```text
Label
DrDoS_SNMP    99.9
BENIGN         0.1
```

## 9. Thống kê đặc trưng số

```text
                                count          mean           std           min           25%           50%           75%           max
Unnamed: 0                   500000.0  7.756638e+04  7.138430e+04  0.000000e+00  2.376675e+04  4.752150e+04  1.260252e+05  2.510250e+05
Source Port                  500000.0  8.340404e+02  2.111675e+03  0.000000e+00  6.480000e+02  7.020000e+02  8.630000e+02  6.549600e+04
Destination Port             500000.0  3.278227e+04  1.894148e+04  0.000000e+00  1.639100e+04  3.281950e+04  4.916725e+04  6.553500e+04
Protocol                     500000.0  1.698171e+01  4.564647e-01  0.000000e+00  1.700000e+01  1.700000e+01  1.700000e+01  1.700000e+01
Flow Duration                500000.0  3.199330e+04  1.771297e+06  0.000000e+00  1.000000e+00  2.000000e+00  2.000000e+00  1.200000e+08
Total Fwd Packets            500000.0  2.984560e+00  2.916136e+02  1.000000e+00  2.000000e+00  2.000000e+00  2.000000e+00  9.210400e+04
Total Backward Packets       500000.0  1.282000e-02  9.237561e-01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  2.250000e+02
Total Length of Fwd Packets  500000.0  1.756683e+03  1.223552e+03  0.000000e+00  4.580000e+02  2.688000e+03  2.944000e+03  6.781000e+04
Total Length of Bwd Packets  500000.0  3.005372e+00  4.982022e+02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  2.967540e+05
Fwd Packet Length Max        500000.0  8.771315e+02  6.070563e+02  0.000000e+00  2.290000e+02  1.343000e+03  1.472000e+03  3.079000e+03
Fwd Packet Length Min        500000.0  8.769080e+02  6.072236e+02  0.000000e+00  2.290000e+02  1.343000e+03  1.472000e+03  1.472000e+03
Fwd Packet Length Mean       500000.0  8.769552e+02  6.071624e+02  0.000000e+00  2.290000e+02  1.343000e+03  1.472000e+03  1.472000e+03
Fwd Packet Length Std        500000.0  8.041605e-02  4.588518e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.045099e+03
Bwd Packet Length Max        500000.0  5.370460e-01  3.090561e+01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  3.549000e+03
Bwd Packet Length Min        500000.0  3.457000e-02  2.149465e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  3.150000e+02
Bwd Packet Length Mean       500000.0  1.689413e-01  9.868552e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  2.246154e+03
Bwd Packet Length Std        500000.0  1.846271e-01  1.087325e+01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.413697e+03
Flow Bytes/s                 500000.0           inf           NaN  0.000000e+00  4.580000e+08  1.307000e+09  1.472000e+09           inf
Flow Packets/s               500000.0           inf           NaN  4.465229e-02  1.000000e+06  1.000000e+06  2.000000e+06           inf
Flow IAT Mean                500000.0  1.805420e+03  1.179650e+05  0.000000e+00  1.000000e+00  2.000000e+00  2.000000e+00  2.986036e+07
Flow IAT Std                 500000.0  3.607600e+03  2.301866e+05  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  5.171950e+07
Flow IAT Max                 500000.0  1.172524e+04  7.372932e+05  0.000000e+00  1.000000e+00  2.000000e+00  2.000000e+00  1.199379e+08
Flow IAT Min                 500000.0  2.234317e+01  5.558321e+03  0.000000e+00  1.000000e+00  2.000000e+00  2.000000e+00  2.392800e+06
Fwd IAT Total                500000.0  3.075105e+04  1.759037e+06  0.000000e+00  1.000000e+00  2.000000e+00  2.000000e+00  1.200000e+08
Fwd IAT Mean                 500000.0  1.997906e+03  1.243546e+05  0.000000e+00  1.000000e+00  2.000000e+00  2.000000e+00  2.816640e+07
Fwd IAT Std                  500000.0  3.761524e+03  2.478298e+05  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  4.878564e+07
Fwd IAT Max                  500000.0  1.070228e+04  7.112856e+05  0.000000e+00  1.000000e+00  2.000000e+00  2.000000e+00  1.199379e+08
Fwd IAT Min                  500000.0  2.166493e+01  5.585550e+03  0.000000e+00  1.000000e+00  2.000000e+00  2.000000e+00  2.392800e+06
Bwd IAT Total                500000.0  1.250677e+04  1.050373e+06  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.199999e+08
Bwd IAT Mean                 500000.0  9.250086e+02  1.040635e+05  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  4.479045e+07
Bwd IAT Std                  500000.0  2.111758e+03  2.058556e+05  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  6.334326e+07
Bwd IAT Max                  500000.0  6.071455e+03  5.426154e+05  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  8.958090e+07
Bwd IAT Min                  500000.0  3.530000e-03  2.240661e-01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  9.200000e+01
Fwd PSH Flags                500000.0  1.880000e-04  1.371003e-02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00
Bwd PSH Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Fwd URG Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Bwd URG Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Fwd Header Length            500000.0 -7.781213e+07  3.989362e+08 -4.250876e+09  0.000000e+00  0.000000e+00  4.000000e+01  5.888000e+03
Bwd Header Length            500000.0  2.737280e-01  1.431322e+01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  4.524000e+03
Fwd Packets/s                500000.0  1.367862e+06  6.459600e+05  0.000000e+00  1.000000e+06  1.000000e+06  2.000000e+06  3.000000e+06
Bwd Packets/s                500000.0  1.149149e+01  2.042898e+03  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+06
Min Packet Length            500000.0  8.769077e+02  6.072241e+02  0.000000e+00  2.290000e+02  1.343000e+03  1.472000e+03  1.472000e+03
Max Packet Length            500000.0  8.774540e+02  6.072479e+02  0.000000e+00  2.290000e+02  1.343000e+03  1.472000e+03  3.549000e+03
Packet Length Mean           500000.0  8.770063e+02  6.071119e+02  0.000000e+00  2.290000e+02  1.343000e+03  1.472000e+03  1.717647e+03
Packet Length Std            500000.0  1.646285e-01  9.017096e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.388468e+03
Packet Length Variance       500000.0  8.133497e+01  7.385125e+03  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.927844e+06
FIN Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
SYN Flag Count               500000.0  4.000000e-06  1.999998e-03  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00
RST Flag Count               500000.0  1.880000e-04  1.371003e-02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00
PSH Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
ACK Flag Count               500000.0  4.900000e-04  2.213054e-02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00
URG Flag Count               500000.0  1.058000e-03  3.250973e-02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00
CWE Flag Count               500000.0  8.000000e-04  2.827298e-02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00
ECE Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Down/Up Ratio                500000.0  1.930000e-03  6.094491e-02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  6.000000e+00
Average Packet Size          500000.0  1.315322e+03  9.106766e+02  0.000000e+00  3.435000e+02  2.013000e+03  2.208000e+03  2.208000e+03
Avg Fwd Segment Size         500000.0  8.769552e+02  6.071624e+02  0.000000e+00  2.290000e+02  1.343000e+03  1.472000e+03  1.472000e+03
Avg Bwd Segment Size         500000.0  1.689413e-01  9.868552e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  2.246154e+03
Fwd Header Length.1          500000.0 -7.781213e+07  3.989362e+08 -4.250876e+09  0.000000e+00  0.000000e+00  4.000000e+01  5.888000e+03
Fwd Avg Bytes/Bulk           500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Fwd Avg Packets/Bulk         500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Fwd Avg Bulk Rate            500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Bwd Avg Bytes/Bulk           500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Bwd Avg Packets/Bulk         500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Bwd Avg Bulk Rate            500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Subflow Fwd Packets          500000.0  2.984560e+00  2.916136e+02  1.000000e+00  2.000000e+00  2.000000e+00  2.000000e+00  9.210400e+04
Subflow Fwd Bytes            500000.0  1.756683e+03  1.223552e+03  0.000000e+00  4.580000e+02  2.688000e+03  2.944000e+03  6.781000e+04
Subflow Bwd Packets          500000.0  1.282000e-02  9.237561e-01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  2.250000e+02
Subflow Bwd Bytes            500000.0  3.005372e+00  4.982022e+02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  2.967540e+05
Init_Win_bytes_forward       500000.0  2.234876e+01  1.158292e+03 -1.000000e+00 -1.000000e+00 -1.000000e+00 -1.000000e+00  6.553500e+04
Init_Win_bytes_backward      500000.0  3.042756e+00  3.756137e+02 -1.000000e+00 -1.000000e+00 -1.000000e+00 -1.000000e+00  6.391900e+04
act_data_pkt_fwd             500000.0  1.006476e+00  3.205531e-01  0.000000e+00  1.000000e+00  1.000000e+00  1.000000e+00  6.200000e+01
min_seg_size_forward         500000.0 -3.903572e+07  1.999009e+08 -1.062719e+09  0.000000e+00  0.000000e+00  2.000000e+01  1.472000e+03
Active Mean                  500000.0  2.285250e+02  3.647202e+04  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.605015e+07
Active Std                   500000.0  7.650140e+01  1.802562e+04  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  6.542969e+06
Active Max                   500000.0  3.540497e+02  6.106674e+04  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  2.402423e+07
Active Min                   500000.0  1.840512e+02  3.281613e+04  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.605015e+07
Idle Mean                    500000.0  7.818769e+03  5.788593e+05  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.192194e+08
Idle Std                     500000.0  7.228672e+02  9.649104e+04  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  3.735780e+07
Idle Max                     500000.0  8.684579e+03  6.209419e+05  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.192194e+08
Idle Min                     500000.0  7.121075e+03  5.560888e+05  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.192194e+08
Inbound                      500000.0  9.982060e-01  4.231767e-02  0.000000e+00  1.000000e+00  1.000000e+00  1.000000e+00  1.000000e+00
```

## 10. Giá trị không hợp lệ

- NaN trong cột số: **0**
- Giá trị vô cực: **8,430**

## 11. Biểu đồ

Biểu đồ phân bố nhãn: `reports\figures\DrDoS_SNMP.png`
