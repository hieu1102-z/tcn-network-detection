# Báo cáo EDA CICDDoS2019

Chế độ: `all`. Giới hạn mỗi CSV: **toàn bộ** dòng. Seed: 42. Thống kê áp dụng cho phần dữ liệu đã đọc. Khi có giới hạn, đây là các dòng đầu mỗi file, không phải mẫu đại diện ngẫu nhiên.

## 1. Tổng quan dữ liệu

- Số file: 11
- Số dòng đã đọc: 50,063,112
- Số cột sau hợp nhất schema: 88
- Bộ nhớ DataFrame: 199.20 MiB

[Bảng đầy đủ: files](tables/files.csv)


```text
                 file  bytes_on_disk  rows_loaded  columns
0       DrDoS_DNS.csv     2133307948      5074413       88
1      DrDoS_LDAP.csv      917302277      2181542       88
2     DrDoS_MSSQL.csv     1889181756      4524498       88
3   DrDoS_NetBIOS.csv     1697479829      4094986       88
4       DrDoS_NTP.csv      645008606      1217007       88
5      DrDoS_SNMP.csv     2172579815      5161377       88
6      DrDoS_SSDP.csv     1252686219      2611374       88
7       DrDoS_UDP.csv     1506039371      3136802       88
8             Syn.csv      637312127      1582681       88
9            TFTP.csv     9302011115     20107827       88
10         UDPLag.csv      157968770       370605       88
```

**Chunking:** 100,000 dòng/chunk; đã quét 50,063,112 dòng. Giữ mẫu ngẫu nhiên tối đa 200,000 dòng (thực tế 200,000). Count/mean/std/min/max, missing, inf và nhãn tổng hợp trên toàn bộ dòng quét. Trung vị/phân vị, thống kê phi số, histogram, boxplot, tương quan và ngoại lai tính trên mẫu; số lượng/tỷ lệ ngoại lai chỉ mô tả mẫu, không phải tổng dataset. Duplicate dùng fingerprint 128-bit lưu SQLite trên đĩa, có xác suất va chạm rất nhỏ. Fingerprint so sánh biểu diễn chuỗi gốc (sau strip nhãn), nên 1 và 1.0 được xem là khác nhau khi cách ghi trong CSV khác nhau. Bộ nhớ DataFrame ở trên là bộ nhớ mẫu, chưa gồm chunk và bộ đệm.

### Kiểu dữ liệu

[Bảng đầy đủ: schema](tables/schema.csv)


```text
                                      dtype  non_null
Unnamed: 0                          numeric  50063112
Flow ID                              string  50063112
Source IP                            string  50063112
Source Port                         numeric  50063112
Destination IP                       string  50063112
Destination Port                    numeric  50063112
Protocol                            numeric  50063112
Timestamp                            string  50063112
Flow Duration                       numeric  50063112
Total Fwd Packets                   numeric  50063112
Total Backward Packets              numeric  50063112
Total Length of Fwd Packets         numeric  50063112
Total Length of Bwd Packets         numeric  50063112
Fwd Packet Length Max               numeric  50063112
Fwd Packet Length Min               numeric  50063112
Fwd Packet Length Mean              numeric  50063112
Fwd Packet Length Std               numeric  50063112
Bwd Packet Length Max               numeric  50063112
Bwd Packet Length Min               numeric  50063112
Bwd Packet Length Mean              numeric  50063112
Bwd Packet Length Std               numeric  50063112
Flow Bytes/s                        numeric  49814088
Flow Packets/s                      numeric  50063112
Flow IAT Mean                       numeric  50063112
Flow IAT Std                        numeric  50063112
Flow IAT Max                        numeric  50063112
Flow IAT Min                        numeric  50063112
Fwd IAT Total                       numeric  50063112
Fwd IAT Mean                        numeric  50063112
Fwd IAT Std                         numeric  50063112
Fwd IAT Max                         numeric  50063112
Fwd IAT Min                         numeric  50063112
Bwd IAT Total                       numeric  50063112
Bwd IAT Mean                        numeric  50063112
Bwd IAT Std                         numeric  50063112
Bwd IAT Max                         numeric  50063112
Bwd IAT Min                         numeric  50063112
Fwd PSH Flags                       numeric  50063112
Bwd PSH Flags                       numeric  50063112
Fwd URG Flags                       numeric  50063112
Bwd URG Flags                       numeric  50063112
Fwd Header Length                   numeric  50063112
Bwd Header Length                   numeric  50063112
Fwd Packets/s                       numeric  50063112
Bwd Packets/s                       numeric  50063112
Min Packet Length                   numeric  50063112
Max Packet Length                   numeric  50063112
Packet Length Mean                  numeric  50063112
Packet Length Std                   numeric  50063112
Packet Length Variance              numeric  50063112
FIN Flag Count                      numeric  50063112
SYN Flag Count                      numeric  50063112
RST Flag Count                      numeric  50063112
PSH Flag Count                      numeric  50063112
ACK Flag Count                      numeric  50063112
URG Flag Count                      numeric  50063112
CWE Flag Count                      numeric  50063112
ECE Flag Count                      numeric  50063112
Down/Up Ratio                       numeric  50063112
Average Packet Size                 numeric  50063112
Avg Fwd Segment Size                numeric  50063112
Avg Bwd Segment Size                numeric  50063112
Fwd Header Length.1                 numeric  50063112
Fwd Avg Bytes/Bulk                  numeric  50063112
Fwd Avg Packets/Bulk                numeric  50063112
Fwd Avg Bulk Rate                   numeric  50063112
Bwd Avg Bytes/Bulk                  numeric  50063112
Bwd Avg Packets/Bulk                numeric  50063112
Bwd Avg Bulk Rate                   numeric  50063112
Subflow Fwd Packets                 numeric  50063112
Subflow Fwd Bytes                   numeric  50063112
Subflow Bwd Packets                 numeric  50063112
Subflow Bwd Bytes                   numeric  50063112
Init_Win_bytes_forward              numeric  50063112
Init_Win_bytes_backward             numeric  50063112
act_data_pkt_fwd                    numeric  50063112
min_seg_size_forward                numeric  50063112
Active Mean                         numeric  50063112
Active Std                          numeric  50063112
Active Max                          numeric  50063112
Active Min                          numeric  50063112
Idle Mean                           numeric  50063112
Idle Std                            numeric  50063112
Idle Max                            numeric  50063112
Idle Min                            numeric  50063112
SimillarHTTP                 numeric/string  50063112
Inbound                             numeric  50063112
Label                                string  50063112
```

### Năm dòng đầu


