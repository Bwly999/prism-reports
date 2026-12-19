"""Check the report template after changing its content, independently of the demo data."""
from pathlib import Path

FOCUS = ['pr', 'issue', 'lab', 'compare', 'tech']
TITLES = {
    'pr': '大批量导出任务的超时与重试优化',
    'issue': '支付回调重试后，为什么同一笔订单会收到两次通知？',
    'lab': '长上下文中不同检索窗口对回答质量的影响',
    'compare': '调整图像压缩参数前后的页面加载体验',
    'tech': '多级缓存中的失效通知与一致性保证',
    'bundle': '移动端批量文件导出与校验流程优化',
}
QA = Path('checks/read')

# Test fixtures only. These edits happen on isolated copies of the exported documents.
VARIANTS = {
 'shorter_subject': ('pr', """h.textContent='订单列表首屏加载优化'"""),
 'latin_subject': ('pr', """h.textContent='ExportJobRetryPolicyConfiguration 的兼容性修复'"""),
 'one_metric': ('pr', """
   root.querySelectorAll('.pTable>div:nth-child(n+3),.outcome~.outcome,.pGoals span+span,.goals div+div')
       .forEach(e=>e.remove())
 """),
 'no_measurement': ('pr', """
   root.querySelector('.chipArt').remove()
   root.querySelectorAll('.paperEnd,footer').forEach(e=>e.remove())
   h.textContent='任务中断后可从上次进度继续'
   const tag=root.querySelector('.tag')
   tag.className='tag warn'
   tag.textContent='待验证'
   const copy=['后台任务一旦中断，需要重新导出整份文件。','重试时从最后一个完整分片继续，保留已完成的结果。','已验证分片可恢复。尚未完成同负载下的耗时对照。']
   const lead=root.querySelector('.pTake,.prIntro p')
   lead.innerHTML=paper?'<p>可恢复导出进度，耗时变化待验证。</p>':'可恢复导出进度，耗时变化待验证。'
   root.querySelectorAll('.metadata,.prSheet .sourcefoot').forEach(e=>e.remove())
   root.querySelectorAll('.ordinal').forEach((e,i)=>{
     const section=e.closest('section.effects')||e.parentElement
     section.replaceChildren(e)
     const text=document.createElement('p')
     text.textContent=copy[i]
     section.appendChild(text)
   })
 """),
 'unconfirmed': ('issue', """
   h.textContent='重试后出现重复通知，触发条件仍待确认'
   const tag=root.querySelector('.tag')
   tag.textContent='待验证'
   tag.className='tag warn'
   root.querySelectorAll('.paperEnd,footer').forEach(e=>e.remove())
   const intro=root.querySelector('.issueHead p,.iLead+p')
   intro.textContent='已核对三条重复通知记录。总请求量未知，暂时无法估算影响比例。'
   root.querySelectorAll('.impact,.metadata,.iStats,.dotkey,.dotgrid,.content,section').forEach(e=>e.remove())
   const section=document.createElement('section')
   section.innerHTML='<h2>如何验证</h2><p>按订单号核对投递日志，分别检查重试次数和接收时间。</p>'
   intro.after(section)
 """),
}

CHECK = """()=>{
 const root=document.querySelector('.paper,#reader'),h=root.querySelector('h1')
 const box=h.getBoundingClientRect(),frame=root.getBoundingClientRect(),errors=[]
 function collision(a,b){
   return a.left<b.right-1&&b.left<a.right-1&&a.top<b.bottom-1&&b.top<a.bottom-1
 }
 const text=document.createRange()
 text.selectNodeContents(h)
 for(const art of root.querySelectorAll('.chipArt img,.labCover img,.zipMini img,.zipHero img,.tag,.sizeSelect')){
   const rect=art.getBoundingClientRect()
   if(rect.width&&Array.from(text.getClientRects()).some(r=>collision(r,rect)))errors.push('title overlap')
 }
 if(box.left<frame.left-1||box.right>frame.right+1||box.bottom>frame.bottom+1)errors.push('outside frame')
 for(const e of root.querySelectorAll('h1,.pLead,.labCover,.iLead,.iTitle,.pGoals,.pTake,.pTable,.pTable>div,.miniRanks,.iBench,.iStats,.compIntro,.zipMini,p')){
   if(e.clientWidth&&e.scrollWidth>e.clientWidth+1)errors.push(e.className||e.tagName)
 }
 return errors
}"""

