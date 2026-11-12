# Báo cáo EDA CICIDS2017

Encoding CSV: `cp1252`. Các trường trùng tên được giữ riêng bằng hậu tố `.1` (pandas) hoặc `__duplicate_N` (sau strip khoảng trắng). Nhãn gốc được giữ để phân tích IDS nhiều loại tấn công, không gộp mọi nhãn thành DDoS. CSV không có timestamp/IP không đủ căn cứ để suy thứ tự thời gian từ vị trí dòng.

Chế độ: `all`. Giới hạn mỗi CSV: **toàn bộ** dòng. Seed: 42. Thống kê áp dụng cho phần dữ liệu đã đọc. Khi có giới hạn, đây là các dòng đầu mỗi file, không phải mẫu đại diện ngẫu nhiên.

## 1. Tổng quan dữ liệu

- Số file: 8
- Số dòng đã đọc: 3,119,345
- Số cột sau hợp nhất schema: 85
- Bộ nhớ DataFrame: 183.74 MiB

[Bảng đầy đủ: files](tables/files.csv)


```text
                                                          file  bytes_on_disk  rows_loaded  columns
0             Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv       96101069       225745       85
1         Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv      101874777       286467       85
2                    Friday-WorkingHours-Morning.pcap_ISCX.csv       75386737       191033       85
3                            Monday-WorkingHours.pcap_ISCX.csv      268649908       529918       85
4  Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv      108723183       288602       85
5       Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv       92030223       458968       85
6                           Tuesday-WorkingHours.pcap_ISCX.csv      174696560       445909       85
7                         Wednesday-workingHours.pcap_ISCX.csv      285642925       692703       85
```

**Chunking:** 50,000 dòng/chunk; đã quét 3,119,345 dòng. Giữ mẫu ngẫu nhiên tối đa 200,000 dòng (thực tế 200,000). Count/mean/std/min/max, missing, inf và nhãn tổng hợp trên toàn bộ dòng quét. Trung vị/phân vị, thống kê phi số, histogram, boxplot, tương quan và ngoại lai tính trên mẫu; số lượng/tỷ lệ ngoại lai chỉ mô tả mẫu, không phải tổng dataset. Duplicate dùng fingerprint 128-bit lưu SQLite trên đĩa, có xác suất va chạm rất nhỏ. Fingerprint so sánh biểu diễn chuỗi gốc (sau strip nhãn), nên 1 và 1.0 được xem là khác nhau khi cách ghi trong CSV khác nhau. Bộ nhớ DataFrame ở trên là bộ nhớ mẫu, chưa gồm chunk và bộ đệm.

### Kiểu dữ liệu

[Bảng đầy đủ: schema](tables/schema.csv)


```text
                                      dtype  non_null
Flow ID                      numeric/string   2830743
Source IP                    numeric/string   2830743
Source Port                         numeric   2830743
Destination IP               numeric/string   2830743
Destination Port                    numeric   2830743
Protocol                            numeric   2830743
Timestamp                    numeric/string   2830743
Flow Duration                       numeric   2830743
Total Fwd Packets                   numeric   2830743
Total Backward Packets              numeric   2830743
Total Length of Fwd Packets         numeric   2830743
Total Length of Bwd Packets         numeric   2830743
Fwd Packet Length Max               numeric   2830743
Fwd Packet Length Min               numeric   2830743
Fwd Packet Length Mean              numeric   2830743
Fwd Packet Length Std               numeric   2830743
Bwd Packet Length Max               numeric   2830743
Bwd Packet Length Min               numeric   2830743
Bwd Packet Length Mean              numeric   2830743
Bwd Packet Length Std               numeric   2830743
Flow Bytes/s                        numeric   2829385
Flow Packets/s                      numeric   2830743
Flow IAT Mean                       numeric   2830743
Flow IAT Std                        numeric   2830743
Flow IAT Max                        numeric   2830743
Flow IAT Min                        numeric   2830743
Fwd IAT Total                       numeric   2830743
Fwd IAT Mean                        numeric   2830743
Fwd IAT Std                         numeric   2830743
Fwd IAT Max                         numeric   2830743
Fwd IAT Min                         numeric   2830743
Bwd IAT Total                       numeric   2830743
Bwd IAT Mean                        numeric   2830743
Bwd IAT Std                         numeric   2830743
Bwd IAT Max                         numeric   2830743
Bwd IAT Min                         numeric   2830743
Fwd PSH Flags                       numeric   2830743
Bwd PSH Flags                       numeric   2830743
Fwd URG Flags                       numeric   2830743
Bwd URG Flags                       numeric   2830743
Fwd Header Length                   numeric   2830743
Bwd Header Length                   numeric   2830743
Fwd Packets/s                       numeric   2830743
Bwd Packets/s                       numeric   2830743
Min Packet Length                   numeric   2830743
Max Packet Length                   numeric   2830743
Packet Length Mean                  numeric   2830743
Packet Length Std                   numeric   2830743
Packet Length Variance              numeric   2830743
FIN Flag Count                      numeric   2830743
SYN Flag Count                      numeric   2830743
RST Flag Count                      numeric   2830743
PSH Flag Count                      numeric   2830743
ACK Flag Count                      numeric   2830743
URG Flag Count                      numeric   2830743
CWE Flag Count                      numeric   2830743
ECE Flag Count                      numeric   2830743
Down/Up Ratio                       numeric   2830743
Average Packet Size                 numeric   2830743
Avg Fwd Segment Size                numeric   2830743
Avg Bwd Segment Size                numeric   2830743
Fwd Header Length.1                 numeric   2830743
Fwd Avg Bytes/Bulk                  numeric   2830743
Fwd Avg Packets/Bulk                numeric   2830743
Fwd Avg Bulk Rate                   numeric   2830743
Bwd Avg Bytes/Bulk                  numeric   2830743
Bwd Avg Packets/Bulk                numeric   2830743
Bwd Avg Bulk Rate                   numeric   2830743
Subflow Fwd Packets                 numeric   2830743
Subflow Fwd Bytes                   numeric   2830743
Subflow Bwd Packets                 numeric   2830743
Subflow Bwd Bytes                   numeric   2830743
Init_Win_bytes_forward              numeric   2830743
Init_Win_bytes_backward             numeric   2830743
act_data_pkt_fwd                    numeric   2830743
min_seg_size_forward                numeric   2830743
Active Mean                         numeric   2830743
Active Std                          numeric   2830743
Active Max                          numeric   2830743
Active Min                          numeric   2830743
Idle Mean                           numeric   2830743
Idle Std                            numeric   2830743
Idle Max                            numeric   2830743
Idle Min                            numeric   2830743
Label                        numeric/string   2830743
```

### Năm dòng đầu