```text
   Unnamed: 0                               Flow ID     Source IP  Source Port Destination IP  Destination Port  Protocol                   Timestamp  Flow Duration  Total Fwd Packets  Total Backward Packets  Total Length of Fwd Packets  Total Length of Bwd Packets  Fwd Packet Length Max  Fwd Packet Length Min  Fwd Packet Length Mean  Fwd Packet Length Std  Bwd Packet Length Max  Bwd Packet Length Min  Bwd Packet Length Mean  Bwd Packet Length Std  Flow Bytes/s  Flow Packets/s  Flow IAT Mean  Flow IAT Std  Flow IAT Max  Flow IAT Min  Fwd IAT Total  Fwd IAT Mean  Fwd IAT Std  Fwd IAT Max  Fwd IAT Min  Bwd IAT Total  Bwd IAT Mean  Bwd IAT Std  Bwd IAT Max  Bwd IAT Min  Fwd PSH Flags  Bwd PSH Flags  Fwd URG Flags  Bwd URG Flags  Fwd Header Length  Bwd Header Length   Fwd Packets/s  Bwd Packets/s  Min Packet Length  Max Packet Length  Packet Length Mean  Packet Length Std  Packet Length Variance  FIN Flag Count  SYN Flag Count  RST Flag Count  PSH Flag Count  ACK Flag Count  URG Flag Count  CWE Flag Count  ECE Flag Count  Down/Up Ratio  Average Packet Size  Avg Fwd Segment Size  Avg Bwd Segment Size  Fwd Header Length.1  Fwd Avg Bytes/Bulk  Fwd Avg Packets/Bulk  Fwd Avg Bulk Rate  Bwd Avg Bytes/Bulk  Bwd Avg Packets/Bulk  Bwd Avg Bulk Rate  Subflow Fwd Packets  Subflow Fwd Bytes  Subflow Bwd Packets  Subflow Bwd Bytes  Init_Win_bytes_forward  Init_Win_bytes_backward  act_data_pkt_fwd  min_seg_size_forward  Active Mean  Active Std  Active Max  Active Min  Idle Mean  Idle Std  Idle Max  Idle Min SimillarHTTP  Inbound      Label
0       425.0  172.16.0.5-192.168.50.1-634-60495-17    172.16.0.5        634.0   192.168.50.1           60495.0      17.0  2018-12-01 10:51:39.813448        28415.0               97.0                     0.0                      42680.0                          0.0                  440.0                  440.0                   440.0                    0.0                    0.0                    0.0                     0.0                    0.0  1.502024e+06     3413.689952     295.989583    500.959301        3596.0           1.0        28415.0    295.989583   500.959301       3596.0          1.0            0.0           0.0          0.0          0.0          0.0            0.0            0.0            0.0            0.0              -97.0                0.0     3413.689952            0.0              440.0              440.0               440.0                0.0                     0.0             0.0             0.0             0.0             0.0             0.0             0.0             0.0             0.0            0.0           444.536082                 440.0                   0.0                -97.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                 97.0            42680.0                  0.0                0.0                    -1.0                     -1.0              96.0                  -1.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0      1.0  DrDoS_DNS
1       430.0  172.16.0.5-192.168.50.1-60495-634-17  192.168.50.1        634.0     172.16.0.5           60495.0      17.0  2018-12-01 10:51:39.820842            2.0                2.0                     0.0                        880.0                          0.0                  440.0                  440.0                   440.0                    0.0                    0.0                    0.0                     0.0                    0.0  4.400000e+08  1000000.000000       2.000000      0.000000           2.0           2.0            2.0      2.000000     0.000000          2.0          2.0            0.0           0.0          0.0          0.0          0.0            0.0            0.0            0.0            0.0               -2.0                0.0  1000000.000000            0.0              440.0              440.0               440.0                0.0                     0.0             0.0             0.0             0.0             0.0             0.0             0.0             0.0             0.0            0.0           660.000000                 440.0                   0.0                 -2.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  2.0              880.0                  0.0                0.0                    -1.0                     -1.0               1.0                  -1.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0      0.0  DrDoS_DNS
2      1654.0  172.16.0.5-192.168.50.1-634-46391-17    172.16.0.5        634.0   192.168.50.1           46391.0      17.0  2018-12-01 10:51:39.852499        48549.0              200.0                     0.0                      88000.0                          0.0                  440.0                  440.0                   440.0                    0.0                    0.0                    0.0                     0.0                    0.0  1.812602e+06     4119.549321     243.964824    578.101371        5418.0           1.0        48549.0    243.964824   578.101371       5418.0          1.0            0.0           0.0          0.0          0.0          0.0            0.0            0.0            0.0            0.0             -200.0                0.0     4119.549321            0.0              440.0              440.0               440.0                0.0                     0.0             0.0             0.0             0.0             0.0             0.0             0.0             0.0             0.0            0.0           442.200000                 440.0                   0.0               -200.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                200.0            88000.0                  0.0                0.0                    -1.0                     -1.0             199.0                  -1.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0      1.0  DrDoS_DNS
3      2927.0  172.16.0.5-192.168.50.1-634-11894-17    172.16.0.5        634.0   192.168.50.1           11894.0      17.0  2018-12-01 10:51:39.890213        48337.0              200.0                     0.0                      88000.0                          0.0                  440.0                  440.0                   440.0                    0.0                    0.0                    0.0                     0.0                    0.0  1.820552e+06     4137.617146     242.899497    485.292695        3337.0           1.0        48337.0    242.899497   485.292695       3337.0          1.0            0.0           0.0          0.0          0.0          0.0            0.0            0.0            0.0            0.0             -200.0                0.0     4137.617146            0.0              440.0              440.0               440.0                0.0                     0.0             0.0             0.0             0.0             0.0             0.0             0.0             0.0             0.0            0.0           442.200000                 440.0                   0.0               -200.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                200.0            88000.0                  0.0                0.0                    -1.0                     -1.0             199.0                  -1.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0      1.0  DrDoS_DNS
4       694.0  172.16.0.5-192.168.50.1-634-27878-17    172.16.0.5        634.0   192.168.50.1           27878.0      17.0  2018-12-01 10:51:39.941151        32026.0              200.0                     0.0                      88000.0                          0.0                  440.0                  440.0                   440.0                    0.0                    0.0                    0.0                     0.0                    0.0  2.747767e+06     6244.925998     160.934673    196.891271        1236.0           0.0        32026.0    160.934673   196.891271       1236.0          0.0            0.0           0.0          0.0          0.0          0.0            0.0            0.0            0.0            0.0             -200.0                0.0     6244.925998            0.0              440.0              440.0               440.0                0.0                     0.0             0.0             0.0             0.0             0.0             0.0             0.0             0.0             0.0            0.0           442.200000                 440.0                   0.0               -200.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                200.0            88000.0                  0.0                0.0                    -1.0                     -1.0             199.0                  -1.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0      1.0  DrDoS_DNS
```

### Năm dòng cuối


