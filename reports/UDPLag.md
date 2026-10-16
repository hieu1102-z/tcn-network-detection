# Báo cáo EDA - `UDPLag.csv`

## 1. Kích thước dữ liệu

- File: `data\raw\UDPLag.csv`
- Số dòng: **370,605**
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
   Unnamed: 0                                 Flow ID   Source IP  Source Port Destination IP  Destination Port  Protocol                   Timestamp  Flow Duration  Total Fwd Packets  Total Backward Packets  Total Length of Fwd Packets  Total Length of Bwd Packets  Fwd Packet Length Max  Fwd Packet Length Min  Fwd Packet Length Mean  Fwd Packet Length Std  Bwd Packet Length Max  Bwd Packet Length Min  Bwd Packet Length Mean  Bwd Packet Length Std  Flow Bytes/s  Flow Packets/s  Flow IAT Mean  Flow IAT Std  Flow IAT Max  Flow IAT Min  Fwd IAT Total  Fwd IAT Mean  Fwd IAT Std  Fwd IAT Max  Fwd IAT Min  Bwd IAT Total  Bwd IAT Mean  Bwd IAT Std  Bwd IAT Max  Bwd IAT Min  Fwd PSH Flags  Bwd PSH Flags  Fwd URG Flags  Bwd URG Flags  Fwd Header Length  Bwd Header Length  Fwd Packets/s  Bwd Packets/s  Min Packet Length  Max Packet Length  Packet Length Mean  Packet Length Std  Packet Length Variance  FIN Flag Count  SYN Flag Count  RST Flag Count  PSH Flag Count  ACK Flag Count  URG Flag Count  CWE Flag Count  ECE Flag Count  Down/Up Ratio  Average Packet Size  Avg Fwd Segment Size  Avg Bwd Segment Size  Fwd Header Length.1  Fwd Avg Bytes/Bulk  Fwd Avg Packets/Bulk  Fwd Avg Bulk Rate  Bwd Avg Bytes/Bulk  Bwd Avg Packets/Bulk  Bwd Avg Bulk Rate  Subflow Fwd Packets  Subflow Fwd Bytes  Subflow Bwd Packets  Subflow Bwd Bytes  Init_Win_bytes_forward  Init_Win_bytes_backward  act_data_pkt_fwd  min_seg_size_forward  Active Mean  Active Std  Active Max  Active Min  Idle Mean  Idle Std  Idle Max  Idle Min SimillarHTTP  Inbound    Label
