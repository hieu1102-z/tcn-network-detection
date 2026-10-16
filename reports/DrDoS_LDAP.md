# Báo cáo EDA - `DrDoS_LDAP.csv`

## 1. Kích thước dữ liệu

- File: `data\raw\DrDoS_LDAP.csv`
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
   Unnamed: 0                               Flow ID   Source IP  Source Port Destination IP  Destination Port  Protocol                   Timestamp  Flow Duration  Total Fwd Packets  Total Backward Packets  Total Length of Fwd Packets  Total Length of Bwd Packets  Fwd Packet Length Max  Fwd Packet Length Min  Fwd Packet Length Mean  Fwd Packet Length Std  Bwd Packet Length Max  Bwd Packet Length Min  Bwd Packet Length Mean  Bwd Packet Length Std  Flow Bytes/s  Flow Packets/s  Flow IAT Mean  Flow IAT Std  Flow IAT Max  Flow IAT Min  Fwd IAT Total  Fwd IAT Mean  Fwd IAT Std  Fwd IAT Max  Fwd IAT Min  Bwd IAT Total  Bwd IAT Mean   Bwd IAT Std  Bwd IAT Max  Bwd IAT Min  Fwd PSH Flags  Bwd PSH Flags  Fwd URG Flags  Bwd URG Flags  Fwd Header Length  Bwd Header Length  Fwd Packets/s  Bwd Packets/s  Min Packet Length  Max Packet Length  Packet Length Mean  Packet Length Std  Packet Length Variance  FIN Flag Count  SYN Flag Count  RST Flag Count  PSH Flag Count  ACK Flag Count  URG Flag Count  CWE Flag Count  ECE Flag Count  Down/Up Ratio  Average Packet Size  Avg Fwd Segment Size  Avg Bwd Segment Size  Fwd Header Length.1  Fwd Avg Bytes/Bulk  Fwd Avg Packets/Bulk  Fwd Avg Bulk Rate  Bwd Avg Bytes/Bulk  Bwd Avg Packets/Bulk  Bwd Avg Bulk Rate  Subflow Fwd Packets  Subflow Fwd Bytes  Subflow Bwd Packets  Subflow Bwd Bytes  Init_Win_bytes_forward  Init_Win_bytes_backward  act_data_pkt_fwd  min_seg_size_forward  Active Mean  Active Std  Active Max  Active Min  Idle Mean  Idle Std  Idle Max  Idle Min SimillarHTTP  Inbound       Label
