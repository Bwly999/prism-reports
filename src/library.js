const archive=INPUT.cases
const extras=[
 ['weekly','研发周报','CalendarDays','工作台研发周报','把项目节奏放进日历。按天分解计划数和交付数，明确本周成果、延误原因与下一步负责人。','WEEK 24','演示周报 · 2026.06.08 — 06.12'],
 ['brief','摘要评测','BookOpen','哪句话值得留下？','在一组相同文本上比较两种摘要策略，给出人工参照、选句规则、命中与失败示例。','NOTE 01','自编短文 · 手工标注 · 规则实测'],
 ['cost','调用成本','Calculator','模型调用成本','拆分未缓存输入、缓存读取与输出费用。允许按单个假设调整预算，列明单价和未计成本。','COST 06','演示用量与假设单价 · 人民币'],
 ['outage','故障复盘','Activity','发布后的 18 分钟','按分钟说明异常范围，区分检测、干预和恢复时点，区分证据与尚待验证的根因。','INC 018','模拟故障 · 每分钟 1,000 次请求'],
 ['cache','缓存选型','Boxes','三种缓存策略怎么选？','在相同请求序列和容量限制下回放不同策略，报告命中率和失效边界，并给出选择依据。','BENCH 03','本地模拟回放 · 每组 12,000 次请求'],
 ['bundle','PR 报告','GitPullRequest','CSV 导出压缩','用压缩前后的数据展示改动背景、目标和效果。用回读校验和多个档位检验取舍。','PR #142','PR 示例 · 本地 CSV 压缩实测']
].map(([key,title,icon,h,desc,id,note])=>({key,title,icon,h,desc,id,note,extra:true}))
tabs.push(...extras)
const styles={
 weekly:['台历周刊','项目沟通'],brief:['人文书刊','评测研究'],cost:['薄荷账单','评测研究'],
 outage:['事件时间线','问题诊断'],cache:['像素矩阵','工程决策'],bundle:['浅紫工艺','项目沟通'],
 pr:['银白科技','项目沟通'],lab:['点阵实验室','评测研究'],issue:['样本格阵','问题诊断'],
 compare:['极简双线','评测研究'],tech:['透明线框','工程决策']
}
const extraHints={
 weekly:['本周计划及验收记录','各工作日完成数与延误项','下一步动作、时间和负责人','用浅黄色台历与黑色大数字做主视觉，日历按实际工作日排列。分开标注完成和顺延。'],
 brief:['原文和取样方式','人工参照与评分口径','逐条选句、命中结果和失败例证','采用暖白书页、宋体大标题、细分隔线和开卷线稿。选一条能揭示局限的原文，让读者直接核对判断。'],
 cost:['用量、计费币种和周期','单价及其生效范围','基线账单、假设与未计费用','用薄荷绿圆环和账单式明细，每项保留单位、数量与金额。情景预测应与真实扣费清楚区分。'],
 outage:['请求日志与统计粒度','发生、发现、止损、恢复的时间','支持根因的证据和可验证的后续动作','以浅杏色时间轴对齐逐分钟影响和事件节点。把已知事实与待验证的假设分列。'],
 cache:['候选策略、流量与容量','同序列的回放记录','各档胜负及适用边界','用黑白点阵突出命中率，用对照表揭示变化。准确读数放在点阵旁，说明取整规则。'],
 bundle:['变更前的文件与传输需求','体积目标与兼容性条件','逐档体积与回读校验','使用淡紫背景、立体文件与印刷刻度。只讲背景、目标、效果，缩减率和内容一致性同等重要。']
}
let group='全部',mode='web',lastReport=null
const everyday=['pr','issue','lab','compare','tech']
const more=['weekly','outage','cost','cache','brief','bundle']
const libraryKeys=[...everyday,...more]
function route(key){
 return key+(mode==='paper'?'/poster':'')
}
const skillGuide='https://github.com/Bwly999/prism-reports#安装-prism-skill'
function catalog(){
 const keys=libraryKeys.filter(k=>group==='全部'||styles[k][1]===group)
 const filters=['全部','项目沟通','评测研究','问题诊断','工程决策']
 return `<div class="limit libraryPage">
 <div class="libTop"><div><h1>报告案例库<sup>${tabs.length}</sup></h1></div>
 <div class="seg">${[['web','Monitor','网页'],['paper','Image','一图流']].map(([k,i,t])=>`<button data-op="display" data-v="${k}" aria-pressed="${mode===k}">${I(i,16)}${t}</button>`).join('')}</div></div>
 <div class="filters">${filters.map(g=>`<button data-op="filter" data-v="${g}" aria-pressed="${group===g}">${g}</button>`).join('')}</div>
 ${group==='全部'?shelf(everyday,'常用报告','primaryShelf')+shelf(more,'更多场景','otherShelf'):shelf(keys)}
 <footer class="libraryTools">
 <a href="https://bwly999.github.io/prism-reports/dense/">高密版案例 ↗</a>
 <a href="${skillGuide}">安装 Prism Skill ↗</a>
 <a href="https://bwly999.github.io/prism-reports/Prism-skill.zip" download>下载 Skill 包 ↓</a>
 </footer>
 </div>`
}
function shelf(keys,title='',style=''){
 const label=title?`<h2 class="shelfTitle">${title}</h2>`:''
 return `${label}<div class="shelf thumb${mode} ${style}">${keys.map(k=>{
  const d=tabs.find(r=>r.key===k),photo=INPUT.thumb?.[mode]?.[k]
  return `<a class="book" href="#${route(k)}" data-op="nav" data-v="${route(k)}"><div class="previewBox hue-${k}">${photo?`<img alt="" src="${photo}">`:''}</div>
  <div class="bookName"><div><h3>${d.h}</h3><span>${d.title}　 /　${styles[k][0]}</span></div>${I('ArrowUpRight',19)}</div></a>`
 }).join('')}</div>`
}
function selectLibrary(op,v){
 if(op==='display'){
  mode=v
  history.replaceState(null,'','#'+route('library'))
 }
 else group=v
 $('#reader').innerHTML=catalog()
 $('#reader button[data-op="'+op+'"][aria-pressed=true]').focus({preventScroll:true})
}
function libraryHeader(){
 $('#browse').innerHTML=I('LayoutGrid',16)+'案例库<span>'+tabs.length+'</span>'
 $('#back').innerHTML=I('ArrowRight',16)+'返回报告'
}
function navigate(path){
 const poster=path.endsWith('/poster')
 const key=poster?path.slice(0,-7):path
 const d=tabs.find(t=>t.key===key)
 if(!d&&key!=='library')return navigate('library')
 const isLib=key==='library'
 if(d)current=d
 const prior=document.body.dataset.page
 if(isLib){
  mode=poster?'paper':'web'
  if(current)lastReport=current.key
 }
 document.title=(isLib?'报告案例库':current.h)+' · Prism'
 document.body.dataset.page=key
 $('#browse').setAttribute('aria-pressed',isLib)
 $('#sections').hidden=isLib
 $('.actions').hidden=isLib
 $('#back').hidden=!isLib||!lastReport
 $('#repo').hidden=!isLib||!!lastReport
 const reader=$('#reader')
 reader.className=key
 if(isLib){
  reader.innerHTML=catalog()
 }else{
  const nav=$('#sections')
  nav.innerHTML=(d.extra?more:everyday).map(k=>tabs.find(t=>t.key===k)).map(t=>button('nav',t.icon,t.title,t.key,t===d?'active':'')).join('')
  const btn=nav.querySelector('.active')
  btn.setAttribute('aria-current','page')
  nav.scrollLeft=btn.offsetLeft-nav.clientWidth/2+btn.clientWidth/2
  reader.innerHTML=({lab:experiment,pr:pullRequest,issue:incident,compare:comparison,tech:technical,...caseLayouts})[key]()+footer()
  ;({lab:chartEvents,compare:compareEvents,tech:techEvents,issue:traceEvents})[key]?.()
 }
 $('#popover').hidden=true
 window.scrollTo(0,0)
 if(location.hash!=='#'+path)try{history[prior?'pushState':'replaceState'](null,'','#'+path)}catch{}
 if(poster&&!isLib)openPoster()
}
function reportId(){return current.id||{pr:'PR #128',issue:'RCA–008',compare:'EXP–024',lab:'EXP–024',tech:'IVF–FLAT'}[current.key]}
function extraFoot(){return current.note}