```text
                                   Flow ID       Source IP  Source Port Destination IP  Destination Port  Protocol      Timestamp  Flow Duration  Total Fwd Packets  Total Backward Packets  Total Length of Fwd Packets  Total Length of Bwd Packets  Fwd Packet Length Max  Fwd Packet Length Min  Fwd Packet Length Mean  Fwd Packet Length Std  Bwd Packet Length Max  Bwd Packet Length Min  Bwd Packet Length Mean  Bwd Packet Length Std  Flow Bytes/s  Flow Packets/s  Flow IAT Mean  Flow IAT Std  Flow IAT Max  Flow IAT Min  Fwd IAT Total  Fwd IAT Mean  Fwd IAT Std  Fwd IAT Max  Fwd IAT Min  Bwd IAT Total  Bwd IAT Mean  Bwd IAT Std  Bwd IAT Max  Bwd IAT Min  Fwd PSH Flags  Bwd PSH Flags  Fwd URG Flags  Bwd URG Flags  Fwd Header Length  Bwd Header Length  Fwd Packets/s  Bwd Packets/s  Min Packet Length  Max Packet Length  Packet Length Mean  Packet Length Std  Packet Length Variance  FIN Flag Count  SYN Flag Count  RST Flag Count  PSH Flag Count  ACK Flag Count  URG Flag Count  CWE Flag Count  ECE Flag Count  Down/Up Ratio  Average Packet Size  Avg Fwd Segment Size  Avg Bwd Segment Size  Fwd Header Length.1  Fwd Avg Bytes/Bulk  Fwd Avg Packets/Bulk  Fwd Avg Bulk Rate  Bwd Avg Bytes/Bulk  Bwd Avg Packets/Bulk  Bwd Avg Bulk Rate  Subflow Fwd Packets  Subflow Fwd Bytes  Subflow Bwd Packets  Subflow Bwd Bytes  Init_Win_bytes_forward  Init_Win_bytes_backward  act_data_pkt_fwd  min_seg_size_forward  Active Mean  Active Std  Active Max  Active Min  Idle Mean  Idle Std  Idle Max  Idle Min   Label
0  192.168.10.5-104.16.207.165-54865-443-6  104.16.207.165        443.0   192.168.10.5           54865.0       6.0  7/7/2017 3:30            3.0                2.0                     0.0                         12.0                          0.0                    6.0                    6.0                     6.0                    0.0                    0.0                    0.0                     0.0                    0.0  4.000000e+06    666666.66670            3.0           0.0           3.0           3.0            3.0           3.0          0.0          3.0          3.0            0.0           0.0          0.0          0.0          0.0            0.0            0.0            0.0            0.0               40.0                0.0  666666.666700       0.000000                6.0                6.0                 6.0                0.0                     0.0             0.0             0.0             0.0             0.0             1.0             0.0             0.0             0.0            0.0                  9.0                   6.0                   0.0                 40.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  2.0               12.0                  0.0                0.0                    33.0                     -1.0               1.0                  20.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0  BENIGN
1    192.168.10.5-104.16.28.216-55054-80-6   104.16.28.216         80.0   192.168.10.5           55054.0       6.0  7/7/2017 3:30          109.0                1.0                     1.0                          6.0                          6.0                    6.0                    6.0                     6.0                    0.0                    6.0                    6.0                     6.0                    0.0  1.100917e+05     18348.62385          109.0           0.0         109.0         109.0            0.0           0.0          0.0          0.0          0.0            0.0           0.0          0.0          0.0          0.0            0.0            0.0            0.0            0.0               20.0               20.0    9174.311927    9174.311927                6.0                6.0                 6.0                0.0                     0.0             0.0             0.0             0.0             0.0             1.0             1.0             0.0             0.0            1.0                  9.0                   6.0                   6.0                 20.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  1.0                6.0                  1.0                6.0                    29.0                    256.0               0.0                  20.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0  BENIGN
2    192.168.10.5-104.16.28.216-55055-80-6   104.16.28.216         80.0   192.168.10.5           55055.0       6.0  7/7/2017 3:30           52.0                1.0                     1.0                          6.0                          6.0                    6.0                    6.0                     6.0                    0.0                    6.0                    6.0                     6.0                    0.0  2.307692e+05     38461.53846           52.0           0.0          52.0          52.0            0.0           0.0          0.0          0.0          0.0            0.0           0.0          0.0          0.0          0.0            0.0            0.0            0.0            0.0               20.0               20.0   19230.769230   19230.769230                6.0                6.0                 6.0                0.0                     0.0             0.0             0.0             0.0             0.0             1.0             1.0             0.0             0.0            1.0                  9.0                   6.0                   6.0                 20.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  1.0                6.0                  1.0                6.0                    29.0                    256.0               0.0                  20.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0  BENIGN
3  192.168.10.16-104.17.241.25-46236-443-6   104.17.241.25        443.0  192.168.10.16           46236.0       6.0  7/7/2017 3:30           34.0                1.0                     1.0                          6.0                          6.0                    6.0                    6.0                     6.0                    0.0                    6.0                    6.0                     6.0                    0.0  3.529412e+05     58823.52941           34.0           0.0          34.0          34.0            0.0           0.0          0.0          0.0          0.0            0.0           0.0          0.0          0.0          0.0            0.0            0.0            0.0            0.0               20.0               20.0   29411.764710   29411.764710                6.0                6.0                 6.0                0.0                     0.0             0.0             0.0             0.0             0.0             1.0             1.0             0.0             0.0            1.0                  9.0                   6.0                   6.0                 20.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  1.0                6.0                  1.0                6.0                    31.0                    329.0               0.0                  20.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0  BENIGN
4  192.168.10.5-104.19.196.102-54863-443-6  104.19.196.102        443.0   192.168.10.5           54863.0       6.0  7/7/2017 3:30            3.0                2.0                     0.0                         12.0                          0.0                    6.0                    6.0                     6.0                    0.0                    0.0                    0.0                     0.0                    0.0  4.000000e+06    666666.66670            3.0           0.0           3.0           3.0            3.0           3.0          0.0          3.0          3.0            0.0           0.0          0.0          0.0          0.0            0.0            0.0            0.0            0.0               40.0                0.0  666666.666700       0.000000                6.0                6.0                 6.0                0.0                     0.0             0.0             0.0             0.0             0.0             1.0             0.0             0.0             0.0            0.0                  9.0                   6.0                   0.0                 40.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  2.0               12.0                  0.0                0.0                    32.0                     -1.0               1.0                  20.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0  BENIGN
```

### Năm dòng cuối


