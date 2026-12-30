"""Check published results and rebuild the offline dashboard dataset."""
import csv
import json
from pathlib import Path
from math import isclose, isfinite

root = Path(__file__).resolve().parent
data = {}
for name in 'breadth constituents common covariates joint_selection google intervals later_models windows'.split():
    with (root / (name + '.csv')).open(encoding='utf8') as stream:
        rows = list(csv.DictReader(stream))
    for row in rows:
        for field in row.keys() - {'method', 'period', 'reference', 'panel', 'model', 'inputs'}:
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
for row in data['covariates'] + data['breadth']:
    collection = 'breadth' if row['panel']=='Breadth' else 'covariates'
    group = [r for r in data[collection] if r['model'] == row['model'] and r['period'] == row['period']]
    for key, label in [('saving_base', 'Base'), ('saving_walk', 'Last close')]:
        reference, = [r['mae'] for r in group if r['inputs'] == label]
        assert isclose(reference - row['mae'], row[key], abs_tol=1e-8)
assert len(data['windows']) == 28 and len(data['common']) == 10
(root / 'data.js').write_text('const D = ' + json.dumps(data, indent=1) + ';\n', encoding='utf8')
