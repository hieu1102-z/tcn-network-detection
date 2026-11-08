# Báo cáo EDA CICIDS2017

Encoding CSV: `utf-8-sig`. Các trường trùng tên được giữ riêng bằng hậu tố `.1` (pandas) hoặc `__duplicate_N` (sau strip khoảng trắng). Nhãn gốc được giữ để phân tích IDS nhiều loại tấn công, không gộp mọi nhãn thành DDoS. CSV không có timestamp/IP không đủ căn cứ để suy thứ tự thời gian từ vị trí dòng.

Chế độ: `all`. Giới hạn mỗi CSV: **toàn bộ** dòng. Seed: 42. Thống kê áp dụng cho phần dữ liệu đã đọc. Khi có giới hạn, đây là các dòng đầu mỗi file, không phải mẫu đại diện ngẫu nhiên.

## 1. Tổng quan dữ liệu

- Số file: 8
- Số dòng đã đọc: 2,830,743
- Số cột sau hợp nhất schema: 79
- Bộ nhớ DataFrame: 129.57 MiB

[Bảng đầy đủ: files](tables/files.csv)


```text
                                                          file  bytes_on_disk  rows_loaded  columns
0             Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv       77123859       225745       79
1         Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv       76906168       286467       79
2                    Friday-WorkingHours-Morning.pcap_ISCX.csv       58316725       191033       79
3                            Monday-WorkingHours.pcap_ISCX.csv      176927918       529918       79
4  Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv       83102436       288602       79
5       Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv       52023263       170366       79
6                           Tuesday-WorkingHours.pcap_ISCX.csv      135078995       445909       79
7                         Wednesday-workingHours.pcap_ISCX.csv      225166395       692703       79
```

**Chunking:** 100,000 dòng/chunk; đã quét 2,830,743 dòng. Giữ mẫu ngẫu nhiên tối đa 200,000 dòng (thực tế 200,000). Count/mean/std/min/max, missing, inf và nhãn tổng hợp trên toàn bộ dòng quét. Trung vị/phân vị, thống kê phi số, histogram, boxplot, tương quan và ngoại lai tính trên mẫu; số lượng/tỷ lệ ngoại lai chỉ mô tả mẫu, không phải tổng dataset. Duplicate dùng fingerprint 128-bit lưu SQLite trên đĩa, có xác suất va chạm rất nhỏ. Fingerprint so sánh biểu diễn chuỗi gốc (sau strip nhãn), nên 1 và 1.0 được xem là khác nhau khi cách ghi trong CSV khác nhau. Bộ nhớ DataFrame ở trên là bộ nhớ mẫu, chưa gồm chunk và bộ đệm.

### Kiểu dữ liệu

[Bảng đầy đủ: schema](tables/schema.csv)


```text
                               dtype  non_null
Destination Port             numeric   2830743
Flow Duration                numeric   2830743
Total Fwd Packets            numeric   2830743
Total Backward Packets       numeric   2830743
Total Length of Fwd Packets  numeric   2830743
Total Length of Bwd Packets  numeric   2830743
Fwd Packet Length Max        numeric   2830743
Fwd Packet Length Min        numeric   2830743
Fwd Packet Length Mean       numeric   2830743
Fwd Packet Length Std        numeric   2830743
Bwd Packet Length Max        numeric   2830743
Bwd Packet Length Min        numeric   2830743
Bwd Packet Length Mean       numeric   2830743
Bwd Packet Length Std        numeric   2830743
Flow Bytes/s                 numeric   2829385
Flow Packets/s               numeric   2830743
Flow IAT Mean                numeric   2830743
Flow IAT Std                 numeric   2830743
Flow IAT Max                 numeric   2830743
Flow IAT Min                 numeric   2830743
Fwd IAT Total                numeric   2830743
Fwd IAT Mean                 numeric   2830743
Fwd IAT Std                  numeric   2830743
Fwd IAT Max                  numeric   2830743
Fwd IAT Min                  numeric   2830743
Bwd IAT Total                numeric   2830743
Bwd IAT Mean                 numeric   2830743
Bwd IAT Std                  numeric   2830743
Bwd IAT Max                  numeric   2830743
Bwd IAT Min                  numeric   2830743
Fwd PSH Flags                numeric   2830743
Bwd PSH Flags                numeric   2830743
Fwd URG Flags                numeric   2830743
Bwd URG Flags                numeric   2830743
Fwd Header Length            numeric   2830743
Bwd Header Length            numeric   2830743
Fwd Packets/s                numeric   2830743
Bwd Packets/s                numeric   2830743
Min Packet Length            numeric   2830743
Max Packet Length            numeric   2830743
Packet Length Mean           numeric   2830743
Packet Length Std            numeric   2830743
Packet Length Variance       numeric   2830743
FIN Flag Count               numeric   2830743
SYN Flag Count               numeric   2830743
RST Flag Count               numeric   2830743
PSH Flag Count               numeric   2830743
ACK Flag Count               numeric   2830743
URG Flag Count               numeric   2830743
CWE Flag Count               numeric   2830743
ECE Flag Count               numeric   2830743
Down/Up Ratio                numeric   2830743
Average Packet Size          numeric   2830743
Avg Fwd Segment Size         numeric   2830743
Avg Bwd Segment Size         numeric   2830743
Fwd Header Length.1          numeric   2830743
Fwd Avg Bytes/Bulk           numeric   2830743
Fwd Avg Packets/Bulk         numeric   2830743
Fwd Avg Bulk Rate            numeric   2830743
Bwd Avg Bytes/Bulk           numeric   2830743
Bwd Avg Packets/Bulk         numeric   2830743
Bwd Avg Bulk Rate            numeric   2830743
Subflow Fwd Packets          numeric   2830743
Subflow Fwd Bytes            numeric   2830743
Subflow Bwd Packets          numeric   2830743
Subflow Bwd Bytes            numeric   2830743
Init_Win_bytes_forward       numeric   2830743
Init_Win_bytes_backward      numeric   2830743
act_data_pkt_fwd             numeric   2830743
min_seg_size_forward         numeric   2830743
Active Mean                  numeric   2830743
Active Std                   numeric   2830743
Active Max                   numeric   2830743
Active Min                   numeric   2830743
Idle Mean                    numeric   2830743
Idle Std                     numeric   2830743
Idle Max                     numeric   2830743
Idle Min                     numeric   2830743
Label                         string   2830743
```

### Năm dòng đầu