```text
                                    Flow ID       Source IP  Source Port Destination IP  Destination Port  Protocol       Timestamp  Flow Duration  Total Fwd Packets  Total Backward Packets  Total Length of Fwd Packets  Total Length of Bwd Packets  Fwd Packet Length Max  Fwd Packet Length Min  Fwd Packet Length Mean  Fwd Packet Length Std  Bwd Packet Length Max  Bwd Packet Length Min  Bwd Packet Length Mean  Bwd Packet Length Std  Flow Bytes/s  Flow Packets/s  Flow IAT Mean   Flow IAT Std  Flow IAT Max  Flow IAT Min  Fwd IAT Total  Fwd IAT Mean   Fwd IAT Std  Fwd IAT Max  Fwd IAT Min  Bwd IAT Total  Bwd IAT Mean  Bwd IAT Std  Bwd IAT Max  Bwd IAT Min  Fwd PSH Flags  Bwd PSH Flags  Fwd URG Flags  Bwd URG Flags  Fwd Header Length  Bwd Header Length  Fwd Packets/s  Bwd Packets/s  Min Packet Length  Max Packet Length  Packet Length Mean  Packet Length Std  Packet Length Variance  FIN Flag Count  SYN Flag Count  RST Flag Count  PSH Flag Count  ACK Flag Count  URG Flag Count  CWE Flag Count  ECE Flag Count  Down/Up Ratio  Average Packet Size  Avg Fwd Segment Size  Avg Bwd Segment Size  Fwd Header Length.1  Fwd Avg Bytes/Bulk  Fwd Avg Packets/Bulk  Fwd Avg Bulk Rate  Bwd Avg Bytes/Bulk  Bwd Avg Packets/Bulk  Bwd Avg Bulk Rate  Subflow Fwd Packets  Subflow Fwd Bytes  Subflow Bwd Packets  Subflow Bwd Bytes  Init_Win_bytes_forward  Init_Win_bytes_backward  act_data_pkt_fwd  min_seg_size_forward  Active Mean  Active Std  Active Max  Active Min  Idle Mean  Idle Std  Idle Max  Idle Min   Label
5    192.168.10.3-192.168.10.14-53-51114-17   192.168.10.14      51114.0   192.168.10.3              53.0      17.0  5/7/2017 12:10        32215.0                4.0                     2.0                        112.0                        152.0                   28.0                   28.0                    28.0                0.00000                   76.0                   76.0                    76.0                    0.0  8.194940e+03      186.248642         6443.0   13617.579480       30780.0           3.0        30832.0   10277.33333   17755.84381      30780.0          4.0            3.0           3.0          0.0          3.0          3.0            0.0            0.0            0.0            0.0               80.0               64.0     124.165761      62.082881               28.0               76.0           41.714286          23.421602              548.571429             0.0             0.0             0.0             0.0             0.0             0.0             0.0             0.0            0.0            48.666667                  28.0                  76.0                 80.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  4.0              112.0                  2.0              152.0                    -1.0                     -1.0               3.0                  20.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0  BENIGN
6    192.168.10.3-192.168.10.16-53-24054-17   192.168.10.16      24054.0   192.168.10.3              53.0      17.0   5/7/2017 3:02          324.0                2.0                     2.0                         84.0                        362.0                   42.0                   42.0                    42.0                0.00000                  181.0                  181.0                   181.0                    0.0  1.376543e+06    12345.679010          108.0     183.597386         320.0           2.0            2.0       2.00000       0.00000          2.0          2.0            2.0           2.0          0.0          2.0          2.0            0.0            0.0            0.0            0.0               40.0               40.0    6172.839506    6172.839506               42.0              181.0           97.600000          76.133435             5796.300000             0.0             0.0             0.0             0.0             0.0             0.0             0.0             0.0            1.0           122.000000                  42.0                 181.0                 40.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  2.0               84.0                  2.0              362.0                    -1.0                     -1.0               1.0                  20.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0  BENIGN
7  192.168.10.51-23.208.163.130-58030-443-6  23.208.163.130        443.0  192.168.10.51           58030.0       6.0  5/7/2017 10:06           82.0                2.0                     1.0                         31.0                          6.0                   31.0                    0.0                    15.5               21.92031                    6.0                    6.0                     6.0                    0.0  4.512195e+05    36585.365850           41.0      52.325902          78.0           4.0            4.0       4.00000       0.00000          4.0          4.0            0.0           0.0          0.0          0.0          0.0            1.0            0.0            0.0            0.0               64.0               20.0   24390.243900   12195.121950                0.0               31.0           17.000000          16.350331              267.333333             0.0             1.0             0.0             0.0             1.0             0.0             0.0             0.0            0.0            22.666667                  15.5                   6.0                 64.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  2.0               31.0                  1.0                6.0                  1006.0                      0.0               0.0                  32.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0  BENIGN
8    192.168.10.3-192.168.10.14-53-51694-17   192.168.10.14      51694.0   192.168.10.3              53.0      17.0   5/7/2017 1:19      1048635.0                6.0                     2.0                        192.0                        256.0                   32.0                   32.0                    32.0                0.00000                  128.0                  128.0                   128.0                    0.0  4.272221e+02        7.628965       149805.0  375521.040500     1000947.0           1.0      1033613.0  206722.60000  444210.06860    1000947.0          1.0            3.0           3.0          0.0          3.0          3.0            0.0            0.0            0.0            0.0              120.0               40.0       5.721724       1.907241               32.0              128.0           53.333333          42.332021             1792.000000             0.0             0.0             0.0             0.0             0.0             0.0             0.0             0.0            0.0            60.000000                  32.0                 128.0                120.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  6.0              192.0                  2.0              256.0                    -1.0                     -1.0               5.0                  20.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0  BENIGN
9    192.168.10.3-192.168.10.14-53-57949-17   192.168.10.14      57949.0   192.168.10.3              53.0      17.0   5/7/2017 2:43        94939.0                4.0                     2.0                        188.0                        226.0                   47.0                   47.0                    47.0                0.00000                  113.0                  113.0                   113.0                    0.0  4.360695e+03       63.198475        18987.8   31664.102560       73049.0           1.0        73051.0   24350.33333   42174.28246      73049.0          1.0           48.0          48.0          0.0         48.0         48.0            0.0            0.0            0.0            0.0              104.0               64.0      42.132317      21.066158               47.0              113.0           65.857143          32.204702             1037.142857             0.0             0.0             0.0             0.0             0.0             0.0             0.0             0.0            0.0            76.833333                  47.0                 113.0                104.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  4.0              188.0                  2.0              226.0                    -1.0                     -1.0               3.0                  20.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0  BENIGN
```

## 2. Thống kê mô tả

Chỉ tính feature số trên giá trị hữu hạn; loại ID, index và nhãn. std là độ lệch chuẩn mẫu (ddof=1); 50% là trung vị.

[Bảng đầy đủ: descriptive_statistics](tables/descriptive_statistics.csv)