```text
   Unnamed: 0                                Flow ID   Source IP  Source Port Destination IP  Destination Port  Protocol                   Timestamp  Flow Duration  Total Fwd Packets  Total Backward Packets  Total Length of Fwd Packets  Total Length of Bwd Packets  Fwd Packet Length Max  Fwd Packet Length Min  Fwd Packet Length Mean  Fwd Packet Length Std  Bwd Packet Length Max  Bwd Packet Length Min  Bwd Packet Length Mean  Bwd Packet Length Std  Flow Bytes/s  Flow Packets/s  Flow IAT Mean  Flow IAT Std  Flow IAT Max  Flow IAT Min  Fwd IAT Total  Fwd IAT Mean  Fwd IAT Std  Fwd IAT Max  Fwd IAT Min  Bwd IAT Total  Bwd IAT Mean  Bwd IAT Std  Bwd IAT Max  Bwd IAT Min  Fwd PSH Flags  Bwd PSH Flags  Fwd URG Flags  Bwd URG Flags  Fwd Header Length  Bwd Header Length  Fwd Packets/s  Bwd Packets/s  Min Packet Length  Max Packet Length  Packet Length Mean  Packet Length Std  Packet Length Variance  FIN Flag Count  SYN Flag Count  RST Flag Count  PSH Flag Count  ACK Flag Count  URG Flag Count  CWE Flag Count  ECE Flag Count  Down/Up Ratio  Average Packet Size  Avg Fwd Segment Size  Avg Bwd Segment Size  Fwd Header Length.1  Fwd Avg Bytes/Bulk  Fwd Avg Packets/Bulk  Fwd Avg Bulk Rate  Bwd Avg Bytes/Bulk  Bwd Avg Packets/Bulk  Bwd Avg Bulk Rate  Subflow Fwd Packets  Subflow Fwd Bytes  Subflow Bwd Packets  Subflow Bwd Bytes  Init_Win_bytes_forward  Init_Win_bytes_backward  act_data_pkt_fwd  min_seg_size_forward  Active Mean  Active Std  Active Max  Active Min  Idle Mean  Idle Std  Idle Max  Idle Min SimillarHTTP  Inbound    Label
5    350624.0  172.16.0.5-192.168.50.1-60490-14102-6  172.16.0.5      60490.0   192.168.50.1           14102.0       6.0  2018-12-01 13:30:30.740273            1.0                2.0                     0.0                          0.0                          0.0                    0.0                    0.0                     0.0                    0.0                    0.0                    0.0                     0.0                    0.0           0.0    2.000000e+06       1.000000      0.000000           1.0           1.0            1.0           1.0          0.0          1.0          1.0            0.0           0.0          0.0          0.0          0.0            0.0            0.0            0.0            0.0               40.0                0.0   2.000000e+06       0.000000                0.0                0.0                 0.0                0.0                     0.0             0.0             0.0             0.0             0.0             1.0             0.0             0.0             0.0            0.0                  0.0                   0.0                   0.0                 40.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  2.0                0.0                  0.0                0.0                  5840.0                     -1.0               0.0                  20.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0      1.0  UDP-lag
6    336856.0  172.16.0.5-192.168.50.1-60491-58360-6  172.16.0.5      60491.0   192.168.50.1           58360.0       6.0  2018-12-01 13:30:30.740323            1.0                2.0                     0.0                          0.0                          0.0                    0.0                    0.0                     0.0                    0.0                    0.0                    0.0                     0.0                    0.0           0.0    2.000000e+06       1.000000      0.000000           1.0           1.0            1.0           1.0          0.0          1.0          1.0            0.0           0.0          0.0          0.0          0.0            0.0            0.0            0.0            0.0               40.0                0.0   2.000000e+06       0.000000                0.0                0.0                 0.0                0.0                     0.0             0.0             0.0             0.0             0.0             1.0             0.0             0.0             0.0            0.0                  0.0                   0.0                   0.0                 40.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  2.0                0.0                  0.0                0.0                  5840.0                     -1.0               0.0                  20.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0      1.0  UDP-lag
7    115128.0   172.16.0.5-192.168.50.1-60492-2905-6  172.16.0.5      60492.0   192.168.50.1            2905.0       6.0  2018-12-01 13:30:30.740374            2.0                2.0                     0.0                          0.0                          0.0                    0.0                    0.0                     0.0                    0.0                    0.0                    0.0                     0.0                    0.0           0.0    1.000000e+06       2.000000      0.000000           2.0           2.0            2.0           2.0          0.0          2.0          2.0            0.0           0.0          0.0          0.0          0.0            0.0            0.0            0.0            0.0               40.0                0.0   1.000000e+06       0.000000                0.0                0.0                 0.0                0.0                     0.0             0.0             0.0             0.0             0.0             1.0             0.0             0.0             0.0            0.0                  0.0                   0.0                   0.0                 40.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  2.0                0.0                  0.0                0.0                  5840.0                     -1.0               0.0                  20.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0      1.0  UDP-lag
8     51370.0  172.16.0.5-192.168.50.1-60493-45714-6  172.16.0.5      60493.0   192.168.50.1           45714.0       6.0  2018-12-01 13:30:30.740424            0.0                2.0                     0.0                          0.0                          0.0                    0.0                    0.0                     0.0                    0.0                    0.0                    0.0                     0.0                    0.0           NaN             inf       0.000000      0.000000           0.0           0.0            0.0           0.0          0.0          0.0          0.0            0.0           0.0          0.0          0.0          0.0            0.0            0.0            0.0            0.0               40.0                0.0   0.000000e+00       0.000000                0.0                0.0                 0.0                0.0                     0.0             0.0             0.0             0.0             0.0             1.0             0.0             0.0             0.0            0.0                  0.0                   0.0                   0.0                 40.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  2.0                0.0                  0.0                0.0                  5840.0                     -1.0               0.0                  20.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0      1.0  UDP-lag
9    317173.0  172.16.0.5-192.168.50.1-60494-44935-6  172.16.0.5      60494.0   192.168.50.1           44935.0       6.0  2018-12-01 13:30:30.740425          134.0                2.0                     2.0                          0.0                          0.0                    0.0                    0.0                     0.0                    0.0                    0.0                    0.0                     0.0                    0.0           0.0    2.985075e+04      44.666667     75.632885         132.0           1.0            1.0           1.0          0.0          1.0          1.0            1.0           1.0          0.0          1.0          1.0            0.0            0.0            0.0            0.0               40.0               40.0   1.492537e+04   14925.373134                0.0                0.0                 0.0                0.0                     0.0             0.0             0.0             0.0             0.0             1.0             0.0             0.0             0.0            1.0                  0.0                   0.0                   0.0                 40.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  2.0                0.0                  2.0                0.0                  5840.0                      0.0               0.0                  20.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0            0      1.0  UDP-lag
```

## 2. Thống kê mô tả

Chỉ tính feature số trên giá trị hữu hạn; loại ID, index và nhãn. std là độ lệch chuẩn mẫu (ddof=1); 50% là trung vị.

[Bảng đầy đủ: descriptive_statistics](tables/descriptive_statistics.csv)


