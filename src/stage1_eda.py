
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Đường dẫn file CSV thực tế của bạn
DATA_PATH = Path("data/raw/DrDoS_DNS.csv")
OUTPUT_DIR = Path("reports/figures")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Chỉ đọc 100.000 dòng đầu để khảo sát ban đầu.
# Có thể tăng số dòng khi máy đủ RAM.
df = pd.read_csv(
    DATA_PATH,
    nrows=100_000,
    low_memory=False
)

# Chuẩn hóa tên cột, loại bỏ khoảng trắng thừa
df.columns = df.columns.str.strip()

print("===== 1. KÍCH THƯỚC DỮ LIỆU =====")
print("Số dòng:", len(df))
print("Số cột:", len(df.columns))

print("\n===== 2. DANH SÁCH CỘT =====")
print(df.columns.tolist())

print("\n===== 3. KIỂU DỮ LIỆU =====")
print(df.dtypes)

print("\n===== 4. 5 DÒNG ĐẦU =====")
print(df.head())

print("\n===== 5. GIÁ TRỊ THIẾU =====")
missing = df.isna().sum().sort_values(ascending=False)
print(missing[missing > 0])

print("\n===== 6. DÒNG TRÙNG LẶP =====")
print("Số dòng trùng:", df.duplicated().sum())

# Tìm cột nhãn, không phân biệt chữ hoa/thường
label_candidates = [
    c for c in df.columns
    if c.strip().lower() in {"label", "class", "attack"}
]

if not label_candidates:
    raise ValueError(
        "Không tìm thấy cột nhãn. "
        "Hãy kiểm tra tên cột trong danh sách ở trên."
    )

LABEL_COL = label_candidates[0]
df[LABEL_COL] = df[LABEL_COL].astype("string").str.strip()

print("\n===== 7. PHÂN BỐ NHÃN =====")
label_counts = df[LABEL_COL].value_counts(dropna=False)
print(label_counts)

print("\n===== 8. TỶ LỆ NHÃN (%) =====")
print((label_counts / len(df) * 100).round(2))

plt.figure(figsize=(12, 6))
label_counts.plot(kind="bar")
plt.title("Phân bố nhãn trong dữ liệu khảo sát")
plt.xlabel("Nhãn")
plt.ylabel("Số dòng")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "label_distribution.png", dpi=150)
plt.close()

# Tóm tắt thống kê các cột số
numeric = df.select_dtypes(include="number")
print("\n===== 9. THỐNG KÊ ĐẶC TRƯNG SỐ =====")
print(numeric.describe().T)

# Kiểm tra vô cực và NaN trong các cột số
print("\n===== 10. GIÁ TRỊ KHÔNG HỢP LỆ =====")
print("NaN trong cột số:", numeric.isna().sum().sum())
print("Giá trị vô cực:", (~__import__("numpy").isfinite(
    numeric.to_numpy()
)).sum())

print("\nĐã lưu biểu đồ vào:", OUTPUT_DIR)
