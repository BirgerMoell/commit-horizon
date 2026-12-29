import json, subprocess, pathlib
path = pathlib.Path('data.json')
raw = json.loads(subprocess.check_output([
    'curl','-fsSG','--retry','3','--max-time','90','https://play.clickhouse.com/',
    '--data','user=play','--data-urlencode','query='+pathlib.Path('query.sql').read_text()]))
rows = raw['data']
latest = rows[-1]['latest']
old = json.loads(path.read_text()) if path.exists() else {}
if latest < old.get('through','2025-10-01'):
    raise ValueError('Archive regressed')
for i,r in enumerate(rows,1):
    assert r['month']==(2011+i//12)*100+i%12+1 and r['pushes']>0 and r['accounts']>0
base = [r for r in rows if 202410<=r['month']<=202509]
ratio = sum(r['reported'] for r in base)/sum(r['pushes'] for r in base)
assert 1<ratio<3
for r in rows:
    r['estimated']=r['month']>=202510
    reported=r.pop('reported')
    r['commits']=round(r['pushes']*ratio) if r['estimated'] else reported
    assert r['commits']>0
result=dict(through=latest, accounts=raw['totals']['accounts'], calibration=ratio, data=rows)
print(latest, result['accounts'], ratio, sum(r['commits'] for r in rows),rows[-1])
path.write_text(json.dumps(result,indent=2)+'\n')

# Ship one coherent snapshot even when browsers cache HTML and JSON separately.
page = pathlib.Path('index.html')
head, marker, rest = page.read_text().partition('<script type="application/json" id="snapshot">')
_, closing, tail = rest.partition('</script>')
assert marker and closing
snapshot = json.dumps(result, separators=(',', ':')).replace('<', r'\u003c')
page.write_text(head + marker + snapshot + closing + tail)
