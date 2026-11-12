"""CICIDS2017 label aliases; current CSVs support a tabular track only."""

from .common import DatasetSpec

LABELS = (
    "BENIGN", "Bot", "DDoS", "DoS GoldenEye", "DoS Hulk", "DoS Slowhttptest",
    "DoS slowloris", "FTP-Patator", "Heartbleed", "Infiltration", "PortScan",
    "SSH-Patator", "Web Attack - Brute Force", "Web Attack - Sql Injection",
    "Web Attack - XSS",
)
LABEL_MAPPING = {label: label for label in LABELS}
# Exact strings observed in the EDA labels table; do not replace arbitrary text.
LABEL_MAPPING.update({
    "Web Attack – Brute Force": "Web Attack - Brute Force",
    "Web Attack – Sql Injection": "Web Attack - Sql Injection",
    "Web Attack – XSS": "Web Attack - XSS",
    "Web Attack \ufffd Brute Force": "Web Attack - Brute Force",
    "Web Attack \ufffd Sql Injection": "Web Attack - Sql Injection",
    "Web Attack \ufffd XSS": "Web Attack - XSS",
})

SPEC = DatasetSpec(
    name="cicids2017",
    labels=LABELS,
    label_mapping=LABEL_MAPPING,
    metadata_columns=("Unnamed: 0", "Flow ID", "Source IP", "Destination IP", "Timestamp"),
)
