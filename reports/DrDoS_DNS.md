# Báo cáo EDA - `DrDoS_DNS.csv`

## 1. Kích thước dữ liệu

- File: `data\raw\DrDoS_DNS.csv`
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
   Unnamed: 0                               Flow ID     Source IP  Source Port Destination IP  Destination Port  Protocol                   Timestamp  Flow Duration  Total Fwd Packets  Total Backward Packets  Total Length of Fwd Packets  Total Length of Bwd Packets  Fwd Packet Length Max  Fwd Packet Length Min  Fwd Packet Length Mean  Fwd Packet Length Std  Bwd Packet Length Max  Bwd Packet Length Min  Bwd Packet Length Mean  Bwd Packet Length Std  Flow Bytes/s  Flow Packets/s  Flow IAT Mean  Flow IAT Std  Flow IAT Max  Flow IAT Min  Fwd IAT Total  Fwd IAT Mean  Fwd IAT Std  Fwd IAT Max  Fwd IAT Min  Bwd IAT Total  Bwd IAT Mean  Bwd IAT Std  Bwd IAT Max  Bwd IAT Min  Fwd PSH Flags  Bwd PSH Flags  Fwd URG Flags  Bwd URG Flags  Fwd Header Length  Bwd Header Length   Fwd Packets/s  Bwd Packets/s  Min Packet Length  Max Packet Length  Packet Length Mean  Packet Length Std  Packet Length Variance  FIN Flag Count  SYN Flag Count  RST Flag Count  PSH Flag Count  ACK Flag Count  URG Flag Count  CWE Flag Count  ECE Flag Count  Down/Up Ratio  Average Packet Size  Avg Fwd Segment Size  Avg Bwd Segment Size  Fwd Header Length.1  Fwd Avg Bytes/Bulk  Fwd Avg Packets/Bulk  Fwd Avg Bulk Rate  Bwd Avg Bytes/Bulk  Bwd Avg Packets/Bulk  Bwd Avg Bulk Rate  Subflow Fwd Packets  Subflow Fwd Bytes  Subflow Bwd Packets  Subflow Bwd Bytes  Init_Win_bytes_forward  Init_Win_bytes_backward  act_data_pkt_fwd  min_seg_size_forward  Active Mean  Active Std  Active Max  Active Min  Idle Mean  Idle Std  Idle Max  Idle Min SimillarHTTP  Inbound      Label
