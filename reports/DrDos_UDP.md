# Báo cáo EDA - `DrDos_UDP.csv`

## 1. Kích thước dữ liệu

- File: `data\raw\DrDos_UDP.csv`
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
   Unnamed: 0                                 Flow ID   Source IP  Source Port Destination IP  Destination Port  Protocol                   Timestamp  Flow Duration  Total Fwd Packets  Total Backward Packets  Total Length of Fwd Packets  Total Length of Bwd Packets  Fwd Packet Length Max  Fwd Packet Length Min  Fwd Packet Length Mean  Fwd Packet Length Std  Bwd Packet Length Max  Bwd Packet Length Min  Bwd Packet Length Mean  Bwd Packet Length Std  Flow Bytes/s  Flow Packets/s  Flow IAT Mean  Flow IAT Std  Flow IAT Max  Flow IAT Min  Fwd IAT Total  Fwd IAT Mean   Fwd IAT Std  Fwd IAT Max  Fwd IAT Min  Bwd IAT Total  Bwd IAT Mean  Bwd IAT Std  Bwd IAT Max  Bwd IAT Min  Fwd PSH Flags  Bwd PSH Flags  Fwd URG Flags  Bwd URG Flags  Fwd Header Length  Bwd Header Length  Fwd Packets/s  Bwd Packets/s  Min Packet Length  Max Packet Length  Packet Length Mean  Packet Length Std  Packet Length Variance  FIN Flag Count  SYN Flag Count  RST Flag Count  PSH Flag Count  ACK Flag Count  URG Flag Count  CWE Flag Count  ECE Flag Count  Down/Up Ratio  Average Packet Size  Avg Fwd Segment Size  Avg Bwd Segment Size  Fwd Header Length.1  Fwd Avg Bytes/Bulk  Fwd Avg Packets/Bulk  Fwd Avg Bulk Rate  Bwd Avg Bytes/Bulk  Bwd Avg Packets/Bulk  Bwd Avg Bulk Rate  Subflow Fwd Packets  Subflow Fwd Bytes  Subflow Bwd Packets  Subflow Bwd Bytes  Init_Win_bytes_forward  Init_Win_bytes_backward  act_data_pkt_fwd  min_seg_size_forward  Active Mean  Active Std  Active Max  Active Min  Idle Mean  Idle Std  Idle Max  Idle Min SimillarHTTP  Inbound      Label
