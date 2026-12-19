"""Editorial layouts. Web and paper share measurements, not a screenshot."""
import re
from figures import *
keys=['pr','issue','lab','compare','tech']
names=['PR 报告','问题分析','实验报告','前后对比','技术分析']
icons=['GitPullRequest','ScanSearch','FlaskConical','Columns2','Cpu']
logo=(ROOT/'src/index.html').read_text().split('title="Prism 首页">')[1].split('</button>')[0]
HEAD={
 'pr':('PR #128','性能优化','两项目标达成','向量检索性能优化','每次查询只搜最相关的 8 个分区，P95 延迟从 <b>5.30 ms</b> 降到 <b>1.18 ms</b>。<br>前十名召回率达标，余量仅有 0.04 个百分点。','10 万条向量','480 次配对','64 个分区'),
 'issue':('RCA–008','漏检分析','原因已定位','高召回率背后的漏检','召回率达到 <b>99.04%</b>，仍有 <b>1/12</b> 的查询没能找全前十名。<br>漏掉的 46 条结果，全部在候选打分前就被排除了。','每次取前 10 条','480 次查询','搜索 8 个分区'),
 'lab':('EXP–024','规模实验','条件成立','多大规模下，检索又快又准？','固定搜索 8 个分区。20 档中，P95 延迟都至少减半，<br>只有 <b>8.5 万至 10 万</b> 的 4 档同时达到 99% 的召回目标。','128 维向量','9,600 组配对','20 档规模'),
 'compare':('EXP–024','配对分析','同批对照','检索提速，谁反而等得更久？','P95 延迟下降 <b>77.8%</b>，480 次查询中有 <b>478 次</b> 更快。<br>两次变慢的查询都找全了结果，最长多等了 1.61 ms。','10 万条向量','480 次配对','全量与分区检索'),
 'tech':('TECH–016','索引选型','三档可选','IVF 索引该搜多少个分区？','召回率至少 99%、P95 延迟不超过 2 ms 时，优先选 <b>8 个分区</b>。<br>若要减少漏检，可试 12 个。16 个只剩 0.012 ms 的延迟余量。','10 万条向量','480 次查询','10 档独立复测'),
}
def header(k,paper):
    code,label,status,title,lead,*tags=HEAD[k]
    idx=keys.index(k)
    tags=''.join('<span>'+ic(i,14)+t+'</span>' for i,t in zip(['Database','Activity','Layers'],tags))
    brand=(f'<div class="paperhead"><div class="logo">{logo}<em>Dense</em></div><b>{names[idx]}</b><span>{code}</span></div>' if paper else '')
    if paper:
        title,lead={
          'pr':('向量检索性能优化','在 10 万条向量上，P95 从 <b>5.30 ms</b> 降至 <b>1.18 ms</b>。召回率比门槛高 0.04 个百分点。'),
          'issue':('召回率 99.04%，<br>为何还会漏检？','每次取前十名。4,800 个目标中漏了 46 个，分散在 40 次查询里。平均 <b>每 12 次查询就有 1 次</b> 没找全。'),
          'lab':('多大规模下，<br>检索又快又准？','固定搜 8 个分区，20 档的 P95 都至少减半。仅 <b>8.5 万至 10 万</b> 的最后四档同时达到 99% 召回率。'),
          'compare':('检索提速，<br>谁反而等得更久？','480 次查询有 478 次更快。变慢的两次都找全了结果，最长多等了 <b>1.61 ms</b>。'),
          'tech':('IVF 索引该搜<br>多少个分区？','要求召回率 ≥ 99%、P95 ≤ 2 ms。十档实测中有三档达标，优先选最快的 <b>8 个分区</b>。')
        }[k]
    elif k=='tech':
        title='IVF 索引该搜<span class="together">多少个分区？</span>'
    elif k=='lab':
        title='多大规模下，<span class="together">检索又快又准？</span>'
    elif k=='compare':
        title='检索提速，<span class="together">谁反而等得更久？</span>'
    cap={'pr':'20 档规模 · 全量检索 P95','issue':'#003 · 选中 8 / 64 个分区','lab':'计时样本 · 120 组切片','compare':'Flat　/　IVF','tech':'IVF–Flat　/　64 分区'}[k]
    return brand+f'''<header class="hero"><div class="heading"><div class="eyebrow"><strong>{code}</strong><i></i>{label}<span class="state">{status}</span></div>
    <h1>{title}</h1></div><div class="art"><div class="glyph">{cover_art(k)}</div><span>{cap}</span></div>
    <p class="lead">{lead}</p><div class="meta">{tags}</div></header>'''