0         425  172.16.0.5-192.168.50.1-634-60495-17    172.16.0.5          634   192.168.50.1             60495        17  2018-12-01 10:51:39.813448          28415                 97                       0                      42680.0                          0.0                  440.0                  440.0                   440.0                    0.0                    0.0                    0.0                     0.0                    0.0  1.502024e+06     3413.689952     295.989583    500.959301        3596.0           1.0        28415.0    295.989583   500.959301       3596.0          1.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                -97                  0     3413.689952            0.0              440.0              440.0               440.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0           444.536082                 440.0                   0.0                  -97                   0                     0                  0                   0                     0                  0                   97              42680                    0                  0                      -1                       -1                96                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_DNS
1         430  172.16.0.5-192.168.50.1-60495-634-17  192.168.50.1          634     172.16.0.5             60495        17  2018-12-01 10:51:39.820842              2                  2                       0                        880.0                          0.0                  440.0                  440.0                   440.0                    0.0                    0.0                    0.0                     0.0                    0.0  4.400000e+08  1000000.000000       2.000000      0.000000           2.0           2.0            2.0      2.000000     0.000000          2.0          2.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 -2                  0  1000000.000000            0.0              440.0              440.0               440.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0           660.000000                 440.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2                880                    0                  0                      -1                       -1                 1                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        0  DrDoS_DNS
2        1654  172.16.0.5-192.168.50.1-634-46391-17    172.16.0.5          634   192.168.50.1             46391        17  2018-12-01 10:51:39.852499          48549                200                       0                      88000.0                          0.0                  440.0                  440.0                   440.0                    0.0                    0.0                    0.0                     0.0                    0.0  1.812602e+06     4119.549321     243.964824    578.101371        5418.0           1.0        48549.0    243.964824   578.101371       5418.0          1.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0               -200                  0     4119.549321            0.0              440.0              440.0               440.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0           442.200000                 440.0                   0.0                 -200                   0                     0                  0                   0                     0                  0                  200              88000                    0                  0                      -1                       -1               199                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_DNS
3        2927  172.16.0.5-192.168.50.1-634-11894-17    172.16.0.5          634   192.168.50.1             11894        17  2018-12-01 10:51:39.890213          48337                200                       0                      88000.0                          0.0                  440.0                  440.0                   440.0                    0.0                    0.0                    0.0                     0.0                    0.0  1.820552e+06     4137.617146     242.899497    485.292695        3337.0           1.0        48337.0    242.899497   485.292695       3337.0          1.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0               -200                  0     4137.617146            0.0              440.0              440.0               440.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0           442.200000                 440.0                   0.0                 -200                   0                     0                  0                   0                     0                  0                  200              88000                    0                  0                      -1                       -1               199                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_DNS
4         694  172.16.0.5-192.168.50.1-634-27878-17    172.16.0.5          634   192.168.50.1             27878        17  2018-12-01 10:51:39.941151          32026                200                       0                      88000.0                          0.0                  440.0                  440.0                   440.0                    0.0                    0.0                    0.0                     0.0                    0.0  2.747767e+06     6244.925998     160.934673    196.891271        1236.0           0.0        32026.0    160.934673   196.891271       1236.0          0.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0               -200                  0     6244.925998            0.0              440.0              440.0               440.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0           442.200000                 440.0                   0.0                 -200                   0                     0                  0                   0                     0                  0                  200              88000                    0                  0                      -1                       -1               199                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_DNS
```

## 5. Giá trị thiếu

```text
Flow Bytes/s    5
```

## 6. Dòng trùng lặp

- Số dòng trùng: **0**

## 7. Phân bố nhãn

Cột nhãn: `Label`

```text
Label
DrDoS_DNS    498095
BENIGN         1905
```

## 8. Tỷ lệ nhãn

```text
Label
DrDoS_DNS    99.62
BENIGN        0.38
```

## 9. Thống kê đặc trưng số

```text
                                count          mean           std           min           25%           50%           75%           max