0      101418   172.16.0.5-192.168.50.1-43443-6652-17  172.16.0.5        43443   192.168.50.1              6652        17  2018-12-01 12:36:57.628026         218395                  6                       0                       2088.0                          0.0                  393.0                  321.0                   348.0              35.088460                    0.0                    0.0                     0.0                    0.0  9.560658e+03    2.747316e+01   43679.000000  59812.246961      110075.0           0.0       218395.0  43679.000000  59812.246961     110075.0          0.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 -6                  0   2.747316e+01            0.0              321.0              393.0          344.142857          33.617597             1130.142857               0               0               0               0               0               0               0               0            0.0               401.50                 348.0                   0.0                   -6                   0                     0                  0                   0                     0                  0                    6               2088                    0                  0                      -1                       -1                 5                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_UDP
1       21564   172.16.0.5-192.168.50.1-54741-9712-17  172.16.0.5        54741   192.168.50.1              9712        17  2018-12-01 12:36:57.628076         108219                  4                       0                       1398.0                          0.0                  369.0                  330.0                   349.5              22.516660                    0.0                    0.0                     0.0                    0.0  1.291825e+04    3.696209e+01   36073.000000  62478.536731      108217.0           1.0       108219.0  36073.000000  62478.536731     108217.0          1.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 -4                  0   3.696209e+01            0.0              330.0              369.0          345.600000          21.361180              456.300000               0               0               0               0               0               0               0               0            0.0               432.00                 349.5                   0.0                   -4                   0                     0                  0                   0                     0                  0                    4               1398                    0                  0                      -1                       -1                 3                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_UDP
2       23389   172.16.0.5-192.168.50.1-56589-4680-17  172.16.0.5        56589   192.168.50.1              4680        17  2018-12-01 12:36:57.628164         104579                  4                       0                       1438.0                          0.0                  389.0                  330.0                   359.5              34.063666                    0.0                    0.0                     0.0                    0.0  1.375037e+04    3.824860e+01   34859.666667  60376.981751      104577.0           1.0       104579.0  34859.666667  60376.981751     104577.0          1.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 -4                  0   3.824860e+01            0.0              330.0              389.0          353.600000          32.315631             1044.300000               0               0               0               0               0               0               0               0            0.0               442.00                 359.5                   0.0                   -4                   0                     0                  0                   0                     0                  0                    4               1438                    0                  0                      -1                       -1                 3                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_UDP
3       48872   172.16.0.5-192.168.50.1-40233-2644-17  172.16.0.5        40233   192.168.50.1              2644        17  2018-12-01 12:36:57.628166         110967                  4                       0                       1544.0                          0.0                  389.0                  383.0                   386.0               3.464102                    0.0                    0.0                     0.0                    0.0  1.391405e+04    3.604675e+01   36989.000000  64065.095270      110965.0           1.0       110967.0  36989.000000  64065.095270     110965.0          1.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 -4                  0   3.604675e+01            0.0              383.0              389.0          386.600000           3.286335               10.800000               0               0               0               0               0               0               0               0            0.0               483.25                 386.0                   0.0                   -4                   0                     0                  0                   0                     0                  0                    4               1544                    0                  0                      -1                       -1                 3                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_UDP
4       80354  172.16.0.5-192.168.50.1-33989-16901-17  172.16.0.5        33989   192.168.50.1             16901        17  2018-12-01 12:36:57.628217              1                  2                       0                        766.0                          0.0                  383.0                  383.0                   383.0               0.000000                    0.0                    0.0                     0.0                    0.0  7.660000e+08    2.000000e+06       1.000000      0.000000           1.0           1.0            1.0      1.000000      0.000000          1.0          1.0            0.0           0.0          0.0          0.0          0.0              0              0              0              0                 -2                  0   2.000000e+06            0.0              383.0              383.0          383.000000           0.000000                0.000000               0               0               0               0               0               0               0               0            0.0               574.50                 383.0                   0.0                   -2                   0                     0                  0                   0                     0                  0                    2                766                    0                  0                      -1                       -1                 1                    -1          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0        1  DrDoS_UDP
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
DrDoS_UDP    499001
BENIGN          999
```

## 8. Tỷ lệ nhãn

```text
Label
DrDoS_UDP    99.8
BENIGN        0.2
```

## 9. Thống kê đặc trưng số

```text
                                count          mean           std           min           25%           50%           75%           max
