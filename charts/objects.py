"""Art plates and engineering drawings. Each diagram occupies its own coordinate space."""
from ink import *

def plume(p):
    medians=np.median(B[-1].reshape(120,4),axis=1)
    assert np.allclose([min(medians),max(medians)],[.658344,1.910875])
    s=pic('plume',-26,26,738,619)
    return featured(p,label='A.01    /    WIND STUDY',title=['风的切片'],desc=['四次查询折成一片。','耗时中位数越高，叶片越长。'],amount='120',unit='片　/　480 次查询',note='分区检索　·　颜色标记先后顺序',draw=s,accent='#ff7b58',font=serif,size=74)

def optical(p):
    s=grid(660,680,22,'#cdd4d9',.85)
    for x in [28,625]:
        for y in [42,636]:s+=cross(x,y)
    s+=line(334,6,334,662,'#929292',1,.8,'5 6')
    s+=pic('optical',132,0,405,680)
    for i,(title,x,y,offset) in enumerate([('镜片压圈',235,95,-28),('透镜',433,194,-23),('可变光圈',227,320,-28),('图像传感器',432,438,-35),('电路板',208,571,-40)]):
        right=i%2
        u=632 if right else 31
        turn=528 if right else 149
        Y=y+offset
        s+=path(f'M{x} {y}H{turn+(offset if right else -offset)}L{turn} {Y}H{u}','#111',1.2)
        s+=circle(x,y,5,'#000','#fff',2)
        s+=tx(u,Y-12,title,21,550,ink,'end' if right else 'start')+tx(u,Y+24,'0'+str(i+1),16,500,'#555','end' if right else 'start',mono)
    return featured(p,label='T.01    /    EXPLODED VIEW',title=['光学模组','分解图'],desc=['光线穿过镜片与光圈，','在传感器上转成电信号。'],amount='05',unit='组部件　/　沿光轴展开',note='结构示意　·　间距不代表装配尺寸',draw=s,bg='#f5f8fa',accent='#8cccff')

def matrix(p):
    assert TRACE['group'][:8]==[56,40,6,32,58,43,51,15]
    s=grid(671,660,23,'#e4ddd4',.9)+pic('matrix',13,55,649,554)
    s+=tx(32,52,'QUERY   #003',18,550,ink,family=mono,ls=1)+line(202,46,512,46,'#bbb',1,1,'2 6')
    s+=rect(535,35,17,17,'#ff9260',4)+tx(563,51,'已选中',18,500)
    for i,k in enumerate(TRACE['group'][:8]):
        x=38+76*i
        s+=rect(x,602,65,41,'#ffdbc9',5)+tx(x+32,630,f'{k:02d}',22,570,ink,'middle',mono)
    s+=tx(330,672,'所选分区编号，按中心相似度从高到低排列',17,450,'#555','middle')
    return featured(p,label='T.02    /    PARTITION MAP',title=['只搜索','八个分区'],desc=['每格是一个向量分区。','抬起的部分进入下一轮打分。'],amount='8 / 64',unit='选中分区　/　全部分区',note='合成向量实测　·　位置按编号排列',draw=s,bg='#fffaf4',accent='#ff9051')

def orbit(p):
    s=grad('aura',['#151515','#000000'],radial=True)+circle(340,340,324,'url(#aura)')
    def xy(r,i):
        a=2*pi*i/480-pi/2
        return 340+r*cos(a),340+r*sin(a)
    for r in (100,128,244,294,308):s+=circle(340,340,r,'none','#aaa',.6,.51)
    s+=tx(340,351,'46',72,430,'#fff','middle',ls=-4)+tx(340,391,'条漏检',20,440,'#efc097','middle',ls=2)
    for i,h in enumerate(H):
        if i%4==0 and i%120:s+=line(*xy(296,i),*xy(305 if i%20 else 319,i),'#bbb',1)
        if h<10:s+=line(*xy(144,i),*xy(246+(10-h)*13,i),'#ff8e45',1.7)
        for j in range(10):
            x,y=xy(146+j*10.2,i)
            if j<h:s+=circle(x,y,.90+.032*j,'#fff8ee',o=.34+.064*j)
            else:s+=circle(x,y,2.7,'#ff934d')
        if h<10:s+=circle(*xy(246+(10-h)*13,i),2.9,'#ffb567')
    for i in range(0,480,120):s+=tx(*xy(321,i),str(i+1).zfill(3),14,500,'white','middle',mono,extra='dy="5"')
    return featured(p,label='A.02    /    ORBIT',title=['召回率的','另一面'],desc=['每条射线代表一次查询。','橙点是漏检数，每格一个。'],amount='99.04%',unit='前十召回率　/　4,800 个目标',note='从顶部顺时针读　·　共 480 次查询',draw=s,color='#fff',bg='#000',accent='#ff9048')