```text
                                 count          mean           std           min         1%          5%           25%        median           75%           95%           99%           max  quantile_sample_count quantiles_scope
Source Port                  2830743.0  4.112886e+04  2.229494e+04  0.000000e+00  80.000000  123.000000  32812.000000  50948.000000  5.841500e+04  6.254000e+04  6.488300e+04  6.553500e+04               181561.0  uniform_sample
Destination Port             2830743.0  8.071483e+03  1.828363e+04  0.000000e+00  22.000000   53.000000     53.000000     80.000000  4.430000e+02  5.523300e+04  6.170940e+04  6.553500e+04               181561.0  uniform_sample
Protocol                     2830743.0  9.880341e+00  5.261922e+00  0.000000e+00   6.000000    6.000000      6.000000      6.000000  1.700000e+01  1.700000e+01  1.700000e+01  1.700000e+01               181561.0  uniform_sample
Flow Duration                2830743.0  1.478566e+07  3.365374e+07 -1.300000e+01   1.000000    4.000000    155.000000  31359.000000  3.018229e+06  1.009500e+08  1.177349e+08  1.200000e+08               181561.0  uniform_sample
Total Fwd Packets            2830743.0  9.361160e+00  7.496728e+02  1.000000e+00   1.000000    1.000000      2.000000      2.000000  5.000000e+00  1.900000e+01  4.800000e+01  2.197590e+05               181561.0  uniform_sample
Total Backward Packets       2830743.0  1.039377e+01  9.973883e+02  0.000000e+00   0.000000    0.000000      1.000000      2.000000  4.000000e+00  1.700000e+01  5.600000e+01  2.919220e+05               181561.0  uniform_sample
Total Length of Fwd Packets  2830743.0  5.493024e+02  9.993589e+03  0.000000e+00   0.000000    0.000000     12.000000     62.000000  1.870000e+02  1.740000e+03  1.159500e+04  1.290000e+07               181561.0  uniform_sample
Total Length of Bwd Packets  2830743.0  1.616264e+04  2.263088e+06  0.000000e+00   0.000000    0.000000      2.000000    122.000000  4.760000e+02  1.160100e+04  7.094300e+04  6.554530e+08               181561.0  uniform_sample
Fwd Packet Length Max        2830743.0  2.075999e+02  7.171848e+02  0.000000e+00   0.000000    0.000000      6.000000     37.000000  8.100000e+01  7.190000e+02  2.937400e+03  2.482000e+04               181561.0  uniform_sample
Fwd Packet Length Min        2830743.0  1.871366e+01  6.033935e+01  0.000000e+00   0.000000    0.000000      0.000000      2.000000  3.600000e+01  5.300000e+01  7.800000e+01  2.325000e+03               181561.0  uniform_sample
Fwd Packet Length Mean       2830743.0  5.820194e+01  1.860912e+02  0.000000e+00   0.000000    0.000000      6.000000     34.000000  5.000000e+01  1.423636e+02  1.048941e+03  5.940857e+03               181561.0  uniform_sample
Fwd Packet Length Std        2830743.0  6.891013e+01  2.811871e+02  0.000000e+00   0.000000    0.000000      0.000000      0.000000  2.616295e+01  2.471059e+02  1.109111e+03  7.125597e+03               181561.0  uniform_sample
Bwd Packet Length Max        2830743.0  8.708495e+02  1.946367e+03  0.000000e+00   0.000000    0.000000      2.000000     79.000000  2.700000e+02  5.792000e+03  8.760000e+03  1.953000e+04               181561.0  uniform_sample
Bwd Packet Length Min        2830743.0  4.104958e+01  6.886260e+01  0.000000e+00   0.000000    0.000000      0.000000      0.000000  7.700000e+01  1.680000e+02  2.500000e+02  2.896000e+03               181561.0  uniform_sample
Bwd Packet Length Mean       2830743.0  3.059493e+02  6.052568e+02  0.000000e+00   0.000000    0.000000      2.000000     72.000000  1.800000e+02  1.932500e+03  2.321400e+03  5.800500e+03               181561.0  uniform_sample
Bwd Packet Length Std        2830743.0  3.353257e+02  8.396932e+02  0.000000e+00   0.000000    0.000000      0.000000      0.000000  7.636753e+01  2.181008e+03  4.128319e+03  8.194660e+03               181561.0  uniform_sample
Flow Bytes/s                 2827876.0  1.491719e+06  2.594016e+07 -2.610000e+08   0.000000    0.000000    119.216387   4592.348242  1.632653e+05  2.247737e+06  1.233333e+07  2.071000e+09               181407.0  uniform_sample
Flow Packets/s               2827876.0  7.085423e+04  2.544154e+05 -2.000000e+06   0.062151    0.142288      3.607649    106.473595  2.325581e+04  6.666667e+05  2.000000e+06  4.000000e+06               181407.0  uniform_sample
Flow IAT Mean                2830743.0  1.298449e+06  4.507944e+06 -1.300000e+01   1.000000    3.000000     63.666667  11782.647059  3.251036e+05  7.643849e+06  2.200000e+07  1.200000e+08               181561.0  uniform_sample
Flow IAT Std                 2830743.0  2.919271e+06  8.045870e+06  0.000000e+00   0.000000    0.000000      0.000000    133.367912  6.514450e+05  2.490000e+07  3.354000e+07  8.480026e+07               181561.0  uniform_sample
Flow IAT Max                 2830743.0  9.182475e+06  2.445954e+07 -1.300000e+01   1.000000    3.000000    123.000000  30880.000000  2.179964e+06  8.480000e+07  9.990000e+07  1.200000e+08               181561.0  uniform_sample
Flow IAT Min                 2830743.0  1.623796e+05  2.950282e+06 -1.400000e+01   0.000000    1.000000      3.000000      4.000000  6.400000e+01  6.090300e+04  6.000444e+05  1.200000e+08               181561.0  uniform_sample
Fwd IAT Total                2830743.0  1.448296e+07  3.357581e+07  0.000000e+00   0.000000    0.000000      0.000000     34.000000  1.126337e+06  1.010000e+08  1.180000e+08  1.200000e+08               181561.0  uniform_sample
Fwd IAT Mean                 2830743.0  2.610193e+06  9.525722e+06  0.000000e+00   0.000000    0.000000      0.000000     24.000000  1.870536e+05  1.440000e+07  5.754000e+07  1.200000e+08               181561.0  uniform_sample
Fwd IAT Std                  2830743.0  3.266957e+06  9.639055e+06  0.000000e+00   0.000000    0.000000      0.000000      0.000000  6.079441e+04  3.230000e+07  4.440000e+07  8.460293e+07               181561.0  uniform_sample
Fwd IAT Max                  2830743.0  9.042939e+06  2.452916e+07  0.000000e+00   0.000000    0.000000      0.000000     32.000000  8.120420e+05  8.480000e+07  9.990000e+07  1.200000e+08               181561.0  uniform_sample
Fwd IAT Min                  2830743.0  1.021893e+06  8.591436e+06 -1.200000e+01   0.000000    0.000000      0.000000      3.000000  4.800000e+01  3.641200e+04  5.694000e+07  1.200000e+08               181561.0  uniform_sample
Bwd IAT Total                2830743.0  9.893830e+06  2.873661e+07  0.000000e+00   0.000000    0.000000      0.000000      3.000000  9.774600e+04  9.960000e+07  1.170000e+08  1.200000e+08               181561.0  uniform_sample
Bwd IAT Mean                 2830743.0  1.805784e+06  8.887197e+06  0.000000e+00   0.000000    0.000000      0.000000      3.000000  1.839500e+04  8.388558e+06  5.490000e+07  1.200000e+08               181561.0  uniform_sample
Bwd IAT Std                  2830743.0  1.485973e+06  6.278469e+06  0.000000e+00   0.000000    0.000000      0.000000      0.000000  1.532756e+04  5.090819e+06  4.000000e+07  8.441801e+07               181561.0  uniform_sample
Bwd IAT Max                  2830743.0  4.684692e+06  1.716095e+07  0.000000e+00   0.000000    0.000000      0.000000      3.000000  6.082900e+04  3.000000e+07  9.870000e+07  1.200000e+08               181561.0  uniform_sample
Bwd IAT Min                  2830743.0  9.672614e+05  8.308983e+06  0.000000e+00   0.000000    0.000000      0.000000      1.000000  4.500000e+01  8.440000e+02  5.302000e+07  1.200000e+08               181561.0  uniform_sample
Fwd PSH Flags                2830743.0  4.644646e-02  2.104500e-01  0.000000e+00   0.000000    0.000000      0.000000      0.000000  0.000000e+00  0.000000e+00  1.000000e+00  1.000000e+00               181561.0  uniform_sample
Bwd PSH Flags                2830743.0  0.000000e+00  0.000000e+00  0.000000e+00   0.000000    0.000000      0.000000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               181561.0  uniform_sample
Fwd URG Flags                2830743.0  1.112782e-04  1.054826e-02  0.000000e+00   0.000000    0.000000      0.000000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00               181561.0  uniform_sample
Bwd URG Flags                2830743.0  0.000000e+00  0.000000e+00  0.000000e+00   0.000000    0.000000      0.000000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               181561.0  uniform_sample
Fwd Header Length            2830743.0 -2.599739e+04  2.105286e+07 -3.221223e+10  20.000000   20.000000     40.000000     64.000000  1.120000e+02  4.920000e+02  1.328000e+03  4.644908e+06               181561.0  uniform_sample
Bwd Header Length            2830743.0 -2.273275e+03  1.452209e+06 -1.073741e+09   0.000000    0.000000     20.000000     40.000000  1.040000e+02  4.880000e+02  1.512000e+03  5.838440e+06               181561.0  uniform_sample
Fwd Packets/s                2830743.0  6.386535e+04  2.475371e+05  0.000000e+00   0.031221    0.079454      1.799875     60.720141  1.204819e+04  5.652174e+05  1.500000e+06  3.000000e+06               181561.0  uniform_sample
Bwd Packets/s                2830743.0  6.995192e+03  3.815170e+04  0.000000e+00   0.000000    0.000000      0.121675     19.847177  7.326007e+03  2.380952e+04  7.142857e+04  2.000000e+06               181561.0  uniform_sample
Min Packet Length            2830743.0  1.643450e+01  2.523772e+01  0.000000e+00   0.000000    0.000000      0.000000      2.000000  3.600000e+01  5.300000e+01  7.400000e+01  1.448000e+03               181561.0  uniform_sample
Max Packet Length            2830743.0  9.504024e+02  2.028229e+03  0.000000e+00   0.000000    0.000000      6.000000     87.000000  5.170000e+02  5.792000e+03  1.013500e+04  2.482000e+04               181561.0  uniform_sample
Packet Length Mean           2830743.0  1.719444e+02  3.054915e+02  0.000000e+00   0.000000    0.000000      6.000000     57.200000  1.196000e+02  9.179231e+02  1.292556e+03  3.337143e+03               181561.0  uniform_sample
Packet Length Std            2830743.0  2.949756e+02  6.318001e+02  0.000000e+00   0.000000    0.000000      0.000000     25.980762  1.703417e+02  1.791113e+03  2.931430e+03  4.731522e+03               181561.0  uniform_sample
Packet Length Variance       2830743.0  4.861548e+05  1.647490e+06  0.000000e+00   0.000000    0.000000      0.000000    675.000000  2.901630e+04  3.208087e+06  8.593279e+06  2.240000e+07               181561.0  uniform_sample
FIN Flag Count               2830743.0  3.537976e-02  1.847378e-01  0.000000e+00   0.000000    0.000000      0.000000      0.000000  0.000000e+00  0.000000e+00  1.000000e+00  1.000000e+00               181561.0  uniform_sample
SYN Flag Count               2830743.0  4.644646e-02  2.104500e-01  0.000000e+00   0.000000    0.000000      0.000000      0.000000  0.000000e+00  0.000000e+00  1.000000e+00  1.000000e+00               181561.0  uniform_sample
RST Flag Count               2830743.0  2.423392e-04  1.556536e-02  0.000000e+00   0.000000    0.000000      0.000000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00               181561.0  uniform_sample
PSH Flag Count               2830743.0  2.980705e-01  4.574107e-01  0.000000e+00   0.000000    0.000000      0.000000      0.000000  1.000000e+00  1.000000e+00  1.000000e+00  1.000000e+00               181561.0  uniform_sample
ACK Flag Count               2830743.0  3.158443e-01  4.648513e-01  0.000000e+00   0.000000    0.000000      0.000000      0.000000  1.000000e+00  1.000000e+00  1.000000e+00  1.000000e+00               181561.0  uniform_sample
URG Flag Count               2830743.0  9.482316e-02  2.929706e-01  0.000000e+00   0.000000    0.000000      0.000000      0.000000  0.000000e+00  1.000000e+00  1.000000e+00  1.000000e+00               181561.0  uniform_sample
CWE Flag Count               2830743.0  1.112782e-04  1.054826e-02  0.000000e+00   0.000000    0.000000      0.000000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00               181561.0  uniform_sample
ECE Flag Count               2830743.0  2.433990e-04  1.559935e-02  0.000000e+00   0.000000    0.000000      0.000000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00               181561.0  uniform_sample
Down/Up Ratio                2830743.0  6.835004e-01  6.804920e-01  0.000000e+00   0.000000    0.000000      0.000000      1.000000  1.000000e+00  1.000000e+00  2.000000e+00  1.560000e+02               181561.0  uniform_sample
Average Packet Size          2830743.0  1.919837e+02  3.318603e+02  0.000000e+00   0.000000    0.000000      7.500000     72.250000  1.490000e+02  9.924167e+02  1.454125e+03  3.893333e+03               181561.0  uniform_sample
Avg Fwd Segment Size         2830743.0  5.820194e+01  1.860912e+02  0.000000e+00   0.000000    0.000000      6.000000     34.000000  5.000000e+01  1.423636e+02  1.048941e+03  5.940857e+03               181561.0  uniform_sample
Avg Bwd Segment Size         2830743.0  3.059493e+02  6.052568e+02  0.000000e+00   0.000000    0.000000      2.000000     72.000000  1.800000e+02  1.932500e+03  2.321400e+03  5.800500e+03               181561.0  uniform_sample
Fwd Header Length.1          2830743.0 -2.599739e+04  2.105286e+07 -3.221223e+10  20.000000   20.000000     40.000000     64.000000  1.120000e+02  4.920000e+02  1.328000e+03  4.644908e+06               181561.0  uniform_sample
Fwd Avg Bytes/Bulk           2830743.0  0.000000e+00  0.000000e+00  0.000000e+00   0.000000    0.000000      0.000000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               181561.0  uniform_sample
Fwd Avg Packets/Bulk         2830743.0  0.000000e+00  0.000000e+00  0.000000e+00   0.000000    0.000000      0.000000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               181561.0  uniform_sample
Fwd Avg Bulk Rate            2830743.0  0.000000e+00  0.000000e+00  0.000000e+00   0.000000    0.000000      0.000000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               181561.0  uniform_sample
Bwd Avg Bytes/Bulk           2830743.0  0.000000e+00  0.000000e+00  0.000000e+00   0.000000    0.000000      0.000000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               181561.0  uniform_sample
Bwd Avg Packets/Bulk         2830743.0  0.000000e+00  0.000000e+00  0.000000e+00   0.000000    0.000000      0.000000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               181561.0  uniform_sample
Bwd Avg Bulk Rate            2830743.0  0.000000e+00  0.000000e+00  0.000000e+00   0.000000    0.000000      0.000000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               181561.0  uniform_sample
Subflow Fwd Packets          2830743.0  9.361160e+00  7.496728e+02  1.000000e+00   1.000000    1.000000      2.000000      2.000000  5.000000e+00  1.900000e+01  4.800000e+01  2.197590e+05               181561.0  uniform_sample
Subflow Fwd Bytes            2830743.0  5.492919e+02  9.980070e+03  0.000000e+00   0.000000    0.000000     12.000000     62.000000  1.870000e+02  1.740000e+03  1.159500e+04  1.287034e+07               181561.0  uniform_sample
Subflow Bwd Packets          2830743.0  1.039377e+01  9.973883e+02  0.000000e+00   0.000000    0.000000      1.000000      2.000000  4.000000e+00  1.700000e+01  5.600000e+01  2.919220e+05               181561.0  uniform_sample
Subflow Bwd Bytes            2830743.0  1.616230e+04  2.263057e+06  0.000000e+00   0.000000    0.000000      2.000000    122.000000  4.760000e+02  1.160100e+04  7.094300e+04  6.554530e+08               181561.0  uniform_sample
Init_Win_bytes_forward       2830743.0  6.989837e+03  1.433873e+04 -1.000000e+00  -1.000000   -1.000000     -1.000000    251.000000  8.192000e+03  2.920000e+04  6.553500e+04  6.553500e+04               181561.0  uniform_sample
Init_Win_bytes_backward      2830743.0  1.989433e+03  8.456883e+03 -1.000000e+00  -1.000000   -1.000000     -1.000000     -1.000000  2.350000e+02  1.257900e+04  4.240800e+04  6.553500e+04               181561.0  uniform_sample
act_data_pkt_fwd             2830743.0  5.418218e+00  6.364257e+02  0.000000e+00   0.000000    0.000000      0.000000      1.000000  2.000000e+00  1.100000e+01  2.600000e+01  2.135570e+05               181561.0  uniform_sample
min_seg_size_forward         2830743.0 -2.741688e+03  1.084989e+06 -5.368707e+08  20.000000   20.000000     20.000000     24.000000  3.200000e+01  3.600000e+01  4.000000e+01  1.380000e+02               181561.0  uniform_sample
Active Mean                  2830743.0  8.155132e+04  6.485999e+05  0.000000e+00   0.000000    0.000000      0.000000      0.000000  0.000000e+00  2.071765e+05  2.017204e+06  1.100000e+08               181561.0  uniform_sample
Active Std                   2830743.0  4.113412e+04  3.933815e+05  0.000000e+00   0.000000    0.000000      0.000000      0.000000  0.000000e+00  6.344589e+04  1.065100e+06  7.420000e+07               181561.0  uniform_sample
Active Max                   2830743.0  1.531825e+05  1.025825e+06  0.000000e+00   0.000000    0.000000      0.000000      0.000000  0.000000e+00  4.354930e+05  4.014304e+06  1.100000e+08               181561.0  uniform_sample
Active Min                   2830743.0  5.829582e+04  5.770923e+05  0.000000e+00   0.000000    0.000000      0.000000      0.000000  0.000000e+00  8.745500e+04  1.259396e+06  1.100000e+08               181561.0  uniform_sample
Idle Mean                    2830743.0  8.316037e+06  2.363008e+07  0.000000e+00   0.000000    0.000000      0.000000      0.000000  0.000000e+00  8.440000e+07  9.970000e+07  1.200000e+08               181561.0  uniform_sample
Idle Std                     2830743.0  5.038439e+05  4.602984e+06  0.000000e+00   0.000000    0.000000      0.000000      0.000000  0.000000e+00  4.703043e+04  1.880000e+07  7.690000e+07               181561.0  uniform_sample
Idle Max                     2830743.0  8.695752e+06  2.436689e+07  0.000000e+00   0.000000    0.000000      0.000000      0.000000  0.000000e+00  8.480000e+07  9.980000e+07  1.200000e+08               181561.0  uniform_sample
Idle Min                     2830743.0  7.920031e+06  2.336342e+07  0.000000e+00   0.000000    0.000000      0.000000      0.000000  0.000000e+00  8.440000e+07  9.970000e+07  1.200000e+08               181561.0  uniform_sample
```