Unnamed: 0                   500000.0  6.096872e+04  3.543347e+04  0.000000e+00  30367.000000  6.075900e+04  9.112800e+04  1.290540e+05
Source Port                  500000.0  4.646168e+04  9.514766e+03  0.000000e+00  39761.000000  4.694700e+04  5.398225e+04  6.553000e+04
Destination Port             500000.0  3.323383e+04  1.870737e+04  0.000000e+00  17118.000000  3.325450e+04  4.946000e+04  6.553500e+04
Protocol                     500000.0  1.696858e+01  5.953365e-01  0.000000e+00     17.000000  1.700000e+01  1.700000e+01  1.700000e+01
Flow Duration                500000.0  1.209483e+05  1.632631e+06  0.000000e+00      1.000000  5.200000e+01  1.088470e+05  1.200000e+08
Total Fwd Packets            500000.0  3.834674e+00  6.050457e+00  1.000000e+00      2.000000  4.000000e+00  4.000000e+00  2.232000e+03
Total Backward Packets       500000.0  2.307400e-02  1.352891e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  3.610000e+02
Total Length of Fwd Packets  500000.0  1.399072e+03  1.195945e+03  0.000000e+00    766.000000  1.398000e+03  1.438000e+03  5.907600e+04
Total Length of Bwd Packets  500000.0  4.398784e+00  4.517068e+02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.732320e+05
Fwd Packet Length Max        500000.0  3.954698e+02  1.055317e+02  0.000000e+00    375.000000  3.890000e+02  3.930000e+02  3.547000e+03
Fwd Packet Length Min        500000.0  3.663459e+02  1.111340e+02  0.000000e+00    330.000000  3.740000e+02  3.830000e+02  1.472000e+03
Fwd Packet Length Mean       500000.0  3.794329e+02  1.071694e+02  0.000000e+00    349.500000  3.750000e+02  3.830000e+02  1.472000e+03
Fwd Packet Length Std        500000.0  1.525118e+01  1.709310e+01  0.000000e+00      0.000000  0.000000e+00  3.406367e+01  1.085286e+03
Bwd Packet Length Max        500000.0  8.771540e-01  4.132360e+01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  3.413000e+03
Bwd Packet Length Min        500000.0  7.892600e-02  3.066047e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  3.230000e+02
Bwd Packet Length Mean       500000.0  2.700010e-01  1.143672e+01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.673412e+03
Bwd Packet Length Std        500000.0  2.728152e-01  1.361527e+01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.304334e+03
Flow Bytes/s                 499999.0           inf           NaN  0.000000e+00  12965.212795  1.500000e+07  7.500000e+08           inf
Flow Packets/s               500000.0           inf           NaN  3.427990e-02     36.754571  3.921569e+04  2.000000e+06           inf
Flow IAT Mean                500000.0  2.158790e+04  2.140189e+05  0.000000e+00      1.000000  5.000000e+01  3.627667e+04  3.889549e+07
Flow IAT Std                 500000.0  3.482671e+04  3.754739e+05  0.000000e+00      0.000000  5.773503e-01  6.121876e+04  6.736895e+07
Flow IAT Max                 500000.0  6.715393e+04  8.068819e+05  0.000000e+00      1.000000  5.100000e+01  1.088200e+05  1.166865e+08
Flow IAT Min                 500000.0  4.135178e+01  8.983948e+03  0.000000e+00      1.000000  1.000000e+00  1.000000e+00  2.875592e+06
Fwd IAT Total                500000.0  1.194093e+05  1.627875e+06  0.000000e+00      1.000000  5.100000e+01  1.088450e+05  1.200000e+08
Fwd IAT Mean                 500000.0  2.196497e+04  2.193503e+05  0.000000e+00      1.000000  5.000000e+01  3.627600e+04  3.889549e+07
Fwd IAT Std                  500000.0  3.512269e+04  3.854345e+05  0.000000e+00      0.000000  0.000000e+00  6.121645e+04  6.736895e+07
Fwd IAT Max                  500000.0  6.616649e+04  8.038156e+05  0.000000e+00      1.000000  5.000000e+01  1.088190e+05  1.166865e+08
Fwd IAT Min                  500000.0  3.812578e+01  8.948576e+03  0.000000e+00      1.000000  1.000000e+00  1.000000e+00  2.875592e+06
Bwd IAT Total                500000.0  1.702311e+04  1.188577e+06  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.199999e+08
Bwd IAT Mean                 500000.0  1.115861e+03  5.989114e+04  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.180080e+07
Bwd IAT Std                  500000.0  2.282598e+03  1.336114e+05  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  2.638739e+07
Bwd IAT Max                  500000.0  6.568568e+03  4.491237e+05  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  5.918554e+07
Bwd IAT Min                  500000.0  7.592000e-03  2.997975e-01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.000000e+02
Fwd PSH Flags                500000.0  2.100000e-04  1.448987e-02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.000000e+00
Bwd PSH Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Fwd URG Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Bwd URG Flags                500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Fwd Header Length            500000.0 -1.843496e+08  1.041564e+09 -2.550526e+10      0.000000  4.000000e+01  8.000000e+01  1.297400e+04
Bwd Header Length            500000.0  4.734240e-01  1.681427e+01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  3.864000e+03
Fwd Packets/s                500000.0  7.731591e+05  9.209041e+05  0.000000e+00     36.736006  3.942183e+03  2.000000e+06  4.000000e+06
Bwd Packets/s                500000.0  2.320532e+01  2.875792e+03  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.000000e+06
Min Packet Length            500000.0  3.663452e+02  1.111362e+02  0.000000e+00    330.000000  3.740000e+02  3.830000e+02  1.472000e+03
Max Packet Length            500000.0  3.959910e+02  1.100358e+02  0.000000e+00    375.000000  3.890000e+02  3.930000e+02  3.547000e+03
Packet Length Mean           500000.0  3.773486e+02  1.075865e+02  0.000000e+00    345.600000  3.750000e+02  3.830000e+02  1.472000e+03
Packet Length Std            500000.0  1.471927e+01  1.871870e+01  0.000000e+00      0.000000  0.000000e+00  3.231563e+01  1.232634e+03
Packet Length Variance       500000.0  5.670461e+02  8.595756e+03  0.000000e+00      0.000000  0.000000e+00  1.044300e+03  1.519387e+06
FIN Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
SYN Flag Count               500000.0  1.800000e-04  1.341521e-02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.000000e+00
RST Flag Count               500000.0  2.100000e-04  1.448987e-02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.000000e+00
PSH Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
ACK Flag Count               500000.0  1.230000e-03  3.504982e-02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.000000e+00
URG Flag Count               500000.0  1.478000e-03  3.841638e-02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.000000e+00
CWE Flag Count               500000.0  9.300000e-04  3.048175e-02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.000000e+00
ECE Flag Count               500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Down/Up Ratio                500000.0  3.548000e-03  8.228867e-02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  6.000000e+00
Average Packet Size          500000.0  5.154328e+02  1.811015e+02  0.000000e+00    432.000000  5.138333e+02  5.745000e+02  2.208000e+03
Avg Fwd Segment Size         500000.0  3.794329e+02  1.071694e+02  0.000000e+00    349.500000  3.750000e+02  3.830000e+02  1.472000e+03
Avg Bwd Segment Size         500000.0  2.700010e-01  1.143672e+01  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.673412e+03
Fwd Header Length.1          500000.0 -1.843496e+08  1.041564e+09 -2.550526e+10      0.000000  4.000000e+01  8.000000e+01  1.297400e+04
Fwd Avg Bytes/Bulk           500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Fwd Avg Packets/Bulk         500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Fwd Avg Bulk Rate            500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Bwd Avg Bytes/Bulk           500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Bwd Avg Packets/Bulk         500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Bwd Avg Bulk Rate            500000.0  0.000000e+00  0.000000e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  0.000000e+00
Subflow Fwd Packets          500000.0  3.834674e+00  6.050457e+00  1.000000e+00      2.000000  4.000000e+00  4.000000e+00  2.232000e+03
Subflow Fwd Bytes            500000.0  1.399072e+03  1.195945e+03  0.000000e+00    766.000000  1.398000e+03  1.438000e+03  5.907600e+04
Subflow Bwd Packets          500000.0  2.307400e-02  1.352891e+00  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  3.610000e+02
Subflow Bwd Bytes            500000.0  4.398784e+00  4.517068e+02  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.732320e+05
Init_Win_bytes_forward       500000.0  4.738733e+01  1.621057e+03 -1.000000e+00     -1.000000 -1.000000e+00 -1.000000e+00  6.553500e+04
Init_Win_bytes_backward      500000.0  1.075652e+01  6.081840e+02 -1.000000e+00     -1.000000 -1.000000e+00 -1.000000e+00  6.553500e+04
act_data_pkt_fwd             500000.0  2.803598e+00  3.335513e+00  0.000000e+00      1.000000  1.000000e+00  3.000000e+00  1.670000e+02
min_seg_size_forward         500000.0 -5.520820e+07  2.358453e+08 -1.062719e+09      0.000000  2.000000e+01  2.000000e+01  1.472000e+03
Active Mean                  500000.0  6.314793e+02  1.201960e+05  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  6.151289e+07
Active Std                   500000.0  2.850161e+02  7.752743e+04  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  4.868047e+07
Active Max                   500000.0  8.895306e+02  1.636060e+05  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  7.286843e+07
Active Min                   500000.0  4.177469e+02  9.701169e+04  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  6.151289e+07
Idle Mean                    500000.0  1.130389e+04  7.728399e+05  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.166865e+08
Idle Std                     500000.0  5.978128e+02  9.109677e+04  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  3.551041e+07
Idle Max                     500000.0  1.193128e+04  7.970878e+05  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.166865e+08
Idle Min                     500000.0  1.082910e+04  7.600640e+05  0.000000e+00      0.000000  0.000000e+00  0.000000e+00  1.166865e+08
Inbound                      500000.0  9.957340e-01  6.517522e-02  0.000000e+00      1.000000  1.000000e+00  1.000000e+00  1.000000e+00
```

## 10. Giá trị không hợp lệ

- NaN trong cột số: **1**
- Giá trị vô cực: **8,440**

## 11. Biểu đồ

Biểu đồ phân bố nhãn: `reports\figures\DrDos_UDP.png`