def terrain(p):
    # The surface interpolates empirical quantiles; x encodes size, depth encodes rank.
    sample=np.percentile(A,np.arange(50,100),axis=1)
    def point(x,r):
        v=sample[r,x]
        return (76+25*x+2.36*r,548+3.3*x-3.94*r-35*v)
    s=grad('inkwash',['#ff6352','#ffaf80','#fff7db'],True)
    for x in (0,6,12,19):
        s+=line(76+25*x,548+3.3*x,76+25*x+113,548+3.3*x-189,'#bbb',1,.9,'3 5')
    for r in range(49,-1,-1):
        row=[point(x,r) for x in range(20)]
        d=curve(row)
        if r==49:d+=f'L667 418L189 355Z'
        else:d+='L'+curve([point(x,r+1) for x in reversed(range(20))])[1:]+'Z'
        fill=mix(['fff9dc','ffb07a','ff8467','ffd997'],r/50)
        s+=path(d,'none',0,fill)
        s+=path(curve(row),'#080808',.97 if r%5 else 1.5,o=.76)
        for i in range(20):
            if r<49:s+=line(*point(i,r),*point(i,r+1),'#111',.54,.68)
    bottom=[(76+25*x,548+3.3*x) for x in range(20)]
    s+=path(curve([point(x,0) for x in range(20)])+'L'+curve(bottom[::-1])[1:]+'Z','#111',1,'#fff3d5')
    for i in range(20):s+=line(*bottom[i],*point(i,0),'#000',.8)
    for i in (0,9,19):
        x,y=bottom[i]
        s+=tx(x,y+30,['0.5','5','10 万'][[0,9,19].index(i)],20,540,ink,'middle')
    px,py=point(19,49)
    s+=circle(px,py,5,'black')+path(f'M{px} {n(py)}h-20l-30 -76H385','#000',1.3)
    s+=tx(385,py-87,'P99  /  7.45 ms',23,600)
    s+=tx(82,173,'延迟',17,500)+path('M92 190v134m-6 -126l6 -8l6 8','#000',1.35)
    s+=tx(106,533,'P50',17,510)
    return featured(p,label='A.03    /    RELIEF',title=['延迟地貌'],desc=['横向是向量规模，纵深从','P50 到 P99。高度表示耗时。'],amount='7.45 ms',unit='10 万条向量　/　全量检索 P99',note='20 档规模　·　每档 480 次查询',draw=s,bg='#fff8e0',font=serif,size=72,accent='#ff8352')

def tide(p):
    # Each measured latency contributes exactly one grain. Position along the
    # sloping x-axis is log latency. Density controls the vertical envelope.
    rng=np.random.default_rng(109)
    colors=['00a8ea','29c3d9','44dbb5','72d2ed','8487fe']
    s=''
    for j,row in enumerate(B):
        u=np.log10(row)
        x=53+(u+1.60)*186+j*2.3
        base=321+j*12.6
        # Gaussian density estimate in log10(ms) with a fixed 0.053 bandwidth.
        density=np.exp(-.5*((u[:,None]-u[None,:])/.053)**2).mean(axis=1)
        height=density*430
        y=base-height*(rng.uniform(0,1,480)**.75)
        c=mix(colors,j/19)
        dots=''.join(f'M{n(a)} {n(b)}h.01' for a,b in zip(x,y))
        s+=path(dots,c,2.7+j*.048,o=.73)
    s+=path('M97 584H642M97 584L53 341','#666',1)
    for v in [.03,.1,1,10]:
        x=97+(log(v,10)+1.6)*186
        s+=line(x,584,x,594)+tx(x,620,str(v),19,500,ink,'middle')
    s+=tx(648,620,'ms',19,500,ink,'end')
    for i in (0,19):
        s+=tx(52+i*2.3,340+i*12.6,'0.5万' if not i else '10万',16,500,ink,'end')
    s+=tx(620,48,'LOG  /  ms',16,550,'#555','end',mono)
    return featured(p,label='A.04    /    PARTICLE FIELD',title=['微粒潮汐'],desc=['每点是一次分区检索。','沿横轴向右，查询越来越慢。'],amount='9,600',unit='个观测值　/　20 层样本',note='横轴为对数刻度　·　波高反映密度',draw=s,bg='#f4fbff',size=70,accent='#55dcdd')

