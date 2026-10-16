# Báo cáo EDA - `Syn.csv`

## 1. Kích thước dữ liệu

- File: `data\raw\Syn.csv`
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
   Unnamed: 0                                Flow ID   Source IP  Source Port Destination IP  Destination Port  Protocol                   Timestamp  Flow Duration  Total Fwd Packets  Total Backward Packets  Total Length of Fwd Packets  Total Length of Bwd Packets  Fwd Packet Length Max  Fwd Packet Length Min  Fwd Packet Length Mean  Fwd Packet Length Std  Bwd Packet Length Max  Bwd Packet Length Min  Bwd Packet Length Mean  Bwd Packet Length Std  Flow Bytes/s  Flow Packets/s  Flow IAT Mean  Flow IAT Std  Flow IAT Max  Flow IAT Min  Fwd IAT Total  Fwd IAT Mean   Fwd IAT Std  Fwd IAT Max  Fwd IAT Min  Bwd IAT Total  Bwd IAT Mean  Bwd IAT Std  Bwd IAT Max  Bwd IAT Min  Fwd PSH Flags  Bwd PSH Flags  Fwd URG Flags  Bwd URG Flags  Fwd Header Length  Bwd Header Length  Fwd Packets/s  Bwd Packets/s  Min Packet Length  Max Packet Length  Packet Length Mean  Packet Length Std  Packet Length Variance  FIN Flag Count  SYN Flag Count  RST Flag Count  PSH Flag Count  ACK Flag Count  URG Flag Count  CWE Flag Count  ECE Flag Count  Down/Up Ratio  Average Packet Size  Avg Fwd Segment Size  Avg Bwd Segment Size  Fwd Header Length.1  Fwd Avg Bytes/Bulk  Fwd Avg Packets/Bulk  Fwd Avg Bulk Rate  Bwd Avg Bytes/Bulk  Bwd Avg Packets/Bulk  Bwd Avg Bulk Rate  Subflow Fwd Packets  Subflow Fwd Bytes  Subflow Bwd Packets  Subflow Bwd Bytes  Init_Win_bytes_forward  Init_Win_bytes_backward  act_data_pkt_fwd  min_seg_size_forward    Active Mean     Active Std  Active Max  Active Min     Idle Mean      Idle Std    Idle Max    Idle Min SimillarHTTP  Inbound Label
