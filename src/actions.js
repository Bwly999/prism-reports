libraryHeader()
const instructions={...extraHints,
 lab:['实验假设与通过标准','基线、实验配置、样本量与测量方法','原始观测、反例和适用边界','首屏交代结果是否支持假设，图旁解释变化和单位。没有改善也照实写出持平、退化或样本不足，并列出例外和适用边界。'],
 pr:['背景与原方案的具体瓶颈','这次改动的目标和验收标准','相同条件下的前后效果与代价','正文只保留背景、目标和效果。先说改动和是否达标，列出前后值、差异和代价。单个指标独占一行。没有量化结果时，用一句可核实的观察代替大数字，去掉空表和通过标记。一图流给标题和插图各自留空间，没有合适插图就让标题占满整行。'],
 issue:['异常现象、统计分母与影响范围','一条可复现记录及候选原因','根因证据、干预结果和后续措施','分别写明影响面、事件数和各自的分母。用一个可复核的例子解释原因，再看整体干预结果和代价。一图流写出当前条件。若分母未知，只报已知数量。若原因未定，把“已定位”改为“待验证”，标出已知事实、尚缺证据和下一步。'],
 compare:['同批输入的实验前后观测值和单位','控制条件、样本配对规则与评价方向','改善、退化、代价与适用条件','让图、表、摘要和导出图使用同一指标。用同一尺度比较实验前后分布，区分配对样本和整体分位数。突出当前指标，列出基线、实验值、绝对差和相对变化，标注样本量。缺少逐条数据时用汇总表或成对条形图。'],
 tech:['目标、限制与候选设计','技术路径、参数范围与测量值','成本、边界和下一步验证计划','先给适用条件和建议，再用路径图说明机制。标清单例与总体，列出不同配置的得失及剩余余量。只允许选择实测档位。']
}
function makePrompt(key=current.key){
 const t=tabs.find(t=>t.key===key),ins=instructions[key]
 return `请把当前对话与我提供的材料整理成一份中文「${t.title}」。参考所附 Prism 版式，换成我的主题、证据、数字和配图。明确区分实测、推断和建议。
${t.desc}
先核实三类资料
${ins.slice(0,3).map((v,i)=>idx(i+1)+'　'+v).join('\n')}
${ins[3]}
用白底和黑字，深色只用黑色。用浅灰细线、浅蓝、薄荷或杏色区分层级，保留充分的空白。沿用「${styles[key][0]}」的字阶与留白。提供离线可用的响应式 HTML 和适合手机阅读的单张 PNG。长标题按语义换行。去掉无关插画和无依据的内容。先核对原始数据、口径、单位和舍入，再打开 390px 与 1440px 的网页和导出 PNG 检查可读性，附可复核的证据。每个数字应能在材料中定位或复算。缺失证据标注未验证，不沿用示例数据。如缺少决定结论的资料，每次只问我一个问题。`
}
const menu=$('#menu'),modal=$('#sheet'),popover=$('#popover')
$('#home').onclick=()=>navigate('library')
$('#viewPNG').innerHTML=I('Image',16)+'一图流'
$('#viewPNG').title='预览一图流'
$('#export').setAttribute('aria-label','导出报告')
modal.addEventListener('close',()=>{
 if(modal.open)return
 if(modal.classList.contains('preview')&&location.hash==='#'+current.key+'/poster'){
  history.replaceState(null,'','#'+current.key)
 }
 if(modal.querySelector('#toast'))document.body.appendChild($('#toast'))
 modal.className=''
 modal.innerHTML=''
})
$('#export').innerHTML=I('Download',16)+'导出报告'+I('ChevronDown',15)
$('#reuse').innerHTML=I('Copy',16)+'复用模板'
$('#reuse').title='复用模板'
$('#reuse').setAttribute('aria-label','复用模板')
function reuse(){
 let ins=instructions[current.key]
 modal.innerHTML=`<div class="dialogHead">${glyph(current.icon)}<div><small>PRISM　/　TEMPLATE</small><h2>复用${current.title}模板</h2></div><button data-op="close" aria-label="关闭">${I('X',20)}</button></div>
 <p>下载网页或一图流版式，连同指令和材料交给 AI。也可<a href="${skillGuide}" target="_blank" rel="noopener">安装 Prism Skill</a>，由 AI 根据内容选版。</p>
 <div class="needs">${ins.slice(0,3).map((v,i)=>`<div><b>${idx(i+1)}</b>${v}</div>`).join('')}</div>
 <label for="promptText">可编辑的 AI 指令</label><textarea spellcheck="false" id="promptText">${esc(makePrompt())}</textarea>
 <div class="dialogFoot">${button('reference','FileCode2','网页版式','','outline')}${button('paperRef','FileImage','一图流版式','','outline')}${button('copy','Copy','复制指令','','primary')}</div>`
 modal.showModal()
}
function toggleMenu(show=false){
 menu.hidden=!show
 $('#export').setAttribute('aria-expanded',show)
 if(show)menu.innerHTML=button('live','Monitor','交互网页 · HTML')+button('png','Image','一图流 · PNG')+button('csv','TableProperties','本页数据 · CSV')
}
function downloadLabel(){return current.title+'-'+current.h}
function save(blob,name){
 const a=document.createElement('a');a.href=URL.createObjectURL(blob)
 a.download=name||'Prism-'+downloadLabel()
 document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),50000)
}
function exportSheet(){
 if(current.extra)return csv(caseCSV())
 switch(current.key){
 case 'pr':return csv([['指标','实验前','实验后','单位'],...cardsFor(last).map(t=>[t.label,last.a[t.k],last.b[t.k],t.unit])])
 case 'lab':return csv([['向量数','Flat P95(ms)','IVF P95(ms)','Flat QPS','IVF QPS','IVF Recall@10(%)','平均候选数'],...db.points.map(p=>[p.size,p.a.p95,p.b.p95,p.a.qps,p.b.qps,p.b.recall,p.b.candidates])])
 case 'compare':{
  const p=db.points[scaleIndex]
  return csv([['向量数','查询序号','实验前 Flat(ns)','实验后 IVF(ns)','实验后命中数(Top10)'],...p.samples.map((v,i)=>[p.size,i+1,...v])])}
 case 'tech':return csv([['探测数','候选数','P95(ms)','Recall@10(%)','漏检数','受影响查询'],...db.sweep.map(r=>[r.probes,r.candidates,r.p95,r.recall,r.misses,r.affected])])
 default:return csv([['查询序号','前十命中数(8个分区)','漏检数'],...INPUT.hits.map((h,i)=>[i+1,h,10-h])])
 }
}
function csv(rows){save(new Blob(['\uFEFF',rows.map(r=>r.map(v=>/[,"\n\r]/.test(String(v))?'"'+String(v).replaceAll('"','""')+'"':v).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'}),'Prism-'+downloadLabel()+'.csv')}
function snapshot(){
 let clone=$('#reader').cloneNode(true)
 clone.classList.add('still')
 clone.querySelectorAll('.tooltip,.info,button.next,.next,.regular .outline,.controlbar button,#explain button,.console .boxhead button,footer button,.jumpLink,.comparisonList .outline').forEach(e=>e.remove())
 clone.querySelectorAll('.probe').forEach(b=>b.style.display='none')
 clone.querySelectorAll('input').forEach(el=>{el.setAttribute('value',el.value);el.disabled=true})
 clone.querySelectorAll('*[tabindex],*[onclick]').forEach(el=>{el.removeAttribute('onclick');el.removeAttribute('tabindex')})
 if(clone.querySelector('select'))clone.querySelector('select').replaceWith(db.points[scaleIndex].size/10000+' 万条向量')
 clone.querySelectorAll('.sizeSelect svg').forEach(e=>e.remove())
 clone.querySelectorAll('button').forEach(e=>e.disabled=true)
 return clone
}
function refHTML(paper=false){
 const view=paper?posterNode():snapshot()
 return '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width='+(paper?'450':'device-width,initial-scale=1')+'"><title>'+esc(current.h)+'</title><style>'+$('#css').textContent+'</style></head><body>'+view.outerHTML+'</body></html>'
}
function liveHTML(){
 const state=encodeURIComponent(JSON.stringify({page:current.key,choices,metric,whichTrace,probe,techN,scaleIndex,percentile}))
 return '<!doctype html><html lang="zh-CN" data-initial="'+state+'">'+document.head.outerHTML+'<body>'+$('.topbar').outerHTML+'<main id="reader"></main><div id="popover" hidden></div><dialog id="sheet"></dialog><div id="toast" role="status"></div>'+$('#source').outerHTML+'</body></html>'
}
async function asPNG(){
 let shell=document.createElement('div'),width=450,scale=3
 shell.style.cssText='position:fixed;width:'+width+'px;left:-2200px;top:0'
 shell.className='frame';const content=posterNode()
 shell.appendChild(content);document.body.appendChild(shell)
 try{
 await Promise.all([...shell.querySelectorAll('img')].map(x=>x.decode()))
 await document.fonts.ready
 let h=Math.ceil(shell.getBoundingClientRect().height)
 let xml=new XMLSerializer().serializeToString(content)
 const s=`<svg xmlns="http://www.w3.org/2000/svg" width="${width*scale}" height="${h*scale}" viewBox="0 0 ${width} ${h}"><foreignObject width="${width}" height="${h}"><div xmlns="http://www.w3.org/1999/xhtml" class="frame"><style>${esc($('#css').textContent)}</style>${xml}</div></foreignObject></svg>`
 const pic=new Image()
 pic.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(s)
 await pic.decode()
 const canvas=document.createElement('canvas');canvas.width=width*scale;canvas.height=h*scale
 const ctx=canvas.getContext('2d');ctx.fillStyle='#fff'
 ctx.fillRect(0,0,canvas.width,canvas.height);ctx.drawImage(pic,0,0)
 return await new Promise((resolve,reject)=>canvas.toBlob(b=>b?resolve(b):reject(new Error('canvas error')),'image/png'))
 }finally{shell.remove()}
}
document.addEventListener('click',async e=>{
 let b=e.target.closest('[data-op]')
 if(!e.target.closest('#popover'))popover.hidden=true
 if(e.target.closest('#export')){toggleMenu(menu.hidden);return}
 toggleMenu()
 if(e.target.closest('#reuse')){reuse();return}
 if(e.target.closest('#viewPNG')){
  history.replaceState(null,'','#'+current.key+'/poster')
  await openPoster()
  return
 }
 if(!b)return
 const {op,v}=b.dataset
 switch(op){
 case 'nav':
  if(b.tagName==='A'&&(e.metaKey||e.ctrlKey||e.shiftKey))return
  e.preventDefault();navigate(v==='library'?route(v):v);break
 case 'back':navigate(lastReport);break
 case 'display':case 'filter':selectLibrary(op,v);break
 case 'choose':choose(b);break
 case 'info':{
 let rect=b.getBoundingClientRect()
 popover.textContent=v;popover.style.left=Math.min(window.innerWidth-248,Math.max(10,rect.left-75))+'px';popover.style.top=(rect.bottom+scrollY+9)+'px';popover.hidden=false;break
 }
 case 'metric':metric=v;$('#perfPlot').innerHTML=timeChart();$$('.performance .seg button').forEach(el=>el.setAttribute('aria-pressed',el===b));chartEvents();break
 case 'comparePR':scaleIndex=19;percentile=95;navigate('compare');break
 case 'percentile':percentile=+v;$('#comparison').innerHTML=compareInner();break
 case 'trace':whichTrace=+v;probe=8;refreshTrace();break
 case 'resetTrace':probe=8;refreshTrace();break
 case 'recover':probe=+v;refreshTrace();break
 case 'techReset':case 'jump':$('#techRange').value=op==='techReset'?3:+v;$('#techRange').oninput()
 if(b.closest('.optimum')&&innerWidth<1000)$('.console').scrollIntoView({block:'center',behavior:'smooth'});break
 case 'zoomImage':{
  let fit=$('.imgStage').classList.toggle('fit')
  b.innerHTML=I(fit?'ZoomIn':'ZoomOut',16)+(fit?'放大阅读':'看全图')
  $('.imgStage').scrollTop=0;break
 }
 case 'saveImage':save(posterBlob,'Prism-'+downloadLabel()+'.png');break
 case 'close':modal.close();break
 case 'copy':
 try{await navigator.clipboard.writeText($('#promptText').value);msg('已复制，可粘贴到原对话')}
 catch{$('#promptText').select();msg(document.execCommand('copy')?'已复制':'请手动复制选中的指令')}break
 case 'csv':exportSheet();break
 case 'paperRef':save(new Blob([refHTML(true)],{type:'text/html;charset=utf-8'}),'Prism-一图流版式-'+downloadLabel()+'.html');break
 case 'reference':save(new Blob([refHTML()],{type:'text/html;charset=utf-8'}),'Prism-版式参考-'+downloadLabel()+'.html');break
 case 'live':save(new Blob([liveHTML()],{type:'text/html;charset=utf-8'}),'Prism-'+downloadLabel()+'.html');break
 case 'png':{
 let name=downloadLabel()
 $('#export').disabled=true;msg('正在排版一图流…')
 try{save(await asPNG(),'Prism-'+name+'.png');msg('一图流已生成')}
 catch(err){console.error(err);msg('导出失败，请使用新版 Chrome 或 Edge')}
 finally{$('#export').disabled=false}break
 }
 }
})
addEventListener('keydown',e=>{if(e.key==='Escape'){toggleMenu();popover.hidden=true}})
addEventListener('hashchange',()=>{if(modal.open)modal.close();toggleMenu();navigate(location.hash.slice(1)||START)})
let start=START
if(document.documentElement.dataset.initial){
 const conf=JSON.parse(decodeURIComponent(document.documentElement.dataset.initial))
 start=conf.page
 Object.assign(choices,conf.choices)
 ;({metric,whichTrace,probe,techN,scaleIndex,percentile}=conf)
}
toggleMenu()
navigate(location.hash.slice(1)||start)

