"""Generate six self-contained case studies. No network or private records."""
from collections import OrderedDict
from pathlib import Path
import gzip, csv, random, json
here=Path(__file__).resolve().parent
def cache_rates(seq,cap):
    fifo=OrderedDict()
    lru=OrderedDict()
    lfu={}
    hits=[0]*3
    for t,k in enumerate(seq):
        for j,bag in enumerate((fifo,lru)):
            if k in bag:
                hits[j]+=1
                if j: bag.move_to_end(k)
            else:
                if len(bag)==cap:bag.popitem(last=False)
                bag[k]=None
        if k in lfu:
            hits[2]+=1
            lfu[k]=(lfu[k][0]+1,t)
        else:
            if len(lfu)==cap:del lfu[min(lfu,key=lfu.get)]
            lfu[k]=(1,t)
    return hits
def replay():
    all_rows=[]
    for i,name in enumerate(('固定热点','热点迁移','顺序扫描')):
        rng=random.Random(24+i)
        seq=[]
        for n in range(12000):
            start=(n//600%8)*32 if i==1 else 0
            k=start+rng.randrange(24) if rng.random()<.8 else rng.randrange(256)
            if i==2 and n%300<100:k=n%300+156
            seq.append(k)
        all_rows.append(dict(name=name,first=seq[:26],hits=[cache_rates(seq,c) for c in [16,32,64,128]]))
    return all_rows
def bundle():
    data=(here/'raw.csv').read_bytes()
    records=len(list(csv.DictReader((here/'raw.csv').open())))
    assert records==9600
    samples=[]
    for level in [1,6,9]:
        blob=gzip.compress(data,level,mtime=0)
        assert gzip.decompress(blob)==data
        samples.append([level,len(blob)])
    return dict(size=len(data),rows=records,levels=samples)
# Last integer is the manually annotated sentence containing the final decision.
notes=[
 ['权限调整','团队复查了导出记录。','决定先关闭匿名下载。','登录用户仍可访问。',2],
 ['发布窗口','本周暂缓发布。','支付回归还有两个失败用例。','周五再评估。',1],
 ['文案评审','周三收到三份反馈。','结论是保留原来的按钮文案。','编辑组已留档。',2],
 ['检索阈值','上轮决定降低检索阈值。','这次回放却发现误报上升。','最终恢复原阈值。',3],
 ['导出服务','新的压缩包已经过校验。','前端完成了入口联调。','最终只向内测用户开放。',3],
 ['流量切换','决定把灰度流量提高到两成。','错误率已连续一小时稳定。','值班人员继续观察。',1],
 ['缓存额度','候选配置有三档。','保留中间档作为默认值。','下周重测冷启动。',2],
 ['模板导航','下版将合并两个重复入口。','这是访谈中最常出现的建议。','设计稿已更新。',1],
 ['超时设置','会上讨论了两种重试策略。','最终决定维持两秒超时。','平台组负责复核。',2],
 ['日志留存','保留期缩短至七天。','日志成本增长过快。','结论已发到项目群。',1],
 ['兼容策略','旧版客户端仍有请求。','本月继续保留旧接口。','新版文档同步更新。',2],
 ['列表排序','用户更常打开最近的文件。','按创建时间排序的试验已结束。','决定默认按最近访问排序。',3]]
def extraction():
    tests=[]
    for title,*body,answer in notes:
        score=[sum(w in s for w in ['决定','最终','结论']) for s in body]
        chosen=score.index(max(score))+1
        tests.append([title,*body,answer,chosen])
    return tests
def samples():
    weekly=[
     ['06.08','周一','导出服务',3,2,'完成文件分片与命名规则，批量下载仍在联调。'],
     ['06.09','周二','模板导航',4,4,'上线场景筛选，合并两个重复入口。'],
     ['06.10','周三','回归测试',3,3,'补齐窄屏与长图回归用例，修复表格换行。'],
     ['06.11','周四','权限联调',4,3,'成员权限已验证，访客权限等待安全复核。'],
     ['06.12','周五','灰度发布',4,3,'灰度环境已切换，历史文件回填留到下周。']]
    outage=[0]*5+[8,26,51,105,152,211,197,181,165,160,153,144,112,80,46,21,11,3]+[0]*7
    assert len(outage)==30
    return dict(weekly=weekly,outage=outage,cache=replay(),bundle=bundle(),notes=extraction(),
                bill=dict(input=420,output=84,prices=[12,3,36]))
if __name__=='__main__':
    d=samples()
    (here/'cases.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
    print('Progress',sum(r[4] for r in d['weekly']),'/',sum(r[3] for r in d['weekly']))
    print('Notes',sum(r[4]==1 for r in d['notes']),sum(r[4]==r[5] for r in d['notes']))
    print('Failures',sum(d['outage']))
    print('Compression',d['bundle'])
    print('Cache',[(r['name'],r['hits']) for r in d['cache']])