```text
                                  count          mean           std           min            1%           5%           25%       median           75%           95%           99%           max  quantile_sample_count quantiles_scope
Source Port                  50063112.0  3.266417e+04  2.746077e+04  0.000000e+00  5.270000e+02   571.000000    846.000000      38502.0  6.248000e+04  6.315600e+04  6.427801e+04  6.553400e+04               200000.0  uniform_sample
Destination Port             50063112.0  3.283233e+04  1.890640e+04  0.000000e+00  6.490000e+02  3376.000000  16484.000000      32927.0  4.930425e+04  6.223805e+04  6.487500e+04  6.553500e+04               200000.0  uniform_sample
Protocol                     50063112.0  1.653778e+01  2.208164e+00  0.000000e+00  6.000000e+00    17.000000     17.000000         17.0  1.700000e+01  1.700000e+01  1.700000e+01  1.700000e+01               200000.0  uniform_sample
Flow Duration                50063112.0  1.123535e+06  5.507000e+06  0.000000e+00  0.000000e+00     1.000000      1.000000          2.0  1.082330e+05  3.119030e+06  9.007787e+06  1.200000e+08               200000.0  uniform_sample
Total Fwd Packets            50063112.0  4.986730e+00  2.444261e+02  1.000000e+00  2.000000e+00     2.000000      2.000000          2.0  4.000000e+00  6.000000e+00  5.000000e+01  1.001480e+05               200000.0  uniform_sample
Total Backward Packets       50063112.0  2.201056e-02  1.496926e+00  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  4.602000e+03               200000.0  uniform_sample
Total Length of Fwd Packets  50063112.0  2.394542e+03  6.685970e+03  0.000000e+00  0.000000e+00   422.000000   1032.000000       1896.0  2.928000e+03  3.096000e+03  2.200000e+04  1.526642e+07               200000.0  uniform_sample
Total Length of Bwd Packets  50063112.0  5.960831e+00  3.990884e+03  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  1.099376e+07               200000.0  uniform_sample
Fwd Packet Length Max        50063112.0  6.793276e+02  4.563536e+02  0.000000e+00  0.000000e+00   211.000000    411.000000        516.0  7.260000e+02  1.472000e+03  1.472000e+03  3.212000e+04               200000.0  uniform_sample
Fwd Packet Length Min        50063112.0  6.737759e+02  4.603182e+02  0.000000e+00  0.000000e+00   211.000000    401.000000        516.0  7.190000e+02  1.472000e+03  1.472000e+03  2.021000e+03               200000.0  uniform_sample
Fwd Packet Length Mean       50063112.0  6.771155e+02  4.576801e+02  0.000000e+00  0.000000e+00   211.000000    407.272727        516.0  7.190000e+02  1.472000e+03  1.472000e+03  3.015291e+03               200000.0  uniform_sample
Fwd Packet Length Std        50063112.0  2.421159e+00  1.151512e+01  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  2.251666e+01  3.508846e+01  2.221556e+03               200000.0  uniform_sample
Bwd Packet Length Max        50063112.0  4.420297e-01  3.912334e+01  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  3.796000e+04               200000.0  uniform_sample
Bwd Packet Length Min        50063112.0  4.503108e-02  2.702984e+00  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  1.460000e+03               200000.0  uniform_sample
Bwd Packet Length Mean       50063112.0  1.388866e-01  9.212415e+00  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  5.011060e+03               200000.0  uniform_sample
Bwd Packet Length Std        50063112.0  1.269924e-01  1.013265e+01  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  7.045095e+03               200000.0  uniform_sample
Flow Bytes/s                 48699876.0  8.103047e+08  9.281606e+08  0.000000e+00  0.000000e+00   504.870154   1030.817266  516000000.0  1.032000e+09  2.944000e+09  2.944000e+09  2.944000e+09               194512.0  uniform_sample
Flow Packets/s               48699876.0  1.095652e+06  9.105922e+05  3.051751e-02  8.877032e-01     1.319137     36.710720    1000000.0  2.000000e+06  2.000000e+06  2.000000e+06  4.000000e+06               194512.0  uniform_sample
Flow IAT Mean                50063112.0  2.478656e+05  6.210009e+05  0.000000e+00  0.000000e+00     1.000000      1.000000          2.0  3.605008e+04  1.005452e+06  1.287328e+06  6.553614e+07               200000.0  uniform_sample
Flow IAT Std                 50063112.0  4.014864e+05  9.584709e+05  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  6.066479e+04  1.733106e+06  1.797943e+06  6.808293e+07               200000.0  uniform_sample
Flow IAT Max                 50063112.0  7.375710e+05  2.083127e+06  0.000000e+00  0.000000e+00     1.000000      1.000000          2.0  1.081792e+05  3.003595e+06  3.128309e+06  1.199544e+08               200000.0  uniform_sample
Flow IAT Min                 50063112.0  3.616533e+01  2.479265e+04  0.000000e+00  0.000000e+00     0.000000      1.000000          1.0  1.000000e+00  4.500000e+01  4.900000e+01  6.553614e+07               200000.0  uniform_sample
Fwd IAT Total                50063112.0  1.123033e+06  5.506278e+06  0.000000e+00  0.000000e+00     1.000000      1.000000          2.0  1.082245e+05  3.118582e+06  9.007646e+06  1.200000e+08               200000.0  uniform_sample
Fwd IAT Mean                 50063112.0  2.504139e+05  6.466696e+05  0.000000e+00  0.000000e+00     1.000000      1.000000          2.0  3.604833e+04  1.005510e+06  1.287351e+06  6.553614e+07               200000.0  uniform_sample
Fwd IAT Std                  50063112.0  4.027520e+05  9.725572e+05  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  6.065263e+04  1.733105e+06  1.797943e+06  6.736895e+07               200000.0  uniform_sample
Fwd IAT Max                  50063112.0  7.372550e+05  2.082164e+06  0.000000e+00  0.000000e+00     1.000000      1.000000          2.0  1.081700e+05  3.003583e+06  3.128133e+06  1.199544e+08               200000.0  uniform_sample
Fwd IAT Min                  50063112.0  3.510949e+01  2.486171e+04  0.000000e+00  0.000000e+00     0.000000      1.000000          1.0  1.000000e+00  4.600000e+01  4.900000e+01  6.553614e+07               200000.0  uniform_sample
Bwd IAT Total                50063112.0  2.789727e+04  1.424356e+06  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  1.200000e+08               200000.0  uniform_sample
Bwd IAT Mean                 50063112.0  5.965600e+03  3.203940e+05  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  5.896159e+07               200000.0  uniform_sample
Bwd IAT Std                  50063112.0  1.057049e+04  5.583350e+05  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  8.338428e+07               200000.0  uniform_sample
Bwd IAT Max                  50063112.0  2.108816e+04  1.074716e+06  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  1.197442e+08               200000.0  uniform_sample
Bwd IAT Min                  50063112.0  2.781241e-02  1.022333e+00  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  2.580000e+02               200000.0  uniform_sample
Fwd PSH Flags                50063112.0  1.624749e-04  1.274553e-02  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00               200000.0  uniform_sample
Bwd PSH Flags                50063112.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               200000.0  uniform_sample
Fwd URG Flags                50063112.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               200000.0  uniform_sample
Bwd URG Flags                50063112.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               200000.0  uniform_sample
Fwd Header Length            50063112.0 -1.089788e+08  1.504417e+09 -2.529271e+11 -2.125438e+09    -4.000000      0.000000         40.0  4.000000e+01  1.032000e+03  2.944000e+03  1.559380e+05               200000.0  uniform_sample
Bwd Header Length            50063112.0 -7.323052e+03  3.942470e+06 -2.125438e+09  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  1.472800e+05               200000.0  uniform_sample
Fwd Packets/s                50063112.0  1.065712e+06  9.157461e+05  0.000000e+00  0.000000e+00     0.999521     27.459420    1000000.0  2.000000e+06  2.000000e+06  2.000000e+06  4.000000e+06               200000.0  uniform_sample
Bwd Packets/s                50063112.0  1.053992e+02  3.431649e+03  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  2.000000e+06               200000.0  uniform_sample
Min Packet Length            50063112.0  6.737697e+02  4.603154e+02  0.000000e+00  0.000000e+00   211.000000    401.000000        516.0  7.190000e+02  1.472000e+03  1.472000e+03  1.472000e+03               200000.0  uniform_sample
Max Packet Length            50063112.0  6.796044e+02  4.574519e+02  0.000000e+00  0.000000e+00   211.000000    411.000000        516.0  7.270000e+02  1.472000e+03  1.472000e+03  3.796000e+04               200000.0  uniform_sample
Packet Length Mean           50063112.0  6.769295e+02  4.578046e+02  0.000000e+00  0.000000e+00   211.000000    408.000000        516.0  7.200000e+02  1.472000e+03  1.472000e+03  4.023945e+03               200000.0  uniform_sample
Packet Length Std            50063112.0  2.395383e+00  1.347320e+01  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  2.136118e+01  3.361760e+01  6.616562e+03               200000.0  uniform_sample
Packet Length Variance       50063112.0  1.872650e+02  1.841514e+04  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  4.563000e+02  1.130143e+03  4.377889e+07               200000.0  uniform_sample
FIN Flag Count               50063112.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               200000.0  uniform_sample
SYN Flag Count               50063112.0  1.661902e-05  4.076610e-03  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00               200000.0  uniform_sample
RST Flag Count               50063112.0  1.624749e-04  1.274553e-02  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00               200000.0  uniform_sample
PSH Flag Count               50063112.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               200000.0  uniform_sample
ACK Flag Count               50063112.0  4.124740e-02  1.988619e-01  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  1.000000e+00  1.000000e+00               200000.0  uniform_sample
URG Flag Count               50063112.0  6.983785e-04  2.641762e-02  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00               200000.0  uniform_sample
CWE Flag Count               50063112.0  4.066867e-04  2.016237e-02  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00               200000.0  uniform_sample
ECE Flag Count               50063112.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               200000.0  uniform_sample
Down/Up Ratio                50063112.0  5.249774e-03  8.090972e-02  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  2.300000e+01               200000.0  uniform_sample
Average Packet Size          50063112.0  9.753198e+02  7.063411e+02  0.000000e+00  0.000000e+00   316.500000    574.500000        649.5  1.078500e+03  2.208000e+03  2.208000e+03  4.025779e+03               200000.0  uniform_sample
Avg Fwd Segment Size         50063112.0  6.771155e+02  4.576801e+02  0.000000e+00  0.000000e+00   211.000000    407.272727        516.0  7.190000e+02  1.472000e+03  1.472000e+03  3.015291e+03               200000.0  uniform_sample
Avg Bwd Segment Size         50063112.0  1.388866e-01  9.212415e+00  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  5.011060e+03               200000.0  uniform_sample
Fwd Header Length.1          50063112.0 -1.089788e+08  1.504417e+09 -2.529271e+11 -2.125438e+09    -4.000000      0.000000         40.0  4.000000e+01  1.032000e+03  2.944000e+03  1.559380e+05               200000.0  uniform_sample
Fwd Avg Bytes/Bulk           50063112.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               200000.0  uniform_sample
Fwd Avg Packets/Bulk         50063112.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               200000.0  uniform_sample
Fwd Avg Bulk Rate            50063112.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               200000.0  uniform_sample
Bwd Avg Bytes/Bulk           50063112.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               200000.0  uniform_sample
Bwd Avg Packets/Bulk         50063112.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               200000.0  uniform_sample
Bwd Avg Bulk Rate            50063112.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               200000.0  uniform_sample
Subflow Fwd Packets          50063112.0  4.986730e+00  2.444261e+02  1.000000e+00  2.000000e+00     2.000000      2.000000          2.0  4.000000e+00  6.000000e+00  5.000000e+01  1.001480e+05               200000.0  uniform_sample
Subflow Fwd Bytes            50063112.0  2.394542e+03  6.685970e+03  0.000000e+00  0.000000e+00   422.000000   1032.000000       1896.0  2.928000e+03  3.096000e+03  2.200000e+04  1.526642e+07               200000.0  uniform_sample
Subflow Bwd Packets          50063112.0  2.201056e-02  1.496926e+00  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  4.602000e+03               200000.0  uniform_sample
Subflow Bwd Bytes            50063112.0  5.960831e+00  3.990884e+03  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  1.099376e+07               200000.0  uniform_sample
Init_Win_bytes_forward       50063112.0  2.524134e+02  1.431296e+03 -1.000000e+00 -1.000000e+00    -1.000000     -1.000000         -1.0 -1.000000e+00 -1.000000e+00  5.840000e+03  6.553500e+04               200000.0  uniform_sample
Init_Win_bytes_backward      50063112.0  3.647037e+00  4.047690e+02 -1.000000e+00 -1.000000e+00    -1.000000     -1.000000         -1.0 -1.000000e+00 -1.000000e+00 -1.000000e+00  6.553500e+04               200000.0  uniform_sample
act_data_pkt_fwd             50063112.0  3.269073e+00  1.404742e+01  0.000000e+00  0.000000e+00     1.000000      1.000000          1.0  3.000000e+00  5.000000e+00  4.900000e+01  5.043000e+03               200000.0  uniform_sample
min_seg_size_forward         50063112.0 -4.483264e+07  2.136268e+08 -1.408238e+09 -1.062719e+09    -1.000000      0.000000          8.0  2.000000e+01  2.210000e+02  1.472000e+03  1.480000e+03               200000.0  uniform_sample
Active Mean                  50063112.0  6.132369e+02  6.230542e+04  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  6.151289e+07               200000.0  uniform_sample
Active Std                   50063112.0  2.211365e+02  2.435963e+04  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  4.868047e+07               200000.0  uniform_sample
Active Max                   50063112.0  9.554598e+02  8.077155e+04  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  7.286843e+07               200000.0  uniform_sample
Active Min                   50063112.0  4.910094e+02  5.870855e+04  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  6.151289e+07               200000.0  uniform_sample
Idle Mean                    50063112.0  7.828654e+04  1.274560e+06  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  1.192194e+08               200000.0  uniform_sample
Idle Std                     50063112.0  2.050911e+04  4.202331e+05  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  6.600292e+07               200000.0  uniform_sample
Idle Max                     50063112.0  1.058493e+05  1.728602e+06  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  1.192194e+08               200000.0  uniform_sample
Idle Min                     50063112.0  5.875499e+04  1.020585e+06  0.000000e+00  0.000000e+00     0.000000      0.000000          0.0  0.000000e+00  0.000000e+00  0.000000e+00  1.192194e+08               200000.0  uniform_sample
Inbound                      50063112.0  9.987339e-01  3.556035e-02  0.000000e+00  1.000000e+00     1.000000      1.000000          1.0  1.000000e+00  1.000000e+00  1.000000e+00  1.000000e+00               200000.0  uniform_sample
```