0       21010         172.16.0.5-192.168.50.1-0-0-0  172.16.0.5            0   192.168.50.1                 0         0  2018-12-01 11:22:40.254769        9141643              85894                      28                          0.0                          0.0                    0.0                    0.0                     0.0                    0.0                    0.0                    0.0                     0.0                    0.0  0.000000e+00    9.398967e+03      106.39591    209.905159        2968.0           0.0      9141643.0    106.430594    209.94653       2968.0          0.0      8487477.0      314351.0  1.147263e+06    5975703.0          0.0              0              0              0              0                  0                  0   9.395904e+03       3.062907                0.0                0.0                 0.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0                  0.0                   0.0                   0.0                    0                   0                     0                  0                   0                     0                  0                85894                  0                   28                  0                      -1                       -1                 0                     0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_LDAP
1       20932   172.16.0.5-192.168.50.1-900-1808-17  172.16.0.5          900   192.168.50.1              1808        17  2018-12-01 11:22:40.255361              1                  2                       0                       2944.0                          0.0                 1472.0                 1472.0                  1472.0                    0.0                    0.0                    0.0                     0.0                    0.0  2.944000e+09    2.000000e+06        1.00000      0.000000           1.0           1.0            1.0      1.000000      0.00000          1.0          1.0            0.0           0.0  0.000000e+00          0.0          0.0              0              0              0              0                 -2                  0   2.000000e+06       0.000000             1472.0             1472.0              1472.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0               2208.0                1472.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2               2944                    0                  0                      -1                       -1                 1                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_LDAP
2       27876  172.16.0.5-192.168.50.1-900-58766-17  172.16.0.5          900   192.168.50.1             58766        17  2018-12-01 11:22:40.255568              2                  2                       0                       2944.0                          0.0                 1472.0                 1472.0                  1472.0                    0.0                    0.0                    0.0                     0.0                    0.0  1.472000e+09    1.000000e+06        2.00000      0.000000           2.0           2.0            2.0      2.000000      0.00000          2.0          2.0            0.0           0.0  0.000000e+00          0.0          0.0              0              0              0              0                 -2                  0   1.000000e+06       0.000000             1472.0             1472.0              1472.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0               2208.0                1472.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2               2944                    0                  0                      -1                       -1                 1                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_LDAP
3       24270  172.16.0.5-192.168.50.1-900-35228-17  172.16.0.5          900   192.168.50.1             35228        17  2018-12-01 11:22:40.256113              1                  2                       0                       2944.0                          0.0                 1472.0                 1472.0                  1472.0                    0.0                    0.0                    0.0                     0.0                    0.0  2.944000e+09    2.000000e+06        1.00000      0.000000           1.0           1.0            1.0      1.000000      0.00000          1.0          1.0            0.0           0.0  0.000000e+00          0.0          0.0              0              0              0              0                 -2                  0   2.000000e+06       0.000000             1472.0             1472.0              1472.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0               2208.0                1472.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2               2944                    0                  0                      -1                       -1                 1                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_LDAP
4        5109  172.16.0.5-192.168.50.1-900-44969-17  172.16.0.5          900   192.168.50.1             44969        17  2018-12-01 11:22:40.256285              2                  2                       0                       2944.0                          0.0                 1472.0                 1472.0                  1472.0                    0.0                    0.0                    0.0                     0.0                    0.0  1.472000e+09    1.000000e+06        2.00000      0.000000           2.0           2.0            2.0      2.000000      0.00000          2.0          2.0            0.0           0.0  0.000000e+00          0.0          0.0              0              0              0              0                 -2                  0   1.000000e+06       0.000000             1472.0             1472.0              1472.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0               2208.0                1472.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2               2944                    0                  0                      -1                       -1                 1                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_LDAP
```

## 5. Giá trị thiếu

```text
Flow Bytes/s    4
```

## 6. Dòng trùng lặp

- Số dòng trùng: **0**

## 7. Phân bố nhãn

Cột nhãn: `Label`

```text
Label
DrDoS_LDAP    499688
BENIGN           312
```

## 8. Tỷ lệ nhãn

```text
Label
DrDoS_LDAP    99.94
BENIGN         0.06
```

## 9. Thống kê đặc trưng số

```text
                                count          mean           std           min           25%           50%           75%           max