```text
   Destination Port  Flow Duration  Total Fwd Packets  Total Backward Packets  Total Length of Fwd Packets  Total Length of Bwd Packets  Fwd Packet Length Max  Fwd Packet Length Min  Fwd Packet Length Mean  Fwd Packet Length Std  Bwd Packet Length Max  Bwd Packet Length Min  Bwd Packet Length Mean  Bwd Packet Length Std  Flow Bytes/s  Flow Packets/s  Flow IAT Mean  Flow IAT Std  Flow IAT Max  Flow IAT Min  Fwd IAT Total  Fwd IAT Mean  Fwd IAT Std  Fwd IAT Max  Fwd IAT Min  Bwd IAT Total  Bwd IAT Mean  Bwd IAT Std  Bwd IAT Max  Bwd IAT Min  Fwd PSH Flags  Bwd PSH Flags  Fwd URG Flags  Bwd URG Flags  Fwd Header Length  Bwd Header Length  Fwd Packets/s  Bwd Packets/s  Min Packet Length  Max Packet Length  Packet Length Mean  Packet Length Std  Packet Length Variance  FIN Flag Count  SYN Flag Count  RST Flag Count  PSH Flag Count  ACK Flag Count  URG Flag Count  CWE Flag Count  ECE Flag Count  Down/Up Ratio  Average Packet Size  Avg Fwd Segment Size  Avg Bwd Segment Size  Fwd Header Length.1  Fwd Avg Bytes/Bulk  Fwd Avg Packets/Bulk  Fwd Avg Bulk Rate  Bwd Avg Bytes/Bulk  Bwd Avg Packets/Bulk  Bwd Avg Bulk Rate  Subflow Fwd Packets  Subflow Fwd Bytes  Subflow Bwd Packets  Subflow Bwd Bytes  Init_Win_bytes_forward  Init_Win_bytes_backward  act_data_pkt_fwd  min_seg_size_forward  Active Mean  Active Std  Active Max  Active Min  Idle Mean  Idle Std  Idle Max  Idle Min   Label
0           54865.0            3.0                2.0                     0.0                         12.0                          0.0                    6.0                    6.0                     6.0                    0.0                    0.0                    0.0                     0.0                    0.0  4.000000e+06    666666.66670            3.0           0.0           3.0           3.0            3.0           3.0          0.0          3.0          3.0            0.0           0.0          0.0          0.0          0.0            0.0            0.0            0.0            0.0               40.0                0.0  666666.666700       0.000000                6.0                6.0                 6.0                0.0                     0.0             0.0             0.0             0.0             0.0             1.0             0.0             0.0             0.0            0.0                  9.0                   6.0                   0.0                 40.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  2.0               12.0                  0.0                0.0                    33.0                     -1.0               1.0                  20.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0  BENIGN
1           55054.0          109.0                1.0                     1.0                          6.0                          6.0                    6.0                    6.0                     6.0                    0.0                    6.0                    6.0                     6.0                    0.0  1.100917e+05     18348.62385          109.0           0.0         109.0         109.0            0.0           0.0          0.0          0.0          0.0            0.0           0.0          0.0          0.0          0.0            0.0            0.0            0.0            0.0               20.0               20.0    9174.311927    9174.311927                6.0                6.0                 6.0                0.0                     0.0             0.0             0.0             0.0             0.0             1.0             1.0             0.0             0.0            1.0                  9.0                   6.0                   6.0                 20.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  1.0                6.0                  1.0                6.0                    29.0                    256.0               0.0                  20.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0  BENIGN
2           55055.0           52.0                1.0                     1.0                          6.0                          6.0                    6.0                    6.0                     6.0                    0.0                    6.0                    6.0                     6.0                    0.0  2.307692e+05     38461.53846           52.0           0.0          52.0          52.0            0.0           0.0          0.0          0.0          0.0            0.0           0.0          0.0          0.0          0.0            0.0            0.0            0.0            0.0               20.0               20.0   19230.769230   19230.769230                6.0                6.0                 6.0                0.0                     0.0             0.0             0.0             0.0             0.0             1.0             1.0             0.0             0.0            1.0                  9.0                   6.0                   6.0                 20.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  1.0                6.0                  1.0                6.0                    29.0                    256.0               0.0                  20.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0  BENIGN
3           46236.0           34.0                1.0                     1.0                          6.0                          6.0                    6.0                    6.0                     6.0                    0.0                    6.0                    6.0                     6.0                    0.0  3.529412e+05     58823.52941           34.0           0.0          34.0          34.0            0.0           0.0          0.0          0.0          0.0            0.0           0.0          0.0          0.0          0.0            0.0            0.0            0.0            0.0               20.0               20.0   29411.764710   29411.764710                6.0                6.0                 6.0                0.0                     0.0             0.0             0.0             0.0             0.0             1.0             1.0             0.0             0.0            1.0                  9.0                   6.0                   6.0                 20.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  1.0                6.0                  1.0                6.0                    31.0                    329.0               0.0                  20.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0  BENIGN
4           54863.0            3.0                2.0                     0.0                         12.0                          0.0                    6.0                    6.0                     6.0                    0.0                    0.0                    0.0                     0.0                    0.0  4.000000e+06    666666.66670            3.0           0.0           3.0           3.0            3.0           3.0          0.0          3.0          3.0            0.0           0.0          0.0          0.0          0.0            0.0            0.0            0.0            0.0               40.0                0.0  666666.666700       0.000000                6.0                6.0                 6.0                0.0                     0.0             0.0             0.0             0.0             0.0             1.0             0.0             0.0             0.0            0.0                  9.0                   6.0                   0.0                 40.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  2.0               12.0                  0.0                0.0                    32.0                     -1.0               1.0                  20.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0  BENIGN
```

### Năm dòng cuối


```text
   Destination Port  Flow Duration  Total Fwd Packets  Total Backward Packets  Total Length of Fwd Packets  Total Length of Bwd Packets  Fwd Packet Length Max  Fwd Packet Length Min  Fwd Packet Length Mean  Fwd Packet Length Std  Bwd Packet Length Max  Bwd Packet Length Min  Bwd Packet Length Mean  Bwd Packet Length Std  Flow Bytes/s  Flow Packets/s  Flow IAT Mean   Flow IAT Std  Flow IAT Max  Flow IAT Min  Fwd IAT Total  Fwd IAT Mean   Fwd IAT Std  Fwd IAT Max  Fwd IAT Min  Bwd IAT Total  Bwd IAT Mean  Bwd IAT Std  Bwd IAT Max  Bwd IAT Min  Fwd PSH Flags  Bwd PSH Flags  Fwd URG Flags  Bwd URG Flags  Fwd Header Length  Bwd Header Length  Fwd Packets/s  Bwd Packets/s  Min Packet Length  Max Packet Length  Packet Length Mean  Packet Length Std  Packet Length Variance  FIN Flag Count  SYN Flag Count  RST Flag Count  PSH Flag Count  ACK Flag Count  URG Flag Count  CWE Flag Count  ECE Flag Count  Down/Up Ratio  Average Packet Size  Avg Fwd Segment Size  Avg Bwd Segment Size  Fwd Header Length.1  Fwd Avg Bytes/Bulk  Fwd Avg Packets/Bulk  Fwd Avg Bulk Rate  Bwd Avg Bytes/Bulk  Bwd Avg Packets/Bulk  Bwd Avg Bulk Rate  Subflow Fwd Packets  Subflow Fwd Bytes  Subflow Bwd Packets  Subflow Bwd Bytes  Init_Win_bytes_forward  Init_Win_bytes_backward  act_data_pkt_fwd  min_seg_size_forward  Active Mean  Active Std  Active Max  Active Min  Idle Mean  Idle Std  Idle Max  Idle Min   Label
5              53.0        32215.0                4.0                     2.0                        112.0                        152.0                   28.0                   28.0                    28.0                0.00000                   76.0                   76.0                    76.0                    0.0  8.194940e+03      186.248642         6443.0   13617.579480       30780.0           3.0        30832.0   10277.33333   17755.84381      30780.0          4.0            3.0           3.0          0.0          3.0          3.0            0.0            0.0            0.0            0.0               80.0               64.0     124.165761      62.082881               28.0               76.0           41.714286          23.421602              548.571429             0.0             0.0             0.0             0.0             0.0             0.0             0.0             0.0            0.0            48.666667                  28.0                  76.0                 80.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  4.0              112.0                  2.0              152.0                    -1.0                     -1.0               3.0                  20.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0  BENIGN
6              53.0          324.0                2.0                     2.0                         84.0                        362.0                   42.0                   42.0                    42.0                0.00000                  181.0                  181.0                   181.0                    0.0  1.376543e+06    12345.679010          108.0     183.597386         320.0           2.0            2.0       2.00000       0.00000          2.0          2.0            2.0           2.0          0.0          2.0          2.0            0.0            0.0            0.0            0.0               40.0               40.0    6172.839506    6172.839506               42.0              181.0           97.600000          76.133435             5796.300000             0.0             0.0             0.0             0.0             0.0             0.0             0.0             0.0            1.0           122.000000                  42.0                 181.0                 40.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  2.0               84.0                  2.0              362.0                    -1.0                     -1.0               1.0                  20.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0  BENIGN
7           58030.0           82.0                2.0                     1.0                         31.0                          6.0                   31.0                    0.0                    15.5               21.92031                    6.0                    6.0                     6.0                    0.0  4.512195e+05    36585.365850           41.0      52.325902          78.0           4.0            4.0       4.00000       0.00000          4.0          4.0            0.0           0.0          0.0          0.0          0.0            1.0            0.0            0.0            0.0               64.0               20.0   24390.243900   12195.121950                0.0               31.0           17.000000          16.350331              267.333333             0.0             1.0             0.0             0.0             1.0             0.0             0.0             0.0            0.0            22.666667                  15.5                   6.0                 64.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  2.0               31.0                  1.0                6.0                  1006.0                      0.0               0.0                  32.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0  BENIGN
8              53.0      1048635.0                6.0                     2.0                        192.0                        256.0                   32.0                   32.0                    32.0                0.00000                  128.0                  128.0                   128.0                    0.0  4.272221e+02        7.628965       149805.0  375521.040500     1000947.0           1.0      1033613.0  206722.60000  444210.06860    1000947.0          1.0            3.0           3.0          0.0          3.0          3.0            0.0            0.0            0.0            0.0              120.0               40.0       5.721724       1.907241               32.0              128.0           53.333333          42.332021             1792.000000             0.0             0.0             0.0             0.0             0.0             0.0             0.0             0.0            0.0            60.000000                  32.0                 128.0                120.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  6.0              192.0                  2.0              256.0                    -1.0                     -1.0               5.0                  20.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0  BENIGN
9              53.0        94939.0                4.0                     2.0                        188.0                        226.0                   47.0                   47.0                    47.0                0.00000                  113.0                  113.0                   113.0                    0.0  4.360695e+03       63.198475        18987.8   31664.102560       73049.0           1.0        73051.0   24350.33333   42174.28246      73049.0          1.0           48.0          48.0          0.0         48.0         48.0            0.0            0.0            0.0            0.0              104.0               64.0      42.132317      21.066158               47.0              113.0           65.857143          32.204702             1037.142857             0.0             0.0             0.0             0.0             0.0             0.0             0.0             0.0            0.0            76.833333                  47.0                 113.0                104.0                 0.0                   0.0                0.0                 0.0                   0.0                0.0                  4.0              188.0                  2.0              226.0                    -1.0                     -1.0               3.0                  20.0          0.0         0.0         0.0         0.0        0.0       0.0       0.0       0.0  BENIGN
```