### Thống kê cột phi số

[Bảng đầy đủ: categorical_statistics](tables/categorical_statistics.csv)


```text
                 count  unique                                     top    freq
Flow ID         200000  199035  172.16.0.5-192.168.50.1-62468-30353-17       3
Source IP       200000      32                              172.16.0.5  199741
Destination IP  200000      67                            192.168.50.1  199741
Timestamp       200000  200000              2018-12-01 13:48:44.025110       1
SimillarHTTP    200000       9                                       0  115141
Label           200000      13                                    TFTP   80554
```

## 3. Giá trị thiếu, vô cực và trùng lặp

[Bảng đầy đủ: missing_and_infinity](tables/missing_and_infinity.csv)


```text
                             missing_count  missing_pct  positive_inf  negative_inf
Unnamed: 0                               0      0.00000             0             0
Flow ID                                  0      0.00000             0             0
Source IP                                0      0.00000             0             0
Source Port                              0      0.00000             0             0
Destination IP                           0      0.00000             0             0
Destination Port                         0      0.00000             0             0
Protocol                                 0      0.00000             0             0
Timestamp                                0      0.00000             0             0
Flow Duration                            0      0.00000             0             0
Total Fwd Packets                        0      0.00000             0             0
Total Backward Packets                   0      0.00000             0             0
Total Length of Fwd Packets              0      0.00000             0             0
Total Length of Bwd Packets              0      0.00000             0             0
Fwd Packet Length Max                    0      0.00000             0             0
Fwd Packet Length Min                    0      0.00000             0             0
Fwd Packet Length Mean                   0      0.00000             0             0
Fwd Packet Length Std                    0      0.00000             0             0
Bwd Packet Length Max                    0      0.00000             0             0
Bwd Packet Length Min                    0      0.00000             0             0
Bwd Packet Length Mean                   0      0.00000             0             0
Bwd Packet Length Std                    0      0.00000             0             0
Flow Bytes/s                        249024      0.49742       1114212             0
Flow Packets/s                           0      0.00000       1363236             0
Flow IAT Mean                            0      0.00000             0             0
Flow IAT Std                             0      0.00000             0             0
Flow IAT Max                             0      0.00000             0             0
Flow IAT Min                             0      0.00000             0             0
Fwd IAT Total                            0      0.00000             0             0
Fwd IAT Mean                             0      0.00000             0             0
Fwd IAT Std                              0      0.00000             0             0
Fwd IAT Max                              0      0.00000             0             0
Fwd IAT Min                              0      0.00000             0             0
Bwd IAT Total                            0      0.00000             0             0
Bwd IAT Mean                             0      0.00000             0             0
Bwd IAT Std                              0      0.00000             0             0
Bwd IAT Max                              0      0.00000             0             0
Bwd IAT Min                              0      0.00000             0             0
Fwd PSH Flags                            0      0.00000             0             0
Bwd PSH Flags                            0      0.00000             0             0
Fwd URG Flags                            0      0.00000             0             0
Bwd URG Flags                            0      0.00000             0             0
Fwd Header Length                        0      0.00000             0             0
Bwd Header Length                        0      0.00000             0             0
Fwd Packets/s                            0      0.00000             0             0
Bwd Packets/s                            0      0.00000             0             0
Min Packet Length                        0      0.00000             0             0
Max Packet Length                        0      0.00000             0             0
Packet Length Mean                       0      0.00000             0             0
Packet Length Std                        0      0.00000             0             0
Packet Length Variance                   0      0.00000             0             0
FIN Flag Count                           0      0.00000             0             0
SYN Flag Count                           0      0.00000             0             0
RST Flag Count                           0      0.00000             0             0
PSH Flag Count                           0      0.00000             0             0
ACK Flag Count                           0      0.00000             0             0
URG Flag Count                           0      0.00000             0             0
CWE Flag Count                           0      0.00000             0             0
ECE Flag Count                           0      0.00000             0             0
Down/Up Ratio                            0      0.00000             0             0
Average Packet Size                      0      0.00000             0             0
Avg Fwd Segment Size                     0      0.00000             0             0
Avg Bwd Segment Size                     0      0.00000             0             0
Fwd Header Length.1                      0      0.00000             0             0
Fwd Avg Bytes/Bulk                       0      0.00000             0             0
Fwd Avg Packets/Bulk                     0      0.00000             0             0
Fwd Avg Bulk Rate                        0      0.00000             0             0
Bwd Avg Bytes/Bulk                       0      0.00000             0             0
Bwd Avg Packets/Bulk                     0      0.00000             0             0
Bwd Avg Bulk Rate                        0      0.00000             0             0
Subflow Fwd Packets                      0      0.00000             0             0
Subflow Fwd Bytes                        0      0.00000             0             0
Subflow Bwd Packets                      0      0.00000             0             0
Subflow Bwd Bytes                        0      0.00000             0             0
Init_Win_bytes_forward                   0      0.00000             0             0
Init_Win_bytes_backward                  0      0.00000             0             0
act_data_pkt_fwd                         0      0.00000             0             0
min_seg_size_forward                     0      0.00000             0             0
Active Mean                              0      0.00000             0             0
Active Std                               0      0.00000             0             0
Active Max                               0      0.00000             0             0
Active Min                               0      0.00000             0             0
Idle Mean                                0      0.00000             0             0
Idle Std                                 0      0.00000             0             0
Idle Max                                 0      0.00000             0             0
Idle Min                                 0      0.00000             0             0
SimillarHTTP                             0      0.00000             0             0
Inbound                                  0      0.00000             0             0
Label                                    0      0.00000             0             0
```

