// The mobile sheet has its own reading order, independent of the desktop grid.
function posterNode(){
 const layouts={...casePosters,pr:prPoster,issue:issuePoster,compare:comparisonPoster,lab:labPoster,tech:techPoster}
 const fn=layouts[current.key]
 const paper=document.createElement('article')
 paper.className='paper paper-'+current.key
 let id=reportId()
 paper.innerHTML=`<div class="paperHeading"><div>${$('.brand svg').outerHTML}Prism</div>
 <span>${current.title}</span><em>${id}</em></div>
 ${fn()}
 <div class="paperEnd"><span>${I(current.extra?current.icon:'Database',14)}${current.extra?extraFoot():'合成向量实测　/　单线程 CPU'}</span>${current.extra?styles[current.key][0]:db.date.replaceAll('-','.')}</div>`
 return paper
}
function paperTable(pt){
 return `<div class="pTable"><div><span>指标</span><span>实验前</span><span>实验后</span><span>变化</span></div>
 ${cardsFor(pt).map((t,i)=>`<div><span>${['P95 / ms','吞吐量 / QPS','召回率 / %'][i]}</span><span>${t.a}</span><strong>${t.b}</strong><span>${trendBadge(t)}</span></div>`).join('')}</div>`
}
function prPoster(){
 return `<div class="pLead"><div>${tag('目标达成')}
 <h1>向量检索<br>性能优化</h1></div>${chipArt()}</div>
 <div class="pTake"><div>${I('ArrowDownRight',42)}${faster}</div><span>P95 延迟降低<br><b>5.30 → 1.18 ms</b></span></div>
 <section>${ordinal(1,'背景')}<p>原方案每次都要扫描全部 10 万条向量。<br>引入 IVF 索引后，只查 64 个分区中最接近的 8 个。</p></section>
 <section>${ordinal(2,'目标')}<div class="pGoals"><span>${I('Check',15)}P95 延迟至少减半</span><span>${I('Check',15)}召回率不低于 99%</span></div></section>
 <section>${ordinal(3,'优化效果')}${paperTable(last)}<div class="pNotes">同一批 480 条查询，以全量检索的前十名为准。pp 表示百分点。</div></section>`
}
function issuePoster(){
 const d=traceData(),ranks=d.neighbors.map(n=>n[2]),hit=ranks.filter(r=>r<=probe).length,max=Math.max(...ranks)
 const r=ranks.findIndex(r=>r>probe),id=String(d.id).padStart(3,'0'),base=db.sweep.find(r=>r.probes===8),wide=db.sweep.find(r=>r.probes===16)
 return `<div class="iLead"><h1>召回率 99.04%，<br>为什么还会漏检？</h1>${tag('已定位','hot')}</div>
 <p>只查前 8 个分区，部分真实近邻在打分前就被过滤。<br>4,800 条目标结果中，漏掉了 <b>46 条</b>。</p>
 <div class="iStats"><span><strong>40</strong> / 480 次查询受影响</span><b>8.33%</b></div>
 ${$('.dotgrid').outerHTML}${$('.dotkey').outerHTML}
 <section><div class="iTitle"><h2>复现查询 #${id}</h2><span>搜索 ${probe} 个分区　·　命中 <b>${hit}/10</b></span></div>
 <div class="miniRanks">${ranks.map((n,i)=>`<span class="${n<=probe?'':'skip'}">${I(n<=probe?'Check':'X',16)}<b>${n}</b></span>`).join('')}</div>
 <p>${r>=0?`第 ${r+1} 名结果的分区中心排在第 ${ranks[r]}，超出了搜索范围。`:`当前范围已经覆盖这条查询的全部前十名。`}图中数字为中心排名，查到第 ${max} 个分区就能找全这 10 条。</p></section>
 <section><h2>扩大搜索范围的代价</h2>
 <div class="iBench"><div>搜索分区<b>8 → 16</b></div><div>漏检条数<b>${base.misses} → ${wide.misses}</b></div><div>P95 / ms<b>${base.p95.toFixed(2)} → ${wide.p95.toFixed(2)}</b></div></div>
 <p>复测时少漏 25 条，P95 接近 2 ms 上限。<br>建议先用真实语料回放，再决定是否扩大范围。</p></section>`
}
function comparisonPoster(){
 const p=db.points[scaleIndex],s=compareStats(p)
 return `<div class="iLead"><h1>实验前后效果对比</h1></div>
 <p>${p.size/10000} 万条向量　·　480 次查询　·　探测 8 / 64 个分区</p>
 <div class="pTake"><div>${I(s.a>s.b?'ArrowDownRight':'ArrowUpRight',38)}${pct(s.a,s.b)}</div><span>P${percentile} 延迟${s.a>=s.b?'降低':'增加'}<br><b>${s.a.toFixed(2)} → ${s.b.toFixed(2)} ms</b></span></div>
 <div class="leg pairKey"><span><i></i>实验前 · Flat</span><span><i></i>实验后 · IVF</span></div>
 ${latencyPlot(s)}
 <p>配对比较时，实验组有 <b>${s.win}</b> 次查询更快。前十名召回率${p.b.recall>=99?'达到':'未达到'} 99% 的目标。</p>
 <section><h2>核心指标对照</h2>${paperTable(p)}
 <div class="pNotes">上图为两组延迟分布，下表固定显示 P95。pp 表示百分点。</div></section>`
}
let posterBlob=null
async function openPoster(){
 const btn=$('#viewPNG'),key=current.key
 btn.disabled=true
 modal.className='preview'
 modal.innerHTML=`<div class="dialogHead"><h2>${current.title} · 一图流</h2><button data-op="close" aria-label="关闭">${I('X',20)}</button></div>
 <div class="imgStage">正在生成 PNG…</div><div class="dialogFoot"></div>`
 modal.showModal()
 try {
 const blob=await asPNG()
 if(!modal.open||current.key!==key||!modal.classList.contains('preview'))return
 posterBlob=blob
 const url=URL.createObjectURL(blob)
 modal.addEventListener('close',()=>{posterBlob=null;URL.revokeObjectURL(url)},{once:true})
 const img=new Image()
 img.alt=current.title+'一图流预览';img.src=url;await img.decode()
 if(!modal.open||current.key!==key||!modal.classList.contains('preview'))return
 $('.imgStage').replaceChildren(img)
 $('.dialogFoot').innerHTML=`<span>${img.naturalWidth} × ${img.naturalHeight} px</span>${button('zoomImage','ZoomIn','放大','','outline')}${button('saveImage','Download','下载 PNG','','primary')}`
 }catch(err){
  console.error(err)
  if($('.imgStage'))$('.imgStage').textContent='生成失败，请使用新版 Chrome 或 Edge。'
 }finally{btn.disabled=false}
}