## 2. Thống kê mô tả

Chỉ tính feature số trên giá trị hữu hạn; loại ID, index và nhãn. std là độ lệch chuẩn mẫu (ddof=1); 50% là trung vị.

[Bảng đầy đủ: descriptive_statistics](tables/descriptive_statistics.csv)


```text
                                 count          mean           std           min         1%         5%         25%        median           75%           95%           99%           max  quantile_sample_count quantiles_scope
Destination Port             2830743.0  8.071483e+03  1.828363e+04  0.000000e+00  22.000000  53.000000   53.000000     80.000000  4.430000e+02  5.522100e+04  6.157700e+04  6.553500e+04               200000.0  uniform_sample
Flow Duration                2830743.0  1.478566e+07  3.365374e+07 -1.300000e+01   1.000000   4.000000  154.000000  31349.500000  3.101393e+06  1.009565e+08  1.177601e+08  1.200000e+08               200000.0  uniform_sample
Total Fwd Packets            2830743.0  9.361160e+00  7.496728e+02  1.000000e+00   1.000000   1.000000    2.000000      2.000000  5.000000e+00  1.900000e+01  4.800000e+01  2.197590e+05               200000.0  uniform_sample
Total Backward Packets       2830743.0  1.039377e+01  9.973883e+02  0.000000e+00   0.000000   0.000000    1.000000      2.000000  4.000000e+00  1.700000e+01  5.600000e+01  2.919220e+05               200000.0  uniform_sample
Total Length of Fwd Packets  2830743.0  5.493024e+02  9.993589e+03  0.000000e+00   0.000000   0.000000   12.000000     62.000000  1.880000e+02  1.765000e+03  1.160100e+04  1.290000e+07               200000.0  uniform_sample
Total Length of Bwd Packets  2830743.0  1.616264e+04  2.263088e+06  0.000000e+00   0.000000   0.000000    2.000000    122.000000  4.800000e+02  1.160100e+04  6.974125e+04  6.554530e+08               200000.0  uniform_sample
Fwd Packet Length Max        2830743.0  2.075999e+02  7.171848e+02  0.000000e+00   0.000000   0.000000    6.000000     37.000000  8.400000e+01  7.300000e+02  3.072000e+03  2.482000e+04               200000.0  uniform_sample
Fwd Packet Length Min        2830743.0  1.871366e+01  6.033935e+01  0.000000e+00   0.000000   0.000000    0.000000      2.000000  3.600000e+01  5.300000e+01  7.800000e+01  2.325000e+03               200000.0  uniform_sample
Fwd Packet Length Mean       2830743.0  5.820194e+01  1.860912e+02  0.000000e+00   0.000000   0.000000    6.000000     34.000000  5.000000e+01  1.440000e+02  1.231133e+03  5.940857e+03               200000.0  uniform_sample
Fwd Packet Length Std        2830743.0  6.891013e+01  2.811871e+02  0.000000e+00   0.000000   0.000000    0.000000      0.000000  2.616295e+01  2.494334e+02  1.136570e+03  7.125597e+03               200000.0  uniform_sample
Bwd Packet Length Max        2830743.0  8.708495e+02  1.946367e+03  0.000000e+00   0.000000   0.000000    2.000000     79.000000  2.820000e+02  5.792000e+03  8.760000e+03  1.953000e+04               200000.0  uniform_sample
Bwd Packet Length Min        2830743.0  4.104958e+01  6.886260e+01  0.000000e+00   0.000000   0.000000    0.000000      0.000000  7.700000e+01  1.670000e+02  2.490000e+02  2.896000e+03               200000.0  uniform_sample
Bwd Packet Length Mean       2830743.0  3.059493e+02  6.052568e+02  0.000000e+00   0.000000   0.000000    2.000000     72.000000  1.805000e+02  1.932500e+03  2.321400e+03  5.800500e+03               200000.0  uniform_sample
Bwd Packet Length Std        2830743.0  3.353257e+02  8.396932e+02  0.000000e+00   0.000000   0.000000    0.000000      0.000000  7.909699e+01  2.181008e+03  4.128319e+03  8.194660e+03               200000.0  uniform_sample
Flow Bytes/s                 2827876.0  1.491719e+06  2.594016e+07 -2.610000e+08   0.000000   0.000000  119.405811   4615.574006  1.643836e+05  2.251116e+06  1.233333e+07  2.071000e+09               199802.0  uniform_sample
Flow Packets/s               2827876.0  7.085423e+04  2.544154e+05 -2.000000e+06   0.062418   0.142406    3.515937    108.337961  2.325581e+04  6.666667e+05  2.000000e+06  4.000000e+06               199802.0  uniform_sample
Flow IAT Mean                2830743.0  1.298449e+06  4.507944e+06 -1.300000e+01   1.000000   3.000000   63.666667  11583.500000  3.300835e+05  7.628672e+06  2.200000e+07  1.200000e+08               200000.0  uniform_sample
Flow IAT Std                 2830743.0  2.919271e+06  8.045870e+06  0.000000e+00   0.000000   0.000000    0.000000    136.254663  6.597629e+05  2.480000e+07  3.310000e+07  8.480026e+07               200000.0  uniform_sample
Flow IAT Max                 2830743.0  9.182475e+06  2.445954e+07 -1.300000e+01   1.000000   3.000000  123.000000  30863.000000  2.275210e+06  8.480000e+07  9.980000e+07  1.200000e+08               200000.0  uniform_sample
Flow IAT Min                 2830743.0  1.623796e+05  2.950282e+06 -1.400000e+01   0.000000   1.000000    3.000000      4.000000  6.400000e+01  6.080500e+04  6.000450e+05  1.200000e+08               200000.0  uniform_sample
Fwd IAT Total                2830743.0  1.448296e+07  3.357581e+07  0.000000e+00   0.000000   0.000000    0.000000     44.000000  1.156570e+06  1.010000e+08  1.180000e+08  1.200000e+08               200000.0  uniform_sample
Fwd IAT Mean                 2830743.0  2.610193e+06  9.525722e+06  0.000000e+00   0.000000   0.000000    0.000000     27.000000  1.863220e+05  1.440000e+07  5.580000e+07  1.200000e+08               200000.0  uniform_sample
Fwd IAT Std                  2830743.0  3.266957e+06  9.639055e+06  0.000000e+00   0.000000   0.000000    0.000000      0.000000  6.384060e+04  3.220000e+07  4.420000e+07  8.460293e+07               200000.0  uniform_sample
Fwd IAT Max                  2830743.0  9.042939e+06  2.452916e+07  0.000000e+00   0.000000   0.000000    0.000000     43.000000  8.081220e+05  8.480000e+07  9.990000e+07  1.200000e+08               200000.0  uniform_sample
Fwd IAT Min                  2830743.0  1.021893e+06  8.591436e+06 -1.200000e+01   0.000000   0.000000    0.000000      3.000000  4.800000e+01  3.510025e+04  5.510100e+07  1.200000e+08               200000.0  uniform_sample
Bwd IAT Total                2830743.0  9.893830e+06  2.873661e+07  0.000000e+00   0.000000   0.000000    0.000000      3.000000  1.019275e+05  9.960000e+07  1.170000e+08  1.200000e+08               200000.0  uniform_sample
Bwd IAT Mean                 2830743.0  1.805784e+06  8.887197e+06  0.000000e+00   0.000000   0.000000    0.000000      3.000000  1.890286e+04  8.413665e+06  5.460000e+07  1.200000e+08               200000.0  uniform_sample
Bwd IAT Std                  2830743.0  1.485973e+06  6.278469e+06  0.000000e+00   0.000000   0.000000    0.000000      0.000000  1.604920e+04  5.098671e+06  4.010000e+07  8.441801e+07               200000.0  uniform_sample
Bwd IAT Max                  2830743.0  4.684692e+06  1.716095e+07  0.000000e+00   0.000000   0.000000    0.000000      3.000000  6.250850e+04  2.980243e+07  9.870000e+07  1.200000e+08               200000.0  uniform_sample
Bwd IAT Min                  2830743.0  9.672614e+05  8.308983e+06  0.000000e+00   0.000000   0.000000    0.000000      1.000000  4.500000e+01  8.410500e+02  5.090000e+07  1.200000e+08               200000.0  uniform_sample
Fwd PSH Flags                2830743.0  4.644646e-02  2.104500e-01  0.000000e+00   0.000000   0.000000    0.000000      0.000000  0.000000e+00  0.000000e+00  1.000000e+00  1.000000e+00               200000.0  uniform_sample
Bwd PSH Flags                2830743.0  0.000000e+00  0.000000e+00  0.000000e+00   0.000000   0.000000    0.000000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               200000.0  uniform_sample
Fwd URG Flags                2830743.0  1.112782e-04  1.054826e-02  0.000000e+00   0.000000   0.000000    0.000000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00               200000.0  uniform_sample
Bwd URG Flags                2830743.0  0.000000e+00  0.000000e+00  0.000000e+00   0.000000   0.000000    0.000000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               200000.0  uniform_sample
Fwd Header Length            2830743.0 -2.599739e+04  2.105286e+07 -3.221223e+10  20.000000  20.000000   40.000000     64.000000  1.200000e+02  4.920000e+02  1.328000e+03  4.644908e+06               200000.0  uniform_sample
Bwd Header Length            2830743.0 -2.273275e+03  1.452209e+06 -1.073741e+09   0.000000   0.000000   20.000000     40.000000  1.040000e+02  4.880000e+02  1.512000e+03  5.838440e+06               200000.0  uniform_sample
Fwd Packets/s                2830743.0  6.386535e+04  2.475371e+05  0.000000e+00   0.031221   0.079741    1.775661     61.128431  1.197605e+04  5.416667e+05  1.500000e+06  3.000000e+06               200000.0  uniform_sample
Bwd Packets/s                2830743.0  6.995192e+03  3.815170e+04  0.000000e+00   0.000000   0.000000    0.123192     19.927960  7.407407e+03  2.380952e+04  7.142857e+04  2.000000e+06               200000.0  uniform_sample
Min Packet Length            2830743.0  1.643450e+01  2.523772e+01  0.000000e+00   0.000000   0.000000    0.000000      2.000000  3.600000e+01  5.300000e+01  7.400000e+01  1.448000e+03               200000.0  uniform_sample
Max Packet Length            2830743.0  9.504024e+02  2.028229e+03  0.000000e+00   0.000000   0.000000    6.000000     87.000000  5.270000e+02  5.792000e+03  1.013500e+04  2.482000e+04               200000.0  uniform_sample
Packet Length Mean           2830743.0  1.719444e+02  3.054915e+02  0.000000e+00   0.000000   0.000000    6.000000     57.333333  1.206000e+02  9.173846e+02  1.292556e+03  3.337143e+03               200000.0  uniform_sample
Packet Length Std            2830743.0  2.949756e+02  6.318001e+02  0.000000e+00   0.000000   0.000000    0.000000     26.197326  1.758883e+02  1.791113e+03  2.931430e+03  4.731522e+03               200000.0  uniform_sample
Packet Length Variance       2830743.0  4.861548e+05  1.647490e+06  0.000000e+00   0.000000   0.000000    0.000000    686.300000  3.093669e+04  3.208087e+06  8.593279e+06  2.240000e+07               200000.0  uniform_sample
FIN Flag Count               2830743.0  3.537976e-02  1.847378e-01  0.000000e+00   0.000000   0.000000    0.000000      0.000000  0.000000e+00  0.000000e+00  1.000000e+00  1.000000e+00               200000.0  uniform_sample
SYN Flag Count               2830743.0  4.644646e-02  2.104500e-01  0.000000e+00   0.000000   0.000000    0.000000      0.000000  0.000000e+00  0.000000e+00  1.000000e+00  1.000000e+00               200000.0  uniform_sample
RST Flag Count               2830743.0  2.423392e-04  1.556536e-02  0.000000e+00   0.000000   0.000000    0.000000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00               200000.0  uniform_sample
PSH Flag Count               2830743.0  2.980705e-01  4.574107e-01  0.000000e+00   0.000000   0.000000    0.000000      0.000000  1.000000e+00  1.000000e+00  1.000000e+00  1.000000e+00               200000.0  uniform_sample
ACK Flag Count               2830743.0  3.158443e-01  4.648513e-01  0.000000e+00   0.000000   0.000000    0.000000      0.000000  1.000000e+00  1.000000e+00  1.000000e+00  1.000000e+00               200000.0  uniform_sample
URG Flag Count               2830743.0  9.482316e-02  2.929706e-01  0.000000e+00   0.000000   0.000000    0.000000      0.000000  0.000000e+00  1.000000e+00  1.000000e+00  1.000000e+00               200000.0  uniform_sample
CWE Flag Count               2830743.0  1.112782e-04  1.054826e-02  0.000000e+00   0.000000   0.000000    0.000000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00               200000.0  uniform_sample
ECE Flag Count               2830743.0  2.433990e-04  1.559935e-02  0.000000e+00   0.000000   0.000000    0.000000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  1.000000e+00               200000.0  uniform_sample
Down/Up Ratio                2830743.0  6.835004e-01  6.804920e-01  0.000000e+00   0.000000   0.000000    0.000000      1.000000  1.000000e+00  1.000000e+00  2.000000e+00  1.560000e+02               200000.0  uniform_sample
Average Packet Size          2830743.0  1.919837e+02  3.318603e+02  0.000000e+00   0.000000   0.000000    7.500000     72.250000  1.495440e+02  9.915000e+02  1.454125e+03  3.893333e+03               200000.0  uniform_sample
Avg Fwd Segment Size         2830743.0  5.820194e+01  1.860912e+02  0.000000e+00   0.000000   0.000000    6.000000     34.000000  5.000000e+01  1.440000e+02  1.231133e+03  5.940857e+03               200000.0  uniform_sample
Avg Bwd Segment Size         2830743.0  3.059493e+02  6.052568e+02  0.000000e+00   0.000000   0.000000    2.000000     72.000000  1.805000e+02  1.932500e+03  2.321400e+03  5.800500e+03               200000.0  uniform_sample
Fwd Header Length.1          2830743.0 -2.599739e+04  2.105286e+07 -3.221223e+10  20.000000  20.000000   40.000000     64.000000  1.200000e+02  4.920000e+02  1.328000e+03  4.644908e+06               200000.0  uniform_sample
Fwd Avg Bytes/Bulk           2830743.0  0.000000e+00  0.000000e+00  0.000000e+00   0.000000   0.000000    0.000000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               200000.0  uniform_sample
Fwd Avg Packets/Bulk         2830743.0  0.000000e+00  0.000000e+00  0.000000e+00   0.000000   0.000000    0.000000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               200000.0  uniform_sample
Fwd Avg Bulk Rate            2830743.0  0.000000e+00  0.000000e+00  0.000000e+00   0.000000   0.000000    0.000000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               200000.0  uniform_sample
Bwd Avg Bytes/Bulk           2830743.0  0.000000e+00  0.000000e+00  0.000000e+00   0.000000   0.000000    0.000000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               200000.0  uniform_sample
Bwd Avg Packets/Bulk         2830743.0  0.000000e+00  0.000000e+00  0.000000e+00   0.000000   0.000000    0.000000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               200000.0  uniform_sample
Bwd Avg Bulk Rate            2830743.0  0.000000e+00  0.000000e+00  0.000000e+00   0.000000   0.000000    0.000000      0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00               200000.0  uniform_sample
Subflow Fwd Packets          2830743.0  9.361160e+00  7.496728e+02  1.000000e+00   1.000000   1.000000    2.000000      2.000000  5.000000e+00  1.900000e+01  4.800000e+01  2.197590e+05               200000.0  uniform_sample
Subflow Fwd Bytes            2830743.0  5.492919e+02  9.980070e+03  0.000000e+00   0.000000   0.000000   12.000000     62.000000  1.880000e+02  1.765000e+03  1.160100e+04  1.287034e+07               200000.0  uniform_sample
Subflow Bwd Packets          2830743.0  1.039377e+01  9.973883e+02  0.000000e+00   0.000000   0.000000    1.000000      2.000000  4.000000e+00  1.700000e+01  5.600000e+01  2.919220e+05               200000.0  uniform_sample
Subflow Bwd Bytes            2830743.0  1.616230e+04  2.263057e+06  0.000000e+00   0.000000   0.000000    2.000000    122.000000  4.800000e+02  1.160100e+04  6.974125e+04  6.554530e+08               200000.0  uniform_sample
Init_Win_bytes_forward       2830743.0  6.989837e+03  1.433873e+04 -1.000000e+00  -1.000000  -1.000000   -1.000000    251.000000  8.192000e+03  2.920000e+04  6.553500e+04  6.553500e+04               200000.0  uniform_sample
Init_Win_bytes_backward      2830743.0  1.989433e+03  8.456883e+03 -1.000000e+00  -1.000000  -1.000000   -1.000000     -1.000000  2.350000e+02  1.447200e+04  4.240800e+04  6.553500e+04               200000.0  uniform_sample
act_data_pkt_fwd             2830743.0  5.418218e+00  6.364257e+02  0.000000e+00   0.000000   0.000000    0.000000      1.000000  2.000000e+00  1.100000e+01  2.600000e+01  2.135570e+05               200000.0  uniform_sample
min_seg_size_forward         2830743.0 -2.741688e+03  1.084989e+06 -5.368707e+08  20.000000  20.000000   20.000000     24.000000  3.200000e+01  3.610000e+01  4.000000e+01  1.380000e+02               200000.0  uniform_sample
Active Mean                  2830743.0  8.155132e+04  6.485999e+05  0.000000e+00   0.000000   0.000000    0.000000      0.000000  0.000000e+00  2.129951e+05  2.096204e+06  1.100000e+08               200000.0  uniform_sample
Active Std                   2830743.0  4.113412e+04  3.933815e+05  0.000000e+00   0.000000   0.000000    0.000000      0.000000  0.000000e+00  6.516138e+04  1.120934e+06  7.420000e+07               200000.0  uniform_sample
Active Max                   2830743.0  1.531825e+05  1.025825e+06  0.000000e+00   0.000000   0.000000    0.000000      0.000000  0.000000e+00  4.498111e+05  4.145702e+06  1.100000e+08               200000.0  uniform_sample
Active Min                   2830743.0  5.829582e+04  5.770923e+05  0.000000e+00   0.000000   0.000000    0.000000      0.000000  0.000000e+00  8.780410e+04  1.322045e+06  1.100000e+08               200000.0  uniform_sample
Idle Mean                    2830743.0  8.316037e+06  2.363008e+07  0.000000e+00   0.000000   0.000000    0.000000      0.000000  0.000000e+00  8.440000e+07  9.970000e+07  1.200000e+08               200000.0  uniform_sample
Idle Std                     2830743.0  5.038439e+05  4.602984e+06  0.000000e+00   0.000000   0.000000    0.000000      0.000000  0.000000e+00  4.884092e+04  1.880000e+07  7.690000e+07               200000.0  uniform_sample
Idle Max                     2830743.0  8.695752e+06  2.436689e+07  0.000000e+00   0.000000   0.000000    0.000000      0.000000  0.000000e+00  8.480000e+07  9.980000e+07  1.200000e+08               200000.0  uniform_sample
Idle Min                     2830743.0  7.920031e+06  2.336342e+07  0.000000e+00   0.000000   0.000000    0.000000      0.000000  0.000000e+00  8.440000e+07  9.970000e+07  1.200000e+08               200000.0  uniform_sample
```