0      281052  172.16.0.5-192.168.50.1-53058-53058-6  172.16.0.5        53058   192.168.50.1             53058         6  2018-12-01 13:30:30.741451      115799309                 19                       2                          0.0                          0.0                    0.0                    0.0                     0.0                    0.0                    0.0                    0.0                     0.0                    0.0           0.0    1.813482e-01   5.789965e+06  7.370247e+06    21714933.0           0.0    115799309.0  6.433295e+06  7.505277e+06   21714933.0          0.0           48.0          48.0          0.0         48.0         48.0              0              0              0              0                380                 40   1.640770e-01       0.017271                0.0                0.0                 0.0                0.0                     0.0               0               0               0               0               1               0               0               0            0.0                  0.0                   0.0                   0.0                  380                   0                     0                  0                   0                     0                  0                   19                  0                    2                  0                    5840                        0                 0                    20  244280.142857  646237.483665   1709809.0         1.0  1.426117e+07  3.220326e+06  21714933.0  11043464.0            0        1   Syn
1      450424  172.16.0.5-192.168.50.1-32237-32237-6  172.16.0.5        32237   192.168.50.1             32237         6  2018-12-01 13:30:30.741452      113973933                 16                       0                          0.0                          0.0                    0.0                    0.0                     0.0                    0.0                    0.0                    0.0                     0.0                    0.0           0.0    1.403830e-01   7.598262e+06  8.575157e+06    20019405.0           0.0    113973933.0  7.598262e+06  8.575157e+06   20019405.0          0.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                320                  0   1.403830e-01       0.000000                0.0                0.0                 0.0                0.0                     0.0               0               0               0               0               1               0               0               0            0.0                  0.0                   0.0                   0.0                  320                   0                     0                  0                   0                     0                  0                   16                  0                    0                  0                    5840                       -1                 0                    20       9.000000      19.595918        49.0         1.0  1.628198e+07  2.573891e+06  20019405.0  11993631.0            0        1   Syn
2      182979   172.16.0.5-192.168.50.1-60495-9840-6  172.16.0.5        60495   192.168.50.1              9840         6  2018-12-01 13:30:30.741501            112                  2                       2                          0.0                          0.0                    0.0                    0.0                     0.0                    0.0                    0.0                    0.0                     0.0                    0.0           0.0    3.571429e+04   3.733333e+01  6.379916e+01         111.0           0.0            1.0  1.000000e+00  0.000000e+00          1.0          1.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 40                 40   1.785714e+04   17857.142857                0.0                0.0                 0.0                0.0                     0.0               0               0               0               0               1               0               0               0            1.0                  0.0                   0.0                   0.0                   40                   0                     0                  0                   0                     0                  0                    2                  0                    2                  0                    5840                        0                 0                    20       0.000000       0.000000         0.0         0.0  0.000000e+00  0.000000e+00         0.0         0.0            0        1   Syn
3       41540  172.16.0.5-192.168.50.1-59724-59724-6  172.16.0.5        59724   192.168.50.1             59724         6  2018-12-01 13:30:30.741563      105985004                 16                       0                          0.0                          0.0                    0.0                    0.0                     0.0                    0.0                    0.0                    0.0                     0.0                    0.0           0.0    1.509648e-01   7.065667e+06  8.074003e+06    20954123.0           1.0    105985004.0  7.065667e+06  8.074003e+06   20954123.0          1.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                320                  0   1.509648e-01       0.000000                0.0                0.0                 0.0                0.0                     0.0               0               0               0               0               1               0               0               0            0.0                  0.0                   0.0                   0.0                  320                   0                     0                  0                   0                     0                  0                   16                  0                    0                  0                    5840                       -1                 0                    20       7.857143      17.705259        48.0         1.0  1.514071e+07  3.077366e+06  20954123.0  11120336.0            0        1   Syn
4      358711  172.16.0.5-192.168.50.1-60496-32538-6  172.16.0.5        60496   192.168.50.1             32538         6  2018-12-01 13:30:30.741565              1                  2                       0                          0.0                          0.0                    0.0                    0.0                     0.0                    0.0                    0.0                    0.0                     0.0                    0.0           0.0    2.000000e+06   1.000000e+00  0.000000e+00           1.0           1.0            1.0  1.000000e+00  0.000000e+00          1.0          1.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 40                  0   2.000000e+06       0.000000                0.0                0.0                 0.0                0.0                     0.0               0               0               0               0               1               0               0               0            0.0                  0.0                   0.0                   0.0                   40                   0                     0                  0                   0                     0                  0                    2                  0                    0                  0                    5840                       -1                 0                    20       0.000000       0.000000         0.0         0.0  0.000000e+00  0.000000e+00         0.0         0.0            0        1   Syn
```

## 5. Giá trị thiếu

```text
Flow Bytes/s    59150
```

## 6. Dòng trùng lặp

- Số dòng trùng: **0**

## 7. Phân bố nhãn

Cột nhãn: `Label`

```text
Label
Syn       499838
BENIGN       162
```

## 8. Tỷ lệ nhãn

```text
Label
Syn       99.97
BENIGN     0.03
```

## 9. Thống kê đặc trưng số

```text
                                count          mean           std       min            25%        50%           75%           max