def fabric():
    # Twenty measured P95 latencies govern the fan-out of the strands in each bundle.
    levels=np.percentile(B,95,axis=1)
    art=grad('filament',['#54baff','#50e9d4','#6e8afd','#b974ff','#ff7187','#ffa33e'])
    for i,val in enumerate(levels):
        u=i/19
        for j in range(10):
            theta=(i+j/10)/20
            spread=j*.73*(.25+val)
            start=410+160*cos(theta*3.8)
            cusp=290-296*cos(4.8*theta)+spread
            finish=316-214*sin(4.68*i/20+.32)+j*2.35*val
            d=(f'M-20 {n(start)} C{n(240+120*u)} {n(start-85)} {n(285-140*u)} {n(cusp)} '
               f'{n(525+160*cos(theta*4))} {n(302+112*sin(6.2*theta)+spread)} '
               f'S{n(836-175*u)} {n(682-846*theta-spread)} 1080 {n(finish)}')
            art+=path(d,'url(#filament)',1.8 if j==0 else 1.03,o=.84 if j==0 else .63)
    return art

def silk(p):
    w,h=(660,950) if p else (1080,720)
    g=rect(0,0,w,h,'#fffcfa')
    g+=group(fabric(),-312 if p else 0,183 if p else 0,.9 if p else 1)
    g+=tx(48,63,'A.05    /    WOVEN TIME',19,530,ls=2)
    g+=tx(45,145,'时间的织纹',54,640,family=serif,ls=2)
    g+=tx(47,h-110,'20 束，200 根丝线',29,580)
    g+=lines(47,h-66,['每束代表一档数据规模。丝线在右端展开得越宽，','这一档分区检索的 P95 延迟越高。'],21 if p else 18,30)
    g+=tx(w-44,h-42,'0.5 — 10 万条向量',18,450,gray,'end') if not p else ''
    return w,h,g

