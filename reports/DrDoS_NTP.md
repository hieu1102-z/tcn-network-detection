# Báo cáo EDA - `DrDoS_NTP.csv`

## 1. Kích thước dữ liệu

- File: `data\raw\DrDoS_NTP.csv`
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
   Unnamed: 0                                Flow ID       Source IP  Source Port Destination IP  Destination Port  Protocol                   Timestamp  Flow Duration  Total Fwd Packets  Total Backward Packets  Total Length of Fwd Packets  Total Length of Bwd Packets  Fwd Packet Length Max  Fwd Packet Length Min  Fwd Packet Length Mean  Fwd Packet Length Std  Bwd Packet Length Max  Bwd Packet Length Min  Bwd Packet Length Mean  Bwd Packet Length Std  Flow Bytes/s  Flow Packets/s  Flow IAT Mean  Flow IAT Std  Flow IAT Max  Flow IAT Min  Fwd IAT Total  Fwd IAT Mean   Fwd IAT Std  Fwd IAT Max  Fwd IAT Min  Bwd IAT Total  Bwd IAT Mean   Bwd IAT Std  Bwd IAT Max  Bwd IAT Min  Fwd PSH Flags  Bwd PSH Flags  Fwd URG Flags  Bwd URG Flags  Fwd Header Length  Bwd Header Length  Fwd Packets/s  Bwd Packets/s  Min Packet Length  Max Packet Length  Packet Length Mean  Packet Length Std  Packet Length Variance  FIN Flag Count  SYN Flag Count  RST Flag Count  PSH Flag Count  ACK Flag Count  URG Flag Count  CWE Flag Count  ECE Flag Count  Down/Up Ratio  Average Packet Size  Avg Fwd Segment Size  Avg Bwd Segment Size  Fwd Header Length.1  Fwd Avg Bytes/Bulk  Fwd Avg Packets/Bulk  Fwd Avg Bulk Rate  Bwd Avg Bytes/Bulk  Bwd Avg Packets/Bulk  Bwd Avg Bulk Rate  Subflow Fwd Packets  Subflow Fwd Bytes  Subflow Bwd Packets  Subflow Bwd Bytes  Init_Win_bytes_forward  Init_Win_bytes_backward  act_data_pkt_fwd  min_seg_size_forward  Active Mean  Active Std  Active Max  Active Min  Idle Mean       Idle Std   Idle Max   Idle Min          SimillarHTTP  Inbound      Label
