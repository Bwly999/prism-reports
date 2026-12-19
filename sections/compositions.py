"""Six visual studies of one data set. SVG scales are in the units in the captions."""
import csv
from collections import Counter
import json
from math import sin, cos, pi, floor, radians
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ICONS = json.loads((ROOT/'assets/icons.json').read_text())
points = json.loads((ROOT/'data/bench.json').read_text())['points']
with (ROOT/'data/raw.csv').open() as source:
    rows = [row for row in csv.DictReader(source) if row['size']=='100000']
before, after, hits = ([int(row[key]) for row in rows] for key in ('flat_ns','ivf8_ns','hits_at_10'))
a,b = (points[-1][key] for key in ('a','b'))

def rank(sample, pct):
    ordered = sorted(sample)
    pos = pct/100*(len(ordered)-1)
    i = floor(pos)
    return (ordered[i]+(ordered[i+1]-ordered[i])*(pos-i))/1e6

# Editorial headlines refer to this specific benchmark. Guard against stale prose.
saving = 100*(1-rank(after,95)/rank(before,95))
assert len(rows)==480 and round(saving,1)==77.8
assert [round(rank(s,95),2) for s in (before,after)]==[5.30,1.18]
assert [round(rank(s,50),2) for s in (before,after)]==[3.84,.75]
assert round(b['qps']/a['qps'],2)==4.86
assert [round(a['qps']),round(b['qps']),round(b['candidates'])]==[244,1186,12507]
assert [i+1 for i,(x,y) in enumerate(zip(before, after)) if x<=y]==[287,436]
assert Counter(hits)=={10:440,9:37,8:2,5:1}

def icon(key):
    return f'<svg class="ic" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICONS[key]}</svg>'

def svg(width,height,body,label='',cls=''):
    info = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return f'<svg class="{cls}" viewBox="0 0 {width} {height}" {info}>{body}</svg>'

def path(d,color='black',width=1,extra=''):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" {extra}/>'

def dot(x,y,r,color):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{color}"/>'

def txt(x,y,t,align='middle',size=15):
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{align}">{t}</text>'

def ribbon(series,x,y):
    return 'M'+'L'.join(f'{x(i):.2f} {y(v):.2f}' for i,v in enumerate(series))

def over(l,r):
    return f'<div class="over"><span>{l}</span><span>{r}</span></div>'

def sparks(key):
    values=[p['b'][key] for p in points]
    line=ribbon(values,lambda i:4+i*12,lambda v:50-44*(v-min(values))/(max(values)-min(values)))
    y=float(line.split()[-1])
    return svg(238,57,f'<path d="{line}V56H4Z" fill="#e9e9e9"/>'+path(line,'#000',2)+dot(232,y,4,'black'),cls='spark')

def silver():
    hero=f'''<div class="metal" aria-hidden="true"><img alt="" src="@@art@@"></div>
    <div class="eyebrow">{icon("Orbit")} VECTOR SEARCH</div>
    <h1>向量检索，<br>快了多少？</h1>
    <p>扫描更少的候选向量，<br>P95 延迟从 <b>5.30</b> 降至 <b>1.18 ms</b>。</p>
    <div class="signature">100,000 向量<i></i>480 次配对查询</div>'''
    numbers=[('p95','P95 延迟','1.18','ms','降低 77.8%'),('qps','吞吐量','1,186','QPS','达到原来的 4.86 倍'),('recall','前十召回率','99.04','%','下降 0.96 个百分点')]
    columns=''.join(f'<div><span>{name}</span><strong>{n}<small>{u}</small></strong><p>{change}</p>{sparks(k)}</div>' for k,name,n,u,change in numbers)
    metrics=f'''<h2>性能一览</h2><div class="columns">{columns}</div>
    <p class="foot">10 万条向量下的分区检索结果。曲线展示 20 档规模的趋势，各自缩放。</p>'''
    bars=''.join(f'<div class="rail"><span>{label}</span><div><i style="width:{v/6*100:.3f}%"></i></div><b>{v:.2f} <small>ms</small></b></div>' for label,v in [('全量检索',a['p95']),('分区检索',b['p95'])])
    compare=f'''<div class="silver-result"><div><h2>尾部延迟</h2><p>10 万条向量 · P95</p></div><strong>{icon("ArrowDownRight")}77.8%</strong></div>
    {bars}<div class="ruler">{''.join(f'<span>{x}</span>' for x in range(7))}</div>
    <p class="foot">两组使用相同的 480 条查询，横轴单位为毫秒。</p>'''
    return hero,metrics,compare