def stack(p):
    # Isometric, oblique projection with separated routing planes.
    def tile(x,y,rx,ry,h,top,left,right):
        return (path(f'M{x-rx} {y}l{rx} {ry}v{h}l{-rx} {-ry}Z',fill=left)
               +path(f'M{x+rx} {y}l{-rx} {ry}v{h}l{rx} {-ry}Z',fill=right)
               +path(f'M{x} {y-ry}l{rx} {ry}l{-rx} {ry}l{-rx} {-ry}Z','#fff',1.25,top))
    g=grid(674,680,20,'#d6d4eb',1.12)
    g+=grad('rack',['#fff','#ded8fe','#b4adfa'])+grad('disk',['#c4b3ff','#f4f0ff','#dbd6ff','#a191ed'])
    for i,y in enumerate([514,325,135]):
        g+=tile(347,y,239,108,13,'#e4e0ff','#cac3f7','#b4acf9')
        g+=tile(347,y-7,239,108,7,'#f9f8ff','#eeeaff','#e2dbff')
        for j in range(9):
            x=156+j*26
            g+=line(x,y-7-(x-108)*.45,x+196,y-7-(x-108)*.45+88,'#dedbf3',1)
            g+=line(694-x,y-7-(x-108)*.45,498-x,y-7-(x-108)*.45+88,'#dedbf3',1)
        if i==2:
            for j in range(3):
                g+=tile(347,y-24-j*19,96,44,13,'url(#rack)','#bfb1ff','#8c7ded')
            for j in range(3):
                for k in range(3):
                    g+=tile(347+(j-k)*23,y-66+(j+k-2)*11,21,10,4,'#fff','#ccc4ff','#a89aea')
        if i==1:
            for j in range(3):
                for k in range(3):
                    g+=tile(347+(j-k)*50,y-44+(j+k-2)*23,46,22,34,'#ffbe89' if j==k else 'url(#rack)','#e7ddfb','#aaa0ee')
        if i==0:
            for z in range(3):
                Y=y-10-z*28
                g+=path(f'M245 {Y}v24a102 37 0 0 0 204 0v-24Z',fill='url(#disk)')
                g+=f'<ellipse cx="347" cy="{Y}" rx="102" ry="37" fill="#e3dcff" stroke="#fff" stroke-width="2"/>'
                g+=f'<ellipse cx="347" cy="{Y+24}" rx="102" ry="37" stroke="#8273da" stroke-width="2" fill="none"/>'
                for t in range(3):g+=circle(359+t*10,Y+46,2.7,'#fff')
        # Two orthogonal, open buses, a hit exits the diagram and a miss moves down one level.
        if i>0:
            g+=path(f'M223 {y-9}L139 {y+29}V{y+158}L207 {y+188}','#fff',11)
            g+=path(f'M223 {y-9}L139 {y+29}V{y+158}L207 {y+188}','black',2.7,dash='6 7')
            g+=path(f'M201 {y+177}l8 12l-14 1','black',2.7)
        g+=circle(223,y-9,6,'#000','#fff',2)
        g+=path(f'M476 {y-4}l85 -40h93','#000',1.55)
        g+=circle(476,y-4,5,'#000','#fff',2)
        g+=tx(653,y-58,['持久存储','共享缓存','本地缓存'][i],21,570,ink,'end')
        g+=tx(652,y-19,['DISK','L2','L1'][i],16,520,gray,'end',mono)
    return featured(p,label='T.03    /    MEMORY HIERARCHY',title=['一次读取','三层路径'],desc=['先访问离应用最近的一层。','未命中，再沿虚线向下查找。'],amount='L1 → L2',unit='进程内缓存　→　共享缓存',note='架构示意　·　尺寸不代表存储容量',draw=g,bg='#f9f8ff',accent='#b3a4ff',size=57)

def routing(p):
    g=grad('flow1',['#d7eeff','#73cfff','#71dccc'])+grad('flow2',['#ffebce','#ffbc8c','#ffa77f'])
    high,low=0,0
    for i,row in enumerate(TRACE['neighbors']):
        pos=row[2];hit=pos<=8
        y=60+i*34
        goal=90+high*15 if hit else 278+low*15
        high+=hit
        low+=not hit
        color='#77dccd' if hit else '#ffb282'
        g+=tx(6,y+7,f'{i+1:02d}',21,520,ink,family=mono)
        g+=tx(123,y+7,pos,22,550,ink,'middle')
        g+=path(f'M175 {y}H290 C460 {y} 480 {goal} 727 {goal}H775','url(#flow1)' if hit else 'url(#flow2)',12,o=.86)
        g+=circle(174,y,5,ink)
    g+=tx(1,20,'名次',18,500,gray)+tx(122,20,'分区排名',18,500,gray,'middle')
    g+=tx(441,20,'按搜索范围分流',18,480,gray,'middle')
    for y,txt,num in [(120,'命中',high),(308,'漏检',low)]:
        g+=tx(815,y+13,num,63,570,ls=-2.5)+tx(874,y+8,txt,26,600)
    return standard(p,label='T.04   /   ROUTING',title='十个近邻，五个落在范围外',lead='沿着每条色带，追踪前十名结果进入了哪个分区。',metric='5 / 10',unit='实际找回',graph=g,note=['按全量检索的名次排列。分区排名不超过 8 才会被搜索，','其余近邻在打分前就被排除。'],source='查询 #003  ·  单例',accent='#6edccc')
