const improvement=(p,k)=>pct(p.a[k],p.b[k])
const cardsFor=(p,selected)=>[
 ['p95','Timer','P95 延迟','ms',2,true],
 ['qps','Zap','每秒查询数','QPS',0,false],
 ['recall','Target','前十名召回率','%',2,false]
].map(([k,icon,label,unit,digits,low])=>{
 if(k==='p95'&&selected)label='P'+percentile+' 延迟'
 const a=selected&&k==='p95'?selected.a:p.a[k],b=selected&&k==='p95'?selected.b:p.b[k],up=b>a
 return {k,icon,label,unit,difference:b-a,a:number(a,digits),b:number(b,digits),left:a/(Math.max(a,b)||1)*100,right:b/(Math.max(a,b)||1)*100,
 gain:low?!up:up,up,delta:k==='recall'?Math.abs(a-b).toFixed(2)+' pp':pct(a,b)}
})
function trendBadge(t){
 if(t.difference===0)return '<span class="change flat">持平</span>'
 if(t.delta==='—')return '<span class="change flat">—</span>'
 return `<span class="change ${t.gain?'gain':'loss'}">${I(t.up?'ArrowUpRight':'ArrowDownRight',15)}${t.delta}</span>`}
function metricPanels(p){
 return `<div class="resultBlocks">${cardsFor(p).map(t=>`<article class="outcome">
 <div class="outcomeTop"><h3>${I(t.icon,18)}${t.label}</h3>${trendBadge(t)}</div>
 <div class="values"><span>${t.a}${t.k==='recall'?'<small>%</small>':''}</span>${I('ArrowRight',20)}<strong>${t.b}<small>${t.unit}</small></strong></div>
 <div class="twobars" aria-hidden="true">${bar('前',t.left)}${bar('后',t.right)}</div></article>`).join('')}</div>`
}
function bar(name,v){return `<div><label>${name}</label><span><i style="width:${v}%"></i></span></div>`}
function ordinal(n,x){return `<h2 class="ordinal"><span>${idx(n)}</span>${x}</h2>`}
function chipArt(){
 return `<div class="chipArt" aria-hidden="true"><div class="plan"></div><div class="waferShade"></div>
 <svg viewBox="0 0 620 332" class="axis"><g stroke="#c8c8c8" stroke-width=".9" stroke-dasharray="3 4" fill="none"><path d="M7 84L583 264M14 292L588 20M316 4V324"/></g>
 <g stroke="#929292" stroke-width="1.2">${[[79,107],[553,255],[108,247],[541,42]].map(([x,y])=>`<path d="M${x-5} ${y}h10m-5 -5v10"/>`).join('')}</g></svg>
 <img alt="" src="${chip}"/></div>`
}
function pullRequest(){
 return `<div class="limit prSheet">
 <div class="prHero"><div class="prIntro">
 <div class="prByline"><span class="ticket">${I('GitPullRequest',15)}PR #128</span>${tag('目标达成')}</div>
 <h1>向量检索性能优化</h1>
 <p>分区检索让 P95 延迟降低 <mark>${faster}</mark>，<wbr>前十名召回率为 ${number(last.b.recall,2)}%。</p>
 ${meta([['CalendarDays',db.date.replaceAll('-','.')],['Database','10 万条合成向量'],['Layers3','64 个分区']])}
 </div>${chipArt()}</div>
 <section class="brief">
 <div>${ordinal(1,'背景')}<p>原来每次都要比对 10 万条向量。改用 IVF 后，只搜最相关的 8 个分区，平均比对 ${number(last.b.candidates)} 条。</p></div>
 <div>${ordinal(2,'目标')}<div class="goals"><div>${I('Check',16)}<span>P95 延迟至少降低 <b>50%</b></span></div><div>${I('Check',16)}<span>前十名召回率不低于 <b>99%</b></span></div></div></div>
 </section>
 <section class="effects">
 <div class="effectHead">${ordinal(3,'优化效果')}<button data-op="comparePR" class="jumpLink">查看实验对比 ${I('ArrowUpRight',16)}</button></div>
 ${metricPanels(last)}
 <div class="sourcefoot">${I('Info',15)}<span>同一批 480 次查询中，约 95% 在 1.18 ms 内完成。以全量检索为准，4,800 条目标结果中漏了 46 条，召回率下降 0.96 个百分点（pp）。</span></div>
 </section>
 </div>`
}