### Thống kê cột phi số

[Bảng đầy đủ: categorical_statistics](tables/categorical_statistics.csv)


```text
                 count  unique                    top    freq
Flow ID         181561  145577  8.0.6.4-8.6.0.1-0-0-0      68
Source IP       181561    6477             172.16.0.1   35911
Destination IP  181561    9671           192.168.10.3   43722
Timestamp       181561   14887          7/7/2017 2:55    2959
Label           181561      13                 BENIGN  145776
```

## 3. Giá trị thiếu, vô cực và trùng lặp

[Bảng đầy đủ: missing_and_infinity](tables/missing_and_infinity.csv)


```text
                             missing_count  missing_pct  positive_inf  negative_inf
Flow ID                             288602     9.252006             0             0
Source IP                           288602     9.252006             0             0
Source Port                         288602     9.252006             0             0
Destination IP                      288602     9.252006             0             0
Destination Port                    288602     9.252006             0             0
Protocol                            288602     9.252006             0             0
Timestamp                           288602     9.252006             0             0
Flow Duration                       288602     9.252006             0             0
Total Fwd Packets                   288602     9.252006             0             0
Total Backward Packets              288602     9.252006             0             0
Total Length of Fwd Packets         288602     9.252006             0             0
Total Length of Bwd Packets         288602     9.252006             0             0
Fwd Packet Length Max               288602     9.252006             0             0
Fwd Packet Length Min               288602     9.252006             0             0
Fwd Packet Length Mean              288602     9.252006             0             0
Fwd Packet Length Std               288602     9.252006             0             0
Bwd Packet Length Max               288602     9.252006             0             0
Bwd Packet Length Min               288602     9.252006             0             0
Bwd Packet Length Mean              288602     9.252006             0             0
Bwd Packet Length Std               288602     9.252006             0             0
Flow Bytes/s                        289960     9.295541          1509             0
Flow Packets/s                      288602     9.252006          2867             0
Flow IAT Mean                       288602     9.252006             0             0
Flow IAT Std                        288602     9.252006             0             0
Flow IAT Max                        288602     9.252006             0             0
Flow IAT Min                        288602     9.252006             0             0
Fwd IAT Total                       288602     9.252006             0             0
Fwd IAT Mean                        288602     9.252006             0             0
Fwd IAT Std                         288602     9.252006             0             0
Fwd IAT Max                         288602     9.252006             0             0
Fwd IAT Min                         288602     9.252006             0             0
Bwd IAT Total                       288602     9.252006             0             0
Bwd IAT Mean                        288602     9.252006             0             0
Bwd IAT Std                         288602     9.252006             0             0
Bwd IAT Max                         288602     9.252006             0             0
Bwd IAT Min                         288602     9.252006             0             0
Fwd PSH Flags                       288602     9.252006             0             0
Bwd PSH Flags                       288602     9.252006             0             0
Fwd URG Flags                       288602     9.252006             0             0
Bwd URG Flags                       288602     9.252006             0             0
Fwd Header Length                   288602     9.252006             0             0
Bwd Header Length                   288602     9.252006             0             0
Fwd Packets/s                       288602     9.252006             0             0
Bwd Packets/s                       288602     9.252006             0             0
Min Packet Length                   288602     9.252006             0             0
Max Packet Length                   288602     9.252006             0             0
Packet Length Mean                  288602     9.252006             0             0
Packet Length Std                   288602     9.252006             0             0
Packet Length Variance              288602     9.252006             0             0
FIN Flag Count                      288602     9.252006             0             0
SYN Flag Count                      288602     9.252006             0             0
RST Flag Count                      288602     9.252006             0             0
PSH Flag Count                      288602     9.252006             0             0
ACK Flag Count                      288602     9.252006             0             0
URG Flag Count                      288602     9.252006             0             0
CWE Flag Count                      288602     9.252006             0             0
ECE Flag Count                      288602     9.252006             0             0
Down/Up Ratio                       288602     9.252006             0             0
Average Packet Size                 288602     9.252006             0             0
Avg Fwd Segment Size                288602     9.252006             0             0
Avg Bwd Segment Size                288602     9.252006             0             0
Fwd Header Length.1                 288602     9.252006             0             0
Fwd Avg Bytes/Bulk                  288602     9.252006             0             0
Fwd Avg Packets/Bulk                288602     9.252006             0             0
Fwd Avg Bulk Rate                   288602     9.252006             0             0
Bwd Avg Bytes/Bulk                  288602     9.252006             0             0
Bwd Avg Packets/Bulk                288602     9.252006             0             0
Bwd Avg Bulk Rate                   288602     9.252006             0             0
Subflow Fwd Packets                 288602     9.252006             0             0
Subflow Fwd Bytes                   288602     9.252006             0             0
Subflow Bwd Packets                 288602     9.252006             0             0
Subflow Bwd Bytes                   288602     9.252006             0             0
Init_Win_bytes_forward              288602     9.252006             0             0
Init_Win_bytes_backward             288602     9.252006             0             0
act_data_pkt_fwd                    288602     9.252006             0             0
min_seg_size_forward                288602     9.252006             0             0
Active Mean                         288602     9.252006             0             0
Active Std                          288602     9.252006             0             0
Active Max                          288602     9.252006             0             0
Active Min                          288602     9.252006             0             0
Idle Mean                           288602     9.252006             0             0
Idle Std                            288602     9.252006             0             0
Idle Max                            288602     9.252006             0             0
Idle Min                            288602     9.252006             0             0
Label                               288602     9.252006             0             0
```

