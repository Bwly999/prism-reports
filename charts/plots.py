"""Seven quantitative plates. All coordinates come from observations or documented examples."""
from ink import *

def pulse(p):
    values=CASES['outage']
    assert sum(values)==1826 and max(values)==211
    x=lambda i:71+i*29.7
    y=lambda v:331-v*1.125
    points=[(x(i),y(v)) for i,v in enumerate(values)]
    g=grad('sunset',['#ff8154','#ffd4ae','#fff9f1'],True)
    g+=path(curve(points)+'Z',fill='url(#sunset)')
    for t in range(0,201,50):
        g+=line(71,y(t),933,y(t),'#000',1,.21,'3 6')+tx(48,y(t)+7,t,20,490,ink,'end')
    for i in range(0,30,5):
        g+=tx(x(i),376,'09:'+str(30+i),21,450,ink,'middle')
    g+=path(curve(points),'#111',3.3)
    for i,label in [(5,'异常开始'),(10,'峰值 211'),(17,'开始回滚'),(23,'恢复服务')]:
        u,v=points[i]; top=[126,23,80,127][[5,10,17,23].index(i)]
        g+=line(u,top+43,u,v,'#000',1.2,.6,'3 4')+circle(u,v,7,ink,'#fff',2)
        g+=tx(u,top,label,23,600,ink,'middle')+tx(u,top+28,'09:'+str(30+i),19,470,gray,'middle')
    return standard(p,label='L.01   /   INCIDENT',title='发布后的十八分钟',lead='每分钟失败的请求数，09:30 至 09:59。',metric='1,826',unit='次失败请求',graph=g,note=['错误在 09:40 达到峰值，回滚前已开始回落。','恢复时点按失败数首次回到零计算。'],source='模拟故障记录',bg='#fffaf4',accent='#ff8154',font=serif)

def detail(p):
    v=RAW[:,:,4].mean(axis=1)*10
    assert np.flatnonzero(v>=99)[0]==16
    g=grad('sky',['#b2ddff','#edf8ff'],True)
    X=lambda i:66+i*26.5
    Y=lambda n:329-(n-93)*40
    g+=rect(X(15.65),Y(99.4),X(19.25)-X(15.65),Y(98.72)-Y(99.4),'#d9efff',1)
    g+=path(curve([(X(i),Y(vv)) for i,vv in enumerate(v)])+f'V329H66Z',fill='url(#sky)')
    for tick in (93,95,97,99):
        g+=tx(51,Y(tick)+6,str(tick),19,510,ink,'end')+line(66,Y(tick),570,Y(tick),ink,1.1,.55 if tick==99 else .2,'4 5')
    g+=path(curve([(X(i),Y(vv)) for i,vv in enumerate(v)]),'#000',3)
    for i in (0,5,11,16,19):
        g+=circle(X(i),Y(v[i]),5.3,'#fff' if i!=16 else '#64baff',ink,2)+tx(X(i),369,(i+1)/2,19,500,ink,'middle')
    g+=tx(66,31,'前十召回率 / %',21,540)
    g+=rect(478,71,108,35,'none',1,'#000',1.2)
    g+=path('M586 71L623 39M586 106L623 326','#999',1,dash='4 4')
    g+=rect(623,34,334,294,'#e4f3ff',11)
    g+=tx(649,78,'局部放大　8.5 — 10 万',21,590)
    zoom=[(668+i*82,255-(z-99)*815) for i,z in enumerate(v[-4:])]
    g+=line(642,255,939,255,'#444',1,.6,'4 4')+path(curve(zoom),ink,2.5)
    for i,(u,y) in enumerate(zoom):
        g+=circle(u,y,6,ink)+tx(u,y-(55 if i==0 else 20),f'{v[i+16]:.2f}',20,560,ink,'middle')+tx(u,302,f'{(i+17)/2:g}',20,450,ink,'middle')
    return standard(p,label='L.02   /   DETAIL',title='第一次达到 99%',lead='横轴是向量规模，单位为万条。',metric='8.5 万',unit='条合成向量',graph=g,note=['每档 480 次查询。右侧放大最后四个观测点，','保留了达标后的小幅回落。'],source='20 档规模',accent='#8bcfff')