def block(num,title,content,hint='',cl=''):
    return f'<section class="block {cl}"><div class="blockhead"><span class="num">{num:02}</span><h2>{title}</h2><small>{hint}</small></div>{content}</section>'

def pair(left,right,size=''):
    return f'<div class="spread {size}">{left}{right}</div>'

def note(v):return f'<p class="note">{v}</p>'
def small(v):return f'<div class="caption">{v}</div>'
def tag(t,ok=True):
    return f'<span class="badge {"pass" if ok else "warn"}">{t}</span>'
def table(labels,rows,high=(),cls=''):
    body=''.join('<tr'+(' class="highlight"' if j in high else '')+'>'+''.join(f'<td>{e}</td>'for e in row)+'</tr>' for j,row in enumerate(rows))
    return f'<table class="{cls}"><thead><tr>'+''.join(f'<th>{x}</th>' for x in labels)+'</tr></thead><tbody>'+body+'</tbody></table>'

def notes(items,cl=''):
    return f'<div class="notes {cl}">'+''.join(f'<div><b>{name}</b><p>{p}</p></div>'for name,p in items)+'</div>'

def stats(k,paper):
    data={
    'pr': [('P95 延迟降幅','77.8','%','目标 ≥ 50%',gain),('每秒查询数','1,186','','原来的 4.86 倍',1/B.mean(axis=1)),('前十名召回率','99.04','%','4,754 / 4,800 条',rec),('平均候选数','12,507','','扫描量减少 87.5%',C.mean(axis=1))],
    'issue':[('漏检条数','46','条','目标共 4,800 条',None),('受影响比例','8.33','%','40 / 480 次查询',None),('多条漏检','3','次','合计漏掉 9 条',None),('最少命中','5','/ 10','查询 #003',None)],
    'lab':[('两项都达标','4','/ 20','固定搜索 8 个分区',None),('最高降幅','81.8','%','规模 6.5 万条',gain),('首次达标','8.5','万','召回率恰好 99%',rec),('最大规模漏检','46','条','仍有 40 次受影响',miss)],
    'compare':[('P95 延迟','1.18','ms','原为 5.30 ms',None),('耗时至少减半','476','次','占全部 99.17%',None),('节省时间中位数','3.06','ms','按查询逐对相减',None),('超出 2 ms','5','次','其中 2 次变慢',None)],
    'tech':[('推荐搜索范围','8','/ 64','访问 12.5% 的分区',None),('P95 延迟','1.147','ms','距上限 0.853 ms',None),('前十名召回率','99.04','%','仍漏 46 条结果',None),('平均候选数','12,507','','全库 100,000 条',None)]
    }[k]
    if paper:
        data={
        'pr':[('P95 降幅','77.8','%','目标 ≥ 50%'),('召回率','99.04','%','目标 ≥ 99%'),('更快的查询','478','次','共 480 次')],
        'issue':[('受影响比例','8.33','%','40 / 480 次'),('漏掉一条','37','次','共漏 37 条'),('漏掉多条','3','次','共漏 9 条')],
        'lab':[('两项都达标','4','/ 20','每档 480 次'),('最高降幅','81.8','%','规模 6.5 万条'),('首次达标','8.5','万','找回 4,752 条')],
        'compare':[('P95 降幅','77.8','%','5.30 → 1.18 ms'),('至少减半','476','次','占全部 99.17%'),('超出 2 ms','5','次','其中 2 次变慢')],
        'tech':[('前十名召回率','99.04','%','仍漏 46 条'),('P95 延迟','1.147','ms','余量 0.853 ms'),('平均候选数','12,507','','全库 10 万条')]
        }[k]
        data=[(*row,None) for row in data]
    return '<div class="facts">'+''.join(f'<div><div class="kname">{name}</div><strong>{v}<small>{unit}</small></strong><span>{detail}</span>{spark(vals) if vals is not None else ""}</div>'for name,v,unit,detail,vals in data)+'</div>'

def legend():
    return '<div class="legend"><span>实验前 · 全量</span><span>实验后 · 分区</span><small>延迟 / ms</small></div>'