function labPoster(){
 const names={p95:'P95 延迟',qps:'每秒查询数',recall:'前十名召回率'}
 const plot=document.createElement('div')
 plot.innerHTML=timeChart()
 plot.querySelectorAll('.tooltip,.probe').forEach(e=>e.remove())
 return `<div class="labCover"><img alt="" src="${art}"><h1>向量检索<br>性能优化实验</h1></div>
 <p>在 10 万条向量上，IVF 只查 8 个分区，P95 延迟降低 <b>${faster}</b>，召回率达到 <b>99.04%</b>。两项目标均达成。</p>
 <section><h2>${names[metric]}随数据规模的变化</h2>${plot.innerHTML}</section>
 <section><h2>10 万条向量时的结果</h2>${paperTable(last)}
 <div class="pNotes">实验前为全量检索，实验后为 IVF 分区检索。pp 表示百分点。</div></section>
 <section><h2>实验条件与边界</h2><p>20 档规模分别预热 24 次，再用相同的 480 条查询配对计时。已知分区中心有利于 IVF，线上收益仍需验证。</p></section>`
}
function techPoster(){
 const r=db.sweep.find(r=>r.probes===techN)
 return `<div class="iLead"><h1>IVF 索引的精度与成本</h1></div>
 <p>在 64 个分区中，搜索多少个才能同时满足召回率不低于 99% 和 P95 不超过 2 ms 的要求？</p>
 ${schematic(techN)}
 <div class="pNotes">图中高亮查询 #003 选中的分区。下方统计全部 480 次查询。</div>
 <section><div class="iTitle"><h2>搜索 ${techN} 个分区</h2>${tag(r.recall<99?'召回率不足':r.p95>2?'延迟超标':'两项目标均达成',r.recall<99||r.p95>2?'warn':'ok')}</div>
 <div class="iBench"><div>召回率<b>${r.recall.toFixed(2)}%</b></div><div>P95 / ms<b>${r.p95.toFixed(3)}</b></div><div>平均候选数<b>${number(r.candidates)}</b></div></div></section>
 <section><h2>三档配置达到目标</h2>
 <div class="pTable"><div><span>分区数</span><span>召回率</span><span>P95 / ms</span><span>漏检条数</span></div>
 ${db.sweep.filter(r=>r.recall>=99&&r.p95<=2).map(r=>`<div><span>${r.probes}</span><span>${r.recall.toFixed(2)}%</span><strong>${r.p95.toFixed(3)}</strong><span>${r.misses}</span></div>`).join('')}</div>
 <p>10 万条向量独立复测，8 分区的延迟最低。若优先提高召回率，可再验证 16 分区的延迟余量。</p></section>`
}