def curve():
    # Plot empirical quantiles on common axes. Neither curve is a time series.
    x=lambda p:50+7.35*(p-10)
    y=lambda value:229-value*26
    art=''
    for j in range(0,9,2):
        art+=path(f'M50 {y(j)}H704','#000',.7,'opacity=".16" stroke-dasharray="3 4"')+txt(34,y(j)+5,j,'end',18)
    for pct in [10,30,50,70,90,99]:
        art+=txt(x(pct),258,f'P{pct}',size=17)
    for data,c,fill in [(before,'#000','#fff'),(after,'#000','#75caff')]:
        line=ribbon([rank(data,p) for p in range(10,100)],lambda i:x(i+10),y)
        art+=f'<path d="{line}V229H50Z" fill="{fill}" opacity=".6"/>'
        art+=path(line,c,2.7,'stroke-dasharray="8 6"' if data is before else '')
        art+=dot(x(95),y(rank(data,95)),5,c)
    return svg(742,270,art,'从 P10 到 P99，同一分位点下分区检索耗时更低。P95 从 5.30 降到 1.18 毫秒。','curve')

def glass():
    hero=f'''<div class="optic" aria-hidden="true"><img alt="" src="@@art@@"></div>
    <div class="glass-label">{icon('Layers3')} 向量检索实验</div>
    <h1>1.18<small>ms</small></h1>
    <h2>只搜索八个分区</h2>
    <p>在 64 个分区中选择最近的 8 个，<br>让 P95 延迟降低 77.8%。</p>'''
    vals=[('Timer','延迟 · P95','1.18','ms','基线 5.30 ms'),('Database','平均候选数','12,507','','约占全量 12.5%'),('Focus','前十召回率','99.04','%','目标 ≥ 99%')]
    tiles=''.join(f'<div>{icon(i)}<span>{l}</span><strong>{v}<small>{u}</small></strong><p>{n}</p></div>' for i,l,v,u,n in vals)
    metrics=f'''<h2>分区检索的三项读数</h2><div class="orb"></div><div class="tiles">{tiles}</div>'''
    compare=f'''<div class="glass-chart"><h2>延迟分布<span>毫秒</span></h2>
    <div class="curvek"><span>全量</span><span>分区</span></div>{curve()}</div>
    <div class="glass-diff"><p>P95 降低</p><strong>77.8<small>%</small></strong>
    <p>5.30 → 1.18 ms</p><hr><p>同一批查询，按耗时分别排序后比较分位数。</p></div>'''
    return hero,metrics,compare

def scale_chart():
    x=lambda i:56+i*21.8
    y=lambda v:237-v*37
    art=''
    for v in [0,2,4,6]:
        art+=path(f'M56 {y(v)}H474','#aaa',.8)+txt(40,y(v)+6,v,'end',16)
    for i,t in [(0,'0.5'),(5,'3'),(9,'5'),(13,'7'),(19,'10 万')]:
        art+=txt(x(i),263,t,size=16)
    for name,col,caption in [('a','#000','全量'),('b','#da644b','分区')]:
        values=[p[name]['p95'] for p in points]
        art+=path(ribbon(values,x,y),col,2.4)
        art+=''.join(dot(x(i),y(v),3.4,col) for i,v in enumerate(values))
        art+=txt(484,y(values[-1])+6,caption,'start',16)
    return svg(531,275,art,'20 档数据规模下的 P95 毫秒值。10 万条时全量为 5.30，分区为 1.18。')

def whiskers():
    x=lambda v:110+v*94
    art=''
    for j in range(7):
        art+=path(f'M{x(j)} 10V162','#ddd',1)+txt(x(j),190,j,size=18)
    for ds,y,c,l in [(before,49,'#eee','全量'),(after,120,'#ffbd9d','分区')]:
        lo,q1,med,q3,hi=[x(rank(ds,v))for v in [10,25,50,75,90]]
        art+=txt(88,y+7,l,'end',20)
        art+=path(f'M{lo} {y}H{hi}M{lo} {y-12}v24M{hi} {y-12}v24','#333',1.6)
        art+=f'<rect x="{q1}" y="{y-18}" width="{q3-q1}" height="36" fill="{c}" stroke="#000" stroke-width="1.6"/>'
        art+=path(f'M{med} {y-18}v36','#000',3)
        art+=txt(hi+20,y+7,f'{rank(ds,50):.2f}','start',21)
    return svg(720,203,art,'中位耗时由 3.84 毫秒降至 0.75 毫秒。箱体为四分位距，须线为 P10 至 P90。')