def sweep_table(counts,mode='issue',paper=False):
    s=[r for r in sweep if r['probes'] in counts]
    labels=['分区数','漏检 / 条','影响 / 次','召回率','P95 / ms']
    rows=[]
    wide=mode=='tech' and not paper
    for t in s:
        q=t['probes']
        r=[f'<b>{q}</b>',t['misses'],t['affected'],f'{t["recall"]:.2f}%',f'{t["p95"]:.3f}']
        if mode=='tech':
            if wide:r.extend([f'{t["candidates"]:,.0f}',f'{t["qps"]:,.0f}'])
            r.append(tag('达标') if 8<=q<=16 else ('召回低' if q<8 else '超时'))
        rows.append(r)
    if wide:labels+=['平均候选','每秒查询']
    if mode=='tech':labels+=['判定']
    return table(labels,rows,[j for j,t in enumerate(s) if 8<=t['probes']<=16],'sweep')

def summary_table():
    rows=[]
    for label,u,v,unit,lower in [
      ('P50 延迟',np.median(a),np.median(b),'ms',True),('P95 延迟',pa[-1],pb[-1],'ms',True),
      ('P99 延迟',np.percentile(a,99),np.percentile(b,99),'ms',True),
      ('每秒查询数',1000/a.mean(),1000/b.mean(),'',False),
      ('平均候选数',100000,C[-1].mean(),'',True),('前十名召回率',100,rec[-1],'%',False)]:
        fmt=',.2f' if unit else ',.0f'
        dif='−0.96 pp' if unit=='%' else ('−' if lower else '+')+f'{abs(v/u-1)*100:.1f}%'
        rows.append([label,format(u,fmt)+(' ' if unit=='ms' else '')+unit,f'<b>{format(v,fmt)}{" " if unit=="ms" else ""}{unit}</b>',tag(dif,unit!='%')])
    return table(['指标','实验前','实验后','变化'],rows,[1],'metrics')

def scale_table(ids,wide=False):
    rows=[]
    labels=['规模 / 万','前 / ms','后 / ms','降幅','召回率','漏检条数']
    if wide:labels+=['更快次数','受影响次数']
    for j in ids:
        r=[f'{(j+1)/2:g}',f'{pa[j]:.2f}',f'{pb[j]:.2f}',f'{gain[j]:.1f}%',f'{rec[j]:.2f}%',miss[j]]
        if wide:r.extend([faster[j],impact[j]])
        rows.append(r)
    return table(labels,rows,[i for i,j in enumerate(ids) if rec[j]>=99 and gain[j]>=50],'sizes')

def pr(p):
    goals='''<div class="goal"><div><strong>延迟至少减半</strong><span>降低 77.8%</span></div>
    <div class="meter"><i style="width:77.8%"></i><b style="left:50%"></b></div>
    <p>上限 2.65 ms，实测 1.18 ms，留出 1.47 ms。</p></div>
    <div class="goal"><div><strong>召回率不低于 99%</strong><span>实测 99.04%</span></div>
    <div class="slots">'''+''.join('<i></i>'for i in range(48))+'''</div>
    <p>4,800 条结果最多可漏 48 条。已漏 46 条，只剩 2 条余量。</p></div>'''
    intro=block(1,'改了什么',f'''<p>过去每次都要给 10 万条向量打分。改用 IVF 索引后，先把查询与 64 个分区中心比较，只给最相关的 8 个分区内的向量打分，再取前十名。</p>
    <div class="pathway"><span>分区中心<b>64 个</b></span>{ic('ArrowRight')}<span>参与检索<b>8 个</b></span>{ic('ArrowRight')}<span>平均比对<b>12,507 条</b></span></div>''','全量 → 分区')
    target=block(2,'两项目标均达成',goals,'验收余量')
    perf=block(3,'同一批查询的前后读数',summary_table()+small('约 95% 的查询在 1.18 ms 内完成。pp 表示百分点。'),'480 组配对')
    trend=block(4,'收益随规模变化',legend()+lines()+note('从 5,000 条到 10 万条，P95 降幅为 <b>51.6% 至 81.8%</b>。只看速度会高估收益，前 16 档的召回率都没到 99%。'),'20 档实测')
    cases=block(5,'有两次查询变慢了',table(['查询','原耗时','现耗时','增加','找回'],[[f'#{i}',f'{a[i-1]:.2f} ms',f'{b[i-1]:.2f} ms',f'{b[i-1]-a[i-1]:.2f} ms','10/10']for i in (287,436)])+note('478 次更快，其中 476 次耗时至少减半。两次变慢都找全了结果，现有日志无法解释慢因。'),'2 / 480')
    end=block(6,'扩大范围能否减少漏检？',sweep_table([8,12,16])+note('复测同一批查询。改搜 12 个分区可少漏 16 条，P95 增加 0.45 ms。建议先在真实语料上回放 8 和 12 两档。'),'独立复测')
    if p:
        change=block(1,'从全量打分到分区检索','<p>原来每次比对 10 万条向量。现在用 IVF 索引筛出最相关的 8 个分区，平均只比对 <b>12,507 条</b>，再取前十名。</p>'+goals,'64 选 8')
        effect=block(2,'性能收益与准确性代价',summary_table()+small('约 95% 的查询在 1.18 ms 内完成。pp 为百分点。'),'同批配对')
        scales=block(3,'从 5,000 条到 10 万条',legend()+lines()+note('20 档的延迟降幅在 51.6% 至 81.8% 之间。只有最后 4 档同时达到 99% 的召回率。'),'P95 延迟')
        exceptions=block(4,'哪两次反而更慢？',table(['查询','实验前','实验后','增加','命中'],[[f'#{i}',f'{a[i-1]:.2f} ms',f'{b[i-1]:.2f} ms',f'+{b[i-1]-a[i-1]:.2f}','10/10']for i in (287,436)])+note('476 次耗时至少减半，另有 2 次耗时降幅不到一半。两次变慢均未漏检，需要重放请求定位原因。'),'耗时 / ms')
        expand=block(5,'如果更重视召回率',sweep_table([8,12,16])+note('建议先回放 8 和 12 两档。多搜 4 个分区能找回 16 条，P95 增加约 0.45 ms。16 个分区已逼近 2 ms 上限。'),'独立复测')
        return change+effect+scales+exceptions+expand
    return pair(intro,target)+pair(perf,trend,'leftwide')+pair(cases,end)

