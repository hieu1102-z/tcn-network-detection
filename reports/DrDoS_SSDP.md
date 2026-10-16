# Báo cáo EDA - `DrDoS_SSDP.csv`

## 1. Kích thước dữ liệu

- File: `data\raw\DrDoS_SSDP.csv`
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
   Unnamed: 0                               Flow ID   Source IP  Source Port Destination IP  Destination Port  Protocol                   Timestamp  Flow Duration  Total Fwd Packets  Total Backward Packets  Total Length of Fwd Packets  Total Length of Bwd Packets  Fwd Packet Length Max  Fwd Packet Length Min  Fwd Packet Length Mean  Fwd Packet Length Std  Bwd Packet Length Max  Bwd Packet Length Min  Bwd Packet Length Mean  Bwd Packet Length Std  Flow Bytes/s  Flow Packets/s  Flow IAT Mean  Flow IAT Std  Flow IAT Max  Flow IAT Min  Fwd IAT Total  Fwd IAT Mean  Fwd IAT Std  Fwd IAT Max  Fwd IAT Min  Bwd IAT Total   Bwd IAT Mean   Bwd IAT Std  Bwd IAT Max  Bwd IAT Min  Fwd PSH Flags  Bwd PSH Flags  Fwd URG Flags  Bwd URG Flags  Fwd Header Length  Bwd Header Length  Fwd Packets/s  Bwd Packets/s  Min Packet Length  Max Packet Length  Packet Length Mean  Packet Length Std  Packet Length Variance  FIN Flag Count  SYN Flag Count  RST Flag Count  PSH Flag Count  ACK Flag Count  URG Flag Count  CWE Flag Count  ECE Flag Count  Down/Up Ratio  Average Packet Size  Avg Fwd Segment Size  Avg Bwd Segment Size  Fwd Header Length.1  Fwd Avg Bytes/Bulk  Fwd Avg Packets/Bulk  Fwd Avg Bulk Rate  Bwd Avg Bytes/Bulk  Bwd Avg Packets/Bulk  Bwd Avg Bulk Rate  Subflow Fwd Packets  Subflow Fwd Bytes  Subflow Bwd Packets  Subflow Bwd Bytes  Init_Win_bytes_forward  Init_Win_bytes_backward  act_data_pkt_fwd  min_seg_size_forward  Active Mean  Active Std  Active Max  Active Min  Idle Mean  Idle Std  Idle Max  Idle Min SimillarHTTP  Inbound       Label
