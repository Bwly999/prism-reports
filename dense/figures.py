"""Measured data and inline vector graphics for the five Dense reports."""
from pathlib import Path
import base64, csv, json, math
import numpy as np

DIR = Path(__file__).resolve().parent
ROOT = DIR.parent
OUT = ROOT / 'build/dense'
OUT.mkdir(exist_ok=True, parents=True)
DB=json.loads((ROOT/'data/bench.json').read_text())
ICONS=json.loads((ROOT/'assets/icons.json').read_text())
with (ROOT/'data/raw.csv').open() as f:
    raw=list(csv.DictReader(f))
A,B,H,C=[np.array([int(r[k]) for r in raw]).reshape(20,480)
         for k in ('flat_ns','ivf8_ns','hits_at_10','candidates')]
A,B=A/1e6,B/1e6
a,b,h=A[-1],B[-1],H[-1]
points,sweep,traces=DB['points'],DB['sweep'],DB['traces']
pa,pb=np.percentile(A,95,axis=1),np.percentile(B,95,axis=1)
gain=(1-pb/pa)*100
rec=H.mean(axis=1)*10
faster=(A>B).sum(axis=1)
miss=(10-H).sum(axis=1)
impact=(H<10).sum(axis=1)
assert len(raw)==9600 and sum(miss[-1:])==46 and (faster[-1],impact[-1])==(478,40)
assert np.allclose(rec,[p['b']['recall'] for p in points])
assert all(s['misses']==sum(DB['ranks'][s['probes']:]) for s in sweep)

def uri(path,mime='image/webp'):
    return 'data:'+mime+';base64,'+base64.b64encode((ROOT/path).read_bytes()).decode()

def ic(name,size=16):
    return f'<svg class="ic" aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>'

def fig(w,height,content,label,cls=''):
    return f'<svg class="chart {cls}" viewBox="0 0 {w} {height}" role="img" aria-label="{label}" xmlns="http://www.w3.org/2000/svg">{content}</svg>'

def line(x,y,X,Y,c='#dfdfdf',width=1,dash=''):
    return f'<path d="M{x:.2f} {y:.2f} L{X:.2f} {Y:.2f}" fill="none" stroke="{c}" stroke-width="{width}" stroke-dasharray="{dash or "none"}"/>'

def text(x,y,v,anchor='middle',size=13,c='#595959',wt=470):
    return f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" font-size="{size}" font-weight="{wt}" fill="{c}">{v}</text>'

def dot(x,y,r,c,s='#fff',sw=1.5):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{c}" stroke="{s}" stroke-width="{sw}"/>'

def path(coords,c,width=2,fill='none',tail='',attr=''):
    d='L'.join(f'{x:.2f} {y:.2f}' for x,y in coords)
    return f'<path d="M{d}{tail}" fill="{fill}" stroke="{c}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" {attr}/>'

def spark(data):
    x=lambda i:3+80*i/(len(data)-1)
    y=lambda v:28-(v-min(data))/(max(data)-min(data) or 1)*23
    pts=[(x(i),y(v)) for i,v in enumerate(data)]
    s=path(pts,'none',0,'var(--pale)','V32H3Z')+path(pts,'var(--ink)',1.6)
    return fig(88,34,s+dot(*pts[-1],3.4,'var(--ink)'), '各档读数趋势','spark')

def wave(key):
    # An abstract ribbon on the comparison cover, not used as a chart.
    s=''
    for i in range(68):
        t=i/67
        c=f'hsl({216+t*53:.1f} 88% {60+t*16:.2f}%)'
        s+=f'<path d="M1 {153-97*t:.2f} C95 {138+81*t:.2f} 115 {-136+238*t:.2f} 218 {116-43*t:.2f} S340 {223-225*t:.2f} 449 {52+67*t:.2f}" stroke="{c}" fill="none" opacity=".74" stroke-width="1.05"/>'
    return fig(450,210,s,'两组曲线交叠的封面插画')

