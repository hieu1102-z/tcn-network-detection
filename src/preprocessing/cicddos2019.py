"""CICDDoS2019 label mapping and metadata excluded from model features."""

from .common import DatasetSpec

LABELS = (
    "BENIGN", "DrDoS_DNS", "DrDoS_LDAP", "DrDoS_MSSQL", "DrDoS_NetBIOS",
    "DrDoS_NTP", "DrDoS_SNMP", "DrDoS_SSDP", "DrDoS_UDP", "Syn", "TFTP",
    "UDP-lag", "WebDDoS",
)

SPEC = DatasetSpec(
    name="cicddos2019",
    labels=LABELS,
    label_mapping={label: label for label in LABELS},
    metadata_columns=("Unnamed: 0", "Flow ID", "Source IP", "Destination IP", "Timestamp", "SimillarHTTP"),
)