Unnamed: 0                   500000.0  3.888867e+05  2.244693e+05  0.000000  194632.750000   389154.5  5.833292e+05  7.774320e+05
Source Port                  500000.0  3.610503e+04  1.888960e+04  0.000000   19701.000000    35710.5  5.346400e+04  6.553200e+04
Destination Port             500000.0  3.282845e+04  1.890821e+04  0.000000   16476.000000    32873.0  4.917900e+04  6.553500e+04
Protocol                     500000.0  6.002592e+00  1.712348e-01  0.000000       6.000000        6.0  6.000000e+00  1.700000e+01
Flow Duration                500000.0  1.301786e+07  3.368041e+07  0.000000       1.000000        1.0  5.000000e+01  1.199997e+08
Total Fwd Packets            500000.0  3.546806e+00  7.401576e+00  1.000000       2.000000        2.0  2.000000e+00  4.360000e+03
Total Backward Packets       500000.0  3.720640e-01  1.544186e+00  0.000000       0.000000        0.0  0.000000e+00  8.170000e+02
Total Length of Fwd Packets  500000.0  4.578860e-01  6.445931e+01  0.000000       0.000000        0.0  0.000000e+00  3.253000e+04
Total Length of Bwd Packets  500000.0  3.438038e+00  2.081494e+03  0.000000       0.000000        0.0  0.000000e+00  1.468048e+06
Fwd Packet Length Max        500000.0  1.470780e-01  1.303051e+01  0.000000       0.000000        0.0  0.000000e+00  2.847000e+03
Fwd Packet Length Min        500000.0  1.017800e-01  1.063670e+01  0.000000       0.000000        0.0  0.000000e+00  1.472000e+03
Fwd Packet Length Mean       500000.0  1.102887e-01  1.072204e+01  0.000000       0.000000        0.0  0.000000e+00  1.472000e+03
Fwd Packet Length Std        500000.0  1.436738e-02  2.219595e+00  0.000000       0.000000        0.0  0.000000e+00  9.191315e+02
Bwd Packet Length Max        500000.0  1.067880e-01  1.446719e+01  0.000000       0.000000        0.0  0.000000e+00  3.548000e+03
Bwd Packet Length Min        500000.0  1.693000e-02  1.524407e+00  0.000000       0.000000        0.0  0.000000e+00  3.270000e+02
Bwd Packet Length Mean       500000.0  3.950359e-02  4.497565e+00  0.000000       0.000000        0.0  0.000000e+00  1.796876e+03
Bwd Packet Length Std        500000.0  2.982084e-02  4.613149e+00  0.000000       0.000000        0.0  0.000000e+00  1.140673e+03
Flow Bytes/s                 440850.0           inf           NaN  0.000000       0.000000        0.0  0.000000e+00           inf
Flow Packets/s               500000.0           inf           NaN  0.034732   40816.326531  2000000.0  2.000000e+06           inf
Flow IAT Mean                500000.0  9.977129e+05  2.628541e+06  0.000000       1.000000        1.0  4.033333e+01  3.838869e+07
Flow IAT Std                 500000.0  1.366283e+06  3.638957e+06  0.000000       0.000000        0.0  0.000000e+00  6.649116e+07
Flow IAT Max                 500000.0  3.724231e+06  1.000210e+07  0.000000       1.000000        1.0  4.900000e+01  1.151661e+08
Flow IAT Min                 500000.0  5.887078e+00  9.815256e+01  0.000000       1.000000        1.0  1.000000e+00  5.495100e+04
Fwd IAT Total                500000.0  1.301779e+07  3.368043e+07  0.000000       1.000000        1.0  4.600000e+01  1.199997e+08
Fwd IAT Mean                 500000.0  1.088784e+06  2.841664e+06  0.000000       1.000000        1.0  4.600000e+01  3.838869e+07
Fwd IAT Std                  500000.0  1.399734e+06  3.730611e+06  0.000000       0.000000        0.0  0.000000e+00  6.649116e+07
Fwd IAT Max                  500000.0  3.724189e+06  1.000212e+07  0.000000       1.000000        1.0  4.600000e+01  1.151661e+08
Fwd IAT Min                  500000.0  6.286876e+00  1.552422e+01  0.000000       1.000000        1.0  1.000000e+00  7.640000e+02
Bwd IAT Total                500000.0  9.590960e+05  7.849791e+06  0.000000       0.000000        0.0  0.000000e+00  1.197442e+08
Bwd IAT Mean                 500000.0  2.763374e+05  2.274651e+06  0.000000       0.000000        0.0  0.000000e+00  3.991473e+07
Bwd IAT Std                  500000.0  4.752350e+05  3.928062e+06  0.000000       0.000000        0.0  0.000000e+00  6.913433e+07
Bwd IAT Max                  500000.0  8.740794e+05  7.163353e+06  0.000000       0.000000        0.0  0.000000e+00  1.197442e+08
Bwd IAT Min                  500000.0  6.738280e-01  5.112554e+00  0.000000       0.000000        0.0  0.000000e+00  2.040000e+02
Fwd PSH Flags                500000.0  6.200000e-05  7.873772e-03  0.000000       0.000000        0.0  0.000000e+00  1.000000e+00
Bwd PSH Flags                500000.0  0.000000e+00  0.000000e+00  0.000000       0.000000        0.0  0.000000e+00  0.000000e+00
Fwd URG Flags                500000.0  0.000000e+00  0.000000e+00  0.000000       0.000000        0.0  0.000000e+00  0.000000e+00
Bwd URG Flags                500000.0  0.000000e+00  0.000000e+00  0.000000       0.000000        0.0  0.000000e+00  0.000000e+00
Fwd Header Length            500000.0  7.076350e+01  8.206355e+01  0.000000      40.000000       40.0  4.000000e+01  1.219200e+04
Bwd Header Length            500000.0  7.438032e+00  3.030641e+01  0.000000       0.000000        0.0  0.000000e+00  1.636400e+04
Fwd Packets/s                500000.0  1.077740e+06  9.808265e+05  0.000000       0.479939  2000000.0  2.000000e+06  2.000000e+06
Bwd Packets/s                500000.0  2.319389e+03  1.265375e+04  0.000000       0.000000        0.0  0.000000e+00  1.000000e+06
Min Packet Length            500000.0  1.017800e-01  1.063670e+01  0.000000       0.000000        0.0  0.000000e+00  1.472000e+03
Max Packet Length            500000.0  2.148560e-01  1.850659e+01  0.000000       0.000000        0.0  0.000000e+00  3.548000e+03
Packet Length Mean           500000.0  1.221613e-01  1.095481e+01  0.000000       0.000000        0.0  0.000000e+00  1.472000e+03
Packet Length Std            500000.0  3.369533e-02  4.093909e+00  0.000000       0.000000        0.0  0.000000e+00  1.087898e+03
Packet Length Variance       500000.0  1.676119e+01  3.143726e+03  0.000000       0.000000        0.0  0.000000e+00  1.183522e+06
FIN Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000       0.000000        0.0  0.000000e+00  0.000000e+00
SYN Flag Count               500000.0  1.420000e-04  1.191554e-02  0.000000       0.000000        0.0  0.000000e+00  1.000000e+00
RST Flag Count               500000.0  6.200000e-05  7.873772e-03  0.000000       0.000000        0.0  0.000000e+00  1.000000e+00
PSH Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000       0.000000        0.0  0.000000e+00  0.000000e+00
ACK Flag Count               500000.0  9.994320e-01  2.382600e-02  0.000000       1.000000        1.0  1.000000e+00  1.000000e+00
URG Flag Count               500000.0  3.180000e-04  1.782974e-02  0.000000       0.000000        0.0  0.000000e+00  1.000000e+00
CWE Flag Count               500000.0  9.000000e-05  9.486416e-03  0.000000       0.000000        0.0  0.000000e+00  1.000000e+00
ECE Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000       0.000000        0.0  0.000000e+00  0.000000e+00
Down/Up Ratio                500000.0  9.113200e-02  2.882137e-01  0.000000       0.000000        0.0  0.000000e+00  7.000000e+00
Average Packet Size          500000.0  1.734174e-01  1.618291e+01  0.000000       0.000000        0.0  0.000000e+00  2.208000e+03
Avg Fwd Segment Size         500000.0  1.102887e-01  1.072204e+01  0.000000       0.000000        0.0  0.000000e+00  1.472000e+03
Avg Bwd Segment Size         500000.0  3.950359e-02  4.497565e+00  0.000000       0.000000        0.0  0.000000e+00  1.796876e+03
Fwd Header Length.1          500000.0  7.076350e+01  8.206355e+01  0.000000      40.000000       40.0  4.000000e+01  1.219200e+04
Fwd Avg Bytes/Bulk           500000.0  0.000000e+00  0.000000e+00  0.000000       0.000000        0.0  0.000000e+00  0.000000e+00
Fwd Avg Packets/Bulk         500000.0  0.000000e+00  0.000000e+00  0.000000       0.000000        0.0  0.000000e+00  0.000000e+00
Fwd Avg Bulk Rate            500000.0  0.000000e+00  0.000000e+00  0.000000       0.000000        0.0  0.000000e+00  0.000000e+00
Bwd Avg Bytes/Bulk           500000.0  0.000000e+00  0.000000e+00  0.000000       0.000000        0.0  0.000000e+00  0.000000e+00
Bwd Avg Packets/Bulk         500000.0  0.000000e+00  0.000000e+00  0.000000       0.000000        0.0  0.000000e+00  0.000000e+00
Bwd Avg Bulk Rate            500000.0  0.000000e+00  0.000000e+00  0.000000       0.000000        0.0  0.000000e+00  0.000000e+00
Subflow Fwd Packets          500000.0  3.546806e+00  7.401576e+00  1.000000       2.000000        2.0  2.000000e+00  4.360000e+03
Subflow Fwd Bytes            500000.0  4.578860e-01  6.445931e+01  0.000000       0.000000        0.0  0.000000e+00  3.253000e+04
Subflow Bwd Packets          500000.0  3.720640e-01  1.544186e+00  0.000000       0.000000        0.0  0.000000e+00  8.170000e+02
Subflow Bwd Bytes            500000.0  3.438038e+00  2.081494e+03  0.000000       0.000000        0.0  0.000000e+00  1.468048e+06
Init_Win_bytes_forward       500000.0  5.840163e+03  4.223333e+02 -1.000000    5840.000000     5840.0  5.840000e+03  6.553500e+04
Init_Win_bytes_backward      500000.0 -1.639180e-01  1.360887e+02 -1.000000      -1.000000       -1.0 -1.000000e+00  6.072000e+04
act_data_pkt_fwd             500000.0  1.360000e-03  1.621302e-01  0.000000       0.000000        0.0  0.000000e+00  7.600000e+01
min_seg_size_forward         500000.0  2.000066e+01  1.155144e-01  0.000000      20.000000       20.0  2.000000e+01  4.000000e+01
Active Mean                  500000.0  3.464140e+03  5.220132e+04  0.000000       0.000000        0.0  0.000000e+00  6.775650e+06
Active Std                   500000.0  7.294720e+03  1.033528e+05  0.000000       0.000000        0.0  0.000000e+00  3.458125e+06
Active Max                   500000.0  1.624109e+04  2.269290e+05  0.000000       0.000000        0.0  0.000000e+00  8.296237e+06
Active Min                   500000.0  6.646161e+01  1.430552e+04  0.000000       0.000000        0.0  0.000000e+00  6.775650e+06
Idle Mean                    500000.0  2.409798e+06  6.388571e+06  0.000000       0.000000        0.0  0.000000e+00  1.151661e+08
Idle Std                     500000.0  8.825581e+05  2.725097e+06  0.000000       0.000000        0.0  0.000000e+00  5.727195e+07
Idle Max                     500000.0  3.705243e+06  1.000523e+07  0.000000       0.000000        0.0  0.000000e+00  1.151661e+08
Idle Min                     500000.0  1.537315e+06  4.194996e+06  0.000000       0.000000        0.0  0.000000e+00  1.151661e+08
Inbound                      500000.0  9.996600e-01  1.843597e-02  0.000000       1.000000        1.0  1.000000e+00  1.000000e+00
```

## 10. Giá trị không hợp lệ

- NaN trong cột số: **59,150**
- Giá trị vô cực: **118,324**

## 11. Biểu đồ

Biểu đồ phân bố nhãn: `reports\figures\Syn.png`