def check_reading(browser, base):
    QA.mkdir(parents=True, exist_ok=True)
    app = browser.new_page(viewport={'width':1440,'height':900})
    app.set_content(base)
    app.evaluate('document.fonts.ready')
    result = {'priority':FOCUS, 'first_screen':{},'layout_checks':0,'examples':[], 'failures':[]}
    for width,height in [(390,844),(1440,900)]:
        app.set_viewport_size({'width':width,'height':height})
        for mode in ['library','library/poster']:
            app.evaluate('mode=>navigate(mode)',mode)
            cards=app.locator('.book').evaluate_all('es=>es.map(e=>[e.dataset.v,Math.round(e.getBoundingClientRect().top)])')
            assert [c[0].split('/')[0] for c in cards[:5]]==FOCUS
            assert cards[1][1]<height
            result['first_screen'][str(width)+'/'+mode]=cards[:2]
    view=browser.new_page()
    for key,title in TITLES.items():
        app.evaluate('k=>navigate(k)',key)
        variants={'long_title': 'h.textContent=title', **{n:js for n,(k,js) in VARIANTS.items() if k==key}}
        for paper in [True,False]:
            source=app.evaluate('p=>refHTML(p)',paper)
            for name,script in variants.items():
                view.set_content(source)
                view.evaluate("""([title,paper])=>{
                  const root=document.querySelector('.paper,#reader'),h=root.querySelector('h1')
                  """ + script + """
                }""",[title,paper])
                view.evaluate("Promise.all([document.fonts.ready,...Array.from(document.images,i=>i.decode())])")
                for width in ([450] if paper else [320,390,540,560,768,1024,1440]):
                    view.set_viewport_size({'width':width,'height':1050})
                    bad=view.evaluate(CHECK)
                    result['layout_checks']+=1
                    if bad:result['failures'].append([key,name,width,bad])
                    if paper or (bad and width!=450):
                        view.screenshot(path=QA/f'{key}-{name}-{width}.png',full_page=True)
            if paper:result['examples'].extend(key+'/'+n for n in variants)
    result['outcomes']={}
    app.evaluate("navigate('compare')")
    for state in ['equal','increase']:
        record=app.evaluate("""choice=>{
          const p=db.points.at(-1), a=p.a, scale=choice==='equal'?1:1.2
          p.b={...a,p95:a.p95*scale,qps:a.qps/scale}
          p.samples=p.samples.map(([t])=>[t,t*scale,10])
          document.querySelector('#comparison').innerHTML=compareInner()
          const web=document.querySelector('.kHead').innerText, paper=posterNode()
          document.body.append(paper)
          const clear=parent=>{
            const [a,b]=[...parent.querySelectorAll('.curveFlag span')].map(e=>e.getBoundingClientRect())
            return a.bottom+4<=b.top || b.bottom+4<=a.top || a.right+4<=b.left || b.right+4<=a.left
          }
          const clearBoth=clear(document.querySelector('#comparison')) && clear(paper)
          paper.remove()
          return [web,paper.querySelector('.pTake').innerText,paper.querySelector('.pTable>div:nth-child(2) .change').textContent,document.querySelector('.compKey p').innerText,clearBoth]
        }""",state)
        assert record[4], (state, 'paired value labels')
        result['outcomes'][state]=record
        action='持平' if state=='equal' else '增加'
        assert all(action in text for text in record[:2])
        assert record[2]==('持平' if state=='equal' else '20.0%')
        assert '480 次'+('持平' if state=='equal' else '更慢') in record[3]
    view.close()
    app.close()
    return result

if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    with sync_playwright() as driver:
        browser=driver.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        result=check_reading(browser, Path('build/index.html').read_text())
        print(result)
        assert not result['failures']