- Dòng lặp sau lần xuất hiện đầu: **288,804** (9.258%).
- Dòng lặp tính riêng trong từng file: **288,804**.
- Số dòng lặp bổ sung do gộp các file: **0**.
So sánh toàn bộ cột sau chuẩn hóa header/nhãn, bỏ index `Unnamed:*` và nguồn file. Khác schema có thể khiến bản ghi không khớp. Không tự xóa bản ghi trùng hoặc ngoại lai.

[Bảng đầy đủ: duplicates_by_file](tables/duplicates_by_file.csv)

## 4. Phân tích đơn biến

[Bảng đầy đủ: labels](tables/labels.csv)


```text
                              count        pct
BENIGN                      2273097  72.870971
<MISSING>                    288602   9.252006
DoS Hulk                     231073   7.407741
PortScan                     158930   5.094980
DDoS                         128027   4.104291
DoS GoldenEye                 10293   0.329973
FTP-Patator                    7938   0.254477
SSH-Patator                    5897   0.189046
DoS slowloris                  5796   0.185808
DoS Slowhttptest               5499   0.176287
Bot                            1966   0.063026
Web Attack – Brute Force       1507   0.048311
Web Attack – XSS                652   0.020902
Infiltration                     36   0.001154
Web Attack – Sql Injection       21   0.000673
Heartbleed                       11   0.000353
```


![Phân bố nhãn](figures/labels.png)

Biểu đồ tròn dùng số đếm nhãn trên toàn bộ dòng đã quét, kể cả khi chunking. Chú giải hiển thị tỷ lệ của mọi nhãn; trên lát cắt chỉ ghi tỷ lệ từ 2% để tránh chồng chữ.


![Tỷ lệ phần trăm nhãn trên toàn bộ dòng đã quét](figures/labels_pie.png)


![Protocol](figures/categorical_5.png)


![Source Port](figures/categorical_2.png)


