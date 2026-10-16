# Báo cáo EDA - `TFTP.csv`

## 1. Kích thước dữ liệu

- File: `data\raw\TFTP.csv`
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
   Unnamed: 0                                Flow ID   Source IP  Source Port Destination IP  Destination Port  Protocol                   Timestamp  Flow Duration  Total Fwd Packets  Total Backward Packets  Total Length of Fwd Packets  Total Length of Bwd Packets  Fwd Packet Length Max  Fwd Packet Length Min  Fwd Packet Length Mean  Fwd Packet Length Std  Bwd Packet Length Max  Bwd Packet Length Min  Bwd Packet Length Mean  Bwd Packet Length Std  Flow Bytes/s  Flow Packets/s  Flow IAT Mean  Flow IAT Std  Flow IAT Max  Flow IAT Min  Fwd IAT Total  Fwd IAT Mean   Fwd IAT Std  Fwd IAT Max  Fwd IAT Min  Bwd IAT Total  Bwd IAT Mean  Bwd IAT Std  Bwd IAT Max  Bwd IAT Min  Fwd PSH Flags  Bwd PSH Flags  Fwd URG Flags  Bwd URG Flags  Fwd Header Length  Bwd Header Length  Fwd Packets/s  Bwd Packets/s  Min Packet Length  Max Packet Length  Packet Length Mean  Packet Length Std  Packet Length Variance  FIN Flag Count  SYN Flag Count  RST Flag Count  PSH Flag Count  ACK Flag Count  URG Flag Count  CWE Flag Count  ECE Flag Count  Down/Up Ratio  Average Packet Size  Avg Fwd Segment Size  Avg Bwd Segment Size  Fwd Header Length.1  Fwd Avg Bytes/Bulk  Fwd Avg Packets/Bulk  Fwd Avg Bulk Rate  Bwd Avg Bytes/Bulk  Bwd Avg Packets/Bulk  Bwd Avg Bulk Rate  Subflow Fwd Packets  Subflow Fwd Bytes  Subflow Bwd Packets  Subflow Bwd Bytes  Init_Win_bytes_forward  Init_Win_bytes_backward  act_data_pkt_fwd  min_seg_size_forward  Active Mean  Active Std  Active Max  Active Min   Idle Mean  Idle Std    Idle Max    Idle Min SimillarHTTP  Inbound Label
