"""Independently check reported aggregates against recorded query timings."""
import csv,json
from collections import Counter
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
rows=list(csv.DictReader((root/'data/raw.csv').open()))
bench=json.loads((root/'data/bench.json').read_text())
assert len(rows)==9600 and len(bench['points'])==20
for p in bench['points']:
 r=[t for t in rows if int(t['size'])==p['size']]
 assert len(r)==480 and [int(t['query']) for t in r]==list(range(1,481))
 for method,key in [('a','flat_ns'),('b','ivf8_ns')]:
  t=np.array([int(v[key]) for v in r])
  assert round(1e9/t.mean(),2)==p[method]['qps']
  for q in (50,95):assert round(np.percentile(t,q)/1e6,5)==p[method]['p'+str(q)]
 hits=[int(t['hits_at_10']) for t in r]
 assert abs(p['b']['recall']-sum(hits)/4800*100)<1e-8
 assert abs(p['b']['candidates']-np.mean([int(t['candidates']) for t in r]))<=0.000501
assert Counter(hits)=={10:440,9:37,8:2,5:1}
assert p['size']==100000
assert sum(10-v for v in hits)==46 and sum(h<10 for h in hits)==40
for row in bench['sweep']:
 assert row['misses']==sum(bench['ranks'][row['probes']:])
 assert abs(row['recall']-100*(1-row['misses']/4800))<1e-8
assert [v['probes'] for v in bench['sweep'] if v['p95']<=2 and v['recall']>=99]==[8,12,16]
for tr in bench['traces']:
 assert sum(n[2]<=8 for n in tr['neighbors'])==hits[tr['id']-1]
print('20 cohorts verified / 9,600 pairs / QPS, P50, P95, recall and candidate count')
print('100k vectors',p)
print('Top 10 hits',dict(sorted(Counter(hits).items())))
print('Impacted queries',sum(h<10 for h in hits),'Missing results',sum(10-h for h in hits))
print('Verified all ten sweep counts and three traces')
