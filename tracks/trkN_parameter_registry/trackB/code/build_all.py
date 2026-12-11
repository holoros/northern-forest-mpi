import build_m1, build_m2, build_m3, build_m4, build_m5
from build_common import *
import collections
# scenario tidy for m5 structural rows
for r in ROWS:
    if r['model'] == 'FIA yield curves' and r['parameter_group'] in ('yield_curve', 'management_share', 'climate', 'area') and r['scenario'] == 'no_harvest' and r['parameter'] not in ('fia_2024_target_stock_Tg',):
        r['scenario'] = 'ALL'
df = pd.DataFrame(ROWS)[COLS]
# checks
bad = df[df.apply(lambda r: any('—' in str(x) or '–' in str(x) for x in r), axis=1)]
print('em/en dash rows', len(bad))
nov = df[(df.value == '') & (df.status != 'not_recorded')]
print('empty value rows non not_recorded', len(nov)); print(nov[['model','state','parameter']].head(10).to_string())
df.to_csv(T + '/rows_trackB.csv', index=False, quoting=csv.QUOTE_MINIMAL)
print(len(df))
print(df.groupby(['model', 'state']).size().unstack(fill_value=0).to_string())
print(df.status.value_counts().to_string())
# md5 verification of cardinal copies
card = {o: v for o, v in INV.items() if v[0] == 'cardinal' and os.path.isfile(v[2]) and not o.endswith('/run.log') and 'AIDB' not in o and not v[2].endswith('aidb_spatial_unit.csv')}
paths = list(card)
mism = []
for i in range(0, len(paths), 60):
    chunk = paths[i:i + 60]
    out = ssh('md5sum ' + ' '.join("'%s'" % p for p in chunk) + ' 2>&1')
    got = {}
    for l in out.splitlines():
        parts = l.split(None, 1)
        if len(parts) == 2 and len(parts[0]) == 32: got[parts[1].strip()] = parts[0]
    for p in chunk:
        if got.get(p) != card[p][1]: mism.append((p, got.get(p), card[p][1]))
print('cardinal files checked', len(paths), 'mismatch', len(mism)); print(mism[:10])
json.dump({o: dict(host=v[0], md5=v[1], staged_copy=v[2].replace(T + '/', '')) for o, v in INV.items()}, open(T + '/inventory.json', 'w'), indent=1)
