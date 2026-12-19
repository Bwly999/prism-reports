const caseLayouts={weekly:weeklyReport,brief:briefReport,cost:costReport,outage:outageReport,cache:cacheReport,bundle:bundleReport}
const casePosters={weekly:weeklyPaper,brief:briefPaper,cost:costPaper,outage:outagePaper,cache:cachePaper,bundle:bundlePaper}
const choices={day:4,snippet:3,rate:60,minute:10,traffic:1,capacity:1,level:1}
function choose(btn){
 const [key,n]=btn.dataset.v.split(':')
 choices[key]=+n
 const content=$('#reader')
 content.innerHTML=caseLayouts[current.key]()+footer()
 content.querySelector('[data-v="'+key+':'+n+'"]')?.focus({preventScroll:true})
}
function option(key,n,label,cls=''){
 return `<button class="${cls}" data-op="choose" data-v="${key}:${n}" aria-pressed="${choices[key]===n}">${label}</button>`
}
const options=(key,labels)=>`<div class="seg">${labels.map((t,i)=>option(key,i,t)).join('')}</div>`
const keyline=(a,b)=>`<div class="keyline"><span>${a}</span><span>${b}</span></div>`
const pairHead=(a,b='')=>`<div class="pairHead"><h2>${a}</h2>${b}</div>`
const columns=(arr)=>`<div class="narrative">${arr.map(([a,b],i)=>`<div><h3><small>${idx(i+1)}</small>${a}</h3><p>${b}</p></div>`).join('')}</div>`
const caseImg=k=>`<div class="caseImg"><img alt="" src="${INPUT[k]}"></div>`
const sum=arr=>arr.reduce((a,b)=>a+b,0)
const week=archive.weekly,plan=sum(week.map(r=>r[3])),done=sum(week.map(r=>r[4]))
function dayStrip(print){
 return `<div class="dayStrip">${week.map(([date,day,title,n,yes],i)=>{
 let inner=`<div><span>${day}</span><span>${date}</span></div><b>${title}</b><div class="workTicks">${series(n,j=>`<i class="${j<yes?'yes':''}"></i>`)}</div><strong>${yes} / ${n}</strong>`
 return print?`<div class="day" aria-current="${i===choices.day}">${inner}</div>`:option('day',i,inner,'day')
 }).join('')}</div>`
}
function dayNote(){
 const d=week[choices.day]
 return `<div class="dayNote">${I('CalendarDays',17)}<b>${d[1]}记录</b><span>${d[5]}</span></div>`
}
const weekText=[['已交付','模板导航已上线，窄屏和长图回归通过。灰度环境已切换。'],['顺延 3 项','批量下载联调、访客权限复核和历史文件回填尚未完成。'],['下周安排','平台组周一补齐下载和回填。安全组周二确认权限，再扩大灰度。']]
function weeklyReport(){
 return `<div class="folio">
 <div class="weekHero"><div>${keyline('ENGINEERING　/　W24','示例周报')}
 <h1>工作台研发周报</h1><p>本周交付 <b>${done}</b> 项，完成计划的 <b>${(100*done/plan).toFixed(1)}%</b>。<br>灰度环境已就绪，扩大范围前还需通过访客权限复核。</p>
 <div class="dateTape">${I('CalendarDays',17)} 2026.06.08　—　06.12</div></div>
 ${caseImg('calendar')}</div>
 <div class="workZone">${pairHead('一周进展','<div class="dayLegend"><i></i>已交付<i></i>顺延</div>')}${dayStrip(false)}${dayNote()}</div>
 ${columns(weekText)}</div>`
}
function weeklyPaper(){
 return `<div class="weekMini"><div><small>WEEK 24　/　研发组</small><h1>工作台<br>研发周报</h1></div>${caseImg('calendar')}</div>
 <div class="wScore"><b>${done}<small> / ${plan}</small></b><span>本周交付<br><b>计划完成率 ${(100*done/plan).toFixed(1)}%</b></span></div>
 <section><h2>一周进展</h2>${dayStrip(true)}${dayNote()}</section>
 ${weekText.map(([a,b])=>`<section><h2>${a}</h2><p>${b}</p></section>`).join('')}`
}
// The lines describe a stack of turning pages. They do not encode values.
function openBook(){
 const strokes=series(53,i=>{
 const q=i/52,h=q**1.7
 return `<path d="M 300 276 C ${206-76*h} ${216-220*h} ${112-22*q} ${249-133*q} ${25+103*h} ${240-198*q}"/>`
 })
 return `<svg class="opened" viewBox="0 0 600 320" aria-hidden="true">
 <g fill="none" stroke="currentColor" stroke-width="1.35"><g>${strokes}</g><g transform="translate(600 0) scale(-1 1)">${strokes}</g>
 ${series(18,i=>`<path d="M300 276 C ${280-4*i} ${130+i*3} ${314-10*i} ${40+i*2} ${420-11*i} 22" opacity="${.22+i*.037}"/>`)}
 <path d="M17 251 Q219 244 300 279 Q388 242 583 251" stroke-width="3"/></g></svg>`
}
const notes=archive.notes,leadCount=notes.filter(r=>r[4]===1).length,ruleCount=notes.filter(r=>r[4]===r[5]).length
function scoreLines(){
 return `<div class="scoreLines">${[['首句法',leadCount],['关键词法',ruleCount]].map(([title,n],i)=>`<div><span>${title}</span><div>${notes.map(r=>`<i class="${r[4]===(i?r[5]:1)?'hit':''}"></i>`).join('')}</div><b>${n} / 12</b></div>`).join('')}</div>`
}
function extract(){
 const [title,a,b,c,key,choice]=notes[choices.snippet]
 const l=choice===key?'与人工参照一致':`选中第 ${choice} 句，漏掉了人工标注的第 ${key} 句`
 return `<div class="excerpt"><div class="rubric">样本 ${idx(choices.snippet+1)}　/　${title}</div><blockquote>${[a,b,c].map((s,i)=>i+1===key?`<mark>${s}</mark>`:s).join('')}</blockquote>
 <div class="assessment">首句法${key===1?'命中':'未命中'}。关键词法${l}。</div></div>`
}
const methodCopy='找出含有“决定”“最终”“结论”最多种提示词的句子。并列时取靠前的一句。'
function briefReport(){
 return `<div class="folio gazette">
 <div class="mast"><b>研究札记</b><em>Prism Review</em><span>第 01 期　/　文本评测</span></div>
 <div class="bookHero"><div><h1>哪句话值得留下？</h1>
 <p>用一句话概括会议决定，摘第一句够用吗？在 12 条自编纪要中，首句法命中 ${leadCount} 次，借助关键词能找到 ${ruleCount} 条。遇到决定反转，两种方法都可能选错。</p></div>${openBook()}</div>
 <div class="reviewBody"><section>${pairHead('两种选句方法','<small>每格一条纪要，实心为命中</small>')}${scoreLines()}
 <p>${methodCopy}以人工标注的决策句为参照，比较位置是否完全一致。</p></section>
 <section>${pairHead('逐条核对','<small>下划线标出人工参照</small>')}
 <div class="snippetNav">${series(12,i=>option('snippet',i,idx(i+1)))}</div>${extract()}</section></div>
 <div class="postscript"><b>编辑手记</b><p>第 4 条纪要先提到旧决定，再写最终变更。只看关键词会选到旧决定。涉及否定和反转时，建议保留上下文再核对。这里测的是两条选句规则，样本不足以推断大模型的摘要能力。</p></div></div>`
}
function briefPaper(){
 return `<div class="smallBook">${openBook()}<h1>哪句话值得留下？</h1></div><p>用一句话概括会议决定，在 12 条自编纪要中，关键词法比首句法多找出 ${ruleCount-leadCount} 条正确的决策句。</p>
 <section><h2>两种选句方法</h2>${scoreLines()}<p>每格一条纪要，实心代表与人工参照完全一致。${methodCopy}</p></section>
 <section>${extract()}<div class="pNotes">下划线标出人工参照。首句法固定取第一句。</div></section>
 <section><h2>编辑手记</h2><p>第 4 条先说旧决定，再写最终变更，两个方法都选错了。遇到转折要复核原文。以上只评测选句规则。</p></section>`
}

