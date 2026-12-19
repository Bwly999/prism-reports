function traceData(){return db.traces[whichTrace]}
function traceView(){
 const d=traceData(),total=d.neighbors.filter(n=>n[2]<=probe).length
 return `<div class="tHead"><div><h3>查询 #${String(d.id).padStart(3,'0')} 的前十名</h3><p>按全量检索时的名次排列，✓ 表示找回</p></div><strong>${total}<i> / 10</i></strong></div>
 <div class="rankstrip">${d.neighbors.map((n,i)=>`<div class="${n[2]<=probe?'hit':'skip'}" title="向量 ${n[0]} · 中心排名 ${n[2]} · 相似度 ${n[3]}"><small>${idx(i+1)}</small>${I(n[2]<=probe?'Check':'X',20)}<b>${n[2]}</b></div>`).join('')}</div>
 <div class="tLegend"><span>上方是结果名次，下方是所属分区排名</span><div><i></i>命中 <i></i>漏检</div></div>
 <div class="controlbar"><label for="probe">搜索分区数 <b>${probe}</b> / 64</label>${button('resetTrace','RotateCcw','重置')}</div>
 <input type="range" min="1" max="64" step="1" id="probe" value="${probe}" aria-label="本次查询搜索分区数" style="--fill:${(probe-1)/63*100}%">
 <div class="ticks"><span>1</span><span>16</span><span>32</span><span>48</span><span>64</span></div>`
}
function traceExplain(){
 let row=traceData(),miss=row.neighbors.find(n=>n[2]>probe),max=Math.max(...row.neighbors.map(v=>v[2]))
 return `<span class="micro">TRACE / ${String(row.id).padStart(3,'0')}</span><h2>${miss?'为什么漏掉第 '+(row.neighbors.indexOf(miss)+1)+' 名？':'这条查询已全部找回'}</h2><p>${miss?'这条结果属于排名第 <b>'+miss[2]+'</b> 的分区。只搜前 '+probe+' 个分区时，它在打分前就被排除了。':'当前探测范围覆盖了这条查询的全部真实前十名。这只说明该样本已恢复，其他查询仍需分别核验。'}</p><p>这次至少要搜 <b>${max} 个分区</b> 才能找全。${probe>=max?'继续扩大范围只会增加扫描量。':''}</p>${button('recover','Crosshair',probe===max?'回到 8 个分区':'试用 '+max+' 个分区',probe===max?8:max,'outline')}`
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
 <p>只搜 8 个分区，范围外的结果无法参与打分。平均每 12 次查询就有 1 次漏检。</p>
 ${meta([['CalendarDays',db.date.replaceAll('-','.')],['ScanLine','每次取前 10 条'],['Layers3','探测 8 / 64 个分区']])}</div>
 <div class="impact"><div class="impactNums"><span><b>46</b> / 4,800<small>漏检条数 / 目标条数</small></span><span><b>8.33</b> %<small>40 / 480 次查询受影响</small></span></div>
 <div class="dotgrid" role="img" aria-label="480 次查询，其中 440 次全命中，37 次漏 1 条，3 次漏多条">${INPUT.hits.map((h,i)=>`<i class="${h===10?'':h===9?'lost':'multi'}" title="查询 ${i+1} · 命中 ${h}/10"></i>`).join('')}</div>
 <div class="dotkey"><span>全中 440 次</span><span>漏 1 条 37 次</span><span>漏多条 3 次</span></div></div></div></div>
 <div class="limit content">
 <div class="box regular traces">${head('单次查询复现','',seg('trace',db.traces.map((v,i)=>[i,'#'+String(v.id).padStart(3,'0')]),whichTrace))}
 <div class="tracebody"><div id="trace">${traceView()}</div><div id="explain">${traceExplain()}</div></div></div>
 ${section('证据与处置建议',`<div class="method"><div><h3>01　定位丢失环节</h3><p>按分区中心与查询的相似度排序。漏掉的 46 条结果都落在第 9 名及以后的分区，扩大搜索范围可以找回它们。</p></div><div><h3>02　改变一个条件</h3><p>对全部 480 次查询独立复测。搜索范围从 8 个分区扩大到 16 个，漏检从 46 条降至 21 条，P95 从 1.15 ms 升至 1.99 ms。</p></div><div><h3>03　按任务选阈值</h3><p>16 个分区的 P95 已接近 2 ms 上限。建议先用真实查询验证延迟和漏检率。必须找全的请求仍走全量检索。</p></div></div>`+next('tech','查看扩大搜索范围的成本'))}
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
 return `<div class="readouts" aria-live="polite" aria-atomic="true"><div><span>前十名召回率</span><b>${number(r.recall,2)}<small>%</small></b></div><div><span>P95 延迟</span><b>${number(r.p95,3)}<small>ms</small></b></div><div><span>平均候选数量</span><b>${number(r.candidates)}</b></div><div><span>遗漏结果</span><b>${r.misses}<small> / 4,800</small></b></div></div>
 <div class="verdict ${r.recall>=99&&r.p95<=2?'':'fail'}">${I(r.recall>=99&&r.p95<=2?'CircleCheck':'CircleAlert',17)}${r.recall<99?'召回率低于 99%':r.p95>2?'P95 超过 2 ms':'两项达标，延迟余量 '+(2-r.p95).toFixed(3)+' ms'}</div>`
}
function technical(){
 return `<div class="limit pagehero techhero"><div>${stamp('TECH NOTE　/　IVF–FLAT')}<h1>IVF 索引的精度与成本</h1>
 <p>建议先搜 8 个分区。在召回率 ≥ 99%、P95 ≤ 2 ms 的实测配置中，这一档最快。</p></div>
 <div class="techbg" aria-hidden="true">${series(23,j=>`<i style="--j:${j}"></i>`)}</div></div>
 <div class="limit content">
 <div class="duo techduo">
 <div class="box arch">${head('查询路径','Workflow','<span class="micro">QUERY #003</span>')}<div id="diagram">${schematic(techN)}</div><p class="subtle">蓝点是查询 #003 选中的分区。只给这些分区里的向量打分，取前 10 条。指标汇总了全部 480 次查询。</p></div>
 <div class="box console">${head('实测配置','SlidersHorizontal',button('techReset','RotateCcw','重置'))}
 <div class="controlbar"><label for="techRange">探测分区数 <code>nprobe</code></label><strong id="nvalue">${techN}</strong></div>
 <input type="range" id="techRange" value="${db.sweep.findIndex(x=>x.probes===techN)}" min="0" max="9" step="1" aria-label="切换实测分区数量">
 <div class="ticks">${db.sweep.map((r,i)=>`<button data-op="jump" data-v="${i}">${r.probes}</button>`).join('')}</div>
 <div id="techRead">${techText()}</div>
 </div></div>
 <div class="box regular optimum"><div class="recIcon">${I('Target',25)}</div><div><h2>什么时候值得多搜 8 个分区？</h2><p>从 8 个增至 16 个，4,800 条目标结果中可少漏 25 条，但 P95 距上限仅余 0.012 ms。若漏检成本较高，建议先用线上样本复测。</p></div>${button('jump','', '试用 16 个分区',5,'outline')}</div>
 ${section('实测参数表',`<p class="subtle">对 10 万条合成向量独立复测。8、12、16 个分区均达标。8 分区的 P95 本轮为 1.147 ms，主实验为 1.178 ms，两次计时分别采集。</p>`+table(['分区数','候选量','P95 (ms)','Recall@10','遗漏数'],db.sweep.map(r=>[r.probes,number(r.candidates),number(r.p95,3),number(r.recall,2)+'%',r.misses]),'sweep'))}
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