0          72         172.16.0.5-192.168.50.1-0-0-0  172.16.0.5            0   192.168.50.1                 0         0  2018-12-01 12:23:13.663425      119714230              49476                     214                          0.0                          0.0                    0.0                    0.0                     0.0                    0.0                    0.0                    0.0                     0.0                    0.0  0.000000e+00    4.150718e+02    2409.270261   36195.71635     2001059.0           0.0    119714230.0   2419.691359  36275.32503    2001059.0          0.0    114024102.0  535324.422535  1.232162e+06    5976064.0          1.0              0              0              0              0                  0                  0   4.132842e+02        1.78759                0.0                0.0                 0.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0                  0.0                   0.0                   0.0                    0                   0                     0                  0                   0                     0                  0                49476                  0                  214                  0                      -1                       -1                 0                     0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_SSDP
1       55171  172.16.0.5-192.168.50.1-700-36081-17  172.16.0.5          700   192.168.50.1             36081        17  2018-12-01 12:23:13.663475              2                  2                       0                       2944.0                          0.0                 1472.0                 1472.0                  1472.0                    0.0                    0.0                    0.0                     0.0                    0.0  1.472000e+09    1.000000e+06       2.000000       0.00000           2.0           2.0            2.0      2.000000      0.00000          2.0          2.0            0.0       0.000000  0.000000e+00          0.0          0.0              0              0              0              0                 -2                  0   1.000000e+06        0.00000             1472.0             1472.0              1472.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0               2208.0                1472.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2               2944                    0                  0                      -1                       -1                 1                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_SSDP
2       39545  172.16.0.5-192.168.50.1-701-25269-17  172.16.0.5          701   192.168.50.1             25269        17  2018-12-01 12:23:13.663526              1                  2                       0                       2604.0                          0.0                 1302.0                 1302.0                  1302.0                    0.0                    0.0                    0.0                     0.0                    0.0  2.604000e+09    2.000000e+06       1.000000       0.00000           1.0           1.0            1.0      1.000000      0.00000          1.0          1.0            0.0       0.000000  0.000000e+00          0.0          0.0              0              0              0              0                 -2                  0   2.000000e+06        0.00000             1302.0             1302.0              1302.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0               1953.0                1302.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2               2604                    0                  0                      -1                       -1                 1                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_SSDP
3       20334   172.16.0.5-192.168.50.1-702-2533-17  172.16.0.5          702   192.168.50.1              2533        17  2018-12-01 12:23:13.663622              2                  2                       0                       2944.0                          0.0                 1472.0                 1472.0                  1472.0                    0.0                    0.0                    0.0                     0.0                    0.0  1.472000e+09    1.000000e+06       2.000000       0.00000           2.0           2.0            2.0      2.000000      0.00000          2.0          2.0            0.0       0.000000  0.000000e+00          0.0          0.0              0              0              0              0                 -2                  0   1.000000e+06        0.00000             1472.0             1472.0              1472.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0               2208.0                1472.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2               2944                    0                  0                      -1                       -1                 1                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_SSDP
4       18397  172.16.0.5-192.168.50.1-703-34942-17  172.16.0.5          703   192.168.50.1             34942        17  2018-12-01 12:23:13.663844              2                  2                       0                       2944.0                          0.0                 1472.0                 1472.0                  1472.0                    0.0                    0.0                    0.0                     0.0                    0.0  1.472000e+09    1.000000e+06       2.000000       0.00000           2.0           2.0            2.0      2.000000      0.00000          2.0          2.0            0.0       0.000000  0.000000e+00          0.0          0.0              0              0              0              0                 -2                  0   1.000000e+06        0.00000             1472.0             1472.0              1472.0                0.0                     0.0               0               0               0               0               0               0               0               0            0.0               2208.0                1472.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2               2944                    0                  0                      -1                       -1                 1                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_SSDP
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
DrDoS_SSDP    499867
BENIGN           133
```

## 8. Tỷ lệ nhãn

```text
Label
DrDoS_SSDP    99.97
BENIGN         0.03
```

## 9. Thống kê đặc trưng số

```text
                                count          mean           std           min           25%           50%           75%           max