def issue(p):
    dotkey='<div class="dotkey"><span>全中 440 次</span><span>漏 1 条 37 次</span><span>漏多条 3 次</span></div>'
    intro=block(1,'漏检集中在哪些查询？',dot_map()+dotkey+note('每格代表一次查询，按编号从左往右排列。<b>40 次</b>出现漏检，其中 37 次只少一条。'),'480 次查询')
    cases=block(2,'三次多条漏检',trace_grid()+small('列号是结果名次，格内数字是分区排名。只搜前 8 个分区。')+note('查询 #003 的第 4 名落在排名第 15 的分区，即使它与查询非常相似，也没有机会参与打分。'),'9 条 / 46 条')
    chain=block(3,'在打分前就被排除',route('issue')+small('上排是全量检索名次，下排是所属分区的排名。')+note('这次至少要搜 30 个分区才能找全。但 #076 只需 12 个，#364 需要 22 个。找全个案后，仍要复测整批查询。'),'最差个案 · #003')
    hist=''
    for lo,hi in [(9,12),(13,16),(17,24),(25,32),(33,64)]:
        n=sum(DB['ranks'][lo-1:hi])
        hist+=f'<div class="hbar"><span>第 {lo}–{hi} 名</span><i><b style="width:{n/16*100}%"></b></i><strong>{n} 条</strong><small>{n/46:.1%}</small></div>'
    bins=block(4,'漏掉的结果离边界有多远？',hist+note('46 条都在前 8 个分区以外。扩大到 16 个可找回前两组，共 <b>25 条</b>。仍有 4 条排在第 32 名之后。'),'按分区排名')
    test=block(5,'扩大搜索范围的代价',sweep_table([8,12,16,24,32,48])+small('复测全部 480 次查询。延迟上限为 2 ms。'),'固定语料与查询')
    advice=block(6,'如何选择处理方案',notes([('优先试 12 个分区','比 8 个少漏 16 条，仍有约 0.40 ms 余量。用真实请求复测，按查询类型分别检查漏检率。'),('16 个分区接近上限','相对 12 个再找回 9 条，但只剩 0.012 ms。并发、网络和缓存波动都未计入本次测量。'),('必须找全时走全量','48 个分区在这批样本中零漏检，耗时已超限。未来请求仍可能落在没搜到的分区。')]))
    if p:
        overview=block(1,'漏检分布',dot_map()+dotkey+small('按查询编号从左往右排列，每格一次查询。'),'每行 40 次')
        sample=block(2,'最差的一次，只找回一半',route('issue')+small('上排为全量检索的名次，下排为结果所属分区的排名。')+note('只搜前 8 个分区，第 4 名的分区排在第 15，打分前就被排除了。要找全这次的结果，至少要搜 <b>30 个分区</b>。'),'查询 #003')
        traces=block(3,'另外两次也要搜 30 个分区吗？',trace_grid()+note('格内是分区排名。#076 最远排到第 12，#364 排到第 22。是否值得多搜，要看整批请求的收益。'))
        distribution=block(4,'漏掉的 46 条在哪里？',hist+note('全部落在搜索范围之外。搜到第 16 个分区，就能找回前两组的 <b>25 条</b>。'),'分区排名')
        choice=block(5,'多搜几个分区的代价',sweep_table([8,12,16,24,32,48])+small('独立复测 480 次查询。底色为 P95 不超过 2 ms 的档位。'),'10 万条向量')
        recs=block(6,'优先试 12 个分区',notes([('有 2 ms 延迟上限','先用真实请求复测 12 个分区。再加到 16 个可多找回 9 条，但时间余量从 0.401 ms 缩至 0.012 ms。'),('结果必须完整','48 个分区只在本批样本中找全，无法保证未来查询。必须精确时仍走全量检索。')]))
        return overview+sample+traces+distribution+choice+recs
    return pair(intro,cases)+pair(chain,bins)+pair(test,advice,'leftwide')

