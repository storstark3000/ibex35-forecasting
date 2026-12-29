"""Check published results and rebuild the offline dashboard dataset."""
import csv
import json
from pathlib import Path
from math import isclose, isfinite

root = Path(__file__).resolve().parent
data = {}
for name in 'constituents common joint_selection google intervals later_models windows'.split():
    with (root / (name + '.csv')).open(encoding='utf8') as stream:
        rows = list(csv.DictReader(stream))
    for row in rows:
        for field in row.keys() - {'method', 'period', 'reference'}:
            row[field] = float(row[field])
            assert isfinite(row[field])
    data[name] = rows


def mae(period, method):
    value, = [r['MAE'] for r in data['joint_selection']
              if r['period'] == period and r['method'] == method]
    return value


for period, expected in [('selection', 9.60), ('total', 0.39)]:
    gain = 100 * (1 - mae(period, 'Joint') / mae(period, 'Individual'))
    print(period, f'{gain:.2f}%')
    assert round(gain, 2) == expected
for row in data['intervals']:
    period = row['period']
    gap = mae(period, row['reference']) - mae(period, row['method'])
    assert isclose(gap, row['saving'], abs_tol=1e-8)
assert len(data['windows']) == 28 and len(data['common']) == 10
(root / 'data.js').write_text('const D = ' + json.dumps(data, indent=1) + ';\n', encoding='utf8')