Unnamed: 0                   500000.0  1.310811e+04  8.040734e+03  0.000000e+00  6.002000e+03  1.288800e+04  2.007425e+04  2.753700e+04
Source Port                  500000.0  1.117061e+03  4.657156e+03  0.000000e+00  5.820000e+02  7.200000e+02  8.740000e+02  6.549800e+04
Destination Port             500000.0  3.274456e+04  1.899611e+04  0.000000e+00  1.630875e+04  3.276050e+04  4.922800e+04  6.553500e+04
Protocol                     500000.0  1.695784e+01  6.900868e-01  0.000000e+00  1.700000e+01  1.700000e+01  1.700000e+01  1.700000e+01
Flow Duration                500000.0  5.122078e+04  2.045943e+06  0.000000e+00  1.000000e+00  1.000000e+00  2.000000e+00  1.200000e+08
Total Fwd Packets            500000.0  1.004892e+01  6.000634e+02  1.000000e+00  2.000000e+00  2.000000e+00  2.000000e+00  9.997800e+04
Total Backward Packets       500000.0  3.428000e-02  1.332751e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  3.010000e+02
Total Length of Fwd Packets  500000.0  4.623178e+03  1.218118e+04  0.000000e+00  2.928000e+03  2.944000e+03  2.944000e+03  1.760000e+05
Total Length of Bwd Packets  500000.0  9.555810e+00  9.763263e+02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  4.468980e+05
Fwd Packet Length Max        500000.0  1.359250e+03  3.262397e+02  0.000000e+00  1.448000e+03  1.472000e+03  1.472000e+03  3.174000e+03
Fwd Packet Length Min        500000.0  1.356692e+03  3.338456e+02  0.000000e+00  1.448000e+03  1.472000e+03  1.472000e+03  2.020000e+03
Fwd Packet Length Mean       500000.0  1.358695e+03  3.274327e+02  0.000000e+00  1.448000e+03  1.472000e+03  1.472000e+03  2.020000e+03
Fwd Packet Length Std        500000.0  4.454264e-01  1.012105e+01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.168848e+03
Bwd Packet Length Max        500000.0  1.446122e+00  5.413360e+01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  3.607000e+03
Bwd Packet Length Min        500000.0  1.382440e-01  4.039283e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  3.780000e+02
Bwd Packet Length Mean       500000.0  4.296945e-01  1.485262e+01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.806286e+03
Bwd Packet Length Std        500000.0  4.158630e-01  1.688110e+01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.398644e+03
Flow Bytes/s                 499995.0           inf           NaN  0.000000e+00  1.472000e+09  2.944000e+09  2.944000e+09           inf
Flow Packets/s               500000.0           inf           NaN  3.929703e-02  1.000000e+06  2.000000e+06  2.000000e+06           inf
Flow IAT Mean                500000.0  2.858304e+03  1.782994e+05  0.000000e+00  1.000000e+00  1.000000e+00  2.000000e+00  4.505603e+07
Flow IAT Std                 500000.0  5.976750e+03  2.946389e+05  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  5.876782e+07
Flow IAT Max                 500000.0  2.417238e+04  1.051452e+06  0.000000e+00  1.000000e+00  1.000000e+00  2.000000e+00  1.199384e+08
Flow IAT Min                 500000.0  6.627675e+02  1.276924e+05  0.000000e+00  1.000000e+00  1.000000e+00  2.000000e+00  4.505603e+07
Fwd IAT Total                500000.0  4.884497e+04  2.013574e+06  0.000000e+00  1.000000e+00  1.000000e+00  2.000000e+00  1.199999e+08
Fwd IAT Mean                 500000.0  3.638111e+03  1.971105e+05  0.000000e+00  1.000000e+00  1.000000e+00  2.000000e+00  4.505603e+07
Fwd IAT Std                  500000.0  6.790488e+03  3.371570e+05  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  5.876782e+07
Fwd IAT Max                  500000.0  2.291150e+04  1.032352e+06  0.000000e+00  1.000000e+00  1.000000e+00  2.000000e+00  1.199384e+08
Fwd IAT Min                  500000.0  6.584138e+02  1.276950e+05  0.000000e+00  1.000000e+00  1.000000e+00  2.000000e+00  4.505603e+07
Bwd IAT Total                500000.0  3.335106e+04  1.636871e+06  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.199999e+08
Bwd IAT Mean                 500000.0  2.421377e+03  1.492042e+05  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  4.975526e+07
Bwd IAT Std                  500000.0  5.229736e+03  3.016104e+05  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  7.036456e+07
Bwd IAT Max                  500000.0  1.536980e+04  8.442376e+05  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  9.951052e+07
Bwd IAT Min                  500000.0  9.140000e-03  3.830780e-01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  9.400000e+01
Fwd PSH Flags                500000.0  5.780000e-04  2.403471e-02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00
Bwd PSH Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Fwd URG Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Bwd URG Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Fwd Header Length            500000.0 -4.426880e+08  7.875737e+09 -2.529271e+11 -2.000000e+00  0.000000e+00  4.000000e+01  1.559380e+05
Bwd Header Length            500000.0 -4.250056e+03  3.005823e+06 -2.125438e+09  0.000000e+00  0.000000e+00  0.000000e+00  6.044000e+03
Fwd Packets/s                500000.0  1.467923e+06  8.023985e+05  0.000000e+00  1.000000e+06  2.000000e+06  2.000000e+06  3.000000e+06
Bwd Packets/s                500000.0  4.839983e+01  6.805468e+03  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  2.000000e+06
Min Packet Length            500000.0  1.356683e+03  3.338656e+02  0.000000e+00  1.448000e+03  1.472000e+03  1.472000e+03  1.472000e+03
Max Packet Length            500000.0  1.360093e+03  3.263860e+02  0.000000e+00  1.448000e+03  1.472000e+03  1.472000e+03  3.607000e+03
Packet Length Mean           500000.0  1.358814e+03  3.270253e+02  0.000000e+00  1.448000e+03  1.472000e+03  1.472000e+03  1.510345e+03
Packet Length Std            500000.0  6.453509e-01  1.538907e+01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.270080e+03
Packet Length Variance       500000.0  2.372395e+02  1.168416e+04  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.613103e+06
FIN Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
SYN Flag Count               500000.0  7.000000e-05  8.366316e-03  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00
RST Flag Count               500000.0  5.780000e-04  2.403471e-02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00
PSH Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
ACK Flag Count               500000.0  1.048000e-03  3.235589e-02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00
URG Flag Count               500000.0  2.566000e-03  5.059072e-02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00
CWE Flag Count               500000.0  1.492000e-03  3.859763e-02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00
ECE Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Down/Up Ratio                500000.0  4.924000e-03  9.769224e-02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.300000e+01
Average Packet Size          500000.0  2.032566e+03  5.060250e+02  0.000000e+00  2.172000e+03  2.208000e+03  2.208000e+03  2.208000e+03
Avg Fwd Segment Size         500000.0  1.358695e+03  3.274327e+02  0.000000e+00  1.448000e+03  1.472000e+03  1.472000e+03  2.020000e+03
Avg Bwd Segment Size         500000.0  4.296945e-01  1.485262e+01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.806286e+03
Fwd Header Length.1          500000.0 -4.426880e+08  7.875737e+09 -2.529271e+11 -2.000000e+00  0.000000e+00  4.000000e+01  1.559380e+05
Fwd Avg Bytes/Bulk           500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Fwd Avg Packets/Bulk         500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Fwd Avg Bulk Rate            500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Bwd Avg Bytes/Bulk           500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Bwd Avg Packets/Bulk         500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Bwd Avg Bulk Rate            500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Subflow Fwd Packets          500000.0  1.004892e+01  6.000634e+02  1.000000e+00  2.000000e+00  2.000000e+00  2.000000e+00  9.997800e+04
Subflow Fwd Bytes            500000.0  4.623178e+03  1.218118e+04  0.000000e+00  2.928000e+03  2.944000e+03  2.944000e+03  1.760000e+05
Subflow Bwd Packets          500000.0  3.428000e-02  1.332751e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  3.010000e+02
Subflow Bwd Bytes            500000.0  9.555810e+00  9.763263e+02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  4.468980e+05
Init_Win_bytes_forward       500000.0  4.320362e+01  1.413554e+03 -1.000000e+00 -1.000000e+00 -1.000000e+00 -1.000000e+00  6.553500e+04
Init_Win_bytes_backward      500000.0  1.533995e+01  7.619381e+02 -1.000000e+00 -1.000000e+00 -1.000000e+00 -1.000000e+00  6.424000e+04
act_data_pkt_fwd             500000.0  5.335472e+00  2.833922e+01  0.000000e+00  1.000000e+00  1.000000e+00  1.000000e+00  3.990000e+02
min_seg_size_forward         500000.0 -4.355284e+07  2.106934e+08 -1.408238e+09 -1.000000e+00  0.000000e+00  2.000000e+01  1.480000e+03
Active Mean                  500000.0  4.266083e+02  4.105581e+04  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  7.476217e+06
Active Std                   500000.0  8.635367e+01  1.692335e+04  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  7.827056e+06
Active Max                   500000.0  5.380592e+02  5.003607e+04  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.355686e+07
Active Min                   500000.0  3.671891e+02  3.783482e+04  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  6.342870e+06
Idle Mean                    500000.0  1.799268e+04  9.241330e+05  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.017888e+08
Idle Std                     500000.0  8.170395e+02  1.060184e+05  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  3.640597e+07
Idle Max                     500000.0  1.867544e+04  9.536593e+05  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.017888e+08
Idle Min                     500000.0  1.728745e+04  9.030455e+05  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.017888e+08
Inbound                      500000.0  9.947460e-01  7.229389e-02  0.000000e+00  1.000000e+00  1.000000e+00  1.000000e+00  1.000000e+00
```

## 10. Giá trị không hợp lệ

- NaN trong cột số: **5**
- Giá trị vô cực: **42,784**

## 11. Biểu đồ

Biểu đồ phân bố nhãn: `reports\figures\DrDoS_DNS.png`