def lab(p):
    info=block(1,'实验怎么做',notes([('假设','只搜索 64 个分区中的 8 个，P95 耗时至少减半，同时前十名召回率不低于 99%。'),('控制条件','每档先预热 24 次，再让两种算法交替先跑。同一批 480 次查询贯穿所有规模，全量检索作为参照。')]),'单线程 CPU')
    comparison=block(2,'为什么只看降幅会误判？',notes([('小规模的代价','5,000 条时 P95 已下降 51.6%，但 480 次查询有 194 次没找全。按结果条数计算，召回率只有 93.71%。'),('门槛附近有波动','从 9 万增至 10 万条，召回率从 99.10% 回落至 99.04%。四档通过不能推出更大规模一定达标。')]))
    chart1=block(3,'延迟随规模变化',legend()+lines()+note('6.5 万条时降幅最大。3.5 万和 7.5 万处有局部峰值，单轮计时无法归因。'),'P95')
    chart2=block(4,'准确性何时达标？','<div class="legend"><span>全量基准 100%</span><span>分区召回率</span></div>'+lines('recall')+note('8.5 万条时找回 4,752 条，恰好达标。最大规模再多找回 2 条，余量依然很小。'),'Top 10')
    result=block(5,'逐档核对',scale_table(list(range(20)),not p)+small('前、后均为 P95 耗时。底色标出两项目标都达成的档位。降幅按未舍入的计时计算。'),'每档 480 次查询')
    bars=''
    for n,l,mid,r in intervals:
        bars+=f'<div class="ci"><b>{n} 万</b><div><i style="left:{(l-45)*2.5}%;width:{(r-l)*2.5}%"></i><u style="left:{(mid-45)*2.5}%"></u></div><span>{l:.1f} – {r:.1f}%</span></div>'
    stability=block(6,'P95 降幅稳定吗？',bars+small('横轴为 45% 至 85%。黑点为观测降幅，色带为 95% 区间。')+note('在每一档内配对重抽样 3,000 次。10 万条时，降幅区间是 <b>75.5% 至 80.1%</b>。区间只反映本批查询内部的变动。'),'配对自助法')
    limits=block(7,'哪些结论能带到真实环境？',notes([('趋势可作为选型线索','在这 20 档里，分区检索减少了参与打分的向量。规模增大后，延迟降幅整体更大，仍有局部回落。'),('规模门槛需要重测','合成向量使用已知原型，真实语料的聚类质量可能不同。应在目标语料上重新训练分区，再用未参与训练的查询做验证。'),('下一轮保留对照','固定负载，独立重复多轮。除召回率和 P95 外，记录尾部请求、建库开销与并发下的排队时间。')]))
    if p:
        test=block(1,'固定条件，只改变向量规模',note('每档先预热 24 次，再对同一批查询交替执行两种算法。全量前十名作为参照，检验分区检索能否在召回率不低于 99% 时把 P95 耗时减半。'),'9,600 组配对')
        time=block(2,'延迟降幅最高达 81.8%',legend()+lines()+note('6.5 万条时降幅最大，召回率却只有 98.73%。速度收益最大的一档，未必适合上线。'),'20 档规模')
        quality=block(3,'召回率在门槛附近波动',lines('recall')+note('5,000 条时有 194 次没找全。到 9 万条时，召回率为 99.10%，随后又回落到 99.04%。'),'前十名')
        full=block(4,'逐档核对',scale_table(list(range(20)))+small('前、后是 P95 耗时。底色为两项都达标的档位。'),'每档 480 次查询')
        ranges=block(5,'P95 降幅的 95% 区间',bars+small('横轴为 45% 至 85%。黑点为观测降幅，色带为区间。')+note('10 万条时降幅在 75.5% 至 80.1% 之间。这里衡量的是本批查询内部的不确定性。'),'配对重抽样')
        return test+time+quality+full+ranges+block(6,'上线前还要复测什么？',note('真实语料的聚类质量可能不同。用业务语料重建索引，在未参与训练的查询上多轮验证，并加入并发和网络开销。'))

    return pair(info,comparison)+pair(chart1,chart2)+pair(result,'<div class="stack">'+stability+limits+'</div>','leftwide')