def journal():
    hero=over('EXPERIMENTAL NOTES','VOL. 01　 /　检索系统')+f'''
    <div class="abstract"><div><b>研究简报　—　01</b><h1>向量检索的<br>速度与代价</h1>
    <p>对照全量扫描，分区检索的 P95 延迟降低 77.8%，前十召回率下降 0.96 个百分点。</p></div>
    <figure>{scale_chart()}<figcaption>图 1　数据规模与 P95 延迟（ms）</figcaption></figure></div>'''
    comparisons=[('P95 延迟 / ms','5.30','1.18','−77.8%'),('吞吐量 / QPS','244','1,186','×4.86'),('前十召回率','100%','99.04%','−0.96 pp'),('平均候选数','100,000','12,507','−87.5%')]
    lines=''.join(f'<tr><th>{l}</th><td>{x}</td><td>{y}</td><td>{d}</td></tr>' for l,x,y,d in comparisons)
    metrics=f'''<h2><i>表 1</i>检索性能与精度</h2>
    <table><thead><tr><th>指标</th><th>全量检索</th><th>分区检索</th><th>变化</th></tr></thead><tbody>{lines}</tbody></table>
    <p>注　每组 480 次查询。pp 表示百分点。</p>'''
    compare=f'''<h2><i>图 2</i>耗时中位数的变化</h2><div class="whiskers">
    <figure>{whiskers()}<figcaption>耗时 / ms　·　箱内竖线和右侧数字均表示中位数</figcaption></figure>
    <div><b>3.84 → 0.75</b><p>分区检索的耗时更加集中。箱体覆盖中间 50% 的观测，须线两端分别为 P10 和 P90。</p></div></div>'''
    return hero,metrics,compare