0           0     172.16.0.5-192.168.50.1-60675-80-6      172.16.0.5        60675   192.168.50.1                80         6  2018-12-01 09:17:11.183810        5220876                 12                       9                       1928.0                       4290.0                  509.0                    0.0              160.666667             237.878247                 1073.0                    0.0              476.666667             565.257242   1190.987873        4.022313   2.610438e+05  1.117421e+06     5004919.0           2.0       215957.0  1.963245e+04  5.779980e+04     192825.0          2.0      5220754.0     652594.25  1.759944e+06    5005096.0          3.0              0              0              0              0                400                304       2.298465       1.723849                0.0             1073.0          282.636364         424.028587           179800.242424               0               0               0               0               1               0               0               0            0.0           296.095238            160.666667            476.666667                  400                   0                     0                  0                   0                     0                  0                   12               1928                    9               4290                   65535                      243                 4                    32     0.000000    0.000000         0.0         0.0        0.0       0.000000        0.0        0.0  205.174.165.72/c.php        1  DrDoS_NTP
1           7     172.16.0.5-192.168.50.1-60676-80-6      172.16.0.5        60676   192.168.50.1                80         6  2018-12-01 09:17:11.205636       12644252                  5                       2                          0.0                          0.0                    0.0                    0.0                0.000000               0.000000                    0.0                    0.0                0.000000               0.000000      0.000000        0.553611   2.107375e+06  5.161910e+06    12644080.0           1.0     12644252.0  3.161063e+06  6.322011e+06   12644080.0          1.0            1.0          1.00  0.000000e+00          1.0          1.0              0              0              0              0                176                 80       0.395437       0.158175                0.0                0.0            0.000000           0.000000                0.000000               0               0               0               0               1               0               0               0            0.0             0.000000              0.000000              0.000000                  176                   0                     0                  0                   0                     0                  0                    5                  0                    2                  0                   65535                    28960                 0                    32     0.000000    0.000000         0.0         0.0        0.0       0.000000        0.0        0.0                     0        1  DrDoS_NTP
2       12858  192.168.50.7-65.55.163.78-50458-443-6    65.55.163.78          443   192.168.50.7             50458         6  2018-12-01 09:17:12.634569              3                  2                       0                          0.0                          0.0                    0.0                    0.0                0.000000               0.000000                    0.0                    0.0                0.000000               0.000000      0.000000   666666.666667   3.000000e+00  0.000000e+00           3.0           3.0            3.0  3.000000e+00  0.000000e+00          3.0          3.0            0.0          0.00  0.000000e+00          0.0          0.0              0              0              0              0                 40                  0  666666.666667       0.000000                0.0                0.0            0.000000           0.000000                0.000000               0               1               0               0               0               1               0               0            0.0             0.000000              0.000000              0.000000                   40                   0                     0                  0                   0                     0                  0                    2                  0                    0                  0                       0                       -1                 0                    20     0.000000    0.000000         0.0         0.0        0.0       0.000000        0.0        0.0                     0        1     BENIGN
3       10191  192.168.50.7-65.55.163.78-50465-443-6    65.55.163.78          443   192.168.50.7             50465         6  2018-12-01 09:17:13.458370              3                  2                       0                          0.0                          0.0                    0.0                    0.0                0.000000               0.000000                    0.0                    0.0                0.000000               0.000000      0.000000   666666.666667   3.000000e+00  0.000000e+00           3.0           3.0            3.0  3.000000e+00  0.000000e+00          3.0          3.0            0.0          0.00  0.000000e+00          0.0          0.0              0              0              0              0                 40                  0  666666.666667       0.000000                0.0                0.0            0.000000           0.000000                0.000000               0               1               0               0               0               1               0               0            0.0             0.000000              0.000000              0.000000                   40                   0                     0                  0                   0                     0                  0                    2                  0                    0                  0                       0                       -1                 0                    20     0.000000    0.000000         0.0         0.0        0.0       0.000000        0.0        0.0                     0        1     BENIGN
4         239         192.168.50.253-224.0.0.5-0-0-0  192.168.50.253            0      224.0.0.5                 0         0  2018-12-01 09:17:13.470913      114329232                 52                       0                          0.0                          0.0                    0.0                    0.0                0.000000               0.000000                    0.0                    0.0                0.000000               0.000000      0.000000        0.454827   2.241750e+06  4.083247e+06     9950741.0           1.0    114329232.0  2.241750e+06  4.083247e+06    9950741.0          1.0            0.0          0.00  0.000000e+00          0.0          0.0              0              0              0              0                  0                  0       0.454827       0.000000                0.0                0.0            0.000000           0.000000                0.000000               0               0               0               0               0               0               0               0            0.0             0.000000              0.000000              0.000000                    0                   0                     0                  0                   0                     0                  0                   52                  0                    0                  0                      -1                       -1                 0                     0     7.416667    2.466441        15.0         6.0  9527428.0  248706.681286  9950741.0  9092248.0                     0        0     BENIGN
```

## 5. Giá trị thiếu

```text
Flow Bytes/s    21
```

## 6. Dòng trùng lặp

- Số dòng trùng: **0**

## 7. Phân bố nhãn

Cột nhãn: `Label`

```text
Label
DrDoS_NTP    486916
BENIGN        13084
```

## 8. Tỷ lệ nhãn

```text
Label
DrDoS_NTP    97.38
BENIGN        2.62
```

## 9. Thống kê đặc trưng số

```text
                                count          mean           std           min           25%           50%           75%           max