def compare(p):
    one=block(1,'整体分布向左移动',legend()+dumbbells()+note('两组各自从快到慢排序。P99 从 7.45 降到 2.03 ms，仍有 5 次分区检索超过 2 ms。'),'7 个分位点')
    two=block(2,'逐次比较，只有两次变慢',scatter()+note('每点对应同一条查询，横纵轴均为对数刻度。虚线表示用时相等，线下的 478 次查询都变快了。'),'480 组配对')
    rows=[]
    for i in [276,287,357,358,436]:
        u,v=a[i-1],b[i-1]
        rows.append([f'#{i}',f'{u:.2f}',f'{v:.2f}',tag(f'{v-u:+.2f}',v<=u),f'{h[i-1]}/10'])
    tail=block(3,'超过 2 ms 的全部查询',table(['查询','前 / ms','后 / ms','差 / ms','命中'],rows)+note('最慢的 #357 仍比原来快 7.75 ms。另两次变慢的 #287 和 #436，分别多等了 0.32 和 1.61 ms。'),'5 / 480')
    decisions=block(4,'速度和完整性放在一起看',table(['结果','≤ 2 ms','> 2 ms','合计'],[['找全十条',435,5,440],['至少漏一条',40,0,40],['合计',475,5,480]],[0])+note('同时找全且不超时的有 <b>435 次（90.63%）</b>。40 次漏检都很快，因此只查慢请求日志会漏掉所有质量问题。'),'分区检索')
    sizes=block(5,'在其他规模还能复现吗？',scale_table([1,3,7,11,15,19])+small('前后为 P95。底色表示同时达到延迟减半和召回率 99% 的目标。'),'6 档选读')
    end=block(6,'三种读法，三个问题',notes([('尾部改善多少？','两组 P95 相差 4.13 ms，适合核对整体延迟目标。分位点对应的查询未必相同。'),('一次典型查询省多少？','先把每对时间相减，再取中位数，节省 3.06 ms。中间一半查询节省了 2.81 至 3.37 ms。'),('哪些请求需要排查？','两次变慢、五次超时。先重放这些查询，保留逐次 CPU 与排队信息，避免仅凭结果推断原因。')]))
    if p:
        return one+two+tail+decisions+sizes+block(6,'一次查询通常省多少时间？',note('先逐对相减，再取中位数，省下 <b>3.06 ms</b>。中间一半查询节省了 2.81 至 3.37 ms。两组 P95 相差 4.13 ms，那是尾部指标，不能当成典型请求的收益。'))
    return pair(one,two)+pair(tail,decisions)+pair(sizes,end)