0      186059   172.16.0.5-192.168.50.1-58445-4463-17  172.16.0.5        58445   192.168.50.1              4463        17  2018-12-01 13:04:45.928673              1                  2                       0                        766.0                          0.0                  383.0                  383.0                   383.0                    0.0                    0.0                    0.0                     0.0                    0.0   766000000.0       2000000.0            1.0           0.0           1.0           1.0            1.0           1.0          0.0          1.0          1.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 -2                  0      2000000.0            0.0              383.0              383.0               383.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0                574.5                 383.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2                766                    0                  0                      -1                       -1                 1                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  UDP-lag
1      135692   172.16.0.5-192.168.50.1-36908-9914-17  172.16.0.5        36908   192.168.50.1              9914        17  2018-12-01 13:04:45.928913              1                  2                       0                        778.0                          0.0                  389.0                  389.0                   389.0                    0.0                    0.0                    0.0                     0.0                    0.0   778000000.0       2000000.0            1.0           0.0           1.0           1.0            1.0           1.0          0.0          1.0          1.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 -2                  0      2000000.0            0.0              389.0              389.0               389.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0                583.5                 389.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2                778                    0                  0                      -1                       -1                 1                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  UDP-lag
2       33822  172.16.0.5-192.168.50.1-41727-32361-17  172.16.0.5        41727   192.168.50.1             32361        17  2018-12-01 13:04:45.928915              2                  2                       0                        750.0                          0.0                  375.0                  375.0                   375.0                    0.0                    0.0                    0.0                     0.0                    0.0   375000000.0       1000000.0            2.0           0.0           2.0           2.0            2.0           2.0          0.0          2.0          2.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 -2                  0      1000000.0            0.0              375.0              375.0               375.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0                562.5                 375.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2                750                    0                  0                      -1                       -1                 1                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  UDP-lag
3       24498   172.16.0.5-192.168.50.1-55447-5691-17  172.16.0.5        55447   192.168.50.1              5691        17  2018-12-01 13:04:45.929024              2                  2                       0                        738.0                          0.0                  369.0                  369.0                   369.0                    0.0                    0.0                    0.0                     0.0                    0.0   369000000.0       1000000.0            2.0           0.0           2.0           2.0            2.0           2.0          0.0          2.0          2.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 -2                  0      1000000.0            0.0              369.0              369.0               369.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0                553.5                 369.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2                738                    0                  0                      -1                       -1                 1                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  UDP-lag
4      117372  172.16.0.5-192.168.50.1-58794-56335-17  172.16.0.5        58794   192.168.50.1             56335        17  2018-12-01 13:04:45.929096              1                  2                       0                        750.0                          0.0                  375.0                  375.0                   375.0                    0.0                    0.0                    0.0                     0.0                    0.0   750000000.0       2000000.0            1.0           0.0           1.0           1.0            1.0           1.0          0.0          1.0          1.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 -2                  0      2000000.0            0.0              375.0              375.0               375.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0                562.5                 375.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2                750                    0                  0                      -1                       -1                 1                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  UDP-lag
```

## 5. Giá trị thiếu

```text
Flow Bytes/s    36132
```

## 6. Dòng trùng lặp

- Số dòng trùng: **0**

## 7. Phân bố nhãn

Cột nhãn: `Label`

```text
Label
UDP-lag    366461
BENIGN       3705
WebDDoS       439
```

## 8. Tỷ lệ nhãn

```text
Label
UDP-lag    98.88
BENIGN       1.0
WebDDoS     0.12
```

## 9. Thống kê đặc trưng số

```text
                                count          mean           std           min           25%           50%           75%           max