Unnamed: 0                   500000.0  5.986213e+04  3.603538e+04  0.000000e+00  29032.000000  5.807350e+04  8.953100e+04  1.317320e+05
Source Port                  500000.0  4.280438e+04  1.495360e+04  0.000000e+00  37694.000000  4.534200e+04  5.301200e+04  6.552900e+04
Destination Port             500000.0  3.319531e+04  1.864576e+04  0.000000e+00  17129.000000  3.312500e+04  4.935400e+04  6.553500e+04
Protocol                     500000.0  1.699253e+01  2.931662e-01  0.000000e+00     17.000000  1.700000e+01  1.700000e+01  1.700000e+01
Flow Duration                500000.0  8.801731e+04  1.012433e+06  0.000000e+00      1.000000  4.800000e+01  1.084570e+05  1.197142e+08
Total Fwd Packets            500000.0  3.709776e+00  7.005426e+01  1.000000e+00      2.000000  2.000000e+00  4.000000e+00  4.947600e+04
Total Backward Packets       500000.0  4.218000e-03  4.873774e-01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  2.140000e+02
Total Length of Fwd Packets  500000.0  1.483989e+03  1.230386e+03  0.000000e+00    766.000000  1.398000e+03  2.088000e+03  3.139400e+04
Total Length of Bwd Packets  500000.0  6.394720e-01  1.212515e+02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  6.166000e+04
Fwd Packet Length Max        500000.0  4.710128e+02  2.795148e+02  0.000000e+00    375.000000  3.890000e+02  4.010000e+02  2.920000e+03
Fwd Packet Length Min        500000.0  4.446353e+02  2.887767e+02  0.000000e+00    330.000000  3.750000e+02  4.010000e+02  1.472000e+03
Fwd Packet Length Mean       500000.0  4.565090e+02  2.842518e+02  0.000000e+00    349.500000  3.750000e+02  4.010000e+02  2.131000e+03
Fwd Packet Length Std        500000.0  1.392088e+01  1.579924e+01  0.000000e+00      0.000000  0.000000e+00  3.406367e+01  9.064853e+02
Bwd Packet Length Max        500000.0  1.373980e-01  1.417355e+01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  3.135000e+03
Bwd Packet Length Min        500000.0  6.106000e-03  8.129268e-01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  2.550000e+02
Bwd Packet Length Mean       500000.0  4.605873e-02  5.087144e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.825000e+03
Bwd Packet Length Std        500000.0  5.373387e-02  5.617139e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.237045e+03
Flow Bytes/s                 500000.0           inf           NaN  0.000000e+00  13079.857573  1.636735e+07  7.660000e+08           inf
Flow Packets/s               500000.0           inf           NaN  3.825344e-02     36.909222  4.166667e+04  2.000000e+06           inf
Flow IAT Mean                500000.0  1.866431e+04  1.587291e+05  0.000000e+00      1.000000  4.800000e+01  3.612467e+04  3.485526e+07
Flow IAT Std                 500000.0  2.976584e+04  2.758873e+05  0.000000e+00      0.000000  0.000000e+00  6.094394e+04  6.037107e+07
Flow IAT Max                 500000.0  5.496932e+04  5.740171e+05  0.000000e+00      1.000000  4.800000e+01  1.084060e+05  1.045658e+08
Flow IAT Min                 500000.0  8.640426e+00  2.618645e+03  0.000000e+00      1.000000  1.000000e+00  1.000000e+00  1.846583e+06
Fwd IAT Total                500000.0  8.763857e+04  1.010376e+06  0.000000e+00      1.000000  4.800000e+01  1.084550e+05  1.197142e+08
Fwd IAT Mean                 500000.0  1.876964e+04  1.626365e+05  0.000000e+00      1.000000  4.800000e+01  3.612433e+04  3.485526e+07
Fwd IAT Std                  500000.0  2.986649e+04  2.833846e+05  0.000000e+00      0.000000  0.000000e+00  6.094336e+04  6.037107e+07
Fwd IAT Max                  500000.0  5.472594e+04  5.727163e+05  0.000000e+00      1.000000  4.800000e+01  1.084050e+05  1.045658e+08
Fwd IAT Min                  500000.0  8.376426e+00  2.630779e+03  0.000000e+00      1.000000  1.000000e+00  1.000000e+00  1.846583e+06
Bwd IAT Total                500000.0  4.320204e+03  6.230994e+05  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.180271e+08
Bwd IAT Mean                 500000.0  2.800397e+02  4.151764e+04  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.481339e+07
Bwd IAT Std                  500000.0  6.419546e+02  9.712309e+04  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  2.639689e+07
Bwd IAT Max                  500000.0  1.904771e+03  2.844094e+05  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  5.902535e+07
Bwd IAT Min                  500000.0  1.340000e-03  1.451008e-01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  5.900000e+01
Fwd PSH Flags                500000.0  6.000000e-05  7.745742e-03  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.000000e+00
Bwd PSH Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Fwd URG Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Bwd URG Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Fwd Header Length            500000.0 -2.807905e+07  3.543369e+08 -5.951226e+10      0.000000  4.000000e+01  6.800000e+01  1.494000e+04
Bwd Header Length            500000.0 -2.125428e+04  6.721198e+06 -2.125438e+09      0.000000  0.000000e+00  0.000000e+00  2.944000e+03
Fwd Packets/s                500000.0  8.008957e+05  9.276566e+05  0.000000e+00     36.764706  4.081633e+04  2.000000e+06  2.000000e+06
Bwd Packets/s                500000.0  3.089491e+00  2.591531e+02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  7.692308e+04
Min Packet Length            500000.0  4.446340e+02  2.887780e+02  0.000000e+00    330.000000  3.750000e+02  4.010000e+02  1.472000e+03
Max Packet Length            500000.0  4.710917e+02  2.796860e+02  0.000000e+00    375.000000  3.890000e+02  4.010000e+02  3.135000e+03
Packet Length Mean           500000.0  4.545260e+02  2.849566e+02  0.000000e+00    345.600000  3.750000e+02  4.010000e+02  1.472000e+03
Packet Length Std            500000.0  1.332826e+01  1.565771e+01  0.000000e+00      0.000000  0.000000e+00  3.231563e+01  1.201645e+03
Packet Length Variance       500000.0  4.228058e+02  3.965767e+03  0.000000e+00      0.000000  0.000000e+00  1.044300e+03  1.443952e+06
FIN Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
SYN Flag Count               500000.0  3.400000e-05  5.830859e-03  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.000000e+00
RST Flag Count               500000.0  6.000000e-05  7.745742e-03  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.000000e+00
PSH Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
ACK Flag Count               500000.0  2.240000e-04  1.496497e-02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.000000e+00
URG Flag Count               500000.0  3.960000e-04  1.989583e-02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.000000e+00
CWE Flag Count               500000.0  2.860000e-04  1.690913e-02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.000000e+00
ECE Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Down/Up Ratio                500000.0  7.080000e-04  3.898079e-02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  5.000000e+00
Average Packet Size          500000.0  6.352590e+02  4.467588e+02  0.000000e+00    432.000000  5.625000e+02  5.820000e+02  2.208000e+03
Avg Fwd Segment Size         500000.0  4.565090e+02  2.842518e+02  0.000000e+00    349.500000  3.750000e+02  4.010000e+02  2.131000e+03
Avg Bwd Segment Size         500000.0  4.605873e-02  5.087144e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.825000e+03
Fwd Header Length.1          500000.0 -2.807905e+07  3.543369e+08 -5.951226e+10      0.000000  4.000000e+01  6.800000e+01  1.494000e+04
Fwd Avg Bytes/Bulk           500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Fwd Avg Packets/Bulk         500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Fwd Avg Bulk Rate            500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Bwd Avg Bytes/Bulk           500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Bwd Avg Packets/Bulk         500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Bwd Avg Bulk Rate            500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Subflow Fwd Packets          500000.0  3.709776e+00  7.005426e+01  1.000000e+00      2.000000  2.000000e+00  4.000000e+00  4.947600e+04
Subflow Fwd Bytes            500000.0  1.483989e+03  1.230386e+03  0.000000e+00    766.000000  1.398000e+03  2.088000e+03  3.139400e+04
Subflow Bwd Packets          500000.0  4.218000e-03  4.873774e-01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  2.140000e+02
Subflow Bwd Bytes            500000.0  6.394720e-01  1.212515e+02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  6.166000e+04
Init_Win_bytes_forward       500000.0  7.182822e+00  6.791959e+02 -1.000000e+00     -1.000000 -1.000000e+00 -1.000000e+00  6.553500e+04
Init_Win_bytes_backward      500000.0  1.051432e+00  2.374014e+02 -1.000000e+00     -1.000000 -1.000000e+00 -1.000000e+00  6.553500e+04
act_data_pkt_fwd             500000.0  2.606150e+00  3.260564e+00  0.000000e+00      1.000000  1.000000e+00  3.000000e+00  8.300000e+01
min_seg_size_forward         500000.0 -1.169838e+07  1.108842e+08 -1.062719e+09      0.000000  8.000000e+00  2.000000e+01  1.472000e+03
Active Mean                  500000.0  3.163113e+01  9.505074e+03  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  3.775659e+06
Active Std                   500000.0  1.403081e+01  7.697409e+03  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  5.339584e+06
Active Max                   500000.0  4.244603e+01  1.389457e+04  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  7.551315e+06
Active Min                   500000.0  2.137061e+01  7.186535e+03  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  3.009708e+06
Idle Mean                    500000.0  5.383615e+03  5.343985e+05  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.045658e+08
Idle Std                     500000.0  4.200838e+02  8.282867e+04  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  2.888494e+07
Idle Max                     500000.0  5.848313e+03  5.662921e+05  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.045658e+08
Idle Min                     500000.0  5.059197e+03  5.209066e+05  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.045658e+08
Inbound                      500000.0  9.990680e-01  3.051448e-02  0.000000e+00      1.000000  1.000000e+00  1.000000e+00  1.000000e+00
```

## 10. Giá trị không hợp lệ

- NaN trong cột số: **0**
- Giá trị vô cực: **21,196**

## 11. Biểu đồ

Biểu đồ phân bố nhãn: `reports\figures\DrDoS_SSDP.png`
