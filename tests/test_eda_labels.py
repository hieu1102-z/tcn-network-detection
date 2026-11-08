import sys
from pathlib import Path
import tempfile
import pandas as pd
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from eda_labels import LabelAnalysis

raw = pd.DataFrame({'Label': ['BENIGN'] * 40 + ['RARE'] * 3 + [None],
                    'Flow Duration': list(range(40)) + [-1, np.inf, None, 7],
                    'constant': [2] * 44})
scan = LabelAnalysis(43, 10)
for chunk in (raw.iloc[:17], raw.iloc[17:41], raw.iloc[41:]):
    scan.update(chunk)
assert scan.counts == {'BENIGN': 40, 'RARE': 3, '<MISSING>': 1}
assert len(scan.samples['BENIGN']) == 10 and len(scan.samples['RARE']) == 3
assert scan.quality['RARE', 'Flow Duration', 'inf_count'] == 1
assert scan.quality['RARE', 'Flow Duration', 'missing_count'] == 1
assert scan.quality['RARE', 'Flow Duration', 'negative_count'] == 1
assert scan.bounds['constant'] == (2, 2)
repeat = LabelAnalysis(43, 10)
for chunk in (raw.iloc[:17], raw.iloc[17:41], raw.iloc[41:]):
    repeat.update(chunk)
pd.testing.assert_frame_equal(scan.samples['BENIGN'], repeat.samples['BENIGN'])
with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as name:
    target = Path(name)
    (target/'tables').mkdir()
    (target/'figures').mkdir()
    scan.write(target, ['Flow Duration'], raw, 0)
    quality = pd.read_csv(target/'tables/label_quality.csv')
    assert len(quality) == 6
    assert (target/'figures/by_label_1.png').exists()
    assert (target/'quality_decisions.md').exists()
print('Label analysis checks passed')