Unnamed: 0                   500000.0  1.703990e+04  9.839915e+03  0.000000e+00  8.518000e+03  1.703900e+04  2.556100e+04  3.415700e+04
Source Port                  500000.0  8.457636e+02  1.874341e+03  0.000000e+00  6.570000e+02  8.040000e+02  9.000000e+02  6.551000e+04
Destination Port             500000.0  3.278477e+04  1.892335e+04  0.000000e+00  1.641400e+04  3.281700e+04  4.918600e+04  6.553500e+04
Protocol                     500000.0  1.699228e+01  3.070644e-01  0.000000e+00  1.700000e+01  1.700000e+01  1.700000e+01  1.700000e+01
Flow Duration                500000.0  7.000373e+02  6.320837e+04  0.000000e+00  1.000000e+00  1.000000e+00  2.000000e+00  9.681026e+06
Total Fwd Packets            500000.0  4.583420e+00  4.702849e+02  1.000000e+00  2.000000e+00  2.000000e+00  2.000000e+00  8.622000e+04
Total Backward Packets       500000.0  4.070000e-03  3.698563e-01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.810000e+02
Total Length of Fwd Packets  500000.0  2.933459e+03  2.849064e+02  0.000000e+00  2.944000e+03  2.944000e+03  2.944000e+03  4.121600e+04
Total Length of Bwd Packets  500000.0  1.306288e+00  2.400657e+02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.415500e+05
Fwd Packet Length Max        500000.0  1.462786e+03  6.283765e+01  0.000000e+00  1.472000e+03  1.472000e+03  1.472000e+03  2.911000e+03
Fwd Packet Length Min        500000.0  1.462689e+03  6.410049e+01  0.000000e+00  1.472000e+03  1.472000e+03  1.472000e+03  1.472000e+03
Fwd Packet Length Mean       500000.0  1.462712e+03  6.363630e+01  0.000000e+00  1.472000e+03  1.472000e+03  1.472000e+03  1.472000e+03
Fwd Packet Length Std        500000.0  3.553149e-02  3.782521e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.183893e+03
Bwd Packet Length Max        500000.0  2.828540e-01  2.578755e+01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  3.452000e+03
Bwd Packet Length Min        500000.0  2.367800e-02  1.750362e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  3.230000e+02
Bwd Packet Length Mean       500000.0  9.137098e-02  7.283828e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.997895e+03
Bwd Packet Length Std        500000.0  8.811190e-02  8.453125e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.226362e+03
Flow Bytes/s                 499996.0           inf           NaN  0.000000e+00  1.472000e+09  2.944000e+09  2.944000e+09           inf
Flow Packets/s               500000.0           inf           NaN  8.133326e-01  1.000000e+06  2.000000e+06  2.000000e+06           inf
Flow IAT Mean                500000.0  6.690469e+01  6.550616e+03  0.000000e+00  1.000000e+00  1.000000e+00  2.000000e+00  1.639346e+06
Flow IAT Std                 500000.0  1.237029e+02  1.300294e+04  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  2.839428e+06
Flow IAT Max                 500000.0  3.229920e+02  3.133876e+04  0.000000e+00  1.000000e+00  1.000000e+00  2.000000e+00  5.536117e+06
Flow IAT Min                 500000.0  6.420078e+00  2.816925e+02  0.000000e+00  1.000000e+00  1.000000e+00  2.000000e+00  1.747970e+05
Fwd IAT Total                500000.0  5.461024e+02  5.711222e+04  0.000000e+00  1.000000e+00  1.000000e+00  2.000000e+00  9.681026e+06
Fwd IAT Mean                 500000.0  5.960409e+01  6.860813e+03  0.000000e+00  1.000000e+00  1.000000e+00  2.000000e+00  1.684958e+06
Fwd IAT Std                  500000.0  9.715378e+01  1.226564e+04  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  2.839428e+06
Fwd IAT Max                  500000.0  2.177228e+02  2.453673e+04  0.000000e+00  1.000000e+00  1.000000e+00  2.000000e+00  5.536117e+06
Fwd IAT Min                  500000.0  5.698072e+00  2.021208e+01  0.000000e+00  1.000000e+00  1.000000e+00  2.000000e+00  1.082000e+03
Bwd IAT Total                500000.0  4.314413e+02  4.666992e+04  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  9.054380e+06
Bwd IAT Mean                 500000.0  5.860423e+01  7.250012e+03  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  2.502483e+06
Bwd IAT Std                  500000.0  1.047327e+02  1.214950e+04  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  3.539044e+06
Bwd IAT Max                  500000.0  2.725582e+02  3.079404e+04  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  5.975802e+06
Bwd IAT Min                  500000.0  3.582000e-03  3.923945e-01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  8.300000e+01
Fwd PSH Flags                500000.0  8.200000e-05  9.055023e-03  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00
Bwd PSH Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Fwd URG Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Bwd URG Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Fwd Header Length            500000.0 -1.025690e+08  4.584658e+08 -2.125438e+10  0.000000e+00  2.800000e+01  4.000000e+01  3.335200e+04
Bwd Header Length            500000.0 -1.700341e+04  6.011628e+06 -2.125438e+09  0.000000e+00  0.000000e+00  0.000000e+00  3.644000e+03
Fwd Packets/s                500000.0  1.563274e+06  6.689668e+05  0.000000e+00  1.000000e+06  2.000000e+06  2.000000e+06  3.000000e+06
Bwd Packets/s                500000.0  7.639578e+00  2.148724e+03  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+06
Min Packet Length            500000.0  1.462689e+03  6.410438e+01  0.000000e+00  1.472000e+03  1.472000e+03  1.472000e+03  1.472000e+03
Max Packet Length            500000.0  1.462970e+03  6.300340e+01  0.000000e+00  1.472000e+03  1.472000e+03  1.472000e+03  3.452000e+03
Packet Length Mean           500000.0  1.462739e+03  6.311850e+01  0.000000e+00  1.472000e+03  1.472000e+03  1.472000e+03  1.650435e+03
Packet Length Std            500000.0  7.992525e-02  6.856035e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.189727e+03
Packet Length Variance       500000.0  4.701151e+01  5.320973e+03  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.415450e+06
FIN Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
SYN Flag Count               500000.0  3.800000e-05  6.164303e-03  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00
RST Flag Count               500000.0  8.200000e-05  9.055023e-03  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00
PSH Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
ACK Flag Count               500000.0  2.220000e-04  1.489803e-02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00
URG Flag Count               500000.0  3.560000e-04  1.886462e-02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00
CWE Flag Count               500000.0  1.260000e-04  1.122428e-02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00
ECE Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Down/Up Ratio                500000.0  5.800000e-04  3.117155e-02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  6.000000e+00
Average Packet Size          500000.0  2.193421e+03  9.650892e+01  0.000000e+00  2.208000e+03  2.208000e+03  2.208000e+03  2.208000e+03
Avg Fwd Segment Size         500000.0  1.462712e+03  6.363630e+01  0.000000e+00  1.472000e+03  1.472000e+03  1.472000e+03  1.472000e+03
Avg Bwd Segment Size         500000.0  9.137098e-02  7.283828e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.997895e+03
Fwd Header Length.1          500000.0 -1.025690e+08  4.584658e+08 -2.125438e+10  0.000000e+00  2.800000e+01  4.000000e+01  3.335200e+04
Fwd Avg Bytes/Bulk           500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Fwd Avg Packets/Bulk         500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Fwd Avg Bulk Rate            500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Bwd Avg Bytes/Bulk           500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Bwd Avg Packets/Bulk         500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Bwd Avg Bulk Rate            500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Subflow Fwd Packets          500000.0  4.583420e+00  4.702849e+02  1.000000e+00  2.000000e+00  2.000000e+00  2.000000e+00  8.622000e+04
Subflow Fwd Bytes            500000.0  2.933459e+03  2.849064e+02  0.000000e+00  2.944000e+03  2.944000e+03  2.944000e+03  4.121600e+04
Subflow Bwd Packets          500000.0  4.070000e-03  3.698563e-01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.810000e+02
Subflow Bwd Bytes            500000.0  1.306288e+00  2.400657e+02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.415500e+05
Init_Win_bytes_forward       500000.0  4.829398e+00  4.632938e+02 -1.000000e+00 -1.000000e+00 -1.000000e+00 -1.000000e+00  6.553500e+04
Init_Win_bytes_backward      500000.0  1.661186e+00  3.023146e+02 -1.000000e+00 -1.000000e+00 -1.000000e+00 -1.000000e+00  6.553500e+04
act_data_pkt_fwd             500000.0  1.005674e+00  2.102710e-01  0.000000e+00  1.000000e+00  1.000000e+00  1.000000e+00  5.200000e+01
min_seg_size_forward         500000.0 -5.127814e+07  2.277391e+08 -1.062719e+09  0.000000e+00  1.400000e+01  2.000000e+01  1.480000e+03
Active Mean                  500000.0  4.093600e-02  2.894612e+01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  2.046800e+04
Active Std                   500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Active Max                   500000.0  4.093600e-02  2.894612e+01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  2.046800e+04
Active Min                   500000.0  4.093600e-02  2.894612e+01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  2.046800e+04
Idle Mean                    500000.0  1.036660e+01  7.330296e+03  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  5.183302e+06
Idle Std                     500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Idle Max                     500000.0  1.036660e+01  7.330296e+03  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  5.183302e+06
Idle Min                     500000.0  1.036660e+01  7.330296e+03  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  5.183302e+06
Inbound                      500000.0  9.990720e-01  3.044898e-02  0.000000e+00  1.000000e+00  1.000000e+00  1.000000e+00  1.000000e+00
```

## 10. Giá trị không hợp lệ

- NaN trong cột số: **4**
- Giá trị vô cực: **24,586**

## 11. Biểu đồ

Biểu đồ phân bố nhãn: `reports\figures\DrDoS_LDAP.png`