### Thống kê cột phi số

[Bảng đầy đủ: categorical_statistics](tables/categorical_statistics.csv)


```text
        count unique     top    freq
Label  200000     15  BENIGN  160660
```

## 3. Giá trị thiếu, vô cực và trùng lặp

[Bảng đầy đủ: missing_and_infinity](tables/missing_and_infinity.csv)


```text
                             missing_count  missing_pct  positive_inf  negative_inf
Destination Port                         0     0.000000             0             0
Flow Duration                            0     0.000000             0             0
Total Fwd Packets                        0     0.000000             0             0
Total Backward Packets                   0     0.000000             0             0
Total Length of Fwd Packets              0     0.000000             0             0
Total Length of Bwd Packets              0     0.000000             0             0
Fwd Packet Length Max                    0     0.000000             0             0
Fwd Packet Length Min                    0     0.000000             0             0
Fwd Packet Length Mean                   0     0.000000             0             0
Fwd Packet Length Std                    0     0.000000             0             0
Bwd Packet Length Max                    0     0.000000             0             0
Bwd Packet Length Min                    0     0.000000             0             0
Bwd Packet Length Mean                   0     0.000000             0             0
Bwd Packet Length Std                    0     0.000000             0             0
Flow Bytes/s                          1358     0.047973          1509             0
Flow Packets/s                           0     0.000000          2867             0
Flow IAT Mean                            0     0.000000             0             0
Flow IAT Std                             0     0.000000             0             0
Flow IAT Max                             0     0.000000             0             0
Flow IAT Min                             0     0.000000             0             0
Fwd IAT Total                            0     0.000000             0             0
Fwd IAT Mean                             0     0.000000             0             0
Fwd IAT Std                              0     0.000000             0             0
Fwd IAT Max                              0     0.000000             0             0
Fwd IAT Min                              0     0.000000             0             0
Bwd IAT Total                            0     0.000000             0             0
Bwd IAT Mean                             0     0.000000             0             0
Bwd IAT Std                              0     0.000000             0             0
Bwd IAT Max                              0     0.000000             0             0
Bwd IAT Min                              0     0.000000             0             0
Fwd PSH Flags                            0     0.000000             0             0
Bwd PSH Flags                            0     0.000000             0             0
Fwd URG Flags                            0     0.000000             0             0
Bwd URG Flags                            0     0.000000             0             0
Fwd Header Length                        0     0.000000             0             0
Bwd Header Length                        0     0.000000             0             0
Fwd Packets/s                            0     0.000000             0             0
Bwd Packets/s                            0     0.000000             0             0
Min Packet Length                        0     0.000000             0             0
Max Packet Length                        0     0.000000             0             0
Packet Length Mean                       0     0.000000             0             0
Packet Length Std                        0     0.000000             0             0
Packet Length Variance                   0     0.000000             0             0
FIN Flag Count                           0     0.000000             0             0
SYN Flag Count                           0     0.000000             0             0
RST Flag Count                           0     0.000000             0             0
PSH Flag Count                           0     0.000000             0             0
ACK Flag Count                           0     0.000000             0             0
URG Flag Count                           0     0.000000             0             0
CWE Flag Count                           0     0.000000             0             0
ECE Flag Count                           0     0.000000             0             0
Down/Up Ratio                            0     0.000000             0             0
Average Packet Size                      0     0.000000             0             0
Avg Fwd Segment Size                     0     0.000000             0             0
Avg Bwd Segment Size                     0     0.000000             0             0
Fwd Header Length.1                      0     0.000000             0             0
Fwd Avg Bytes/Bulk                       0     0.000000             0             0
Fwd Avg Packets/Bulk                     0     0.000000             0             0
Fwd Avg Bulk Rate                        0     0.000000             0             0
Bwd Avg Bytes/Bulk                       0     0.000000             0             0
Bwd Avg Packets/Bulk                     0     0.000000             0             0
Bwd Avg Bulk Rate                        0     0.000000             0             0
Subflow Fwd Packets                      0     0.000000             0             0
Subflow Fwd Bytes                        0     0.000000             0             0
Subflow Bwd Packets                      0     0.000000             0             0
Subflow Bwd Bytes                        0     0.000000             0             0
Init_Win_bytes_forward                   0     0.000000             0             0
Init_Win_bytes_backward                  0     0.000000             0             0
act_data_pkt_fwd                         0     0.000000             0             0
min_seg_size_forward                     0     0.000000             0             0
Active Mean                              0     0.000000             0             0
Active Std                               0     0.000000             0             0
Active Max                               0     0.000000             0             0
Active Min                               0     0.000000             0             0
Idle Mean                                0     0.000000             0             0
Idle Std                                 0     0.000000             0             0
Idle Max                                 0     0.000000             0             0
Idle Min                                 0     0.000000             0             0
Label                                    0     0.000000             0             0
```