def violin(p):
    # A full mirrored violin and a collision-avoiding, binned dot plot. Log axis.
    x=lambda v:92+np.log(v/.48)/np.log(25/.48)*840
    g=''
    for val in [.5,1,2,4,8,16,25]:
        g+=line(x(val),25,x(val),351,ink,1,.18,'3 6')+tx(x(val),382,val,20,470,ink,'middle')
    for row,y,c,title in [(B[-1],103,'#77dace','分区'),(A[-1],269,'#ffa987','全量')]:
        pos=x(row)
        domain=np.linspace(88,940,324)
        den=np.exp(-.5*((domain[:,None]-pos[None,:])/12)**2).mean(axis=1)
        half=den/den.max()*73
        pts=[(u,y-d) for u,d in zip(domain,half)]+[(u,y+d) for u,d in list(zip(domain,half))[::-1]]
        g+=path(curve(pts)+'Z',c,1.4,c,.57)
        g+=tx(8,y+8,title,23,610)
        bins={}
        for val in pos:bins.setdefault(int(val/4.3),[]).append(val)
        for k,items in bins.items():
            for j in range(len(items)):
                g+=circle(4.3*(k+.5),y+(j-(len(items)-1)/2)*4.25,1.68,'#111',o=.81)
        med=x(np.median(row))
        g+=line(med,y-64,med,y+64,'#fff',4.4)+line(med,y-64,med,y+64,ink,1.4)
        g+=circle(med,y,6,'#fff',ink,2.2)+tx(med+30,y-61,f'{np.median(row):.2f} ms',20,650)
    return standard(p,label='S.01   /   DISTRIBUTION',title='查询耗时集中在哪里？',lead='每个点代表一次计时，白色圆点标出中位数。',metric='960',unit='个计时样本',graph=g,note=['横轴为对数毫秒，散点按小区间堆叠。','小提琴宽度表示组内相对密度，两组分别归一。'],source='10 万条向量',bg='#fff',accent='#62ceb8')

