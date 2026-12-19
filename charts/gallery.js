const $=q=>document.querySelector(q)
const icon=(id,w=17)=>'<svg width="'+w+'" height="'+w+'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+icons[id]+'</svg>'
const phone='<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><rect x="5" y="2" width="14" height="20" rx="2.5"/><path d="M10 18.5h4"/></svg>'
const series={all:'全部作品',...categories}
const options=['plume','silk','optical']
const media=['fan.webp','waves.svg','lens.webp']
const padded=n=>String(n).padStart(2,'0')
let feature=0, filter='all', current=null, edition=matchMedia('(max-width:700px)').matches?'mobile':'desktop'
let savedY=0
$('.kit').insertAdjacentHTML('afterbegin',icon('Download',16))
$('#prev').innerHTML=$('#older').innerHTML=icon('ChevronLeft',18)
$('#next').innerHTML=$('#newer').innerHTML=icon('ChevronRight',18)
$('#scores').innerHTML=[5,10,17,21,16,9,5,11,16,13,8,5].map(h=>'<i style="height:'+h+'px"></i>').join('')
function showFeature(step){
 feature=(feature+step+options.length)%options.length
 const id=options[feature], name=works.find(row=>row[0]===id)[3]
 const link=$('#feature')
 link.href=$('#featureTitle').href='#'+id
 link.className=id
 link.setAttribute('aria-label','查看'+name)
 link.querySelector('img').src=media[feature]
 $('#featureTitle').innerHTML='<span>'+padded(feature+1)+' / 03</span>'+name+icon('ArrowUpRight',16)
}
$('#prev').onclick=()=>showFeature(-1)
$('#next').onclick=()=>showFeature(1)
showFeature(0)
function density(n){
 $('#grid').dataset.columns=n
 document.querySelectorAll('[data-size]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.size==n))
}
let preference=null
document.querySelectorAll('[data-size]').forEach(b=>b.onclick=()=>{
 preference=b.dataset.size
 density(preference)
})
function plates(items){
 return items.map(([key,cat,num,title,typ])=>'<a class="plate" href="#'+key+'"><div class="mat"><img src="'+key+'-thumb.webp" width="990" height="660" alt=""></div><div class="caption"><div><h2>'+title+'</h2><span>'+categories[cat]+'　/　'+typ+'</span></div>'+icon('ArrowUpRight',19)+'</div></a>').join('')
}
function collection(){
 const show=filter==='all'?works:works.filter(d=>d[1]===filter)
 $('#filters').innerHTML=Object.entries(series).map(([id,label])=>'<a href="#'+id+'" '+(filter===id?'aria-current="page"':'')+'>'+label+'<sup>'+(id==='all'?works.length:works.filter(r=>r[1]===id).length)+'</sup></a>').join('')
 $('#grid').innerHTML=plates(show)
 density(preference||([2,4].includes(show.length)?2:3))
}
function changeEdition(mode){
 edition=mode
 const id=current[0],file=id+(edition==='mobile'?'-mobile':'')
 $('#visual').src=file+'.svg'
 $('#visual').alt=current[3]+'。'+current[5]
 $('#expand').href=file+'.png'
 $('#expand').className='paper '+mode
 document.querySelectorAll('[data-edition]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.edition===edition))
 $('#links').innerHTML=['HTML','SVG','PNG'].map(format=>{
  const target=(format==='HTML'?id:file)+'.'+format.toLowerCase()
  return '<a download href="'+target+'" title="下载'+(format==='HTML'?'响应式':mode==='mobile'?'手机版':'桌面版')+format+'">'+icon('Download',16)+format+'</a>'
 }).join('')
}
document.querySelectorAll('[data-edition]').forEach(b=>{
 b.insertAdjacentHTML('afterbegin',b.dataset.edition==='mobile'?phone:icon('Monitor',16))
 b.onclick=()=>changeEdition(b.dataset.edition)
})
function inspect(){
 const [id,cat,code,title,typ,copy,origin]=current
 const seq=filter==='all'?works:works.filter(w=>w[1]===filter)
 const i=seq.indexOf(current)
 $('#older').href='#'+seq[(i-1+seq.length)%seq.length][0]
 $('#newer').href='#'+seq[(i+1)%seq.length][0]
 $('#order').textContent=padded(i+1)+' / '+padded(seq.length)
 $('#num').textContent=code
 $('#type').textContent=categories[cat]+'　/　'+typ
 $('#title').textContent=title
 $('#copy').textContent=copy
 $('#origin').textContent=origin
 $('#back').href='#'+filter
 $('#back').innerHTML=icon('ChevronLeft',16)+series[filter]
 $('#series').innerHTML='<h2>同系列作品</h2><div>'+plates(works.filter(r=>r[1]===cat&&r[0]!==id))+'</div>'
 changeEdition(edition)
}
function render(){
 const h=location.hash.slice(1),previous=current
 current=works.find(r=>r[0]===h)
 if(current&&!previous)savedY=scrollY
 $('#library').hidden=!!current
 $('#viewer').hidden=!current
 if(current){
  if(filter!=='all'&&filter!==current[1])filter='all'
  inspect()
  document.title=current[3]+' · Prism Charts'
  window.scrollTo(0,0)
 }else{
  const dest=Object.hasOwn(series,h)?h:'all'
  const restore=previous&&h&&dest===filter
  filter=dest
  $("#series").replaceChildren()
  collection()
  document.title='图表设计库 · Prism'
  if(restore)window.scrollTo(0,savedY)
  else if(filter!=='all'||(!previous&&h==='all'))$('.tabs').scrollIntoView()
  else window.scrollTo(0,0)
 }
}
if('scrollRestoration' in history)history.scrollRestoration='manual'
addEventListener('hashchange',render)
addEventListener('keydown',e=>{
 if(e.ctrlKey||e.metaKey||e.altKey)return
 if(current&&e.key==='Escape')$('#back').click()
 if(e.key==='ArrowLeft')$(current?'#older':'#prev').click()
 if(e.key==='ArrowRight')$(current?'#newer':'#next').click()
})
render()