- Dòng lặp sau lần xuất hiện đầu: **0** (0.000%).
- Dòng lặp tính riêng trong từng file: **0**.
- Số dòng lặp bổ sung do gộp các file: **0**.
So sánh toàn bộ cột sau chuẩn hóa header/nhãn, bỏ index `Unnamed:*` và nguồn file. Khác schema có thể khiến bản ghi không khớp. Không tự xóa bản ghi trùng hoặc ngoại lai.

[Bảng đầy đủ: duplicates_by_file](tables/duplicates_by_file.csv)

## 4. Phân tích đơn biến

[Bảng đầy đủ: labels](tables/labels.csv)


```text
                  count        pct
TFTP           20082580  40.114526
DrDoS_SNMP      5159870  10.306730
DrDoS_DNS       5071011  10.129236
DrDoS_MSSQL     4522492   9.033581
DrDoS_NetBIOS   4093279   8.176238
DrDoS_UDP       3134645   6.261387
DrDoS_SSDP      2610611   5.214640
DrDoS_LDAP      2179930   4.354364
Syn             1582289   3.160589
DrDoS_NTP       1202642   2.402252
UDP-lag          366461   0.731998
BENIGN            56863   0.113583
WebDDoS             439   0.000877
```


![Phân bố nhãn](figures/labels.png)

Biểu đồ tròn dùng số đếm nhãn trên toàn bộ dòng đã quét, kể cả khi chunking. Chú giải hiển thị tỷ lệ của mọi nhãn; trên lát cắt chỉ ghi tỷ lệ từ 2% để tránh chồng chữ.


![Tỷ lệ phần trăm nhãn trên toàn bộ dòng đã quét](figures/labels_pie.png)


![Protocol](figures/categorical_6.png)


![Source Port](figures/categorical_3.png)


![Destination Port](figures/categorical_5.png)

Histogram và boxplot cho tối đa 8 feature: Flow Duration, Total Fwd Packets, Total Backward Packets, Total Length of Fwd Packets, Total Length of Bwd Packets, Flow Bytes/s, Flow Packets/s, Flow IAT Mean. Giá trị hữu hạn trên mẫu chunking; boxplot ẩn điểm fliers để dễ nhìn.


![Flow Duration](figures/univariate_0.png)


![Total Fwd Packets](figures/univariate_1.png)


![Total Backward Packets](figures/univariate_2.png)


![Total Length of Fwd Packets](figures/univariate_3.png)


![Total Length of Bwd Packets](figures/univariate_4.png)


![Flow Bytes/s](figures/univariate_5.png)


![Flow Packets/s](figures/univariate_6.png)


![Flow IAT Mean](figures/univariate_7.png)

## 5. Phân tích hai biến và đa biến

Ma trận Pearson dùng mẫu chunking, loại cột hằng; NaN/inf được bỏ theo từng cặp. Tương quan không chứng minh quan hệ nhân quả hay giá trị dự báo.

[Bảng đầy đủ: correlation_pearson](tables/correlation_pearson.csv)


![Heatmap tương quan, tối đa 30 cột](figures/correlation_heatmap.png)

Scatter/pairplot: mẫu ngẫu nhiên 10,000 dòng, seed=42; bỏ giá trị thiếu theo biểu đồ. Lớp hiếm có thể vắng trên mẫu. Pairplot tối đa 4 feature.