![Destination Port](figures/categorical_4.png)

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
Fwd IAT Mean                       181561      0.000000  1.870536e+05  1.870536e+05 -2.805804e+05  4.676340e+05      43283  23.839371          2730    1.503627
Fwd IAT Total                      181561      0.000000  1.126337e+06  1.126337e+06 -1.689506e+06  2.815842e+06      42882  23.618508          7266    4.001961
Fwd IAT Max                        181561      0.000000  8.120420e+05  8.120420e+05 -1.218063e+06  2.030105e+06      42834  23.592071         10629    5.854231
Fwd Packet Length Max              181561      6.000000  8.100000e+01  7.500000e+01 -1.065000e+02  1.935000e+02      42544  23.432345          2435    1.341147
Fwd Packet Length Std              181561      0.000000  2.616295e+01  2.616295e+01 -3.924443e+01  6.540738e+01      42531  23.425185          2132    1.174261
Fwd IAT Std                        181561      0.000000  6.079441e+04  6.079441e+04 -9.119161e+04  1.519860e+05      42370  23.336509          9014    4.964723
Packet Length Variance             181561      0.000000  2.901630e+04  2.901630e+04 -4.352445e+04  7.254075e+04      41915  23.085905          4345    2.393135
Bwd Packet Length Std              181561      0.000000  7.636753e+01  7.636753e+01 -1.145513e+02  1.909188e+02      41775  23.008796          5330    2.935652
Bwd Packet Length Max              181561      2.000000  2.700000e+02  2.680000e+02 -4.000000e+02  6.720000e+02      40740  22.438740          5447    3.000094
Destination Port                   181561     53.000000  4.430000e+02  3.900000e+02 -5.320000e+02  1.028000e+03      40328  22.211819          1167    0.642759
Max Packet Length                  181561      6.000000  5.170000e+02  5.110000e+02 -7.605000e+02  1.283500e+03      39926  21.990405          6036    3.324503
Subflow Bwd Bytes                  181561      2.000000  4.760000e+02  4.740000e+02 -7.090000e+02  1.187000e+03      39624  21.824070            16    0.008812
Total Length of Bwd Packets        181561      2.000000  4.760000e+02  4.740000e+02 -7.090000e+02  1.187000e+03      39624  21.824070            16    0.008812
Flow IAT Std                       181561      0.000000  6.514450e+05  6.514450e+05 -9.771675e+05  1.628613e+06      38876  21.412087          6594    3.631837
Bwd IAT Std                        181561      0.000000  1.532756e+04  1.532756e+04 -2.299134e+04  3.831890e+04      38523  21.217662          5183    2.854688
Flow IAT Mean                      181561     63.666667  3.251036e+05  3.250399e+05 -4.874962e+05  8.126634e+05      37067  20.415728          2528    1.392370
Flow IAT Max                       181561    123.000000  2.179964e+06  2.179841e+06 -3.269638e+06  5.449726e+06      37038  20.399755         10620    5.849274
Packet Length Std                  181561      0.000000  1.703417e+02  1.703417e+02 -2.555126e+02  4.258543e+02      36526  20.117757          5125    2.822743
Bwd IAT Max                        181561      0.000000  6.082900e+04  6.082900e+04 -9.124350e+04  1.520725e+05      36312  19.999890          8151    4.489400
Bwd IAT Total                      181561      0.000000  9.774600e+04  9.774600e+04 -1.466190e+05  2.443650e+05      36232  19.955828         10441    5.750684
Idle Min                           181561      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00      36210  19.943710         10430    5.744626
Idle Mean                          181561      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00      36210  19.943710         10367    5.709927
Idle Max                           181561      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00      36210  19.943710         10759    5.925832
Bwd IAT Mean                       181561      0.000000  1.839500e+04  1.839500e+04 -2.759250e+04  4.598750e+04      36051  19.856137          2718    1.497018
Active Mean                        181561      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00      35663  19.642434          1808    0.995809
Active Max                         181561      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00      35663  19.642434          2427    1.336741
Active Min                         181561      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00      35663  19.642434          1558    0.858114
Flow Duration                      181561    155.000000  3.018229e+06  3.018074e+06 -4.526956e+06  7.545340e+06      34390  18.941292          6254    3.444572
Fwd IAT Min                        181561      0.000000  4.800000e+01  4.800000e+01 -7.200000e+01  1.200000e+02      34262  18.870793          2541    1.399530
Flow Bytes/s                       181407    119.216387  1.632653e+05  1.631461e+05 -2.445999e+05  4.079844e+05      34022  18.754513           322    0.177501
Flow IAT Min                       181561      3.000000  6.400000e+01  6.100000e+01 -8.850000e+01  1.555000e+02      33204  18.288068           548    0.301827
Bwd Packet Length Mean             181561      2.000000  1.800000e+02  1.780000e+02 -2.650000e+02  4.470000e+02      30300  16.688606          5342    2.942262
Avg Bwd Segment Size               181561      2.000000  1.800000e+02  1.780000e+02 -2.650000e+02  4.470000e+02      30300  16.688606          5342    2.942262
Packet Length Mean                 181561      6.000000  1.196000e+02  1.136000e+02 -1.644000e+02  2.900000e+02      29635  16.322338          5356    2.949973
Subflow Fwd Bytes                  181561     12.000000  1.870000e+02  1.750000e+02 -2.505000e+02  4.495000e+02      28433  15.660301           460    0.253358
Total Length of Fwd Packets        181561     12.000000  1.870000e+02  1.750000e+02 -2.505000e+02  4.495000e+02      28433  15.660301           460    0.253358
Init_Win_bytes_forward             181561     -1.000000  8.192000e+03  8.193000e+03 -1.229050e+04  2.048150e+04      28056  15.452658          5843    3.218202
Fwd Header Length                  181561     40.000000  1.120000e+02  7.200000e+01 -6.800000e+01  2.200000e+02      27225  14.994960             2    0.001102
Fwd Header Length.1                181561     40.000000  1.120000e+02  7.200000e+01 -6.800000e+01  2.200000e+02      27225  14.994960             2    0.001102
Average Packet Size                181561      7.500000  1.490000e+02  1.415000e+02 -2.047500e+02  3.612500e+02      26222  14.442529          5504    3.031488
Bwd Header Length                  181561     20.000000  1.040000e+02  8.400000e+01 -1.060000e+02  2.300000e+02      22535  12.411807             7    0.003855
Fwd Packets/s                      181561      1.799875  1.204819e+04  1.204639e+04 -1.806779e+04  3.011778e+04      21672  11.936484          2712    1.493713
Total Fwd Packets                  181561      2.000000  5.000000e+00  3.000000e+00 -2.500000e+00  9.500000e+00      21120  11.632454            19    0.010465
Subflow Fwd Packets                181561      2.000000  5.000000e+00  3.000000e+00 -2.500000e+00  9.500000e+00      21120  11.632454            19    0.010465
act_data_pkt_fwd                   181561      0.000000  2.000000e+00  2.000000e+00 -3.000000e+00  5.000000e+00      19744  10.874582            12    0.006609
Flow Packets/s                     181407      3.607649  2.325581e+04  2.325221e+04 -3.487470e+04  5.813412e+04      19559  10.781833          2844    1.567745
Subflow Bwd Packets                181561      1.000000  4.000000e+00  3.000000e+00 -3.500000e+00  8.500000e+00      19562  10.774340            19    0.010465
Total Backward Packets             181561      1.000000  4.000000e+00  3.000000e+00 -3.500000e+00  8.500000e+00      19562  10.774340            19    0.010465
Init_Win_bytes_backward            181561     -1.000000  2.350000e+02  2.360000e+02 -3.550000e+02  5.890000e+02      18270  10.062734          7330    4.037211
Bwd IAT Min                        181561      0.000000  4.500000e+01  4.500000e+01 -6.750000e+01  1.125000e+02      18172  10.008757          2468    1.359323
URG Flag Count                     181561      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00      17234   9.492127         17234    9.492127
Bwd Packets/s                      181561      0.121675  7.326007e+03  7.325886e+03 -1.098871e+04  1.831484e+04      16431   9.049851          1111    0.611916
Idle Std                           181561      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00      14509   7.991254          1948    1.072918
Active Std                         181561      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00      13006   7.163433          1561    0.859766
Fwd Packet Length Mean             181561      6.000000  5.000000e+01  4.400000e+01 -6.000000e+01  1.160000e+02      11996   6.607146          2212    1.218323
Avg Fwd Segment Size               181561      6.000000  5.000000e+01  4.400000e+01 -6.000000e+01  1.160000e+02      11996   6.607146          2212    1.218323
Fwd PSH Flags                      181561      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00       8528   4.697044          8528    4.697044
SYN Flag Count                     181561      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00       8528   4.697044          8528    4.697044
FIN Flag Count                     181561      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00       6445   3.549771          6445    3.549771
Bwd Packet Length Min              181561      0.000000  7.700000e+01  7.700000e+01 -1.155000e+02  1.925000e+02       5480   3.018269          1872    1.031058
Down/Up Ratio                      181561      0.000000  1.000000e+00  1.000000e+00 -1.500000e+00  2.500000e+00       1787   0.984242          1787    0.984242
Fwd Packet Length Min              181561      0.000000  3.600000e+01  3.600000e+01 -5.400000e+01  9.000000e+01        979   0.539213           548    0.301827
Min Packet Length                  181561      0.000000  3.600000e+01  3.600000e+01 -5.400000e+01  9.000000e+01        655   0.360760           604    0.332671
min_seg_size_forward               181561     20.000000  3.200000e+01  1.200000e+01  2.000000e+00  5.000000e+01        134   0.073804             2    0.001102
ECE Flag Count                     181561      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00         47   0.025887            47    0.025887
RST Flag Count                     181561      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00         47   0.025887            47    0.025887
Fwd URG Flags                      181561      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00         28   0.015422            28    0.015422
CWE Flag Count                     181561      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00         28   0.015422            28    0.015422
Protocol                           181561      6.000000  1.700000e+01  1.100000e+01 -1.050000e+01  3.350000e+01          0   0.000000             0    0.000000
Source Port                        181561  32812.000000  5.841500e+04  2.560300e+04 -5.592500e+03  9.681950e+04          0   0.000000             0    0.000000
Bwd URG Flags                      181561      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
Bwd PSH Flags                      181561      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
Bwd Avg Bulk Rate                  181561      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
Bwd Avg Packets/Bulk               181561      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
Bwd Avg Bytes/Bulk                 181561      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
Fwd Avg Bulk Rate                  181561      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
Fwd Avg Packets/Bulk               181561      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
Fwd Avg Bytes/Bulk                 181561      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
PSH Flag Count                     181561      0.000000  1.000000e+00  1.000000e+00 -1.500000e+00  2.500000e+00          0   0.000000             0    0.000000
ACK Flag Count                     181561      0.000000  1.000000e+00  1.000000e+00 -1.500000e+00  2.500000e+00          0   0.000000             0    0.000000
```


![Top 20 feature theo tỷ lệ ngoại lai IQR](figures/outliers.png)

## Giới hạn diễn giải

Đây là EDA mô tả, chưa phải bước chọn feature hay preprocessing. Không dùng thống kê toàn bộ dữ liệu để fit scaler, imputer hoặc chọn ngưỡng mô hình trước khi chia train/validation/test. Nhãn gốc được giữ nguyên ngoài strip khoảng trắng; thiếu nhãn vẫn là thiếu.

## 7. Phân tích theo nhãn và nhận xét

Mẫu phân tầng ngẫu nhiên tối đa 2,000 dòng/nhãn; seed riêng, không thay thế mẫu tổng quan. Tỷ lệ lớp và bảng chất lượng dùng mọi dòng đã quét; phân vị và biểu đồ dùng mẫu phân tầng. Không suy tỷ lệ lớp tự nhiên từ biểu đồ này. <MISSING> được giữ riêng, không coi là ATTACK.

[Chất lượng theo nhãn](tables/label_quality.csv) | [Phân vị theo nhãn](tables/feature_stats_by_label.csv) | [Số mẫu từng lớp](tables/sample_support.csv)

Lớp lớn nhất: BENIGN (2,273,097 dòng, 72.8710%). Lớp nhỏ nhất: Heartbleed (11 dòng).

Lớp có dưới 30 dòng trong mẫu phân tầng (ngưỡng cảnh báo mô tả, không phải bảo đảm thống kê): Web Attack – Sql Injection, Heartbleed.

![Flow Duration; symlog](figures/by_label_1.png)

**Flow Duration:** median trên mẫu từ 48 (PortScan) đến 1.193e+08 (Heartbleed). So sánh thêm p25–p75 trong bảng để đánh giá chồng lấn; khác median chưa chứng minh khả năng phân loại. ATTACK gộp theo mẫu phân tầng nên không biểu diễn hỗn hợp tự nhiên của các loại tấn công.

![Total Fwd Packets; symlog](figures/by_label_2.png)

**Total Fwd Packets:** median trên mẫu từ 1 (PortScan) đến 2792 (Heartbleed). So sánh thêm p25–p75 trong bảng để đánh giá chồng lấn; khác median chưa chứng minh khả năng phân loại. ATTACK gộp theo mẫu phân tầng nên không biểu diễn hỗn hợp tự nhiên của các loại tấn công.

![Total Backward Packets; symlog](figures/by_label_3.png)

**Total Backward Packets:** median trên mẫu từ 0 (DoS Slowhttptest) đến 2069 (Heartbleed). So sánh thêm p25–p75 trong bảng để đánh giá chồng lấn; khác median chưa chứng minh khả năng phân loại. ATTACK gộp theo mẫu phân tầng nên không biểu diễn hỗn hợp tự nhiên của các loại tấn công.

![Total Length of Fwd Packets; symlog](figures/by_label_4.png)

**Total Length of Fwd Packets:** median trên mẫu từ 0 (Web Attack – Brute Force) đến 1.226e+04 (Heartbleed). So sánh thêm p25–p75 trong bảng để đánh giá chồng lấn; khác median chưa chứng minh khả năng phân loại. ATTACK gộp theo mẫu phân tầng nên không biểu diễn hỗn hợp tự nhiên của các loại tấn công.

![Total Length of Bwd Packets; symlog](figures/by_label_5.png)

**Total Length of Bwd Packets:** median trên mẫu từ 0 (Web Attack – Brute Force) đến 7.878e+06 (Heartbleed). So sánh thêm p25–p75 trong bảng để đánh giá chồng lấn; khác median chưa chứng minh khả năng phân loại. ATTACK gộp theo mẫu phân tầng nên không biểu diễn hỗn hợp tự nhiên của các loại tấn công.

![Flow Bytes/s; symlog](figures/by_label_6.png)

**Flow Bytes/s:** median trên mẫu từ 0 (Web Attack – Brute Force) đến 1.395e+05 (PortScan). So sánh thêm p25–p75 trong bảng để đánh giá chồng lấn; khác median chưa chứng minh khả năng phân loại. ATTACK gộp theo mẫu phân tầng nên không biểu diễn hỗn hợp tự nhiên của các loại tấn công.

![Flow Packets/s; symlog](figures/by_label_7.png)

**Flow Packets/s:** median trên mẫu từ 0.1109 (DoS Slowhttptest) đến 4.167e+04 (PortScan). So sánh thêm p25–p75 trong bảng để đánh giá chồng lấn; khác median chưa chứng minh khả năng phân loại. ATTACK gộp theo mẫu phân tầng nên không biểu diễn hỗn hợp tự nhiên của các loại tấn công.

![Flow IAT Mean; symlog](figures/by_label_8.png)

**Flow IAT Mean:** median trên mẫu từ 48 (PortScan) đến 1.05e+07 (DoS Slowhttptest). So sánh thêm p25–p75 trong bảng để đánh giá chồng lấn; khác median chưa chứng minh khả năng phân loại. ATTACK gộp theo mẫu phân tầng nên không biểu diễn hỗn hợp tự nhiên của các loại tấn công.

[Quyết định chất lượng và giới hạn](quality_decisions.md)