Unnamed: 0                   370605.0  1.853020e+05  1.069846e+05  0.000000e+00  92651.000000  1.853020e+05  2.779530e+05  3.706040e+05
Source Port                  370605.0  3.835924e+04  1.781379e+04  0.000000e+00  23937.000000  3.986700e+04  5.381200e+04  6.553200e+04
Destination Port             370605.0  3.265027e+04  1.908144e+04  0.000000e+00  16158.000000  3.272000e+04  4.921100e+04  6.553500e+04
Protocol                     370605.0  7.502648e+00  3.779511e+00  0.000000e+00      6.000000  6.000000e+00  6.000000e+00  1.700000e+01
Flow Duration                370605.0  5.266594e+06  1.250077e+07  0.000000e+00      1.000000  1.000000e+00  1.160000e+02  1.200000e+08
Total Fwd Packets            370605.0  2.966814e+00  2.318471e+01  1.000000e+00      2.000000  2.000000e+00  2.000000e+00  8.456000e+03
Total Backward Packets       370605.0  3.313393e-01  2.459441e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  4.210000e+02
Total Length of Fwd Packets  370605.0  2.008741e+02  6.903242e+02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  6.775000e+04
Total Length of Bwd Packets  370605.0  3.132089e+01  1.980049e+03  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  6.700160e+05
Fwd Packet Length Max        370605.0  6.862216e+01  2.144489e+02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  3.087000e+03
Fwd Packet Length Min        370605.0  6.371142e+01  2.059388e+02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.715000e+03
Fwd Packet Length Mean       370605.0  6.550631e+01  2.080107e+02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  2.595556e+03
Fwd Packet Length Std        370605.0  2.291356e+00  1.562060e+01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.168848e+03
Bwd Packet Length Max        370605.0  4.207061e+00  9.232225e+01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  3.500000e+03
Bwd Packet Length Min        370605.0  7.580389e-01  1.525285e+01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  5.200000e+02
Bwd Packet Length Mean       370605.0  1.580437e+00  3.016794e+01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.946667e+03
Bwd Packet Length Std        370605.0  1.096410e+00  2.889805e+01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.469592e+03
Flow Bytes/s                 334473.0           inf           NaN  0.000000e+00      0.000000  0.000000e+00  0.000000e+00           inf
Flow Packets/s               370605.0           inf           NaN  7.766461e-02  33333.333333  2.000000e+06  2.000000e+06           inf
Flow IAT Mean                370605.0  1.021206e+06  2.403592e+06  0.000000e+00      1.000000  1.000000e+00  5.100000e+01  1.591440e+07
Flow IAT Std                 370605.0  1.619774e+06  3.842401e+06  0.000000e+00      0.000000  0.000000e+00  6.350853e+01  3.596198e+07
Flow IAT Max                 370605.0  3.320899e+06  7.789039e+06  0.000000e+00      1.000000  1.000000e+00  1.110000e+02  9.514679e+07
Flow IAT Min                 370605.0  7.535532e+01  1.372805e+04  0.000000e+00      1.000000  1.000000e+00  1.000000e+00  6.369775e+06
Fwd IAT Total                370605.0  5.261243e+06  1.249984e+07  0.000000e+00      1.000000  1.000000e+00  5.000000e+01  1.200000e+08
Fwd IAT Mean                 370605.0  1.101586e+06  2.548953e+06  0.000000e+00      1.000000  1.000000e+00  5.000000e+01  2.396223e+07
Fwd IAT Std                  370605.0  1.674192e+06  3.960629e+06  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  4.150379e+07
Fwd IAT Max                  370605.0  3.318063e+06  7.789260e+06  0.000000e+00      1.000000  1.000000e+00  5.000000e+01  9.514679e+07
Fwd IAT Min                  370605.0  7.564309e+01  1.549773e+04  0.000000e+00      1.000000  1.000000e+00  1.000000e+00  6.369775e+06
Bwd IAT Total                370605.0  2.107097e+05  3.640221e+06  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.200000e+08
Bwd IAT Mean                 370605.0  3.792434e+04  5.409408e+05  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  2.396215e+07
Bwd IAT Std                  370605.0  6.931042e+04  9.765968e+05  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  4.150365e+07
Bwd IAT Max                  370605.0  1.446798e+05  2.137359e+06  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  7.188644e+07
Bwd IAT Min                  370605.0  5.597010e-01  4.623708e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.870000e+02
Fwd PSH Flags                370605.0  1.173756e-03  3.424006e-02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.000000e+00
Bwd PSH Flags                370605.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Fwd URG Flags                370605.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Bwd URG Flags                370605.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Fwd Header Length            370605.0 -9.147349e+06  1.720933e+08 -2.125438e+10     40.000000  4.000000e+01  4.000000e+01  7.192000e+03
Bwd Header Length            370605.0  6.850971e+00  4.776244e+01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  8.444000e+03
Fwd Packets/s                370605.0  9.525507e+05  9.692583e+05  0.000000e+00      0.274296  6.666667e+05  2.000000e+06  3.000000e+06
Bwd Packets/s                370605.0  1.967976e+03  1.440266e+04  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  2.000000e+06
Min Packet Length            370605.0  6.305427e+01  2.029658e+02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.472000e+03
Max Packet Length            370605.0  7.100372e+01  2.293933e+02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  3.500000e+03
Packet Length Mean           370605.0  6.537189e+01  2.065528e+02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  2.294286e+03
Packet Length Std            370605.0  3.157954e+00  2.933321e+01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.416667e+03
Packet Length Variance       370605.0  8.704077e+02  2.205301e+04  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  2.006945e+06
FIN Flag Count               370605.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
SYN Flag Count               370605.0  1.322162e-04  1.149779e-02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.000000e+00
RST Flag Count               370605.0  1.173756e-03  3.424006e-02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.000000e+00
PSH Flag Count               370605.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
ACK Flag Count               370605.0  8.581158e-01  3.489318e-01  0.000000e+00      1.000000  1.000000e+00  1.000000e+00  1.000000e+00
URG Flag Count               370605.0  5.078183e-03  7.108030e-02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.000000e+00
CWE Flag Count               370605.0  3.356674e-03  5.783957e-02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.000000e+00
ECE Flag Count               370605.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Down/Up Ratio                370605.0  8.697670e-02  3.063284e-01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.200000e+01
Average Packet Size          370605.0  9.192308e+01  3.015699e+02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  2.409000e+03
Avg Fwd Segment Size         370605.0  6.550631e+01  2.080107e+02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  2.595556e+03
Avg Bwd Segment Size         370605.0  1.580437e+00  3.016794e+01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.946667e+03
Fwd Header Length.1          370605.0 -9.147349e+06  1.720933e+08 -2.125438e+10     40.000000  4.000000e+01  4.000000e+01  7.192000e+03
Fwd Avg Bytes/Bulk           370605.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Fwd Avg Packets/Bulk         370605.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Fwd Avg Bulk Rate            370605.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Bwd Avg Bytes/Bulk           370605.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Bwd Avg Packets/Bulk         370605.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Bwd Avg Bulk Rate            370605.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Subflow Fwd Packets          370605.0  2.966814e+00  2.318471e+01  1.000000e+00      2.000000  2.000000e+00  2.000000e+00  8.456000e+03
Subflow Fwd Bytes            370605.0  2.008741e+02  6.903242e+02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  6.775000e+04
Subflow Bwd Packets          370605.0  3.313393e-01  2.459441e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  4.210000e+02
Subflow Bwd Bytes            370605.0  3.132089e+01  1.980049e+03  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  6.700160e+05
Init_Win_bytes_forward       370605.0  5.101134e+03  2.917394e+03 -1.000000e+00   5840.000000  5.840000e+03  5.840000e+03  6.553500e+04
Init_Win_bytes_backward      370605.0  4.013379e+01  1.214107e+03 -1.000000e+00     -1.000000 -1.000000e+00 -1.000000e+00  6.553500e+04
act_data_pkt_fwd             370605.0  3.438324e-01  1.425020e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  9.400000e+01
min_seg_size_forward         370605.0 -3.925622e+06  6.447057e+07 -1.062719e+09     20.000000  2.000000e+01  2.000000e+01  1.472000e+03
Active Mean                  370605.0  5.673201e+03  1.349518e+05  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.830012e+07
Active Std                   370605.0  3.762268e+03  1.045507e+05  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  2.284064e+07
Active Max                   370605.0  8.965923e+03  2.178803e+05  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  5.376169e+07
Active Min                   370605.0  3.135027e+03  1.090655e+05  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.461992e+07
Idle Mean                    370605.0  2.944176e+06  7.039896e+06  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  9.514679e+07
Idle Std                     370605.0  4.582582e+05  1.684694e+06  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  3.333886e+07
Idle Max                     370605.0  3.295114e+06  7.794376e+06  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  9.514679e+07
Idle Min                     370605.0  2.599587e+06  6.459172e+06  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  9.514679e+07
Inbound                      370605.0  9.894578e-01  1.021328e-01  0.000000e+00      1.000000  1.000000e+00  1.000000e+00  1.000000e+00
```

## 10. Giá trị không hợp lệ

- NaN trong cột số: **36,132**
- Giá trị vô cực: **72,806**

## 11. Biểu đồ

Biểu đồ phân bố nhãn: `reports\figures\UDPLag.png`