def tech(p):
    trace=traces[0]
    cells=''.join(f'<i class="{"on" if i in trace["group"][:8] else ""}" data-rank="{trace["group"].index(i)+1}">{i:02}</i>' for i in range(64))
    process=f'''<div class="pipeline"><div class="grid64">{cells}</div><div class="steps">
    <p><b>① 给分区排序</b>比较查询与 64 个中心的相似度。</p>
    <p><b>② 扫描候选</b>按排名取前 <strong id="probes">8</strong> 个分区，给其中的向量逐一打分。</p>
    <p><b>③ 取前十名</b>与全量结果核对，本例命中 <strong id="hits">5</strong> 条。</p></div></div>'''
    one=block(1,'一次查询如何穿过索引？',process+small('方格为分区编号，底色表示被选中。示例使用漏检最多的查询 #003。'),'查询 #003')
    controls='<div class="options" role="group" aria-label="选择搜索分区数量">'+''.join(f'<button type="button" data-count="{r["probes"]}" aria-pressed="{str(r["probes"]==8).lower()}">{r["probes"]}</button>' for r in sweep)+'</div>'
    snapshot='''<div class="snapshot"><div><span>前十名召回率</span><b id="recall">99.04%</b></div><div><span>P95 延迟</span><b id="p95">1.147 ms</b></div><div><span>平均候选数</span><b id="candidates">12,507</b></div><div><span>受影响查询</span><b id="affected">40 次</b></div></div>'''
    two=block(2,'搜索分区数',controls+snapshot+'<p class="note" aria-live="polite" id="verdict">8 个分区在这批查询中两项达标。延迟余量 0.853 ms，仍漏 46 条。</p>','全部 480 次查询')
    three=block(3,'十档配置同时核对两条约束',sweep_table([r['probes'] for r in sweep],'tech',p)+small('绿色底纹为达标档。每档独立计时，固定 10 万条向量与 480 次查询。'),'搜索 1 至 64 个分区')
    cost=block(3 if p else 4,'多搜几个，值不值？',table(['分区调整','少漏','增加延迟','剩余余量'],[['8 → 12','16 条','0.452 ms','0.401 ms'],['12 → 16','9 条','0.389 ms','0.012 ms'],['16 → 24','12 条','0.666 ms','超 0.653 ms']])+note('从 8 个增到 16 个，平均比对数量从 12,507 增至 25,007 条。多找回 25 条，代价是 P95 延迟上升 73.3%。'),'边际成本')
    decision=block(4 if p else 5,'按业务约束选档',notes([('延迟优先 · 8 个','在达标档中扫描最少。先用真实流量验证召回率，尤其是低频查询。'),('精度优先 · 12 个','在预算内争取更多结果。若提高到 16 个，应单独留出并发和网络开销。'),('必须找全 · 全量检索','搜 48 个分区只在样本中找全。即使扫满 64 个分区，分区调度与拼接也会增加开销。')]))
    if p:
        table_all=block(2,'按两条约束筛选',sweep_table([r['probes'] for r in sweep],'tech',True)+small('每档复测 480 次查询。底色为召回率和延迟都达标的档位。'),'全部十档')
        return one+table_all+cost+decision
    return pair(one,two)+three+pair(cost,decision)

DETAIL={
'pr':'以上主实验均使用同一批配对计时。扩大搜索范围另做了一轮测试，8 个分区的 P95 为 1.147 ms，主实验为 1.178 ms。',
'issue':'先以全量检索前十名为参照，再逐条核对其分区排名。根因判断只适用于本次按中心筛选、分区内精确打分的实现。',
'lab':'单线程内存检索，随机种子 2026。区间在每档内按查询成对重抽样，随机种子 247，取第 2.5 与 97.5 百分位。',
'compare':'配对差值按未舍入的计时计算，负值表示耗时减少。2 ms 是本例用来区分慢查询的参考线。',
'tech':'本页数据来自独立的参数复测。相同的 8 分区配置在主实验中为 1.178 ms，计时波动不等于算法变化。'}
def finish(k,p):
    code=HEAD[k][0]
    info=DETAIL[k]
    return f'''<footer><h3>{ic('Info',15)} 数据与边界</h3><p>{info} 本例使用合成向量和已知分区中心，仅测单线程内存检索。线上效果需以真实请求复测。</p>
    <div class="sign"><b>Prism <span>/</span> Dense</b><span>NumPy {DB['numpy']}　·　{DB['date'].replace('-','.')}</span><b>{code}</b></div></footer>'''

def render(k,p=False):
    body=dict(pr=pr,issue=issue,compare=compare,tech=tech,lab=lab)[k](p)
    html=f'<article class="report {k} {"paper" if p else "web"}" data-key="{k}">'+header(k,p)+stats(k,p)+body+finish(k,p)+'</article>'

    # Keep values with units on narrow phones.
    return re.sub(r'(?<=\d) (ms|万条|个分区|条|次|个|名|万|个百分点)',r' \1',html)
