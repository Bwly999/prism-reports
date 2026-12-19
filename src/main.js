const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)]
const {bench:db,art,chip,icons}=INPUT, last=db.points.at(-1), first=db.points[0]
const number=(n,k=0)=>Number(n).toLocaleString('en-US',{minimumFractionDigits:k,maximumFractionDigits:k})
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
const pct=(a,b)=>(100*Math.abs((b-a)/a)).toFixed(1)+'%'
const faster=pct(last.a.p95,last.b.p95),boost=(last.b.qps/last.a.qps).toFixed(2)
const I=(name,size=18,cls='')=>`<svg viewBox="0 0 24 24" width="${size}" height="${size}" class="icon ${cls}" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${icons[name]||''}</svg>`
const idx=n=>String(n).padStart(2,'0')
const series=(n,f)=>Array.from({length:n},(_,i)=>f(i)).join('')
const tabs=[
 ['lab','实验报告','FlaskConical','向量检索性能优化实验','先写清实验假设和通过条件。用四个同口径指标展示基线、实验值与相对变化或百分点。主图按规模切换延迟、吞吐量、召回率。列出关键发现、反例、复现方法和原始值。'],
 ['pr','PR 报告','GitPullRequest','向量检索性能优化','只写背景、目标、效果。用简明的前后对照把目标与实际结果对应起来。'],
 ['issue','问题分析','ScanSearch','召回率背后的漏检问题','从异常样本切入，区分影响面和严重性。将复现步骤、排除证据、根因与修复验证关联到同一条记录，允许对比不同修复参数。给出责任边界与待验证项。'],
 ['compare','前后对比','Columns2','实验前后效果对比','用相同条件下的基线与实验数据对照。标出绝对差、变化比例、代价和样本规模。'],
 ['tech','技术分析','Cpu','IVF 索引的精度与成本','绘制计算路径。用交互式参数和同一口径的实测列展示代价，分别给出可行区间、限制条件、最小可行配置及失效边界。']
].map(([key,title,icon,h,desc])=>({key,title,icon,h,desc}))
let current=null,metric='p95',timer,focused=19,whichTrace=0,probe=8,techN=8,scaleIndex=19,percentile=95
const glyph=(s,c='')=>`<span class="glyph ${c}">${I(s,19)}</span>`
const head=(name,icon,rest='')=>`<div class="boxhead"><h2>${icon?I(icon,21):''}${name}</h2>${rest}</div>`
const meta=items=>`<div class="metadata">${items.map(([ic,t])=>`<span>${I(ic,16)}${t}</span>`).join('')}</div>`
const seg=(name,opts,value)=>`<div class="seg">${opts.map(([k,t])=>`<button data-op="${name}" data-v="${k}" aria-pressed="${value==k}">${t}</button>`).join('')}</div>`
const button=(op,icon,t,v='',cls='')=>`<button class="${cls}" data-op="${op}" data-v="${v}">${icon?I(icon,16):''}${t}</button>`
const tag=(label,tone='ok')=>`<span class="tag ${tone}"><i></i>${label}</span>`
const table=(cols,rows,cl='')=>`<div class="tablewrap"><table class="tbl ${cl}"><thead><tr>${cols.map(c=>`<th>${c}</th>`).join('')}</tr></thead><tbody>${rows.map(row=>`<tr>${row.map((c,j)=>`<td data-label="${cols[j]||""}">${c}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`
const section=(title,str,icon='')=>`<section class="box regular">${head(title,icon)}${str}</section>`
const stamp=(text,status='')=>`<div class="stamp"><span>${text}</span>${status}</div>`
const author=()=>meta([['CalendarDays',db.date.replaceAll('-','.')],['Database','10 万条合成向量'],['Cpu','CPU 单线程']])
const next=(to,t)=>`<button class="next" data-op="nav" data-v="${to}">${t}${I('ArrowRight',16)}</button>`
const footer=()=>`<footer class="limit"><span>Prism <i>/</i> ${current.title}</span><span>${pageNote()}</span><button onclick="window.scrollTo({top:0,behavior:'smooth'})">回到顶部 ${I('ArrowUp',14)}</button></footer>`
function pageNote(){
 if(current.key==='compare')return '合成向量　·　480 条查询　·　单线程配对实测'
 if(current.key==='pr')return 'PR 示例　·　10 万条合成向量实测'
 return 'NumPy '+db.numpy+'　·　合成数据实测　·　固定种子 2026'
}
function navigate(key){
 current=tabs.find(t=>t.key===key)||tabs[0]
 document.title=current.h+' · Prism'
 document.body.dataset.page=current.key
 $('#sections').innerHTML=tabs.map(t=>button('nav',t.icon,t.title,t.key,t===current?'active':'')).join('')
 $('#reader').className=current.key
 $('#reader').innerHTML=({lab:experiment,pr:pullRequest,issue:incident,compare:comparison,tech:technical})[current.key]()+footer()
 $('#sections button.active').setAttribute('aria-current','page')
 if(current.key==='lab')chartEvents()
 if(current.key==='compare')compareEvents()
 if(current.key==='tech')techEvents()
 if(current.key==='issue')traceEvents()
 $('#popover').hidden=true
 let nav=$('#sections'),btn=$('#sections .active')
 nav.scrollLeft=btn.offsetLeft-nav.offsetLeft-nav.clientWidth/2+btn.clientWidth/2
 window.scrollTo(0,0)
 if(location.hash!=='#'+current.key)try{history.replaceState(null,'','#'+current.key)}catch{}
}
function msg(text){
 const el=$('#toast')
 ;($('#sheet').open?$('#sheet'):document.body).appendChild(el)
 clearTimeout(timer);el.textContent=text;el.classList.add('live');timer=setTimeout(()=>el.classList.remove('live'),2600)
}
function spark(points,color,id){
 let a=Math.min(...points),b=Math.max(...points)
 let ar=points.map((v,i)=>[3+i*102/(points.length-1),35-29*(v-a)/(b-a||1)])
 let d=curve(ar)
 return `<svg class="spark" viewBox="0 0 110 46" aria-hidden="true"><defs><linearGradient id="grad${id}" x1="0" y1="0" x2="0" y2="1"><stop stop-color="${color}" stop-opacity=".26"/><stop offset="1" stop-color="${color}" stop-opacity="0"/></linearGradient></defs><path d="${d}V45H3Z" fill="url(#grad${id})"/><path d="${d}" fill="none" stroke="${color}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/><circle cx="105" cy="${ar.at(-1)[1]}" r="2.7" fill="${color}"/></svg>`
}
function curve(points){
 return points.map(([x,y],i)=>{
 if(!i)return 'M'+x+','+y
 const [a,b]=points[i-1],gap=(x-a)*.38
 return 'C'+[a+gap,b,x-gap,y,x,y].join(' ')
 }).join('')
}
function observations(list){return `<div class="findings">${list.map(([title,txt],i)=>`<div class="finding"><span>${idx(i+1)}</span><div><h3>${title}</h3><p>${txt}</p></div></div>`).join('')}</div>`}
function experiment(){
 const A=last.a,B=last.b
 const metrics=[
 ['Timer','P95 延迟',number(B.p95,2),'ms','p95','#77c7fb','ArrowDown',faster,'越低越好，95% 的查询耗时不超过这个值。'],
 ['Zap','吞吐量',number(B.qps),'QPS','qps','#6bceb6','ArrowUp',pct(A.qps,B.qps),'单线程逐条执行时，每秒可完成的查询数。'],
 ['Target','Recall@10',number(B.recall,2),'%','recall','#82b9f8','ArrowDown',(100-B.recall).toFixed(2)+' pp','实验组与精确检索的前十名平均重合率。pp 表示百分点。'],
 ['Layers3','候选向量数',number(B.candidates),'条','candidates','#f4b779','ArrowDown',pct(A.candidates,B.candidates),'单次查询实际进入精确打分的向量数，取 480 次平均。']
 ]
 const cards=metrics.map(([icon,title,v,unit,key,color,arrow,delta,desc])=>{
 let baseline=key==='recall'?'100%':number(A[key],key==='p95'?2:0)
 return `<article class="box stat" style="--tone:${color}"><div class="statname">${I(icon,17)}${title}<button aria-label="说明：${title}" class="info" data-op="info" data-v="${desc} 迷你图按数据量从 0.5 万至 10 万排列。">${I('Info',14)}</button></div><strong>${v}<small class="${unit==='%'?'pc':''}">${unit}</small></strong><div class="delta"><b class="${key==='recall'?'cost':''}">${I(arrow,13)}${delta}</b> <span>基线 ${baseline}</span></div>${spark(db.points.map(pt=>pt.b[key]),color,key)}</article>`
 }).join('')
 return `<div class="intro"><div class="limit hero">
 <div class="heroArt" aria-hidden="true"><img src="${art}" alt=""><div class="pins">${[[34,40],[58.5,13],[73,52],[90,32]].map(([x,y],i)=>`<i style="left:${x}%;top:${y}%;--len:${[33,68,40,44][i]}px"></i>`).join('')}</div></div>
 <div class="herotext">${stamp('EXP–024',tag('已完成'))}
 <h1>向量检索性能优化实验</h1>
 <p>对比 Flat 全量检索与 IVF 分区检索，评估不同数据规模下的速度与召回率。</p>
 ${author()}</div>
 </div></div>
 <div class="limit content">
 <div class="metrics">${cards}</div>
 <div class="duo">
 <section class="box performance">
 ${head('性能趋势','',seg('metric',[['p95','P95 延迟'],['qps','吞吐量'],['recall','召回率']],metric))}
 <div id="perfPlot">${timeChart()}</div>
 </section>
 <section class="box insights">
 ${head('关键发现','Lightbulb')}
 ${observations([
 ['检索延迟降低 <em>'+faster+'</em>','10 万条向量，P95 从 '+number(A.p95,2)+' ms 降到 '+number(B.p95,2)+' ms。'],
 ['吞吐量达到基线的 <em>'+boost+' 倍</em>','单次只扫描约 1.25 万条候选向量，每秒可完成 '+number(B.qps)+' 次查询。'],
 ['平均召回率 <em>'+B.recall.toFixed(2)+'%</em>','480 条查询中有 40 条漏检。建议先复核低召回样本，再做线上验证。']
 ])}${next('issue','查看漏检原因')}
 </section>
 </div>
 <section class="box regular">
 ${head('实验明细','',button('csv','Download','下载 CSV','','outline'))}
 <p class="subtle">相同的 480 条查询，逐个增加索引中的向量数量。每档先预热 24 次，再交替执行两种方法。</p>
 ${table(['数据量','Flat · P95','IVF · P95','延迟降幅','IVF · QPS','Recall@10'],db.points.filter((p,i)=>[1,3,7,11,15,19].includes(i)).map(({size,a,b})=>[number(size),a.p95.toFixed(2)+' ms',b.p95.toFixed(2)+' ms','<span class="green">−'+pct(a.p95,b.p95)+'</span>',number(b.qps),b.recall.toFixed(2)+'%']))}
 </section>
 ${section('实验设计与边界',`<div class="method"><div><h3>检验什么</h3><p>只查最接近的 8 个分区，能否在 10 万条数据上将 P95 至少减半，并保留 99% 以上的前十名结果？这次样本满足两项条件。</p></div><div><h3>如何复现</h3><p>用 64 个已知中心生成 128 维归一化向量。对查询和候选做内积，使用 Flat 前十名作为参照。计时包含分区选择与取回 ID。</p></div><div><h3>适用范围</h3><p>只测单线程、单轮的内存检索。未计建索引、网络和并发开销。已知中心有利于分区检索，真实语料需要另测。</p></div></div>`+next('tech','分析分区数量与召回率的关系'))}
 </div>`
}
function timeChart(){
 const cfg={p95:['ms',0,6,6],qps:['QPS',0,30000,6],recall:['%',92,102,5]}[metric]
 let [unit,min,max,ticks]=cfg
 let pts=db.points
 if(metric==='qps')max=Math.ceil(Math.max(...pts.flatMap(pt=>[pt.a.qps,pt.b.qps]))/6000)*6000
 function xy(key){return pts.map((pt,i)=>[i*900/19,280-(pt[key][metric]-min)*280/(max-min)])}
 let lines=[['a','#a0a0a0'],['b','#111111']].map(([k,col])=>{
 let ar=xy(k),path=curve(ar)
 return `<path d="${path}V280H0Z" fill="url(#wash${k})"/><path d="${path}" vector-effect="non-scaling-stroke" fill="none" stroke="${col}" ${k==='a'?'stroke-dasharray="6,5"':''} stroke-linecap="round" stroke-width="${k==='b'?2.8:2.2}"/>`
 }).join('')
 const ticksLeft=series(ticks+1,i=>`<div class="gridrow" style="bottom:${i/ticks*100}%"><span>${number(min+(max-min)*i/ticks)}${metric==='recall'?'%':''}</span></div>`)
 return `<div class="legrow"><div class="leg"><span><i></i>IVF 实验组</span><span><i></i>Flat 基线组</span></div><small>${unit==='%'?'召回率':'单位 · '+unit}</small></div>
 <div class="chartbox ${metric}"><div class="graph" data-min="${min}" data-max="${max}" tabindex="0" role="slider" aria-valuemin="1" aria-valuemax="20" aria-label="按左右方向键查看不同数据规模的指标">
 ${ticksLeft}
 <svg viewBox="0 0 900 280" preserveAspectRatio="none" class="curve"><defs>${['#cccccc','#89d6ff'].map((c,i)=>`<linearGradient id="wash${i?'b':'a'}" x1="0" y1="0" x2="0" y2="1"><stop stop-color="${c}" stop-opacity="${i?.26:.13}"/><stop offset="1" stop-color="${c}" stop-opacity=".01"/></linearGradient>`).join('')}</defs>${lines}</svg>
 ${pts.map((pt,i)=>(i%2===1||i===0)?`<span class="xTick t${i}" style="left:${i*100/19}%">${pt.size/10000}</span>`:'').join('')}
 <div class="probe"></div><div class="tooltip" hidden></div></div></div>
 <div class="xTitle">向量规模（万条）</div>`
}
function chartEvents(){
 const g=$('.graph'),tip=$('.tooltip')
 function pick(i,active){
  i=Math.max(0,Math.min(19,i));focused=i
  const pt=db.points[i],p=i/19*100
  g.setAttribute('aria-valuenow',i+1)
  let marker=g.querySelector('.probe')
  marker.style.left=p+'%'
  marker.classList.toggle('show',active)
  marker.innerHTML=['a','b'].map(k=>{
    let y=280*(Number(g.dataset.max)-pt[k][metric])/(Number(g.dataset.max)-Number(g.dataset.min))
    return `<i class="pt ${k}" style="top:${100*y/280}%"></i>`
  }).join('')
  let fmt=v=>metric==='p95'?number(v,2)+' ms':metric==='recall'?number(v,2)+'%':number(v)+' QPS'
  g.setAttribute('aria-valuetext',pt.size+' 条，IVF '+fmt(pt.b[metric])+'，Flat '+fmt(pt.a[metric]))
  tip.hidden=!active
  if(active){
   tip.innerHTML=`<strong>${number(pt.size)} 条向量</strong><div>IVF <b>${fmt(pt.b[metric])}</b></div><div>Flat <b>${fmt(pt.a[metric])}</b></div>`
   tip.style.left='clamp(-8px, calc('+p+'% + '+(p>54?'-164px':'11px')+'), 100% - 155px)'
  }
 }
 pick(19,false)
 const probe=e=>pick(Math.round((e.clientX-g.getBoundingClientRect().left)/g.clientWidth*19),true)
 g.onpointermove=probe;g.onpointerdown=probe
 g.onpointerleave=g.onblur=()=>pick(19,false)
 g.onkeydown=e=>{if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();pick(focused+(e.key==='ArrowLeft'?-1:1),true)}}
}