Unnamed: 0                   500000.0  3.207329e+03  2.112882e+03  0.000000e+00  1.549000e+03  3.099000e+03  4.648000e+03  1.588300e+04
Source Port                  500000.0  2.102773e+03  8.510723e+03  0.000000e+00  6.340000e+02  7.220000e+02  8.800000e+02  6.553200e+04
Destination Port             500000.0  3.214331e+04  1.937430e+04  0.000000e+00  1.530400e+04  3.218400e+04  4.905425e+04  6.553500e+04
Protocol                     500000.0  1.674894e+01  1.658141e+00  0.000000e+00  1.700000e+01  1.700000e+01  1.700000e+01  1.700000e+01
Flow Duration                500000.0  2.954876e+05  5.272174e+06  0.000000e+00  3.540000e+02  1.050000e+03  4.866000e+03  1.199959e+08
Total Fwd Packets            500000.0  6.458222e+01  6.511186e+01  1.000000e+00  1.200000e+01  4.000000e+01  9.800000e+01  9.160000e+02
Total Backward Packets       500000.0  2.586300e-01  9.277877e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.862000e+03
Total Length of Fwd Packets  500000.0  2.817630e+04  2.875329e+04  0.000000e+00  5.280000e+03  1.688000e+04  4.312000e+04  1.760000e+05
Total Length of Bwd Packets  500000.0  3.165212e+02  3.270111e+04  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  8.829488e+06
Fwd Packet Length Max        500000.0  4.270076e+02  9.315705e+01  0.000000e+00  4.400000e+02  4.400000e+02  4.400000e+02  3.569000e+03
Fwd Packet Length Min        500000.0  3.440025e+02  1.376407e+02  0.000000e+00  2.240000e+02  4.400000e+02  4.400000e+02  2.020000e+03
Fwd Packet Length Mean       500000.0  4.140893e+02  8.154091e+01  0.000000e+00  4.284800e+02  4.400000e+02  4.400000e+02  2.666087e+03
Fwd Packet Length Std        500000.0  2.472422e+01  4.612544e+01  0.000000e+00  0.000000e+00  0.000000e+00  3.718064e+01  1.365423e+03
Bwd Packet Length Max        500000.0  1.236004e+01  2.898785e+02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  3.796000e+04
Bwd Packet Length Min        500000.0  1.075132e+00  1.300914e+01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.460000e+03
Bwd Packet Length Mean       500000.0  3.604401e+00  5.307990e+01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  5.011060e+03
Bwd Packet Length Std        500000.0  3.368655e+00  6.004548e+01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  7.045095e+03
Flow Bytes/s                 499979.0           inf           NaN  0.000000e+00  4.191519e+06  1.718750e+07  5.707547e+07           inf
Flow Packets/s               500000.0           inf           NaN  3.051751e-02  1.029160e+04  4.034582e+04  1.348087e+05           inf
Flow IAT Mean                500000.0  1.040546e+04  2.619827e+05  0.000000e+00  7.631579e+00  2.609548e+01  1.024122e+02  6.553614e+07
Flow IAT Std                 500000.0  2.787824e+04  5.159690e+05  0.000000e+00  1.619998e+01  5.159834e+01  2.280351e+02  6.293758e+07
Flow IAT Max                 500000.0  1.255669e+05  2.382677e+06  0.000000e+00  5.500000e+01  2.210000e+02  1.079000e+03  1.199480e+08
Flow IAT Min                 500000.0  1.377084e+03  1.876721e+05  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00  6.553614e+07
Fwd IAT Total                500000.0  2.839561e+05  5.257432e+06  0.000000e+00  3.250000e+02  1.000000e+03  4.420250e+03  1.199959e+08
Fwd IAT Mean                 500000.0  1.454469e+04  3.396968e+05  0.000000e+00  7.000000e+00  2.355352e+01  9.230171e+01  6.553614e+07
Fwd IAT Std                  500000.0  3.365643e+04  6.751337e+05  0.000000e+00  1.534952e+01  4.667875e+01  2.062011e+02  6.624844e+07
Fwd IAT Max                  500000.0  1.185751e+05  2.371683e+06  0.000000e+00  5.200000e+01  2.030000e+02  9.890000e+02  1.199480e+08
Fwd IAT Min                  500000.0  1.308980e+03  1.878455e+05  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  6.553614e+07
Bwd IAT Total                500000.0  2.346964e+05  4.801558e+06  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.198410e+08
Bwd IAT Mean                 500000.0  1.092470e+04  2.647787e+05  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  5.450558e+07
Bwd IAT Std                  500000.0  2.795440e+04  6.249633e+05  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  7.708253e+07
Bwd IAT Max                  500000.0  9.902589e+04  2.194600e+06  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.147456e+08
Bwd IAT Min                  500000.0  6.318000e-02  9.615977e-01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  2.580000e+02
Fwd PSH Flags                500000.0  3.210000e-03  5.656591e-02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00
Bwd PSH Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Fwd URG Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Bwd URG Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Fwd Header Length            500000.0 -3.185702e+08  6.397156e+09 -2.125438e+11  0.000000e+00  1.920000e+02  9.600000e+02  8.800000e+04
Bwd Header Length            500000.0 -3.400107e+04  8.501692e+06 -2.125438e+09  0.000000e+00  0.000000e+00  0.000000e+00  3.726400e+04
Fwd Packets/s                500000.0  1.597934e+05  4.023955e+05  0.000000e+00  9.573195e+03  3.956500e+04  1.315193e+05  4.000000e+06
Bwd Packets/s                500000.0  2.188085e+02  1.250648e+04  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  2.000000e+06
Min Packet Length            500000.0  3.439749e+02  1.376146e+02  0.000000e+00  2.240000e+02  4.400000e+02  4.400000e+02  1.460000e+03
Max Packet Length            500000.0  4.352972e+02  2.853230e+02  0.000000e+00  4.400000e+02  4.400000e+02  4.400000e+02  3.796000e+04
Packet Length Mean           500000.0  4.162314e+02  8.165619e+01  0.000000e+00  4.289231e+02  4.400000e+02  4.400000e+02  4.023945e+03
Packet Length Std            500000.0  2.594947e+01  6.517956e+01  0.000000e+00  0.000000e+00  0.000000e+00  3.843076e+01  6.616562e+03
Packet Length Variance       500000.0  4.921741e+03  1.742081e+05  0.000000e+00  0.000000e+00  0.000000e+00  1.476923e+03  4.377889e+07
FIN Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
SYN Flag Count               500000.0  1.020000e-04  1.009900e-02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00
RST Flag Count               500000.0  3.210000e-03  5.656591e-02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00
PSH Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
ACK Flag Count               500000.0  7.218000e-03  8.465173e-02  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00
URG Flag Count               500000.0  1.484800e-02  1.209445e-01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00
CWE Flag Count               500000.0  1.012200e-02  1.000978e-01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00
ECE Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Down/Up Ratio                500000.0  3.408000e-02  2.590341e-01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  2.300000e+01
Average Packet Size          500000.0  4.432663e+02  9.441003e+01  0.000000e+00  4.408736e+02  4.439286e+02  4.537500e+02  4.025779e+03
Avg Fwd Segment Size         500000.0  4.140893e+02  8.154091e+01  0.000000e+00  4.284800e+02  4.400000e+02  4.400000e+02  2.666087e+03
Avg Bwd Segment Size         500000.0  3.604401e+00  5.307990e+01  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  5.011060e+03
Fwd Header Length.1          500000.0 -3.185702e+08  6.397156e+09 -2.125438e+11  0.000000e+00  1.920000e+02  9.600000e+02  8.800000e+04
Fwd Avg Bytes/Bulk           500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Fwd Avg Packets/Bulk         500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Fwd Avg Bulk Rate            500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Bwd Avg Bytes/Bulk           500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Bwd Avg Packets/Bulk         500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Bwd Avg Bulk Rate            500000.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00
Subflow Fwd Packets          500000.0  6.458222e+01  6.511186e+01  1.000000e+00  1.200000e+01  4.000000e+01  9.800000e+01  9.160000e+02
Subflow Fwd Bytes            500000.0  2.817630e+04  2.875329e+04  0.000000e+00  5.280000e+03  1.688000e+04  4.312000e+04  1.760000e+05
Subflow Bwd Packets          500000.0  2.586300e-01  9.277877e+00  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.862000e+03
Subflow Bwd Bytes            500000.0  3.165212e+02  3.270111e+04  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  8.829488e+06
Init_Win_bytes_forward       500000.0  3.477174e+02  4.279012e+03 -1.000000e+00 -1.000000e+00 -1.000000e+00 -1.000000e+00  6.553500e+04
Init_Win_bytes_backward      500000.0  1.191504e+02  2.104908e+03 -1.000000e+00 -1.000000e+00 -1.000000e+00 -1.000000e+00  6.553500e+04
act_data_pkt_fwd             500000.0  6.347840e+01  6.510736e+01  0.000000e+00  1.100000e+01  3.900000e+01  9.700000e+01  3.990000e+02
min_seg_size_forward         500000.0 -6.567587e+06  8.328504e+07 -1.062719e+09  0.000000e+00  8.000000e+00  2.000000e+01  4.400000e+02
Active Mean                  500000.0  2.205626e+03  9.592807e+04  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.721664e+07
Active Std                   500000.0  7.718455e+02  3.490321e+04  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.100562e+07
Active Max                   500000.0  3.201896e+03  1.181930e+05  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.941638e+07
Active Min                   500000.0  1.713407e+03  9.097258e+04  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.721664e+07
Idle Mean                    500000.0  9.507940e+04  2.158726e+06  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.147455e+08
Idle Std                     500000.0  6.147827e+03  3.669957e+05  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  5.072577e+07
Idle Max                     500000.0  1.006132e+05  2.264537e+06  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.147455e+08
Idle Min                     500000.0  8.983655e+04  2.101361e+06  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00  1.147455e+08
Inbound                      500000.0  9.761220e-01  1.526692e-01  0.000000e+00  1.000000e+00  1.000000e+00  1.000000e+00  1.000000e+00
```

## 10. Giá trị không hợp lệ

- NaN trong cột số: **21**
- Giá trị vô cực: **5,836**

## 11. Biểu đồ

Biểu đồ phân bố nhãn: `reports\figures\DrDoS_NTP.png`
