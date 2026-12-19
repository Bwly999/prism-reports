"""Build the Prism chart folio. Each drawing has independent wide and compact artboards."""
from ink import *
import plots, objects
import shutil

GROUPS={'tech':'技术原理','art':'数据艺术','trend':'趋势变化','stats':'实验统计','compare':'前后对比'}
# id, series, plate, title, diagram, how to read it, origin
WORKS=[
 ('optical','tech','T.01','光学模组分解图','三维爆炸图','沿光轴展开五组部件，让标注线从两侧交替接入。适合讲装配顺序和部件功能。','独立建模的教学示意，未按实物比例绘制。'),
 ('orbit','art','A.02','召回率的另一面','径向点阵','每条射线是一条查询。沿半径从内向外计数，白点是找回的结果，橙点是缺失的结果。橙色线段向外延伸，便于找到例外。','480 次查询，40 次受影响，累计漏检 46 条。'),
 ('plume','art','A.01','风的切片','三维数据雕塑','按查询顺序，每四次取一个中位数。120 个中位数分别决定叶片的径向半轴，叶片越宽代表耗时越高。旋转和褶皱用于造型。','10 万条合成向量，分区检索，480 次计时。'),
 ('matrix','tech','T.02','只搜索八个分区','三维分区阵列','64 个分区按编号排成方阵。抬起的八个分区是这次查询实际选中的分区，底部编号按中心相似度排序。','查询 #003，64 选 8，进入打分的候选有 12,457 条。'),
 ('terrain','art','A.03','延迟地貌','分位数曲面','横向从小样本走向大样本，纵深从中位数走向尾部。每个网格交点对应一个由原始计时算出的分位点。','20 档规模 × 50 个分位点，全量检索。'),
 ('stack','tech','T.03','一次读取，三层路径','等轴测架构图','把访问顺序放到纵轴，虚线表示未命中后的下探。命中本层即可返回。','多级缓存的概念示意，方块数量不编码容量。'),
 ('silk','art','A.05','时间的织纹','参数化丝线','每档数据规模对应一束十根丝线，右端的展开宽度随 P95 耗时增大。弯曲路径和沿线色彩只决定造型。','分区检索，20 档向量规模，每档 480 次查询。'),
 ('routing','tech','T.04','十个近邻的分流','路径流向图','左侧是全量检索前十名及其所属分区的排名。每条带宽相同，代表一个结果。沿色带可看到哪些结果因分区排名靠后而漏掉。','查询 #003 的实际前十名，选中前 8 个分区。'),
 ('tide','art','A.04','微粒潮汐','粒子密度场','每点对应一次查询。点在各自的横轴上按耗时定位，层次表示不同规模。纵向散布受局部密度控制，越密集的区域越高。','9,600 次分区检索，密度按对数毫秒估算。'),
 ('pulse','trend','L.01','发布后的十八分钟','事件标注面积图','用一根时间轴对齐异常、高峰、回滚和恢复。下降早于回滚，单靠曲线无法确认因果关系。','30 分钟模拟记录，每分钟 1,000 次请求。'),
 ('detail','trend','L.02','第一次达到 99%','局部放大图','保留完整趋势，再用独立的纵轴放大最后四个数据点。放大区的虚线仍表示 99% 的目标。','20 档合成向量，前十召回率。'),
 ('violin','stats','S.01','查询耗时集中在哪里？','小提琴图与蜂群点','横轴使用对数刻度。轮廓展示核密度，散点按相邻耗时归组避让，中央白点标出各组中位数。','全量与分区检索各 480 次，含极端值。'),
 ('interval','stats','S.02','降幅有多稳定？','置信区间图','黑点是这批查询的 P95 降幅，色带显示配对重抽样得到的 95% 百分位区间。它只描述这批查询内的变动。','每档有放回抽样 3,000 次，随机种子 247。'),
 ('dumbbell','compare','C.01','策略差距与容量','哑铃图','同一行对比两种缓存策略。端点距离越大，命中率差距越大。重点行保留两端的真实读数。','热点迁移回放，每组 12,000 次请求。'),
 ('slope','compare','C.02','热点移动，排名反转','斜率图','左右两列共享同一标尺，标签放在线段两端。橙线穿过另外两条线，对应 LFU 从第一名到第三名。','相同容量的缓存回放，比较两种负载。'),
 ('waterfall','compare','C.03','每月能省多少钱？','费用瀑布图','把原金额、减少的输入费用、新增读取费用和预计金额接在一起。中间两段从上一项的余额开始。','使用假设单价，输入缓存命中率从 0% 提至 60%。'),
]
KIT='Prism-Charts.zip'
def font():
    data=b64encode((ROOT/'assets/inter.woff2').read_bytes()).decode()
    return "@font-face{font-family:Inter;src:url(data:font/woff2;base64,"+data+") format('woff2');font-weight:100 900}"
def draw(key,title,desc,phone):
    w,h,body=getattr(objects if hasattr(objects,key) else plots,key)(phone)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{title}</title><desc>{desc}</desc><style>{font()}</style>{body}</svg>'
def build():
    for key,cat,num,title,typ,desc,source in WORKS:
        pair=[draw(key,title,desc+source,p) for p in (False,True)]
        for code,svg in zip(['','-mobile'],pair):
            (OUT/(key+code+'.svg')).write_text(svg)
        # The two inline viewports are intentionally independent so dragging a
        # single HTML file into a report workflow works without any asset paths.
        css='body{margin:auto;max-width:1190px}svg{width:100%;height:auto;display:block}svg+svg{display:none}@media(max-width:680px){svg:first-of-type{display:none}svg+svg{display:block}}'
        htmlpage='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+title+' · Prism</title><style>'+css+'</style><body>'+pair[0]+pair[1].replace('id="','id="mobile-').replace('url(#','url(#mobile-')+'</body></html>'
        (OUT/(key+'.html')).write_text(htmlpage)
    shutil.copyfile(HERE/'plume.webp',OUT/'fan.webp')
    (OUT/'waves.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 720">'+objects.fabric()+'</svg>')
    shutil.copyfile(HERE/'optical.webp',OUT/'lens.webp')
    gallery()
def gallery():
    template=HERE/'gallery.html'
    if not template.exists():return
    brand=(ROOT/'src/index.html').read_text().split('title="Prism 首页">')[1].split('</button>')[0]
    icons=json.loads((ROOT/'assets/icons.json').read_text())
    names=['Download','ArrowUpRight','ChevronLeft','ChevronRight','Monitor','ArrowRight','ArrowUp','ExternalLink','Expand','X','Image','FileCode2']
    info={'works':WORKS,'categories':GROUPS,'icons':{i:icons[i] for i in names}}
    head=template.read_text().replace('@@font@@',font()).replace('@@brand@@',brand).replace('@@info@@',json.dumps(info,ensure_ascii=False)).replace('@@style@@',(HERE/'gallery.css').read_text()).replace('@@code@@',(HERE/'gallery.js').read_text())
    (OUT/'index.html').write_text(head)
if __name__=='__main__':build()