![Scatter plot theo nhãn](figures/scatter.png)


![Pairplot theo nhãn](figures/pairplot.png)

## 6. Phát hiện ngoại lai

IQR: x < Q1 − 1,5×IQR hoặc x > Q3 + 1,5×IQR. Z-score: |(x − mean)/std| > 3 với std mẫu. Tỷ lệ tính trên số giá trị hữu hạn từng cột; cột hằng có Z-score count = 0. Khi IQR = 0, mọi giá trị khác Q1 được gắn cờ IQR và cần xem xét riêng. Ngoại lai là dấu hiệu khảo sát, có thể là lưu lượng tấn công hợp lệ.

[Bảng đầy đủ: outliers](tables/outliers.csv)


```text
                             finite_count            q1            q3           iqr         lower         upper  iqr_count    iqr_pct  zscore_count  zscore_pct
feature                                                                                                                                                        
Fwd IAT Min                        200000      1.000000  1.000000e+00  0.000000e+00  1.000000e+00  1.000000e+00      60711  30.355500             1    0.000500
Flow IAT Min                       200000      1.000000  1.000000e+00  0.000000e+00  1.000000e+00  1.000000e+00      60703  30.351500             1    0.000500
Packet Length Mean                 200000    408.000000  7.200000e+02  3.120000e+02 -6.000000e+01  1.188000e+03      48000  24.000000             0    0.000000
Avg Fwd Segment Size               200000    407.272727  7.190000e+02  3.117273e+02 -6.031818e+01  1.186591e+03      47999  23.999500             0    0.000000
Fwd Packet Length Mean             200000    407.272727  7.190000e+02  3.117273e+02 -6.031818e+01  1.186591e+03      47999  23.999500             0    0.000000
Fwd Packet Length Min              200000    401.000000  7.190000e+02  3.180000e+02 -7.600000e+01  1.196000e+03      47919  23.959500             0    0.000000
Min Packet Length                  200000    401.000000  7.190000e+02  3.180000e+02 -7.600000e+01  1.196000e+03      47919  23.959500             0    0.000000
Max Packet Length                  200000    411.000000  7.270000e+02  3.160000e+02 -6.300000e+01  1.201000e+03      47915  23.957500            22    0.011000
Fwd Packet Length Max              200000    411.000000  7.260000e+02  3.150000e+02 -6.150000e+01  1.198500e+03      47909  23.954500             4    0.002000
Average Packet Size                200000    574.500000  1.078500e+03  5.040000e+02 -1.815000e+02  1.834500e+03      47716  23.858000             0    0.000000
Flow Duration                      200000      1.000000  1.082330e+05  1.082320e+05 -1.623470e+05  2.705810e+05      43831  21.915500           981    0.490500
Fwd IAT Total                      200000      1.000000  1.082245e+05  1.082235e+05 -1.623342e+05  2.705598e+05      43822  21.911000           980    0.490000
Flow IAT Max                       200000      1.000000  1.081792e+05  1.081782e+05 -1.622664e+05  2.704466e+05      43374  21.687000           793    0.396500
Fwd IAT Max                        200000      1.000000  1.081700e+05  1.081690e+05 -1.622525e+05  2.704235e+05      43365  21.682500           792    0.396000
Flow IAT Mean                      200000      1.000000  3.605008e+04  3.604908e+04 -5.407262e+04  9.012371e+04      43348  21.674000           768    0.384000
Fwd IAT Mean                       200000      1.000000  3.604833e+04  3.604733e+04 -5.407000e+04  9.011933e+04      43344  21.672000           785    0.392500
Flow IAT Std                       200000      0.000000  6.066479e+04  6.066479e+04 -9.099719e+04  1.516620e+05      43308  21.654000           807    0.403500
Fwd IAT Std                        200000      0.000000  6.065263e+04  6.065263e+04 -9.097894e+04  1.516316e+05      43301  21.650500           814    0.407000
Fwd Header Length                  200000      0.000000  4.000000e+01  4.000000e+01 -6.000000e+01  1.000000e+02      31596  15.798000           129    0.064500
Fwd Header Length.1                200000      0.000000  4.000000e+01  4.000000e+01 -6.000000e+01  1.000000e+02      31596  15.798000           129    0.064500
Flow Bytes/s                       194512   1030.817266  1.032000e+09  1.031999e+09 -1.547997e+09  2.579998e+09      22922  11.784363             0    0.000000
min_seg_size_forward               200000      0.000000  2.000000e+01  2.000000e+01 -3.000000e+01  5.000000e+01      19263   9.631500          8425    4.212500
Packet Length Variance             200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00      13527   6.763500           109    0.054500
Packet Length Std                  200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00      13527   6.763500          1197    0.598500
Fwd Packet Length Std              200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00      13437   6.718500          1286    0.643000
Total Fwd Packets                  200000      2.000000  4.000000e+00  2.000000e+00 -1.000000e+00  7.000000e+00       8391   4.195500             1    0.000500
Subflow Fwd Packets                200000      2.000000  4.000000e+00  2.000000e+00 -1.000000e+00  7.000000e+00       8391   4.195500             1    0.000500
Protocol                           200000     17.000000  1.700000e+01  0.000000e+00  1.700000e+01  1.700000e+01       8326   4.163000          8326    4.163000
Init_Win_bytes_forward             200000     -1.000000 -1.000000e+00  0.000000e+00 -1.000000e+00 -1.000000e+00       8321   4.160500          8205    4.102500
ACK Flag Count                     200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00       8186   4.093000          8186    4.093000
act_data_pkt_fwd                   200000      1.000000  3.000000e+00  2.000000e+00 -2.000000e+00  6.000000e+00       7853   3.926500          2218    1.109000
Total Length of Fwd Packets        200000   1032.000000  2.928000e+03  1.896000e+03 -1.812000e+03  5.772000e+03       5052   2.526000          2140    1.070000
Subflow Fwd Bytes                  200000   1032.000000  2.928000e+03  1.896000e+03 -1.812000e+03  5.772000e+03       5052   2.526000          2140    1.070000
Subflow Bwd Packets                200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00       1330   0.665000           171    0.085500
Bwd Packets/s                      200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00       1330   0.665000           815    0.407500
Total Backward Packets             200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00       1330   0.665000           171    0.085500
Bwd Header Length                  200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00       1325   0.662500           216    0.108000
Init_Win_bytes_backward            200000     -1.000000 -1.000000e+00  0.000000e+00 -1.000000e+00 -1.000000e+00       1254   0.627000            40    0.020000
Bwd IAT Max                        200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00       1173   0.586500           123    0.061500
Bwd IAT Total                      200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00       1173   0.586500           125    0.062500
Bwd IAT Mean                       200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00       1173   0.586500           115    0.057500
Bwd IAT Min                        200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00       1141   0.570500            69    0.034500
Down/Up Ratio                      200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00        968   0.484000           968    0.484000
Idle Min                           200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00        843   0.421500           843    0.421500
Idle Mean                          200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00        843   0.421500           843    0.421500
Idle Max                           200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00        843   0.421500           842    0.421000
Active Min                         200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00        822   0.411000            24    0.012000
Active Mean                        200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00        822   0.411000            59    0.029500
Active Max                         200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00        822   0.411000            66    0.033000
Idle Std                           200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00        656   0.328000           611    0.305500
Active Std                         200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00        455   0.227500            47    0.023500
Inbound                            200000      1.000000  1.000000e+00  0.000000e+00  1.000000e+00  1.000000e+00        226   0.113000           226    0.113000
Bwd IAT Std                        200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00        171   0.085500           122    0.061000
Total Length of Bwd Packets        200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00        140   0.070000            42    0.021000
Bwd Packet Length Max              200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00        140   0.070000            75    0.037500
Bwd Packet Length Mean             200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00        140   0.070000           133    0.066500
Avg Bwd Segment Size               200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00        140   0.070000           133    0.066500
Subflow Bwd Bytes                  200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00        140   0.070000            42    0.021000
URG Flag Count                     200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00        135   0.067500           135    0.067500
Bwd Packet Length Min              200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00         83   0.041500            83    0.041500
CWE Flag Count                     200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00         81   0.040500            81    0.040500
Bwd Packet Length Std              200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00         57   0.028500            49    0.024500
RST Flag Count                     200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00         32   0.016000            32    0.016000
Fwd PSH Flags                      200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00         32   0.016000            32    0.016000
SYN Flag Count                     200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          2   0.001000             2    0.001000
Destination Port                   200000  16484.000000  4.930425e+04  3.282025e+04 -3.274638e+04  9.853462e+04          0   0.000000             0    0.000000
Source Port                        200000    846.000000  6.248000e+04  6.163400e+04 -9.160500e+04  1.549310e+05          0   0.000000             0    0.000000
Bwd PSH Flags                      200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
FIN Flag Count                     200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
Bwd URG Flags                      200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
Fwd URG Flags                      200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
Flow Packets/s                     194512     36.710720  2.000000e+06  1.999963e+06 -2.999908e+06  4.999945e+06          0   0.000000             3    0.001542
Fwd Packets/s                      200000     27.459420  2.000000e+06  1.999973e+06 -2.999931e+06  4.999959e+06          0   0.000000             3    0.001500
PSH Flag Count                     200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
Bwd Avg Bulk Rate                  200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
Bwd Avg Bytes/Bulk                 200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
Bwd Avg Packets/Bulk               200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
Fwd Avg Bytes/Bulk                 200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
Fwd Avg Packets/Bulk               200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
ECE Flag Count                     200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
Fwd Avg Bulk Rate                  200000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
```