0       46970  172.16.0.5-192.168.50.1-64670-64670-6  172.16.0.5        64670   192.168.50.1             64670         6  2018-12-01 13:34:27.403713       13120080                  4                       0                          0.0                          0.0                    0.0                    0.0                     0.0                    0.0                    0.0                    0.0                     0.0                    0.0           0.0        0.304876   4.373360e+06  7.574880e+06    13120078.0           1.0     13120080.0  4.373360e+06  7.574880e+06   13120078.0          1.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 80                  0       0.304876       0.000000                0.0                0.0                 0.0                0.0                     0.0               0               0               0               0               1               0               0               0            0.0                  0.0                   0.0                   0.0                   80                   0                     0                  0                   0                     0                  0                    4                  0                    0                  0                    5840                       -1                 0                    20          1.0         0.0         1.0         1.0  13120078.0       0.0  13120078.0  13120078.0            0        1  TFTP
1      164775  172.16.0.5-192.168.50.1-16405-16405-6  172.16.0.5        16405   192.168.50.1             16405         6  2018-12-01 13:34:27.404124        3990342                  4                       0                          0.0                          0.0                    0.0                    0.0                     0.0                    0.0                    0.0                    0.0                     0.0                    0.0           0.0        1.002420   1.330114e+06  2.303823e+06     3990340.0           1.0      3990342.0  1.330114e+06  2.303823e+06    3990340.0          1.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 80                  0       1.002420       0.000000                0.0                0.0                 0.0                0.0                     0.0               0               0               0               0               1               0               0               0            0.0                  0.0                   0.0                   0.0                   80                   0                     0                  0                   0                     0                  0                    4                  0                    0                  0                    5840                       -1                 0                    20          0.0         0.0         0.0         0.0         0.0       0.0         0.0         0.0            0        1  TFTP
2      177893  172.16.0.5-192.168.50.1-45838-45838-6  172.16.0.5        45838   192.168.50.1             45838         6  2018-12-01 13:34:27.404125       11842236                  4                       0                          0.0                          0.0                    0.0                    0.0                     0.0                    0.0                    0.0                    0.0                     0.0                    0.0           0.0        0.337774   3.947412e+06  6.837116e+06    11842234.0           1.0     11842236.0  3.947412e+06  6.837116e+06   11842234.0          1.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 80                  0       0.337774       0.000000                0.0                0.0                 0.0                0.0                     0.0               0               0               0               0               1               0               0               0            0.0                  0.0                   0.0                   0.0                   80                   0                     0                  0                   0                     0                  0                    4                  0                    0                  0                    5840                       -1                 0                    20          1.0         0.0         1.0         1.0  11842234.0       0.0  11842234.0  11842234.0            0        1  TFTP
3       82756  172.16.0.5-192.168.50.1-27049-27049-6  172.16.0.5        27049   192.168.50.1             27049         6  2018-12-01 13:34:27.404177        3579644                  4                       0                          0.0                          0.0                    0.0                    0.0                     0.0                    0.0                    0.0                    0.0                     0.0                    0.0           0.0        1.117430   1.193215e+06  2.066708e+06     3579643.0           0.0      3579644.0  1.193215e+06  2.066708e+06    3579643.0          0.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 80                  0       1.117430       0.000000                0.0                0.0                 0.0                0.0                     0.0               0               0               0               0               1               0               0               0            0.0                  0.0                   0.0                   0.0                   80                   0                     0                  0                   0                     0                  0                    4                  0                    0                  0                    5840                       -1                 0                    20          0.0         0.0         0.0         0.0         0.0       0.0         0.0         0.0            0        1  TFTP
4      153782  172.16.0.5-192.168.50.1-43305-27049-6  172.16.0.5        43305   192.168.50.1             27049         6  2018-12-01 13:34:27.404228             90                  2                       2                          0.0                          0.0                    0.0                    0.0                     0.0                    0.0                    0.0                    0.0                     0.0                    0.0           0.0    44444.444444   3.000000e+01  5.022947e+01          88.0           1.0            1.0  1.000000e+00  0.000000e+00          1.0          1.0            1.0           1.0          0.0          1.0          1.0              0              0              0              0                 40                 40   22222.222222   22222.222222                0.0                0.0                 0.0                0.0                     0.0               0               0               0               0               1               0               0               0            1.0                  0.0                   0.0                   0.0                   40                   0                     0                  0                   0                     0                  0                    2                  0                    2                  0                    5840                        0                 0                    20          0.0         0.0         0.0         0.0         0.0       0.0         0.0         0.0            0        1  TFTP
```

## 5. Giá trị thiếu

```text
Flow Bytes/s    10466
```

## 6. Dòng trùng lặp

- Số dòng trùng: **0**

## 7. Phân bố nhãn

Cột nhãn: `Label`

```text
Label
TFTP      498945
BENIGN      1055
```

## 8. Tỷ lệ nhãn

```text
Label
TFTP      99.79
BENIGN     0.21
```

## 9. Thống kê đặc trưng số

```text
                                count          mean           std           min           25%           50%           75%           max