function rankAt(arr,p){
 const x=(arr.length-1)*p/100,lo=Math.floor(x),hi=Math.ceil(x)
 return (arr[lo]+(arr[hi]-arr[lo])*(x-lo))/1e6
}
function compareStats(p){
 let before=p.samples.map(t=>t[0]).sort((a,b)=>a-b),after=p.samples.map(t=>t[1]).sort((a,b)=>a-b)
 const a=rankAt(before,percentile),b=rankAt(after,percentile),win=p.samples.filter(r=>r[0]>r[1]).length
 const slower=p.samples.filter(r=>r[0]<r[1]).length
 return {before,after,a,b,win,slower}
}
function latencyPlot(stats){
 let {before,after,a,b}=stats
 const maxVal=Math.max(rankAt(before,99),rankAt(after,99))||1,step=10**Math.floor(Math.log10(maxVal/4)),top=4*step*Math.ceil(maxVal/(4*step))
 let axis=Array.from({length:99},(_,i)=>i+1)
 const d=A=>curve(axis.map(i=>[(i-1)/98*900,250*(1-rankAt(A,i)/top)]))
 const u=(percentile-1)/98*100
 // At 162px (the shortest plot), reserve 29px for each 24px label and its gap.
 const placement=percentile===50?' middle':Math.abs(a-b)*162<29*top?' paired':''
 return `<div class="cdfWrap">
 <div class="yLabel">延迟 / ms</div>
 <div class="cdf" role="img" aria-label="按各组耗时从低到高排列，第 ${percentile} 百分位，实验前 ${a.toFixed(3)}，实验后 ${b.toFixed(3)} 毫秒">
 ${series(5,i=>`<div class="gridrow" style="bottom:${i*25}%"><span>${+((i*top/4).toFixed(3))}</span></div>`)}
 <svg viewBox="0 0 900 250" preserveAspectRatio="none" class="curve"><defs><linearGradient id="gradC" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#9adeff" stop-opacity=".64"/><stop offset="1" stop-color="#ddf6ff" stop-opacity=".4"/></linearGradient></defs>
 <path d="${d(after)}L900 250H0Z" fill="url(#gradC)"/>
 <path d="${d(before)}" vector-effect="non-scaling-stroke" stroke="#9e9e9e" fill="none" stroke-linecap="round" stroke-dasharray="5 5" stroke-width="2.3"/>
 <path d="${d(after)}" vector-effect="non-scaling-stroke" stroke="#111" fill="none" stroke-linecap="round" stroke-width="2.5"/></svg>
 ${[1,25,50,75,99].map(p=>`<span class="xTick" style="left:${(p-1)/98*100}%">P${p}</span>`).join('')}
 <div class="cdfProbe${placement}" style="left:${u}%;--after-width:${b.toFixed(2).length}ch">${[a,b].map((v,i)=>`<div class="curveFlag f${i}" style="bottom:${v/top*100}%"><span>${v.toFixed(2)}</span></div>`).join('')}</div>
 </div></div>`
}
function pairedFinding(p,s){
 const tie=p.samples.length-s.win-s.slower
 return `逐次对照 480 次查询，<b>${s.win}</b> 次更快，${s.slower} 次更慢${tie?'，'+tie+' 次持平':''}。前十名召回率 ${number(p.b.recall,2)}%，${p.b.recall>=99?'达到':'未达到'} 99% 的目标。`
}
function compareInner(){
 const p=db.points[scaleIndex],s=compareStats(p),{a,b}=s
 const fmtA=number(a,2),fmtB=number(b,2)
 return `<div class="compLayout">
 <section class="compPlot">
 ${head('延迟分布','',seg('percentile',[[50,'P50'],[90,'P90'],[95,'P95'],[99,'P99']],percentile))}
 <div class="leg pairKey"><span><i></i>实验前 · Flat</span><span><i></i>实验后 · IVF</span></div>
 ${latencyPlot(s)}
 <p class="plotReading">两组耗时各自从快到慢排列。P${percentile} 表示约 ${percentile}% 的查询在该时间内完成。</p>
 </section>
 <section class="compKey">
 <div><span class="kHead">P${percentile} 延迟${b===a?'持平':b<a?'降低':'增加'}</span><strong class="giant">${a?pct(a,b).slice(0,-1)+'<small>%</small>':'—'}</strong></div>
 <div class="compPair"><div><span>实验前</span><b>${fmtA}<small> ms</small></b></div>${I('ArrowRight',25)}<div><span>实验后</span><b>${fmtB}<small> ms</small></b></div></div>
 <p>${pairedFinding(p,s)}</p>
 </section></div>
 <div class="comparisonList">
 <div class="effectHead"><h2>核心指标对照</h2>${button('csv','Download','导出数据','','outline')}</div>
 <div class="contrastRows">
 <div class="contrastRow fields"><span>指标</span><span>实验前 · Flat</span><span>实验后 · IVF</span><span>变化量</span><span>变化幅度</span></div>
 ${cardsFor(p,s).concat([{k:'candidates',difference:p.b.candidates-p.a.candidates,up:p.b.candidates>p.a.candidates,label:'候选向量数',unit:'条',icon:'Layers3',a:number(p.a.candidates),b:number(p.b.candidates),gain:true,delta:improvement(p,'candidates')}]).map(t=>{
 let d=t.difference
 return `<div class="contrastRow"><span class="labelCol">${I(t.icon,17)}${t.label}</span><span>${t.a} <small>${t.unit}</small></span><span><b>${t.b}</b> <small>${t.unit}</small></span><span>${d===0?'':d>0?'+':'−'}${number(Math.abs(d),t.k==='candidates'||t.k==='qps'?0:2)} <small>${t.k==='recall'?'pp':t.unit}</small></span><span>${trendBadge(t.k==='recall'?{...t,delta:p.a.recall?(100*Math.abs(p.b.recall-p.a.recall)/p.a.recall).toFixed(2)+'%':'—'}:t)}</span></div>`
 }).join('')}
 </div>
 <div class="sourcefoot">${I('Info',15)}<span>变化量为实验后减去实验前，按未舍入的观测值计算。召回率的差值用百分点（pp）表示，变化幅度以实验前为基准。</span></div>
 </div>`
}
function comparison(){
 return `<div class="limit comparePage"><div class="compIntro">
 <div>${stamp('EXP–024　/　BEFORE & AFTER')}<h1>实验前后效果对比</h1>
 <p>用 480 次相同查询，比较全量检索和分区检索（选取 8 个分区）的速度与召回率。</p></div>
 <div class="sizeSelect"><label for="cohort">向量规模</label><div>${I('Database',16)}<select id="cohort">${db.points.map((p,i)=>`<option value="${i}" ${i===scaleIndex?'selected':''}>${p.size/10000} 万条向量</option>`).join('')}</select>${I('ChevronDown',16)}</div></div>
 </div><div id="comparison">${compareInner()}</div></div>`
}
function compareEvents(){
 $('#cohort').onchange=e=>{scaleIndex=+e.target.value;$('#comparison').innerHTML=compareInner()}
}