const bill=archive.bill
function quote(){
 const [a,b,c]=bill.prices,read=bill.input*choices.rate/100
 const rows=[['常规输入',bill.input-read,a],['缓存读取',read,b],['模型输出',bill.output,c]].map(([n,q,p])=>[n,q,p,q*p])
 const total=sum(rows.map(r=>r[3])),full=bill.input*a+bill.output*c
 return {total,full,rows,cut:full-total}
}
const currency=x=>'¥'+number(x,x%1?1:0)
function costRing(){
 let {total,rows}=quote(),cursor=0
 const arcs=rows.map((r,i)=>{
 const len=r[3]/total*100,start=cursor;cursor+=len
 return len?`<circle cx="190" cy="190" r="141" fill="none" stroke="${['#b7ebd9','#cceaff','#fae6b8'][i]}" stroke-width="64" stroke-dasharray="${len-.45} ${100-len+.45}" pathLength="100" transform="rotate(${start*3.6-90} 190 190)"/>`:''
 }).join('')
 return `<div class="ringAccount"><svg viewBox="0 0 380 380" aria-hidden="true">${arcs}
 <g stroke="#111">${series(120,i=>`<path d="M190 11 V${i%5?15:21}" transform="rotate(${i*3} 190 190)" opacity="${i%5?.33:.72}"/>`)}</g></svg>
 <div><span>输出费用占比</span><b>${(rows[2][3]/total*100).toFixed(1)}<small>%</small></b></div></div>`
}
function billLines(){
 const {rows,total}=quote()
 return `<div class="billLines"><div><span>计费项</span><span>百万 tokens</span><span>单价 / ¥</span><span>金额</span></div>${rows.map(([t,q,p,y])=>`<div><span><i></i>${t}</span><span>${number(q,1)}</span><span>${p}</span><b>${currency(y)}</b></div>`).join('')}
 <div class="sumLine"><b>预估月费</b><b>${currency(total)}</b></div></div>`
}
function costReport(){
 const {total,cut,full}=quote()
 return `<div class="folio account">
 <div class="billingHero">
 <div class="billTitle"><div class="tinyTitle">${I('Calculator',16)} 成本测算　 /　假设账单</div>
 <h1>模型调用成本</h1><div class="money"><span>¥</span>${number(total)}</div>
 <p>每月输入 4.2 亿、输出 8,400 万 tokens。<br>缓存命中率为 <b>${choices.rate}%</b> 时，每月可节省 <b>${currency(cut)}</b>。</p></div>
 ${costRing()}</div>
 <div class="ledger">
 <section><div class="tinyTitle">01　 /　调整假设</div>${pairHead('输入缓存命中率','<strong>'+choices.rate+'%</strong>')}
 <div class="rateRail">${[0,20,40,60,80,100].map(n=>option('rate',n,n+'%')).join('')}</div>
 <div class="saving"><div>无缓存月费<b>${currency(full)}</b></div><div>月费降幅<b>${pct(full,total)}</b></div></div>
 <p>命中率每增加 20 个百分点，预计少付 ¥756。输出费用维持 ¥3,024，仍需单独控制生成长度。</p></section>
 <section><div class="tinyTitle">02　 /　费用明细</div>${billLines()}<p>按每百万 tokens 计价。单价为示例，未计缓存写入、存储、税费及折扣。</p></section></div></div>`
}
function costPaper(){
 const {total,cut,full}=quote()
 return `<div class="accountMini"><div><h1>模型调用成本</h1><div class="money"><span>¥</span>${number(total)}</div><p>预估月费 · 人民币</p></div>${costRing()}</div>
 <div class="iBench"><div>命中率<b>${choices.rate}%</b></div><div>月省金额<b>${currency(cut)}</b></div><div>月费降幅<b>${pct(full,total)}</b></div></div>
 <section><h2>按月拆分</h2>${billLines()}<div class="pNotes">每百万 tokens 的假设单价，未计写入、存储、税费与折扣。</div></section>
 <section><h2>节省空间</h2><p>无缓存时每月 ${currency(full)}。命中率每增加 20 个百分点，月费可减少 ¥756，输出费用仍为 ¥3,024。要进一步控制成本，还需要关注生成长度。</p></section>`
}
const errors=archive.outage,failed=sum(errors),peak=Math.max(...errors)
const timeAt=i=>'09:'+idx(30+i)
const events=[[5,'异常开始','新版本开始接收流量，首分钟有 8 次请求失败。'],[10,'错误高峰','211 次请求失败，错误率升至 21.1%。关键日志出现连接池等待超时。'],[17,'开始回滚','流量逐步切回旧版，当分钟有 112 次请求失败。'],[23,'恢复服务','从这一分钟起，观测窗口内未再出现失败请求。']]
function pulse(){
 return `<div class="pulse"><svg viewBox="0 0 900 174" preserveAspectRatio="none" aria-label="每分钟失败请求数，最高每分钟 211 次">
 <defs><linearGradient id="apricot" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#ffb278"/><stop offset="1" stop-color="#ffe2c7"/></linearGradient></defs>
 ${series(4,i=>`<path d="M0 ${i*54+8}h900" stroke="#dedede" stroke-width="1" stroke-dasharray="3 5"/>`)}
 ${errors.map((n,i)=>`<g>${series(4,j=>`<rect x="${i*30+2+j*6.6}" y="${170-Math.max(4,n*.75)}" width="5.45" height="${Math.max(4,n*.75)}" rx="1.6" fill="${i===choices.minute?'#000':n?'url(#apricot)':'#ccc'}"/>`)}</g>`).join('')}
 </svg><div class="pulseTicks">${[0,5,10,15,20,25,30].map(i=>`<span>${i===30?'10:00':timeAt(i)}</span>`).join('')}</div></div>`
}
function chosenEvent(){
 const [m,title,detail]=events.find(r=>r[0]===choices.minute)
 return `<div class="eventDetail"><strong>${timeAt(m)}　${title}</strong><p>${detail}</p></div>`
}
const reviewSteps=[['用户影响','09:35 至 09:53 共有 1,826 次请求失败，占这 18 分钟请求量的 10.14%。没有用户去重信息。'],['根因判断','连接池超时是排查线索。回滚后恢复支持版本相关的判断，还需对照两版配置和等待时长。'],['下一次发布','先在小流量下回放，比较两版连接等待分布，增加按版本统计的错误率告警。']]
function outageReport(){
 return `<div class="folio logbook">
 <div class="eventTitle"><div>${keyline('INC–018　/　POSTMORTEM','模拟故障')}
 <h1>发布后的 <span>18</span> 分钟</h1><p>接口错误率一度升至 21.1%。回滚后服务恢复，具体触发条件仍在排查。</p></div>
 <div class="failureCount"><span>失败请求</span><b>${number(failed)}</b><small>09:35 — 09:53</small></div></div>
 <section class="signal">${pairHead('每分钟失败请求数','<small>每格 1 分钟　/　每分钟 1,000 次请求</small>')}${pulse()}
 <div class="eventPicker">${events.map(([m,t])=>option('minute',m,`<span>${timeAt(m)}</span>${t}`)).join('')}</div>${chosenEvent()}</section>
 ${columns(reviewSteps)}</div>`
}
function outagePaper(){
 return `<div class="eventTitle"><h1>发布后的 <span>18</span> 分钟</h1></div><p>09:35 至 09:53，18,000 次请求中有 <b>1,826 次失败</b>。峰值错误率 21.1%，回滚后服务恢复。</p>
 <section><h2>每分钟失败请求数</h2>${pulse()}${chosenEvent()}</section>
 <section><h2>事件时间线</h2><div class="incidentList">${events.map(([m,t])=>`<div><b>${timeAt(m)}</b>${t}<span>${errors[m]} 次失败</span></div>`).join('')}</div></section>
 <section><h2>还需要验证什么？</h2><p>日志指向连接池等待超时。回滚后的恢复支持版本相关的判断。建议在小流量下对照两版配置与等待分布，验证触发条件。</p></section>`
}