def bootstrap():
    rng=np.random.default_rng(247)
    for i in [3,7,11,15,19]:
        draws=rng.integers(0,480,(3000,480))
        base=np.percentile(A[i][draws],95,axis=1)
        alt=np.percentile(B[i][draws],95,axis=1)
        change=100*(1-np.percentile(B[i],95)/np.percentile(A[i],95))
        lo,hi=np.percentile(100*(1-alt/base),[2.5,97.5])
        yield ((i+1)//2,lo,change,hi)

def interval(p):
    series=list(bootstrap())
    x=lambda x:115+(x-35)*10.82
    g=tx(0,21,'规模',20,560)+tx(754,21,'降幅',20,560,ink,'middle')+tx(953,21,'95% 区间',20,570,ink,'end')
    for val in range(40,91,10):
        g+=line(x(val),38,x(val),336,ink,1,.2,'4 4')+tx(x(val),376,str(val)+'%',19,480,ink,'middle')
    for i,(key,lo,val,hi) in enumerate(series):
        y=70+58*i
        g+=tx(0,y+8,f'{key} 万',23,560)
        g+=line(x(lo),y,x(hi),y,'#c1b4ff',16)
        g+=line(x(lo),y,x(hi),y,ink,1.2)+circle(x(val),y,9,ink,'#fff',2)
        g+=tx(754,y+7,f'{val:.1f}%',21,590,ink,'middle')+tx(957,y+7,f'{lo:.1f}–{hi:.1f}',20,460,ink,'end')
    return standard(p,label='S.02   /   UNCERTAINTY',title='降幅有多稳定？',lead='分区检索相对全量的 P95 延迟降幅。',metric='95%',unit='配对自助法置信区间',graph=g,note=['每档对 480 对查询有放回抽样 3,000 次，','取降幅的 2.5% 和 97.5% 分位点。'],source='单次实验内估计',accent='#b1a1fc',bg='#f8f7ff')

def dumbbell(p):
    # Cache replay at four capacities. The ruler always spans 0 to 100 percent.
    rows=np.array(CASES['cache'][1]['hits'])/120
    x=lambda val:142+val*7.25
    g=circle(145,23,9,'white',ink,2)+tx(168,30,'LFU',19,600)+circle(249,23,9,ink)+tx(268,30,'LRU',19,600)
    g+=tx(5,29,'容量',20,540)
    for t in range(0,101,20):
        g+=tx(x(t),380,str(t)+'%',19,490,ink,'middle')+line(x(t),57,x(t),344,ink,1,.17,'3 6')
    for i,(_,b,a) in enumerate(rows):
        y=95+i*74
        if i==1:g+=rect(0,y-30,960,60,'#d6f7d0',5)
        g+=tx(5,y+7,f'{16*2**i} 条',22,610 if i==1 else 520)
        g+=line(x(a),y,x(b),y,ink,3)
        g+=circle(x(a),y,10,'#fff',ink,2.2)+circle(x(b),y,10,ink)
        g+=tx(x(a)-20,y+7,f'{a:.1f}',21,490,ink,'end')+tx(x(b)+20,y+7,f'{b:.1f}',21,620)
    return standard(p,label='C.01   /   DUMBBELL',title='容量为 32 条时差距最大',lead='热点迁移时，两种缓存策略的命中率。',metric='50.38',unit='个百分点 · 32 条容量',graph=g,note=['容量从 32 条增加到 128 条，命中率差距','从 50.38 个百分点缩小到 21.33 个百分点。'],source='每组回放 12,000 次',accent='#a5dd93',bg='#f8fcf6')

def slope(p):
    a,b=[np.array(entry['hits'][1],float)/120 for entry in CASES['cache'][:2]]
    g=tx(248,24,'固定热点',23,570,ink,'middle')+tx(697,24,'热点迁移',23,570,ink,'middle')
    for x in (248,697):
        g+=line(x,53,x,377,ink,1,.3)
    y=lambda v:385-v*3.78
    for i,(label,c) in enumerate([('FIFO','#a58df4'),('LRU','#000'),('LFU','#ff8956')]):
        y1=y(a[i]);y2=y(b[i])
        g+=line(248,y1,697,y2,c,4.3)
        for xx,yy,v,sign in [(248,y1,a[i],-1),(697,y2,b[i],1)]:
            g+=circle(xx,yy,10,c,'white',2)+tx(xx+sign*23,yy+8,f'{v:.1f}%',23,580,ink,'start' if sign>0 else 'end')
            g+=tx(xx+sign*124,yy+8,label,23,540,ink,'start' if sign>0 else 'end')
    return standard(p,label='C.02   /   SLOPE',title='热点移动，排名反转',lead='容量固定在 32 条，比较两类负载下的命中率。',metric='1 → 3',unit='LFU 排名',graph=g,note=['LFU 在固定热点下领先，热点迁移后降至末位。','连接线只表示两种负载的差异。'],source='三种缓存策略',accent='#ffa881',font=serif)

def waterfall(p):
    bill=CASES['bill']
    normal,cache,output=bill['prices']
    cost=bill['input']*normal+bill['output']*output
    avoid=bill['input']*.6*normal
    extra=bill['input']*.6*cache
    end=cost-avoid+extra
    g=grad('bar',['#79dabe','#a8f1d6'],True)
    g+=line(16,310,944,310,'#777')
    yy=lambda value:310-value*.030
    for i,(label,lo,hi,c,amount) in enumerate([('原账单',0,cost,ink,'¥8,064'),('少付输入费',cost-avoid,cost,'url(#bar)','−3,024'),('新增读取费',cost-avoid,end,'#ffb47a','+756'),('预计月费',0,end,ink,'¥5,796')]):
        x=i*243+42
        g+=rect(x,yy(hi),145,(hi-lo)*.030,c,2)
        g+=tx(x+72,yy(hi)-17,amount,27,590,ink,'middle')+tx(x+72,354,label,23,540,ink,'middle')
        if i<3:g+=line(x+145,yy([cost,cost-avoid,end][i]),x+243,yy([cost,cost-avoid,end][i]),ink,1,.6,'4 5')
    return standard(p,label='C.03   /   WATERFALL',title='每月能省多少钱？',lead='输入缓存命中率从 0% 升到 60%，输出费用不变。',metric='−28.1%',unit='预计总费用变化',graph=g,note=['按月输入 4.2 亿、输出 8,400 万 token 估算。','每百万输入、读取、输出单价分别为 12、3、36 元。'],source='假设计费 · 人民币',accent='#7fe2c3')