- Dòng lặp sau lần xuất hiện đầu: **308,381** (10.894%).
- Dòng lặp tính riêng trong từng file: **256,479**.
- Số dòng lặp bổ sung do gộp các file: **51,902**.
So sánh toàn bộ cột sau chuẩn hóa header/nhãn, bỏ index `Unnamed:*` và nguồn file. Khác schema có thể khiến bản ghi không khớp. Không tự xóa bản ghi trùng hoặc ngoại lai.

[Bảng đầy đủ: duplicates_by_file](tables/duplicates_by_file.csv)

## 4. Phân tích đơn biến

[Bảng đầy đủ: labels](tables/labels.csv)


```text
                              count        pct
BENIGN                      2273097  80.300366
DoS Hulk                     231073   8.162981
PortScan                     158930   5.614427
DDoS                         128027   4.522735
DoS GoldenEye                 10293   0.363615
FTP-Patator                    7938   0.280421
SSH-Patator                    5897   0.208320
DoS slowloris                  5796   0.204752
DoS Slowhttptest               5499   0.194260
Bot                            1966   0.069452
Web Attack � Brute Force       1507   0.053237
Web Attack � XSS                652   0.023033
Infiltration                     36   0.001272
Web Attack � Sql Injection       21   0.000742
Heartbleed                       11   0.000389
```