Unnamed: 0                   500000.0  5.217315e+04  4.443641e+04  0.000000e+00  20000.000000  3.999650e+04  6.506125e+04  1.793920e+05
Source Port                  500000.0  4.709025e+04  2.236247e+04  0.000000e+00  32121.000000  6.246800e+04  6.259200e+04  6.553200e+04
Destination Port             500000.0  3.279038e+04  1.894252e+04  0.000000e+00  16423.000000  3.291000e+04  4.917900e+04  6.553500e+04
Protocol                     500000.0  1.368778e+01  5.046759e+00  0.000000e+00      6.000000  1.700000e+01  1.700000e+01  1.700000e+01
Flow Duration                500000.0  3.467540e+06  3.785126e+06  0.000000e+00      1.000000  2.999976e+06  6.001055e+06  1.194945e+08
Total Fwd Packets            500000.0  4.921104e+00  4.058019e+00  1.000000e+00      2.000000  4.000000e+00  6.000000e+00  2.520000e+02
Total Backward Packets       500000.0  7.794200e-02  9.507033e-01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  2.320000e+02
Total Length of Fwd Packets  500000.0  2.207735e+03  2.326964e+03  0.000000e+00      0.000000  2.064000e+03  3.096000e+03  3.901800e+04
Total Length of Bwd Packets  500000.0  5.102156e+00  6.954464e+02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  2.738440e+05
Fwd Packet Length Max        500000.0  3.602919e+02  2.377659e+02  0.000000e+00      0.000000  5.160000e+02  5.160000e+02  2.971000e+03
Fwd Packet Length Min        500000.0  3.595851e+02  2.376283e+02  0.000000e+00      0.000000  5.160000e+02  5.160000e+02  2.019000e+03
Fwd Packet Length Mean       500000.0  3.599324e+02  2.373785e+02  0.000000e+00      0.000000  5.160000e+02  5.160000e+02  2.019000e+03
Fwd Packet Length Std        500000.0  2.876029e-01  9.245411e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.140563e+03
Bwd Packet Length Max        500000.0  7.381780e-01  3.997253e+01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  3.479000e+03
Bwd Packet Length Min        500000.0  8.322200e-02  3.096770e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  3.270000e+02
Bwd Packet Length Mean       500000.0  2.401180e-01  1.166410e+01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.946133e+03
Bwd Packet Length Std        500000.0  2.089965e-01  1.259229e+01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.398644e+03
Flow Bytes/s                 489534.0           inf           NaN  0.000000e+00      0.000000  5.159284e+02  6.880583e+02           inf
Flow Packets/s               500000.0           inf           NaN  8.014114e-02      0.999971  1.335141e+00  2.000000e+06           inf
Flow IAT Mean                500000.0  6.429866e+05  6.452582e+05  0.000000e+00      1.000000  8.580567e+05  1.200035e+06  1.497358e+07
Flow IAT Std                 500000.0  9.389359e+05  9.901433e+05  0.000000e+00      0.000000  1.160555e+06  1.643430e+06  2.505940e+07
Flow IAT Max                 500000.0  1.746406e+06  1.877457e+06  0.000000e+00      1.000000  2.114828e+06  3.000813e+06  6.631774e+07
Flow IAT Min                 500000.0  1.515401e+01  4.258307e+03  0.000000e+00      1.000000  1.000000e+00  1.000000e+00  2.166672e+06
Fwd IAT Total                500000.0  3.466734e+06  3.784795e+06  0.000000e+00      1.000000  2.999976e+06  6.001051e+06  1.194944e+08
Fwd IAT Mean                 500000.0  6.483764e+05  6.625680e+05  0.000000e+00      1.000000  8.580701e+05  1.200035e+06  2.212412e+07
Fwd IAT Std                  500000.0  9.443467e+05  1.016072e+06  0.000000e+00      0.000000  1.160524e+06  1.643430e+06  3.832009e+07
Fwd IAT Max                  500000.0  1.745956e+06  1.877560e+06  0.000000e+00      1.000000  2.054985e+06  3.000812e+06  6.637235e+07
Fwd IAT Min                  500000.0  1.131889e+01  4.226922e+03  0.000000e+00      1.000000  1.000000e+00  1.000000e+00  2.166672e+06
Bwd IAT Total                500000.0  1.770197e+04  1.195379e+06  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.194944e+08
Bwd IAT Mean                 500000.0  1.743873e+03  8.283373e+04  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  2.212138e+07
Bwd IAT Std                  500000.0  3.533144e+03  1.749070e+05  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  3.831536e+07
Bwd IAT Max                  500000.0  9.242008e+03  5.593361e+05  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  6.636415e+07
Bwd IAT Min                  500000.0  1.527640e-01  2.385535e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.740000e+02
Fwd PSH Flags                500000.0  2.440000e-04  1.561861e-02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.000000e+00
Bwd PSH Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Fwd URG Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Bwd URG Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Fwd Header Length            500000.0 -2.634607e+08  8.672991e+08 -1.700350e+10     40.000000  4.000000e+01  8.000000e+01  3.616000e+03
Bwd Header Length            500000.0 -1.275104e+04  5.206228e+06 -2.125438e+09      0.000000  0.000000e+00  0.000000e+00  3.724000e+03
Fwd Packets/s                500000.0  6.313675e+05  9.126547e+05  0.000000e+00      0.999866  1.333511e+00  2.000000e+06  2.000000e+06
Bwd Packets/s                500000.0  6.698680e+02  5.832433e+03  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.000000e+06
Min Packet Length            500000.0  3.595804e+02  2.376182e+02  0.000000e+00      0.000000  5.160000e+02  5.160000e+02  1.472000e+03
Max Packet Length            500000.0  3.607489e+02  2.398831e+02  0.000000e+00      0.000000  5.160000e+02  5.160000e+02  3.479000e+03
Packet Length Mean           500000.0  3.600194e+02  2.373474e+02  0.000000e+00      0.000000  5.160000e+02  5.160000e+02  1.557333e+03
Packet Length Std            500000.0  3.922623e-01  1.274544e+01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.330234e+03
Packet Length Variance       500000.0  1.625998e+02  9.314218e+03  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.769522e+06
FIN Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
SYN Flag Count               500000.0  7.600000e-05  8.717475e-03  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.000000e+00
RST Flag Count               500000.0  2.440000e-04  1.561861e-02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.000000e+00
PSH Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
ACK Flag Count               500000.0  2.999760e-01  4.582476e-01  0.000000e+00      0.000000  0.000000e+00  1.000000e+00  1.000000e+00
URG Flag Count               500000.0  1.046000e-03  3.232504e-02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.000000e+00
CWE Flag Count               500000.0  5.540000e-04  2.353071e-02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.000000e+00
ECE Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Down/Up Ratio                500000.0  2.974400e-02  1.763501e-01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  8.000000e+00
Average Packet Size          500000.0  4.439296e+02  2.992071e+02  0.000000e+00      0.000000  6.020000e+02  6.450000e+02  2.208000e+03
Avg Fwd Segment Size         500000.0  3.599324e+02  2.373785e+02  0.000000e+00      0.000000  5.160000e+02  5.160000e+02  2.019000e+03
Avg Bwd Segment Size         500000.0  2.401180e-01  1.166410e+01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.946133e+03
Fwd Header Length.1          500000.0 -2.634607e+08  8.672991e+08 -1.700350e+10     40.000000  4.000000e+01  8.000000e+01  3.616000e+03
Fwd Avg Bytes/Bulk           500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Fwd Avg Packets/Bulk         500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Fwd Avg Bulk Rate            500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Bwd Avg Bytes/Bulk           500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Bwd Avg Packets/Bulk         500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Bwd Avg Bulk Rate            500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Subflow Fwd Packets          500000.0  4.921104e+00  4.058019e+00  1.000000e+00      2.000000  4.000000e+00  6.000000e+00  2.520000e+02
Subflow Fwd Bytes            500000.0  2.207735e+03  2.326964e+03  0.000000e+00      0.000000  2.064000e+03  3.096000e+03  3.901800e+04
Subflow Bwd Packets          500000.0  7.794200e-02  9.507033e-01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  2.320000e+02
Subflow Bwd Bytes            500000.0  5.102156e+00  6.954464e+02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  2.738440e+05
Init_Win_bytes_forward       500000.0  1.769843e+03  2.857639e+03 -1.000000e+00     -1.000000 -1.000000e+00  5.840000e+03  6.553500e+04
Init_Win_bytes_backward      500000.0  6.606730e+00  4.908058e+02 -1.000000e+00     -1.000000 -1.000000e+00 -1.000000e+00  6.371100e+04
act_data_pkt_fwd             500000.0  3.586194e+00  4.241599e+00  0.000000e+00      0.000000  3.000000e+00  5.000000e+00  5.200000e+01
min_seg_size_forward         500000.0 -1.152646e+08  3.304666e+08 -1.062719e+09      0.000000  2.000000e+01  2.000000e+01  5.160000e+02
Active Mean                  500000.0  7.952049e+02  6.312964e+04  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.649988e+07
Active Std                   500000.0  9.005625e+01  2.103253e+04  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  8.148542e+06
Active Max                   500000.0  8.979111e+02  7.757909e+04  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  2.402339e+07
Active Min                   500000.0  7.088258e+02  5.398717e+04  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.649988e+07
Idle Mean                    500000.0  1.579898e+05  1.372562e+06  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  6.631774e+07
Idle Std                     500000.0  2.971262e+02  7.579511e+04  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  3.044796e+07
Idle Max                     500000.0  1.582802e+05  1.380960e+06  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  6.631774e+07
Idle Min                     500000.0  1.577446e+05  1.368801e+06  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  6.631774e+07
Inbound                      500000.0  9.978720e-01  4.608119e-02  0.000000e+00      1.000000  1.000000e+00  1.000000e+00  1.000000e+00
```

## 10. Giá trị không hợp lệ

- NaN trong cột số: **10,466**
- Giá trị vô cực: **26,954**

## 11. Biểu đồ

Biểu đồ phân bố nhãn: `reports\figures\TFTP.png`
