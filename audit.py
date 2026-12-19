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

# Recompute the six extra cases with a separate list-based cache implementation.
import gzip, random
cases=json.loads((root/'data/cases.json').read_text())
raw=(root/'data/raw.csv').read_bytes()
assert cases['bundle']['size']==len(raw)
for level,count in cases['bundle']['levels']:
 data=gzip.compress(raw,level,mtime=0)
 assert len(data)==count and gzip.decompress(data)==raw
assert [sum(r[i] for r in cases['weekly']) for i in [3,4]]==[18,15]
minute_bins=cases['outage']
assert sum(minute_bins)==1826 and minute_bins.index(max(minute_bins))==10 and max(minute_bins)==211
assert [i for i,n in enumerate(minute_bins) if n]==list(range(5,23))
assert f'{100*sum(minute_bins)/18000:.2f}'=='10.14'
notes=cases['notes']
for record in notes:
 scored=[len({w for w in ('决定','最终','结论') if s.find(w)>=0})for s in record[1:4]]
 assert max(range(1,4),key=lambda i:scored[i-1])==record[-1]
assert sum(r[-2]==1 for r in notes)==4 and sum(r[-2]==r[-1] for r in notes)==8
bill=cases['bill']
assert bill['prices']==[12,3,36] and bill['input']==420 and bill['output']==84
print('Verified project counts, 30 incident minutes, 12 extraction samples and 3 Gzip round trips')
for i,flow in enumerate(cases['cache']):
 rng=random.Random(24+i)
 seq=[]
 for n in range(12000):
  local=(n//600%8)*32 if i==1 else 0
  value=local+rng.randrange(24) if rng.random()<0.8 else rng.randrange(256)
  if i==2 and n%300<100:value=156+n%300
  seq.append(value)
 assert seq[:26]==flow['first']
 for j,capacity in enumerate((16,32,64,128)):
  for index in range(3):
   hits=0
   queue=[]
   counts={}
   for x in seq:
    if x in queue:
     hits+=1
     counts[x]+=1
     if index:
      queue.remove(x)
      queue.append(x)
    else:
     if len(queue)==capacity:
      target=min(queue,key=counts.get) if index==2 else queue[0]
      queue.remove(target)
     queue.append(x)
     counts[x]=1
   assert hits==flow['hits'][j][index],(i,j,index,hits)
print('Verified 36 cache hit counts on 3 workloads with 12,000 requests each and 4 capacities')
