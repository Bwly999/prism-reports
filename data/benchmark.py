"""Sequential CPU lookup study. Run in this directory. No requests to a remote service."""
import os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
from time import perf_counter_ns
import numpy as np,json,platform,csv
from pathlib import Path
from datetime import datetime,timezone
here=Path(__file__).resolve().parent
def norm(x):return x/np.linalg.norm(x,axis=1,keepdims=True)
def make_data():
    rng=np.random.default_rng(2026)
    prototypes=norm(rng.standard_normal((64,128),dtype=np.float32))
    def make(n):
        labels=rng.integers(len(prototypes),size=n)
        return norm(prototypes[labels]+.17*rng.standard_normal((n,128),dtype=np.float32))
    return prototypes, make(100000),make(504)
def index(data,prototypes):
    labels=np.concatenate([np.argmax(row@prototypes.T,axis=1) for row in np.array_split(data,20)])
    ids=[np.flatnonzero(labels==g) for g in range(len(prototypes))]
    return [(data[i],i) for i in ids],labels
def topk(v): return np.argpartition(v,-10)[-10:]
def flat(q,values):return topk(values@q)
def ivf(q,centers,blocks,probes):
    chosen=np.argsort(centers@q)[-probes:]
    scores=np.concatenate([blocks[i][0]@q for i in chosen])
    ids=np.concatenate([blocks[i][1] for i in chosen])
    return ids[topk(scores)],len(ids)
def stats(t):
    return dict(p95=round(float(np.percentile(t,95))/1e6,5),p50=round(float(np.percentile(t,50))/1e6,5),qps=round(1e9/float(np.mean(t)),2))
def main():
    ct,data,allq=make_data()
    blocks,labels=index(data,ct)
    queries=allq[24:]
    n=len(queries)
    info=dict(date=datetime.now(timezone.utc).date().isoformat(),queries=n,python=platform.python_version(),numpy=np.__version__,clock='perf_counter_ns',points=[],sweep=[],traces=[])
    with (here/'raw.csv').open('w') as raw:
        writer=csv.writer(raw)
        writer.writerow(['size','query','flat_ns','ivf8_ns','hits_at_10','candidates'])
        for size in range(5000,100001,5000):
            part=data[:size]
            slices=[]
            for x,ids in blocks:
                m=np.searchsorted(ids,size)
                slices.append((x[:m],ids[:m]))
            for q in allq[:24]:flat(q,part);ivf(q,ct,slices,8)
            ta,tb,h,c=[],[],[],[]
            for j,q in enumerate(queries):
                if j%2==0:
                    start=perf_counter_ns();a=flat(q,part);dt1=perf_counter_ns()-start
                start=perf_counter_ns();b,k=ivf(q,ct,slices,8);dt2=perf_counter_ns()-start
                if j%2==1:
                    start=perf_counter_ns();a=flat(q,part);dt1=perf_counter_ns()-start
                hits=len(set(a)&set(b))
                writer.writerow((size,j+1,dt1,dt2,hits,k))
                ta.append(dt1);tb.append(dt2);h.append(hits);c.append(k)
            pt=dict(size=size,a={**stats(ta),'recall':100,'candidates':size},b={**stats(tb),'recall':sum(h)*10/n,'candidates':round(float(np.mean(c)),3)})
            print(size,pt['a']['p95'],pt['b']['p95'],pt['b']['recall'],flush=True)
            info['points'].append(pt)
    ground=[flat(q,data) for q in queries]
    ranks=[]
    for i,(a,q) in enumerate(zip(ground,queries)):
        sims=ct@q
        order=np.argsort(sims)[::-1]
        orderRank=np.argsort(order)+1
        hitRanks=orderRank[labels[a]]
        ranks.extend(hitRanks.tolist())
        if (hitRanks>8).sum()>=2 and len(info['traces'])<12:
            best=a[np.argsort(data[a]@q)[::-1]]
            info['traces'].append({'id':i+1,'group':order.tolist(),'similarity':sims[order].tolist(),'neighbors':[
                [int(x),int(labels[x]),int(orderRank[labels[x]]),round(float(data[x]@q),6)] for x in best]})
    info['ranks']=np.bincount(ranks,minlength=65)[1:].tolist()
    for count in [1,2,4,8,12,16,24,32,48,64]:
        elapsed=[];candidates=[];hits=[];errors=[]
        for q in allq[:24]:ivf(q,ct,blocks,count)
        for q,a in zip(queries,ground):
            start=perf_counter_ns();b,k=ivf(q,ct,blocks,count);dt=perf_counter_ns()-start
            elapsed.append(dt);candidates.append(k);hits.append(len(set(a)&set(b)))
            errors.append(10-hits[-1])
        row=dict(probes=count,**stats(elapsed),candidates=round(float(np.mean(candidates)),3),recall=sum(hits)*10/n,misses=sum(errors),affected=sum(e>0 for e in errors))
        assert row['misses']==sum(info['ranks'][count:])
        info['sweep'].append(row)
    print(info['sweep'])
    print('Traces',len(info['traces']))
    (here/'bench.json').write_text(json.dumps(info,ensure_ascii=False,indent=2))
if __name__=='__main__':main()

