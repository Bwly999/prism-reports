function traceData(){return db.traces[whichTrace]}
function traceView(){
 const d=traceData(),total=d.neighbors.filter(n=>n[2]<=probe).length
 return `<div class="tHead"><div><h3>查询 #${String(d.id).padStart(3,'0')} 的前十名</h3><p>按全量检索相似度从高到低排列</p></div><strong>${total}<i> / 10</i></strong></div>
 <div class="rankstrip">${d.neighbors.map((n,i)=>`<div class="${n[2]<=probe?'hit':'skip'}" title="向量 ${n[0]} · 中心排名 ${n[2]} · 相似度 ${n[3]}"><small>${idx(i+1)}</small>${I(n[2]<=probe?'Check':'X',20)}<b>${n[2]}</b></div>`).join('')}</div>
 <div class="tLegend"><span>上方为结果名次，下方为所属中心排名</span><div><i></i>命中 <i></i>漏检</div></div>
 <div class="controlbar"><label for="probe">搜索分区数 <b>${probe}</b> / 64</label>${button('resetTrace','RotateCcw','重置')}</div>
 <input type="range" min="1" max="64" step="1" id="probe" value="${probe}" aria-label="本次查询搜索分区数" style="--fill:${(probe-1)/63*100}%">
 <div class="ticks"><span>1</span><span>16</span><span>32</span><span>48</span><span>64</span></div>`
}
function traceExplain(){
 let row=traceData(),miss=row.neighbors.find(n=>n[2]>probe),max=Math.max(...row.neighbors.map(v=>v[2]))
 return `<span class="micro">TRACE / ${String(row.id).padStart(3,'0')}</span><h2>${miss?'为什么漏掉第 '+(row.neighbors.indexOf(miss)+1)+' 名？':'这条查询已全部找回'}</h2><p>${miss?'向量 '+miss[0]+' 与查询的相似度为 '+miss[3].toFixed(4)+'，但它所属的中心排在第 <b>'+miss[2]+'</b>。只搜索前 '+probe+' 个中心时，这条结果不会进入候选集。':'当前探测范围覆盖了这条查询的全部真实前十名。这只说明该样本已恢复，其他查询仍需分别核验。'}</p><p>这条查询最少需要搜索 <b>${max}</b> 个分区。${probe>=max?'继续扩大范围只会带来额外扫描。':'放宽搜索范围可以验证上述解释。'}</p>${button('recover','Crosshair',probe===max?'回到 8 个分区':'试用 '+max+' 个分区',probe===max?8:max,'outline')}`
}
function traceEvents(){
 let input=$('#probe')
 input.oninput=e=>{
  probe=+e.target.value
  let temp=document.createElement('div');temp.innerHTML=traceView()
  ;['.tHead','.rankstrip','.controlbar'].forEach(k=>{$('#trace '+k).innerHTML=temp.querySelector(k).innerHTML})
  input.style.setProperty('--fill',(probe-1)/63*100+'%')
  $('#explain').innerHTML=traceExplain()
 }
}
function refreshTrace(){
 $('#trace').innerHTML=traceView();$('#explain').innerHTML=traceExplain();traceEvents()
 $$('.traces .seg button').forEach((b,i)=>b.setAttribute('aria-pressed',i===whichTrace))
}
function incident(){
 return `<div class="issueIntro"><div class="limit issueHead"><div>${stamp('RCA–008',tag('已定位','hot'))}<h1>召回率 99.04%，<br>为什么还会漏检？</h1>
 <p>分区筛选提前排除了部分真实近邻。480 次查询里，40 次出现漏检，最差的一次只找回了 5 条。</p>
 ${meta([['CalendarDays',db.date.replaceAll('-','.')],['ScanLine','Top 10 对照'],['Layers3','探测 8 / 64 个分区']])}</div>
 <div class="impact"><div class="impactNums"><span><b>46</b> / 4,800<small>未找回的结果</small></span><span><b>8.33</b> %<small>受影响的查询</small></span></div>
 <div class="dotgrid" role="img" aria-label="480 次查询，其中 440 次全命中，37 次漏 1 条，3 次漏多条">${INPUT.hits.map((h,i)=>`<i class="${h===10?'':h===9?'lost':'multi'}" title="查询 ${i+1} · 命中 ${h}/10"></i>`).join('')}</div>
 <div class="dotkey"><span>全部命中 440</span><span>漏 1 条 37</span><span>漏多条 3</span></div></div></div></div>
 <div class="limit content">
 <div class="box regular traces">${head('逐条复现漏检','',seg('trace',db.traces.map((v,i)=>[i,'#'+String(v.id).padStart(3,'0')]),whichTrace))}
 <div class="tracebody"><div id="trace">${traceView()}</div><div id="explain">${traceExplain()}</div></div></div>
 ${section('证据与处置建议',`<div class="method"><div><h3>01　定位丢失环节</h3><p>按查询与分区中心的相似度排序。46 条未命中的真实近邻都属于第 9 名以后的中心，打分阶段没有见到它们。</p></div><div><h3>02　改变一个条件</h3><p>只把探测数量从 8 调到 16，遗漏数从 46 降到 21。扫描 48 个分区后，这组样本的遗漏数为零。</p></div><div><h3>03　按任务选阈值</h3><p>高召回场景可先回放 16 分区配置，比较线上语料的低分位召回率与 P95。必须精确的请求仍走全量扫描。</p></div></div>`+next('tech','查看扩大搜索范围的成本'))}
 </div>`
}
function schematic(count){
 const order=db.traces[0].group.slice(0,count)
 const coords=i=>[243+i%8*29,55+Math.floor(i/8)*30]
 const node=(x,y,w,t,c)=>`<g transform="translate(${x},${y})"><rect width="${w}" height="54" rx="10" fill="#ffffff" stroke="${c}" stroke-opacity=".82"/><text x="${w/2}" y="33" fill="${c}" font-size="16" font-weight="600" text-anchor="middle">${t}</text></g>`
 return `<svg class="wire" viewBox="0 0 700 330" fill="none" role="img" aria-label="查询向量进入 64 个分区中距离最近的 ${count} 个，候选汇总后选出前十">
 <defs><radialGradient id="aura"><stop stop-color="#8ce0ff" stop-opacity=".18"/><stop offset="1" stop-color="#f3fbff" stop-opacity="0"/></radialGradient><linearGradient id="wireBlue"><stop stop-color="#bee6ff"/><stop offset="1" stop-color="#64c3fb"/></linearGradient><pattern width="15" height="15" patternUnits="userSpaceOnUse" id="smallDots"><circle cx="2" cy="2" r=".85" fill="#cccccc"/></pattern></defs>
 <rect width="700" height="330" fill="url(#smallDots)"/><ellipse cx="350" cy="165" rx="255" ry="195" fill="url(#aura)"/>
 <rect x="219" y="31" width="252" height="258" rx="20" fill="#fcfcfc" fill-opacity=".9" stroke="#acacac" stroke-dasharray="6 5"/>
 ${order.map((id,i)=>{let [x,y]=coords(id);return `<path d="M118 160C190 160 170 ${y} ${x} ${y}M${x} ${y} C510 ${y} 493 160 585 160" stroke="url(#wireBlue)" stroke-width="1.6" opacity="${Math.max(.12,.86-i*.055)}"/>`}).join('')}
 ${series(64,i=>{let [x,y]=coords(i),on=order.includes(i);return `<g><circle cx="${x}" cy="${y}" r="${on?12:8}" fill="${on?'#97d9ff':'#efefef'}" stroke="${on?'#70c2f3':'#cacaca'}" stroke-opacity=".6"/><circle cx="${x}" cy="${y}" r="${on?5:2}" fill="${on?'#000000':'#cacaca'}"/></g>`})}
 ${node(16,133,102,'Query','#191919')}${node(586,133,98,'Top 10','#111111')}
 <g text-anchor="middle" font-size="13" fill="#666666"><text x="68" y="210">128 维向量</text><text x="345" y="314">已选 ${count} / 64 个分区</text><text x="635" y="210">候选重排</text></g>
 </svg>`
}
function techText(){
 let r=db.sweep.find(x=>x.probes===techN)
 return `<div class="readouts"><div><span>前十名召回率</span><b>${number(r.recall,2)}<small>%</small></b></div><div><span>P95 延迟</span><b>${number(r.p95,2)}<small>ms</small></b></div><div><span>平均候选数量</span><b>${number(r.candidates)}</b></div><div><span>遗漏结果</span><b>${r.misses}<small> / 4,800</small></b></div></div>
 <div class="verdict ${r.recall>=99&&r.p95<=2?'':'fail'}">${I(r.recall>=99&&r.p95<=2?'CircleCheck':'CircleAlert',17)}${r.recall<99?'召回率低于 99%':r.p95>2?'P95 超过 2 ms':'满足本次两项约束'}</div>`
}
function technical(){
 return `<div class="limit pagehero techhero"><div>${stamp('TECH NOTE　/　IVF–FLAT')}<h1>IVF 索引的精度与成本</h1>
 <p>当召回率至少为 99%，P95 不超过 2 ms，应该搜索多少个分区？</p></div>
 <div class="techbg" aria-hidden="true">${series(23,j=>`<i style="--j:${j}"></i>`)}</div></div>
 <div class="limit content">
 <div class="duo techduo">
 <div class="box arch">${head('查询路径','Workflow','<span class="micro">QUERY #003</span>')}<div id="diagram">${schematic(techN)}</div><p class="subtle">高亮显示第 3 条查询命中的分区，中心编号逐行递增。指标汇总了全部 480 条查询。</p></div>
 <div class="box console">${head('参数试算','SlidersHorizontal',button('techReset','RotateCcw','重置'))}
 <div class="controlbar"><label for="techRange">探测分区数 <code>nprobe</code></label><strong id="nvalue">${techN}</strong></div>
 <input type="range" id="techRange" value="${db.sweep.findIndex(x=>x.probes===techN)}" min="0" max="9" step="1" aria-label="切换实测分区数量">
 <div class="ticks">${db.sweep.map((r,i)=>`<button data-op="jump" data-v="${i}">${r.probes}</button>`).join('')}</div>
 <div id="techRead">${techText()}</div>
 </div></div>
 <div class="box regular optimum"><div class="recIcon">${I('Target',25)}</div><div><h2>建议从 8 个分区开始</h2><p>在满足两项约束的 8、12、16 三档中，8 个分区的延迟最低。若更重视召回率，可测试 16 个分区，但其 P95 已接近上限。</p></div>${button('jump','', '试用 16 个分区',5,'outline')}</div>
 ${section('实测参数表',`<p class="subtle">使用同一批 10 万条合成向量，单独进行一轮参数扫描。计时与实验报告分开采集，因此同配置的耗时会有波动。滑块只选择实际测过的配置。</p>`+table(['分区数','候选量','P95 (ms)','Recall@10','遗漏数'],db.sweep.map(r=>[r.probes,number(r.candidates),number(r.p95,3),number(r.recall,2)+'%',r.misses]),'sweep'))}
 </div>`
}
function techEvents(){
 const slider=$('#techRange')
 const move=()=>{
 let j=+slider.value
 techN=db.sweep[j].probes;slider.style.setProperty('--fill',j/9*100+'%')
 slider.setAttribute('aria-valuetext',techN+' 个分区')
 $('#nvalue').textContent=techN
 $('#techRead').innerHTML=techText();$('#diagram').innerHTML=schematic(techN)
 $$('.sweep tbody tr').forEach((tr,i)=>tr.classList.toggle('selected',j===i))
 $$('.ticks button').forEach((b,i)=>b.classList.toggle('active',j===i))
 }
 slider.oninput=move;move()
}