def press():
    dots=''.join(dot(7+i%24*16,7+i//24*16,5.9 if n<10 else 5.3,'#ff8869' if n<10 else '#b4d7d1') for i,n in enumerate(hits))
    grid=svg(382,318,dots,'每点为一次查询，按查询序号排列。橙色 40 个点代表至少漏掉一个近邻。')
    hero=f'''<div><div class="tag"><i></i> 数据特写　/　向量检索</div>
    <h1>召回率 <em>99.04%</em><br>就够了吗？</h1>
    <p>在 480 次查询中，<br>有 <b>40 次</b> 未能找全前十名。</p></div>
    <figure>{grid}<figcaption><span>全部找到　440</span><span>有遗漏　40</span></figcaption></figure>'''
    # Group by missed items per query. Every symbol represents an affected query.
    slots=''
    for n in (1,2,5):
        count=hits.count(10-n)
        cells=''.join('<i></i>' for _ in range(count))
        slots+=f'<div><b>漏 {n} 个</b><span>{cells}</span><b>{count} 次</b></div>'
    metrics=f'''<div><div class="tag"><i></i> 合计漏检</div>
    <strong>46<small>条</small></strong><p>40 次查询受影响。<br>其中一次少了五个结果。</p></div>
    <div class="groups"><h2>每次查询漏掉几个结果？</h2>{slots}<p>每个方块代表一次受影响的查询。</p></div>'''
    # Pairing by query, not ranked times. Compare two outliers to the other 478 observations.
    ticks=''
    for i,(x,y) in enumerate(zip(before,after)):
        row,col=divmod(i,120)
        ticks+=path(f'M{4+col*8} {4+row*38}v29','#b3dfd5' if x>y else '#ff6141',5.6)
    chart=svg(960,152,ticks,'480 次查询按序排列，只有第 287、436 次查询在改动后更慢。')
    compare=f'''<div class="story-head"><h2>改动后，<br>多少次查询变快了？</h2><strong>478<small>/ 480</small></strong></div>
    <figure>{chart}<figcaption><span>更快　478</span><span>更慢　2</span></figcaption></figure>
    <p>每行 120 次查询。只有第 287 和 436 次查询变慢。</p>'''
    return hero,metrics,compare

def grid():
    arrows=svg(380,380,''.join(path(f'M{30+i*76} 50v{300-i*76}h{300-i*76}','black',40) for i in range(4)),cls='rays')
    hero=f'''{over("VECTOR INDEX","N° 01")}{arrows}
    <div class="headline"><h1>77.8<small>%</small></h1><b>检索延迟降幅</b></div>
    <div class="base"><span>P95　/　毫秒</span><b>5.30 → 1.18</b></div>'''
    labels=[('延迟','P95','1.18','ms'),('吞吐量','每秒查询','1,186','QPS'),('召回率','Top 10','99.04','%')]
    metrics='<div class="index-head">IVF<em>性能<br>索引</em></div><div class="indexes">'+''.join(
        f'<div><span>0{i+1}</span><b>{l}<small>{info}</small></b><strong>{v}<small>{unit}</small></strong></div>' for i,(l,info,v,unit) in enumerate(labels))+'</div>'
    compare=f'''<div class="swiss-top"><h2>吞吐量<br>全量与分区</h2><strong>4.86<small>×</small></strong></div>
    <div class="swiss-bar"><div style="width:{a['qps']/b['qps']*100}%"></div><b>244</b></div>
    <div class="swiss-bar improved"><div></div><b>1,186</b></div>
    <div class="base"><span>上 · 全量　 下 · 分区</span><span>每秒查询数 / QPS</span></div>'''
    return hero,metrics,compare

def landscape():
    # A decorative etched landscape, kept out of the chart's reading order.
    layers=dot(735,148,98,'#ff9878')
    for j in range(5):
        def horizon(x):
            y=186+41*j+44*sin(x*.0064+j*.9)+26*cos(x*.008+j*2)+12*cos(x*.021+j)+2.2*sin(x*.087+j)
            return y+max(0,560-x)*.38
        coords=[(x,round(horizon(x),1))for x in range(0,1001,5)]
        base='M'+' '.join(f'{x},{y}' for x,y in coords)
        layers+=f'<path fill="#fff9ef" d="{base}V490H0Z"/>'
        thickness=.85+.3*j
        color=['#eed0b3','#eec09c','#e8a887','#d6a18b','#111'][j]
        layers+=f'<defs><path id="ridge{j}" d="{base}" fill="none" stroke="{color}" stroke-width="{thickness}"/></defs>'
        layers+=''.join(f'<use href="#ridge{j}" y="{round(r*(5.7-.36*j),1)}"/>' for r in range(56))
    for x,y,k in [(540,109,1),(570,85,.63),(612,120,.72)]:
        layers+=f'<path transform="translate({x} {y}) scale({k})" d="M-16 -5Q-3 -5 0 0Q4 -9 18 -10Q6 -6 1 4Q-5 -2 -16 -5"/>'
    return svg(1000,460,layers,cls='mountains')

def ink():
    hero=f'''{landscape()}<div class="edition"><i>检索<br>小记</i>实验随笔　/　第一辑</div>
    <h1>只搜八分之一</h1><p>六十四个分区，取最近的八个。<br>平均扫描约 1.25 万条向量。</p>'''
    spokes=''
    for i in range(64):
        theta=radians((i+.5)*360/64)
        xy=lambda r:f'{180+r*sin(theta):.2f},{180-r*cos(theta):.2f}'
        spokes+=path(f'M{xy(105)}L{xy(171 if i<8 else 158)}','#ff815d' if i<8 else '#d4c8b7',7 if i<8 else 4)
    fan=svg(360,360,spokes+txt(180,183,'8 / 64',size=46)+txt(180,222,'所选分区',size=20),'64 个分区中选择 8 个')
    metrics=f'''<figure>{fan}</figure><div><div class="chop">壹　/　检索范围</div>
    <h2>每次要看多少条？</h2><strong>12,507<small>条</small></strong>
    <p>这是 480 次查询的平均候选数。<br>在全部候选中，约占 12.5%。</p></div>'''
    circles=''
    for value,title in [(100000,'全量扫描'),(b['candidates'],'分区检索')]:
        r=(value/100000)**.5*110
        fill='#ecdfca' if value==100000 else '#ff9c78'
        lines=dot(120,119,r,fill)+''.join(path(f'M{120-(r*r-h*h)**.5:.1f} {119+h}H{120+(r*r-h*h)**.5:.1f}','#fff9f0',1.45) for h in range(-int(r)+1,int(r),4))
        circles+=f'<figure>{svg(240,238,lines)}<figcaption>{title}<b>{value:,.0f}</b></figcaption></figure>'
    compare=f'''<div><div class="chop">贰　/　前后对照</div><h2>平均少扫<br>约八万七千条</h2><p>圆的面积表示平均候选数。<br>前十召回率降至 99.04%。</p></div>
    <div class="disks">{circles}</div>'''
    return hero,metrics,compare