![Top 20 feature theo tỷ lệ ngoại lai IQR](figures/outliers.png)

## Giới hạn diễn giải

Đây là EDA mô tả, chưa phải bước chọn feature hay preprocessing. Không dùng thống kê toàn bộ dữ liệu để fit scaler, imputer hoặc chọn ngưỡng mô hình trước khi chia train/validation/test. Nhãn gốc được giữ nguyên ngoài strip khoảng trắng; thiếu nhãn vẫn là thiếu.

## 7. Phân tích theo nhãn và nhận xét

Mẫu phân tầng ngẫu nhiên tối đa 2,000 dòng/nhãn; seed riêng, không thay thế mẫu tổng quan. Tỷ lệ lớp và bảng chất lượng dùng mọi dòng đã quét; phân vị và biểu đồ dùng mẫu phân tầng. Không suy tỷ lệ lớp tự nhiên từ biểu đồ này. <MISSING> được giữ riêng, không coi là ATTACK.

[Chất lượng theo nhãn](tables/label_quality.csv) | [Phân vị theo nhãn](tables/feature_stats_by_label.csv) | [Số mẫu từng lớp](tables/sample_support.csv)

Lớp lớn nhất: TFTP (20,082,580 dòng, 40.1145%). Lớp nhỏ nhất: WebDDoS (439 dòng).

Lớp có dưới 30 dòng trong mẫu phân tầng (ngưỡng cảnh báo mô tả, không phải bảo đảm thống kê): không có.

![Flow Duration; symlog](figures/by_label_1.png)

**Flow Duration:** median trên mẫu từ 1 (DrDoS_DNS) đến 2.998e+06 (TFTP). So sánh thêm p25–p75 trong bảng để đánh giá chồng lấn; khác median chưa chứng minh khả năng phân loại. ATTACK gộp theo mẫu phân tầng nên không biểu diễn hỗn hợp tự nhiên của các loại tấn công.

![Total Fwd Packets; symlog](figures/by_label_2.png)

**Total Fwd Packets:** median trên mẫu từ 1 (WebDDoS) đến 40 (DrDoS_NTP). So sánh thêm p25–p75 trong bảng để đánh giá chồng lấn; khác median chưa chứng minh khả năng phân loại. ATTACK gộp theo mẫu phân tầng nên không biểu diễn hỗn hợp tự nhiên của các loại tấn công.

![Total Backward Packets; symlog](figures/by_label_3.png)

**Total Backward Packets:** median trên mẫu từ 0 (DrDoS_DNS) đến 2 (BENIGN). So sánh thêm p25–p75 trong bảng để đánh giá chồng lấn; khác median chưa chứng minh khả năng phân loại. ATTACK gộp theo mẫu phân tầng nên không biểu diễn hỗn hợp tự nhiên của các loại tấn công.

![Total Length of Fwd Packets; symlog](figures/by_label_4.png)

**Total Length of Fwd Packets:** median trên mẫu từ 0 (Syn) đến 1.738e+04 (DrDoS_NTP). So sánh thêm p25–p75 trong bảng để đánh giá chồng lấn; khác median chưa chứng minh khả năng phân loại. ATTACK gộp theo mẫu phân tầng nên không biểu diễn hỗn hợp tự nhiên của các loại tấn công.

![Total Length of Bwd Packets; symlog](figures/by_label_5.png)

**Total Length of Bwd Packets:** median trên mẫu từ 0 (DrDoS_DNS) đến 92 (BENIGN). So sánh thêm p25–p75 trong bảng để đánh giá chồng lấn; khác median chưa chứng minh khả năng phân loại. ATTACK gộp theo mẫu phân tầng nên không biểu diễn hỗn hợp tự nhiên của các loại tấn công.

![Flow Bytes/s; symlog](figures/by_label_6.png)

**Flow Bytes/s:** median trên mẫu từ 0 (Syn) đến 2.944e+09 (DrDoS_DNS). So sánh thêm p25–p75 trong bảng để đánh giá chồng lấn; khác median chưa chứng minh khả năng phân loại. ATTACK gộp theo mẫu phân tầng nên không biểu diễn hỗn hợp tự nhiên của các loại tấn công.

![Flow Packets/s; symlog](figures/by_label_7.png)

**Flow Packets/s:** median trên mẫu từ 1.334 (TFTP) đến 2e+06 (DrDoS_DNS). So sánh thêm p25–p75 trong bảng để đánh giá chồng lấn; khác median chưa chứng minh khả năng phân loại. ATTACK gộp theo mẫu phân tầng nên không biểu diễn hỗn hợp tự nhiên của các loại tấn công.

![Flow IAT Mean; symlog](figures/by_label_8.png)

**Flow IAT Mean:** median trên mẫu từ 1 (DrDoS_DNS) đến 9.988e+05 (TFTP). So sánh thêm p25–p75 trong bảng để đánh giá chồng lấn; khác median chưa chứng minh khả năng phân loại. ATTACK gộp theo mẫu phân tầng nên không biểu diễn hỗn hợp tự nhiên của các loại tấn công.

[Quyết định chất lượng và giới hạn](quality_decisions.md)