const caps=[16,32,64,128],policy=['FIFO','LRU','LFU']
const trafficNotes=['八成请求集中访问固定的 24 个键。LFU 能保留高频对象。','每 600 次请求更换一次热点。旧热点积累的频次会拖慢 LFU 适应新流量的速度。','每 300 次请求中插入 100 次连续扫描，考察批量访问对热点的影响。']
function cacheRun(){
 const run=archive.cache[choices.traffic],row=run.hits[choices.capacity],top=row.indexOf(Math.max(...row))
 return {run,row,top,cap:caps[choices.capacity]}
}
function cacheMatrix(){
 const {row,top}=cacheRun()
 return `<div class="matrixRow">${row.map((v,i)=>{
 const rate=v/120,px=Math.round(rate)
 return `<div class="matrix ${top===i?'winner':''}">
 <div class="matName">${policy[i]}${i===top?'<em>最高</em>':''}</div>
 <strong>${rate.toFixed(2)}<small>%</small></strong>
 <div class="pixels" aria-hidden="true">${series(100,j=>`<i class="${j<px?'full':''}"></i>`)}</div>
 <span>${number(v)} 次命中</span></div>`
 }).join('')}</div>`
}
function verdictLine(){
 const {row,top}=cacheRun()
 const d=(row[top]-row.slice().sort((a,b)=>b-a)[1])/120
 return `<p class="verdictLine">当前 <b>${policy[top]}</b> 命中率最高，领先第二名 <b>${d.toFixed(2)}</b> 个百分点。${trafficNotes[choices.traffic]}</p>`
}
function cacheTable(){
 return `<div class="capTable"><div><span>容量</span>${policy.map(v=>`<span>${v}</span>`).join('')}</div>${cacheRun().run.hits.map((r,i)=>`<div class="${i===choices.capacity?'atCap':''}"><span>${caps[i]} 条</span>${r.map(n=>`<span class="${n===Math.max(...r)?'best':''}">${(n/120).toFixed(2)}%</span>`).join('')}</div>`).join('')}</div>`
}
function cacheReport(){
 return `<div class="folio cacheLab">
 <div class="cacheTitle"><div>${keyline('CACHE　/　BENCHMARK','本地回放')}<h1>三种缓存策略怎么选？</h1>
 <p>同一组 12,000 次请求，对比先进先出、最近最少使用和最不常用三种淘汰方式。</p></div>
 <div class="cacheOpts"><div>流量${options('traffic',archive.cache.map(t=>t.name))}</div><div>容量${options('capacity',caps)}</div></div></div>
 ${cacheMatrix()}
 <div class="matFoot">每格代表约 1 个百分点，点阵取整。精确命中率见上方数值。</div>
 <div class="cacheResults"><div><h2>${cacheRun().run.name}　/　容量 ${cacheRun().cap} 条</h2>${verdictLine()}<p>每次从空缓存开始。LFU 只记录驻留期间的频次，同频时先淘汰最久未访问的对象。本次只比较命中率，未测内存与更新开销。</p></div><div>${cacheTable()}</div></div></div>`
}
function cachePaper(){
 return `<div class="iLead"><h1>三种缓存策略怎么选？</h1></div><p>${cacheRun().run.name} · 容量 ${cacheRun().cap} 条 · 同序列冷启动</p>${cacheMatrix()}<div class="pNotes">每格约 1 个百分点，点阵取整，上方显示精确命中率。</div>${verdictLine()}
 <section><h2>改变容量后</h2>${cacheTable()}</section>
 <section><h2>如何理解结果</h2><p>FIFO 按到达顺序淘汰，LRU 看最近访问时间，LFU 看驻留期间访问频次。本次只比较命中率，实际选型还需评估内存与更新代价。</p></section>`
}
const zipped=archive.bundle
function zipFacts(){
 const [level,bytes]=zipped.levels[choices.level]
 return {level,bytes,delta:pct(zipped.size,bytes)}
}
function zipBars(){
 const {level,bytes}=zipFacts()
 return `<div class="zipBars">${[['CSV 原文件',zipped.size],['Gzip · '+level+' 级',bytes]].map(([k,n])=>`<div><div><span>${k}</span><b>${number(n)} B</b></div><div><i style="width:${100*n/zipped.size}%"></i></div></div>`).join('')}</div>`
}
const zipSections=[['背景','9,600 行计时数据以 CSV 导出，原文件占 320,647 字节。批量归档会反复传输相同的字段结构。'],['目标','文件体积至少缩小 50%，解压后与原始 CSV 逐字节一致。保留普通 CSV 作为兼容选项。']]
function bundleReport(){
 const {level,bytes,delta}=zipFacts()
 return `<div class="folio fileSheet">
 <div class="zipHero"><div>${keyline('PR #142　 /　EXPORT','示例变更')}
 <h1>CSV 导出<span>压缩</span></h1><p>使用 Gzip ${level} 级压缩，导出体积减少 <b>${delta}</b>。<br>解压回读 9,600 行实验记录，内容校验通过。</p>
 <div class="barCode"><i></i>RAW–09600　/　CSV.GZ</div></div>${caseImg('bundle')}</div>
 <div class="zipStory">${zipSections.map(([a,b],i)=>`<div>${ordinal(i+1,a)}<p>${b}</p></div>`).join('')}</div>
 <section class="zipResult"><div>${ordinal(3,'压缩效果')}<strong>−${delta}</strong><p>节省 ${number(zipped.size-bytes)} 字节</p></div>
 <div>${pairHead('文件大小',options('level',['1 级','6 级','9 级']))}${zipBars()}</div></section>
 <div class="sourcefoot">${I('Info',15)}<span>同一份原始 CSV 在本地压缩。9 级比 6 级仅少 427 字节。未测压缩时间，实际下载速度还取决于网络。</span></div></div>`
}
function bundlePaper(){
 const {level,bytes,delta}=zipFacts()
 return `<div class="zipMini"><div><small>GZIP　/　${level} 级</small><h1>CSV 导出<br>压缩</h1></div>${caseImg('bundle')}</div>
 <div class="zipTotal"><b>−${delta}</b><span>节省 ${number(zipped.size-bytes)} 字节<br>解压校验通过</span></div>
 ${zipSections.map(([a,b],i)=>`<section>${ordinal(i+1,a)}<p>${b}</p></section>`).join('')}
 <section>${ordinal(3,'压缩效果')}${zipBars()}<p>同一份 CSV 在 9 级比 6 级仅少 427 字节。这里比较文件体积，实际下载耗时还取决于网络。</p></section>`
}
function caseCSV(){
 return ({
 weekly:()=>[['日期','星期','模块','计划','交付','记录'],...week],
 brief:()=>[['样本','首句','第二句','第三句','参照句序号','关键词选句序号'],...notes],
 cost:()=>[['缓存命中率(%)','计费项','用量(百万 tokens)','单价(元)','金额(元)'],...quote().rows.map(t=>[choices.rate,...t])],
 outage:()=>[['时间','请求数','失败数','事件'],...errors.map((n,i)=>[timeAt(i),1000,n,events.find(e=>e[0]===i)?.[1]||''])],
 cache:()=>[['流量','容量','请求数','FIFO命中','LRU命中','LFU命中'],...archive.cache.flatMap(r=>r.hits.map((t,i)=>[r.name,caps[i],12000,...t]))],
 bundle:()=>[['等级','原文件字节','压缩后字节','逐字节相同'],...zipped.levels.map(([n,b])=>[n,zipped.size,b,'是'])]
 })[current.key]()
}
