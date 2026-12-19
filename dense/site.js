const one=(s,el=document)=>el.querySelector(s)
const all=(s,el=document)=>Array.from(el.querySelectorAll(s))
const app=one('#app'),menu=one('.menu'),bar=one('.bar'),tip=one('.tip')
let active,mode
function closeMenu(){
 if(!menu)return
 menu.hidden=true
 one('.download').setAttribute('aria-expanded',false)
}
function navigate(){
 const [slug,view]=location.hash.slice(1).split('/')
 active=DATA.keys.includes(slug)?slug:'pr'
 mode=view==='poster'?'poster':'web'
 const poster=mode==='poster'
 document.title=DATA.names[DATA.keys.indexOf(active)]+' · '+(poster?'一图流 · ':'')+'Prism Dense'
 closeMenu()
 tip.hidden=true
 document.body.classList.toggle('poster-mode',poster)
 all('nav a').forEach((a,i)=>{
   const k=DATA.keys[i]
   a.href='#'+k+(poster?'/poster':'')
   if(k===active)a.setAttribute('aria-current','page')
   else a.removeAttribute('aria-current')
 })
 all('.modes a').forEach((a,i)=>{
   a.href='#'+active+(i?'/poster':'')
   if(i===Number(poster))a.setAttribute('aria-current','page')
   else a.removeAttribute('aria-current')
 })
 all('.menu [data-file]').forEach(a=>a.href=active+a.dataset.file)
 one('#classic').href='https://bwly999.github.io/prism-reports/#'+active+(poster?'/poster':'')
 app.replaceChildren(one(poster?'#poster':'#web-'+active).content.cloneNode(true))
 if(poster){
   one('.poster-stage img').src=active+'.png'
   one('.poster-stage img').alt=DATA.names[DATA.keys.indexOf(active)]+'高密版一图流'
   one('.zoom a').href=active+'.png'
   resize()
 }else enhance(active)
 window.scrollTo(0,0)
}
function resize(){
 if(bar)document.documentElement.style.setProperty('--bar-height',bar.offsetHeight+'px')
}
function configure(n){
 const row=DATA.sweep.find(t=>t.probes===n)
 all('[data-count]').forEach(e=>e.setAttribute('aria-pressed',+e.dataset.count===n))
 all('[data-rank]').forEach(e=>e.classList.toggle('on',+e.dataset.rank<=n))
 const text={probes:n,hits:DATA.ranks.filter(r=>r<=n).length,recall:row.recall.toFixed(2)+'%',p95:row.p95.toFixed(3)+' ms',candidates:Math.round(row.candidates).toLocaleString('en-US'),affected:row.affected+' 次'}
 Object.entries(text).forEach(([k,v])=>one('#'+k).textContent=v)
 const conclusion=row.recall<99?'召回率低于目标':row.p95>2?'延迟超过上限':'两项达标'
 const margin=(row.p95>2?'超出预算 ':'延迟余量 ')+Math.abs(2-row.p95).toFixed(3)
 one('#verdict').textContent=n+' 个分区在这批查询中'+conclusion+'。'+margin+' ms，'+(row.misses?'仍漏 '+row.misses+' 条。':'样本中全部找回。')
}
// Both charts and the raw observations follow one selected cohort.
function scrub(coh){
 const panels=all('.scaleplot').map((svg,i)=>{
  const tracker=document.createElement('div')
  tracker.className='tracker'
  tracker.innerHTML='<label><input aria-label="观察规模，单位万条" type="range" min="1" max="20" value="20"><b></b><span></span></label>'
  svg.after(tracker)
  const slider=one('input',tracker)
  slider.oninput=()=>{coh.value=slider.value-1;coh.dispatchEvent(new Event('change'))}
  svg.addEventListener('click',e=>{
   const fraction=((e.clientX-svg.getBoundingClientRect().left)/svg.getBoundingClientRect().width*490-47)/420
   slider.value=Math.round(19*fraction)+1
   slider.oninput()
  })
  const rule=document.createElementNS('http://www.w3.org/2000/svg','line')
  for(const [name,v] of Object.entries({y1:23,y2:174,stroke:'#111','stroke-width':1,'stroke-dasharray':'2 3'}))rule.setAttribute(name,v)
  svg.append(rule)
  return j=>{
   const [a,b,r,g]=DATA.scales[j]
   const size=(j+1)/2+' 万条'
   const description=i===0?`P95　${a} → ${b} ms　↓ ${g}%`:`召回率 ${r}%　${Number(r)>=99?'达到目标':'低于目标'}`
   const x=47+420*j/19
   rule.setAttribute('x1',x)
   rule.setAttribute('x2',x)
   rule.setAttribute('opacity',j===19?'0':'.58')
   slider.value=j+1
   slider.style.setProperty('--pct',j/19*100+'%')
   slider.setAttribute('aria-valuetext',size+' '+description)
   one('b',tracker).textContent=size
   one('span',tracker).textContent=description
  }
 })
 return j=>{
   panels.forEach(sync=>sync(j))
   if(panels.length>1)all('.sizes tbody tr').forEach((row,k)=>row.classList.toggle('selected',j===k))
 }
}
function enhance(k){
 if(k==='tech'){
  all('[data-count]').forEach(btn=>btn.onclick=()=>configure(+btn.dataset.count))
  return
 }
 let size=19,idx=0
 const box=document.createElement('section')
 box.className='inspect'
 const options=['全部查询','出现漏检','实验后更慢','实验后超过 2 ms']
 const optionsHTML=(items,i)=>items.map((v,j)=>'<option value="'+j+'" '+(i===j?'selected':'')+'>'+v+'</option>').join('')
 const cohort=optionsHTML(Array.from({length:20},(_,i)=>(i+1)/2+' 万条向量'),19)
 box.innerHTML=`<div class="filter"><h3>逐条核对原始记录</h3><select aria-label="数据规模">${cohort}</select><select aria-label="筛选查询">${optionsHTML(options,{issue:1,compare:2}[k]||0)}</select></div>
 <table><thead><tr><th>查询</th><th>前 / ms</th><th>后 / ms</th><th>差 / ms</th><th>命中</th><th>候选数</th></tr></thead><tbody></tbody></table>
 <div class="pager"><small role="status"></small><button>上一页</button><button>下一页</button></div>`
 one('footer').before(box)
 const [coh,filter]=all('select',box)
 const [prev,next]=all('button',box)
 const sync=scrub(coh)
 function update(){
   size=+coh.value
   sync(size)
   const list=DATA.rows[size].filter(([id,a,b,h])=>[true,h<10,b>a,b>2e6][+filter.value])
   const ms=t=>(t/1e6).toFixed(3)
   const num=list.length
   one('tbody',box).innerHTML=list.slice(idx,idx+6).map(([id,a,b,h,c])=>`<tr><td>#${String(id).padStart(3,'0')}</td><td>${ms(a)}</td><td>${ms(b)}</td><td>${b>a?'+':''}${ms(b-a)}</td><td>${h}/10</td><td>${c.toLocaleString('en-US')}</td></tr>`).join('')||'<tr><td colspan="6">这档规模没有符合条件的查询。</td></tr>'
   one('.pager small',box).textContent=num?(idx+1)+'–'+Math.min(idx+6,num)+'  /  '+num+' 条':'0 条记录'
   prev.disabled=!idx
   next.disabled=idx+6>=num
 }
 coh.onchange=filter.onchange=()=>{idx=0;update()}
 prev.onclick=()=>{idx-=6;update()}
 next.onclick=()=>{idx+=6;update()}
 update()
 if(k==='issue')all('.dots i').forEach((cell,j)=>{
   const [id,a,b,h]=DATA.rows[19][j]
   cell.removeAttribute('title')
   cell.dataset.detail=`#${String(id).padStart(3,'0')}　命中 ${h}/10　·　${(b/1e6).toFixed(3)} ms`
 })
}
if(bar){
 one('.download').onclick=()=>{
   menu.hidden=!menu.hidden
   one('.download').setAttribute('aria-expanded',!menu.hidden)
 }
 window.addEventListener('hashchange',navigate)
 window.addEventListener('resize',resize)
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!menu.hidden){closeMenu();one('.download').focus()}})
 document.addEventListener('click',e=>{
  if(!e.target.closest('.download'))closeMenu()
  const zoom=e.target.closest('[data-zoom]')
  if(zoom){
   const fit=zoom.dataset.zoom==='fit'
   all('[data-zoom]').forEach(btn=>btn.setAttribute('aria-pressed',btn===zoom))
   one('.poster-stage').classList.toggle('fit',fit)
   window.scrollTo(0,0)
  }
 })
 navigate()
}else if(one('.web'))enhance(one('article').dataset.key)
if(tip){
 document.addEventListener('pointerover',e=>{
  const hit=e.target.closest('[data-detail]')
  if(!hit){tip.hidden=true;return}
  tip.textContent=hit.dataset.detail
  tip.hidden=false
  tip.style.left=Math.max(5,Math.min(innerWidth-tip.offsetWidth-5,e.clientX-60))+'px'
  tip.style.top=(e.clientY-tip.offsetHeight-15)+'px'
 })
 document.addEventListener('scroll',()=>tip.hidden=true)
 document.addEventListener('pointerout',e=>{if(e.target.matches('[data-detail]'))tip.hidden=true})
}