def matrix_art():
    # Exploded partitions. Positions are actual centre IDs from query 003.
    q=traces[0]['group'][:8]
    s=''
    for level in [0,1,2]:
        x,y=202,151-51*level
        s+=f'<path d="M{x-152} {y}l152 62 152 -62v7l-152 62 -152 -62Z" fill="{["#aec2be","#81d8bd","#75dbc3"][level]}"/>'
        s+=f'<path d="M{x-152} {y}l152 62 152 -62 -152 -62Z" fill="{["#f0f5f3","#c9fff1","#ecfff8"][level]}" stroke="#a4cabe" fill-opacity=".88"/>'
        for i in range(64):
            u=x+17.6*(i%8-i//8)
            v=y+7.15*(i%8+i//8-7)
            if i in q:
                s+=f'<path d="M{u} {v-6.2}l15 6.2 -15 6.2 -15 -6.2Z" fill="#37c6a1" stroke="#0ba681"/>'
                if level!=2:s+=line(u,v,u,v-51,'#179973',1,'3 3')
            else:s+=dot(u,v,1.6,'#8bad9f','none')
    return fig(405,240,f'<g transform="translate(0 16)">{s}</g>','八个分区在三层索引中的位置示意')

def cover_art(key):
    if key=='compare':return wave(key)
    if key=='tech':return matrix_art()
    source={'pr':'dense/wave.webp','issue':'charts/matrix.webp','lab':'charts/plume.webp'}[key]
    alt={'pr':'全量检索在 20 档规模下的延迟走势雕塑','issue':'查询 003 选中的 8 个分区','lab':'480 条计时的环形数据雕塑'}[key]
    return f'<img alt="{alt}" src="{uri(source)}">'

def lines(kind='delay'):
    w=490
    x=lambda i:47+420*i/19
    is_recall=kind=='recall'
    low,high,step=(92,100,2) if is_recall else (0,6,2)
    y=lambda v:174-151*(v-low)/(high-low)
    s=''
    for v in range(low,high+1,step):
        s+=line(47,y(v),467,y(v),'#dedede',1,'3 4')+text(36,y(v)+4,str(v)+('%' if is_recall else ''),'end')
    for i in (0,3,7,11,15,19):
        s+=text(x(i),198,f'{(i+1)/2:g}'+(' 万' if i==19 else ''))
    if is_recall:
        s+=line(47,y(99),467,y(99),'#101010',1.2,'5 5')+text(51,y(99)-5,'目标 99%','start',12,'#111',600)
    for dataset,tone in ([(rec,'var(--ink)')] if is_recall else [(pa,'#949494'),(pb,'var(--ink)')]):
        pts=[(x(i),y(v)) for i,v in enumerate(dataset)]
        if tone!='#949494':s+=path(pts,'none',0,'var(--wash)','V174H47Z')
        s+=path(pts,tone,2.65,attr='stroke-dasharray="5 5"' if tone=='#949494' else '')
        for i in range(20):
            s+=dot(*pts[i],4.8 if i==19 or (i==16 and is_recall) else 2.25,tone,'white',1 if i in (16,19) else .4)
    if not is_recall:
        for vals in (pa,pb):s+=text(457,y(vals[-1])-9,f'{vals[-1]:.2f}','end',15,'#111',650)
    if is_recall:
        s+=line(x(16),y(99)+7,x(16),73,'#555',1,'3 3')+text(x(16),93,'8.5 万首次达标','middle',14,'#111',600)
    return fig(w,208,s,'20 档规模的前十名召回率' if is_recall else '20 档规模的 P95 延迟，灰线全量，彩线分区','scaleplot')

def dumbbells():
    s=''
    x=lambda t:70+t*43
    for i in (0,2,4,6,8):
        s+=line(x(i),21,x(i),207,'#ddd',1,'3 3')+text(x(i),14,f'{i} ms' if i==8 else i)
    for j,q in enumerate([5,25,50,75,90,95,99]):
        y=35+j*27
        u,v=[np.percentile(t,q) for t in (a,b)]
        s+=text(2,y+5,f'P{q}','start',14,'black',580)+line(x(v),y,x(u),y,'var(--tint)',5)
        for val,c in [(v,'var(--ink)'),(u,'#989898')]:
            s+=dot(x(val),y,5.5,c)
        s+=text(x(u)+11,y+5,f'{u:.2f}','start',13,'#303030')+text(x(v)-10,y+5,f'{v:.2f}','end',13,'#111',600)
    return fig(460,217,s,'七个耗时分位点。分区检索的读数全部更低。')

def scatter():
    x=lambda v:44+398*math.log2(v/.5)/6
    y=lambda v:194-171*math.log2(v/.5)/6
    s=''
    for t in [0.5,1,2,4,8,16,32]:
        s+=line(x(t),23,x(t),194,'#e3e3e3',1,'3 4')+line(44,y(t),442,y(t),'#e3e3e3',1,'3 4')
        s+=text(x(t),215,t)+text(34,y(t)+5,t,'end')
    s+=line(x(.5),y(.5),x(32),y(32),'#222',1.1,'5 3')
    s+=text(44,12,'实验后 / ms','start',12)+text(442,236,'实验前 / ms','end',12)
    s+=text(75,49,'更慢','start',14,'#111',600)+text(403,169,'更快','end',14,'#111',600)
    for j,(av,bv) in enumerate(zip(a,b)):
        if av>=bv:s+=f'<circle cx="{x(av):.2f}" cy="{y(bv):.2f}" r="2.5" fill="var(--ink)" fill-opacity=".38"/>'
    for j in [287,436]:
        X,Y=x(a[j-1]),y(b[j-1])
        xx,yy=(X-55,Y+8) if j==287 else (X-24,Y-26)
        s+=line(X,Y,xx+4,yy,'#ff8044',1.2)+dot(X,Y,5,'#ff824a')+text(xx,yy+4,'#'+str(j),'end',14,'#000',620)
    return fig(470,239,s,'同一查询前后耗时散点图，双轴对数刻度。有两个点位于等时线上方。')

def trace_grid():
    s=''
    for ix,row in enumerate(traces):
        numbers=[r[2] for r in row['neighbors']]
        cells=''.join(f'<div class="{"lost" if n>8 else "kept"}">{ic("X" if n>8 else "Check",14)}<b>{n}</b></div>' for n in numbers)
        s+=f'<div class="rankrow" data-q="{row["id"]}"><b>#{row["id"]:03d}</b>{cells}<strong>{sum(n<=8 for n in numbers)}/10</strong></div>'
    return '<div class="rankgrid"><div class="rankrow ranknum"><span>查询</span>'+''.join(f'<span>{n}</span>'for n in range(1,11))+'<span>命中</span></div>'+s+'</div>'

def dot_map():
    data=''.join(f'<i class="hit{t}" title="#{i:03d} · 命中 {t}/10"></i>'for i,t in enumerate(h,1))
    return f'<div class="dots" role="img" aria-label="按查询号排列，每格一次查询，440 次全部命中，40 次出现漏检">{data}</div>'

def route(key):
    # All the links in this rank-flow chart correspond to target rows from trace 003.
    s=''
    for i,u in enumerate(traces[0]['neighbors']):
        n=u[2];x=24+i*46
        end=116 if n<=8 else 349
        shift=16*(sum((w[2]<=8)==(n<=8) for w in traces[0]['neighbors'][:i])-2)
        c='#b9c4c5' if n<=8 else '#ffa365'
        s+=f'<path d="M{x} 47 C{x} 104 {end+shift} 69 {end+shift} 130" stroke="{c}" opacity=".74" fill="none" stroke-width="9"/>'
        s+=text(x,15,f'{i+1:02d}',size=12)+text(x,38,n,size=16,c='#111',wt=640)
    for X,t,c in [(116,'保留 5 条','#ecf2f2'),(349,'排除 5 条','#ffe6cf')]:
        s+=f'<rect x="{X-77}" y="126" rx="7" width="154" height="34" fill="{c}"/>'+text(X,148,t,size=15,c='#111',wt=650)
    return fig(464,166,s,'查询 003 的前十名中，有五个结果在分区选择时被排除。')

def bootstrap():
    rng=np.random.default_rng(247)
    for i in [3,7,11,15,19]:
        idx=rng.integers(0,480,(3000,480))
        l,r=np.percentile(100*(1-np.percentile(B[i][idx],95,axis=1)/np.percentile(A[i][idx],95,axis=1)),[2.5,97.5])
        yield ((i+1)//2,l,gain[i],r)

intervals=list(bootstrap())