![Phân bố nhãn](figures/labels.png)

Biểu đồ tròn dùng số đếm nhãn trên toàn bộ dòng đã quét, kể cả khi chunking. Chú giải hiển thị tỷ lệ của mọi nhãn; trên lát cắt chỉ ghi tỷ lệ từ 2% để tránh chồng chữ.


![Tỷ lệ phần trăm nhãn trên toàn bộ dòng đã quét](figures/labels_pie.png)


![Destination Port](figures/categorical_0.png)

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
                             finite_count          q1            q3           iqr         lower         upper  iqr_count    iqr_pct  zscore_count  zscore_pct
feature                                                                                                                                                      
Fwd IAT Mean                       200000    0.000000  1.863220e+05  1.863220e+05 -2.794830e+05  4.658050e+05      47690  23.845000          2961    1.480500
Fwd IAT Max                        200000    0.000000  8.081220e+05  8.081220e+05 -1.212183e+06  2.020305e+06      47253  23.626500         11808    5.904000
Fwd IAT Total                      200000    0.000000  1.156570e+06  1.156570e+06 -1.734856e+06  2.891426e+06      47232  23.616000          7976    3.988000
Fwd Packet Length Std              200000    0.000000  2.616295e+01  2.616295e+01 -3.924443e+01  6.540738e+01      47122  23.561000          2378    1.189000
Fwd IAT Std                        200000    0.000000  6.384060e+04  6.384060e+04 -9.576090e+04  1.596015e+05      46551  23.275500         10075    5.037500
Packet Length Variance             200000    0.000000  3.093669e+04  3.093669e+04 -4.640504e+04  7.734173e+04      46264  23.132000          4766    2.383000
Bwd Packet Length Std              200000    0.000000  7.909699e+01  7.909699e+01 -1.186455e+02  1.977425e+02      46126  23.063000          5868    2.934000
Bwd Packet Length Max              200000    2.000000  2.820000e+02  2.800000e+02 -4.180000e+02  7.020000e+02      44960  22.480000          6012    3.006000
Fwd Packet Length Max              200000    6.000000  8.400000e+01  7.800000e+01 -1.110000e+02  2.010000e+02      44823  22.411500          2733    1.366500
Destination Port                   200000   53.000000  4.430000e+02  3.900000e+02 -5.320000e+02  1.028000e+03      44482  22.241000          1262    0.631000
Max Packet Length                  200000    6.000000  5.270000e+02  5.210000e+02 -7.755000e+02  1.308500e+03      44172  22.086000          6677    3.338500
Subflow Bwd Bytes                  200000    2.000000  4.800000e+02  4.780000e+02 -7.150000e+02  1.197000e+03      43796  21.898000            22    0.011000
Total Length of Bwd Packets        200000    2.000000  4.800000e+02  4.780000e+02 -7.150000e+02  1.197000e+03      43796  21.898000            22    0.011000
Flow IAT Std                       200000    0.000000  6.597629e+05  6.597629e+05 -9.896443e+05  1.649407e+06      42618  21.309000          7261    3.630500
Bwd IAT Std                        200000    0.000000  1.604920e+04  1.604920e+04 -2.407380e+04  4.012301e+04      42364  21.182000          5779    2.889500
Flow IAT Mean                      200000   63.666667  3.300835e+05  3.300198e+05 -4.949661e+05  8.251132e+05      40595  20.297500          2768    1.384000
Bwd IAT Max                        200000    0.000000  6.250850e+04  6.250850e+04 -9.376275e+04  1.562712e+05      39996  19.998000          8956    4.478000
Idle Max                           200000    0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00      39966  19.983000         11856    5.928000
Idle Min                           200000    0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00      39966  19.983000         11498    5.749000
Idle Mean                          200000    0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00      39966  19.983000         11405    5.702500
Bwd IAT Total                      200000    0.000000  1.019275e+05  1.019275e+05 -1.528912e+05  2.548188e+05      39858  19.929000         11510    5.755000
Bwd IAT Mean                       200000    0.000000  1.890286e+04  1.890286e+04 -2.835429e+04  4.725716e+04      39677  19.838500          2954    1.477000
Packet Length Std                  200000    0.000000  1.758883e+02  1.758883e+02 -2.638324e+02  4.397207e+02      39487  19.743500          5650    2.825000
Flow IAT Max                       200000  123.000000  2.275210e+06  2.275088e+06 -3.412508e+06  5.687842e+06      39403  19.701500         11774    5.887000
Active Min                         200000    0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00      39367  19.683500          1759    0.879500
Active Max                         200000    0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00      39367  19.683500          2707    1.353500
Active Mean                        200000    0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00      39367  19.683500          2079    1.039500
Flow Duration                      200000  154.000000  3.101393e+06  3.101239e+06 -4.651704e+06  7.753251e+06      37780  18.890000          7180    3.590000
Fwd IAT Min                        200000    0.000000  4.800000e+01  4.800000e+01 -7.200000e+01  1.200000e+02      37762  18.881000          2762    1.381000
Flow Bytes/s                       199802  119.405811  1.643836e+05  1.642642e+05 -2.462768e+05  4.107798e+05      37455  18.746059           390    0.195193
Flow IAT Min                       200000    3.000000  6.400000e+01  6.100000e+01 -8.850000e+01  1.555000e+02      36214  18.107000           603    0.301500
Avg Bwd Segment Size               200000    2.000000  1.805000e+02  1.785000e+02 -2.657500e+02  4.482500e+02      33444  16.722000          5852    2.926000
Bwd Packet Length Mean             200000    2.000000  1.805000e+02  1.785000e+02 -2.657500e+02  4.482500e+02      33444  16.722000          5852    2.926000
Packet Length Mean                 200000    6.000000  1.206000e+02  1.146000e+02 -1.659000e+02  2.925000e+02      32571  16.285500          5888    2.944000
Subflow Fwd Bytes                  200000   12.000000  1.880000e+02  1.760000e+02 -2.520000e+02  4.520000e+02      31686  15.843000           521    0.260500
Total Length of Fwd Packets        200000   12.000000  1.880000e+02  1.760000e+02 -2.520000e+02  4.520000e+02      31686  15.843000           521    0.260500
Init_Win_bytes_forward             200000   -1.000000  8.192000e+03  8.193000e+03 -1.229050e+04  2.048150e+04      30975  15.487500          6484    3.242000
Average Packet Size                200000    7.500000  1.495440e+02  1.420440e+02 -2.055660e+02  3.626100e+02      28935  14.467500          5979    2.989500
Fwd Header Length                  200000   40.000000  1.200000e+02  8.000000e+01 -8.000000e+01  2.400000e+02      26895  13.447500             2    0.001000
Fwd Header Length.1                200000   40.000000  1.200000e+02  8.000000e+01 -8.000000e+01  2.400000e+02      26895  13.447500             2    0.001000
Bwd Header Length                  200000   20.000000  1.040000e+02  8.400000e+01 -1.060000e+02  2.300000e+02      24929  12.464500             7    0.003500
Fwd Packets/s                      200000    1.775661  1.197605e+04  1.197427e+04 -1.795963e+04  2.993746e+04      23787  11.893500          2944    1.472000
Total Fwd Packets                  200000    2.000000  5.000000e+00  3.000000e+00 -2.500000e+00  9.500000e+00      23426  11.713000            23    0.011500
Subflow Fwd Packets                200000    2.000000  5.000000e+00  3.000000e+00 -2.500000e+00  9.500000e+00      23426  11.713000            23    0.011500
act_data_pkt_fwd                   200000    0.000000  2.000000e+00  2.000000e+00 -3.000000e+00  5.000000e+00      21954  10.977000            15    0.007500
Total Backward Packets             200000    1.000000  4.000000e+00  3.000000e+00 -3.500000e+00  8.500000e+00      21671  10.835500            21    0.010500
Subflow Bwd Packets                200000    1.000000  4.000000e+00  3.000000e+00 -3.500000e+00  8.500000e+00      21671  10.835500            21    0.010500
Flow Packets/s                     199802    3.515937  2.325581e+04  2.325230e+04 -3.487493e+04  5.813426e+04      21474  10.747640          3093    1.548033
Bwd IAT Min                        200000    0.000000  4.500000e+01  4.500000e+01 -6.750000e+01  1.125000e+02      20280  10.140000          2703    1.351500
Init_Win_bytes_backward            200000   -1.000000  2.350000e+02  2.360000e+02 -3.550000e+02  5.890000e+02      20110  10.055000          8189    4.094500
URG Flag Count                     200000    0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00      19105   9.552500         19105    9.552500
Bwd Packets/s                      200000    0.123192  7.407407e+03  7.407284e+03 -1.111080e+04  1.851833e+04      18121   9.060500          1187    0.593500
Idle Std                           200000    0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00      16115   8.057500          2123    1.061500
Active Std                         200000    0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00      14451   7.225500          1711    0.855500
Fwd Packet Length Mean             200000    6.000000  5.000000e+01  4.400000e+01 -6.000000e+01  1.160000e+02      13463   6.731500          2496    1.248000
Avg Fwd Segment Size               200000    6.000000  5.000000e+01  4.400000e+01 -6.000000e+01  1.160000e+02      13463   6.731500          2496    1.248000
Fwd PSH Flags                      200000    0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00       9320   4.660000          9320    4.660000
SYN Flag Count                     200000    0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00       9320   4.660000          9320    4.660000
FIN Flag Count                     200000    0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00       7130   3.565000          7130    3.565000
Bwd Packet Length Min              200000    0.000000  7.700000e+01  7.700000e+01 -1.155000e+02  1.925000e+02       5974   2.987000          1903    0.951500
Down/Up Ratio                      200000    0.000000  1.000000e+00  1.000000e+00 -1.500000e+00  2.500000e+00       1942   0.971000          1942    0.971000
Fwd Packet Length Min              200000    0.000000  3.600000e+01  3.600000e+01 -5.400000e+01  9.000000e+01       1037   0.518500           571    0.285500
Min Packet Length                  200000    0.000000  3.600000e+01  3.600000e+01 -5.400000e+01  9.000000e+01        705   0.352500           601    0.300500
min_seg_size_forward               200000   20.000000  3.200000e+01  1.200000e+01  2.000000e+00  5.000000e+01        160   0.080000             2    0.001000
ECE Flag Count                     200000    0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00         47   0.023500            47    0.023500
RST Flag Count                     200000    0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00         47   0.023500            47    0.023500
Fwd URG Flags                      200000    0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00         31   0.015500            31    0.015500
CWE Flag Count                     200000    0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00         31   0.015500            31    0.015500
Bwd URG Flags                      200000    0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
Bwd PSH Flags                      200000    0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
Bwd Avg Bulk Rate                  200000    0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
Bwd Avg Packets/Bulk               200000    0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
Bwd Avg Bytes/Bulk                 200000    0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
Fwd Avg Bulk Rate                  200000    0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
Fwd Avg Packets/Bulk               200000    0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
Fwd Avg Bytes/Bulk                 200000    0.000000  0.000000e+00  0.000000e+00  0.000000e+00  0.000000e+00          0   0.000000             0    0.000000
PSH Flag Count                     200000    0.000000  1.000000e+00  1.000000e+00 -1.500000e+00  2.500000e+00          0   0.000000             0    0.000000
ACK Flag Count                     200000    0.000000  1.000000e+00  1.000000e+00 -1.500000e+00  2.500000e+00          0   0.000000             0    0.000000
```


![Top 20 feature theo tỷ lệ ngoại lai IQR](figures/outliers.png)

## Giới hạn diễn giải

Đây là EDA mô tả, chưa phải bước chọn feature hay preprocessing. Không dùng thống kê toàn bộ dữ liệu để fit scaler, imputer hoặc chọn ngưỡng mô hình trước khi chia train/validation/test. Nhãn gốc được giữ nguyên ngoài strip khoảng trắng; thiếu nhãn vẫn là thiếu.

## 7. Phân tích theo nhãn và nhận xét

Mẫu phân tầng ngẫu nhiên tối đa 2,000 dòng/nhãn; seed riêng, không thay thế mẫu tổng quan. Tỷ lệ lớp và bảng chất lượng dùng mọi dòng đã quét; phân vị và biểu đồ dùng mẫu phân tầng. Không suy tỷ lệ lớp tự nhiên từ biểu đồ này. <MISSING> được giữ riêng, không coi là ATTACK.

[Chất lượng theo nhãn](tables/label_quality.csv) | [Phân vị theo nhãn](tables/feature_stats_by_label.csv) | [Số mẫu từng lớp](tables/sample_support.csv)

Lớp lớn nhất: BENIGN (2,273,097 dòng, 80.3004%). Lớp nhỏ nhất: Heartbleed (11 dòng).

Lớp có dưới 30 dòng trong mẫu phân tầng (ngưỡng cảnh báo mô tả, không phải bảo đảm thống kê): Web Attack � Sql Injection, Heartbleed.

![Flow Duration; symlog](figures/by_label_1.png)

**Flow Duration:** median trên mẫu từ 48 (PortScan) đến 1.193e+08 (Heartbleed). So sánh thêm p25–p75 trong bảng để đánh giá chồng lấn; khác median chưa chứng minh khả năng phân loại. ATTACK gộp theo mẫu phân tầng nên không biểu diễn hỗn hợp tự nhiên của các loại tấn công.

![Total Fwd Packets; symlog](figures/by_label_2.png)

**Total Fwd Packets:** median trên mẫu từ 1 (PortScan) đến 2792 (Heartbleed). So sánh thêm p25–p75 trong bảng để đánh giá chồng lấn; khác median chưa chứng minh khả năng phân loại. ATTACK gộp theo mẫu phân tầng nên không biểu diễn hỗn hợp tự nhiên của các loại tấn công.

![Total Backward Packets; symlog](figures/by_label_3.png)

**Total Backward Packets:** median trên mẫu từ 0 (DoS Slowhttptest) đến 2069 (Heartbleed). So sánh thêm p25–p75 trong bảng để đánh giá chồng lấn; khác median chưa chứng minh khả năng phân loại. ATTACK gộp theo mẫu phân tầng nên không biểu diễn hỗn hợp tự nhiên của các loại tấn công.

![Total Length of Fwd Packets; symlog](figures/by_label_4.png)

**Total Length of Fwd Packets:** median trên mẫu từ 0 (Web Attack � Brute Force) đến 1.226e+04 (Heartbleed). So sánh thêm p25–p75 trong bảng để đánh giá chồng lấn; khác median chưa chứng minh khả năng phân loại. ATTACK gộp theo mẫu phân tầng nên không biểu diễn hỗn hợp tự nhiên của các loại tấn công.

![Total Length of Bwd Packets; symlog](figures/by_label_5.png)

**Total Length of Bwd Packets:** median trên mẫu từ 0 (Web Attack � Brute Force) đến 7.878e+06 (Heartbleed). So sánh thêm p25–p75 trong bảng để đánh giá chồng lấn; khác median chưa chứng minh khả năng phân loại. ATTACK gộp theo mẫu phân tầng nên không biểu diễn hỗn hợp tự nhiên của các loại tấn công.

![Flow Bytes/s; symlog](figures/by_label_6.png)

**Flow Bytes/s:** median trên mẫu từ 0 (Web Attack � Brute Force) đến 1.395e+05 (PortScan). So sánh thêm p25–p75 trong bảng để đánh giá chồng lấn; khác median chưa chứng minh khả năng phân loại. ATTACK gộp theo mẫu phân tầng nên không biểu diễn hỗn hợp tự nhiên của các loại tấn công.

![Flow Packets/s; symlog](figures/by_label_7.png)

**Flow Packets/s:** median trên mẫu từ 0.1109 (DoS Slowhttptest) đến 4.167e+04 (PortScan). So sánh thêm p25–p75 trong bảng để đánh giá chồng lấn; khác median chưa chứng minh khả năng phân loại. ATTACK gộp theo mẫu phân tầng nên không biểu diễn hỗn hợp tự nhiên của các loại tấn công.

![Flow IAT Mean; symlog](figures/by_label_8.png)

**Flow IAT Mean:** median trên mẫu từ 48 (PortScan) đến 1.05e+07 (DoS Slowhttptest). So sánh thêm p25–p75 trong bảng để đánh giá chồng lấn; khác median chưa chứng minh khả năng phân loại. ATTACK gộp theo mẫu phân tầng nên không biểu diễn hỗn hợp tự nhiên của các loại tấn công.

[Quyết định chất lượng và giới hạn](quality_decisions.md)