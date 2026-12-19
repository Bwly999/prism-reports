from pathlib import Path
from playwright.sync_api import sync_playwright
import numpy as np
import json,csv,os,base64,sys,subprocess
from PIL import Image,ImageStat
from reading_tests import check_reading, FOCUS
os.chdir(Path(__file__).resolve().parent)
base=Path('build/index.html').read_text()
dest=Path('build')
evidence=Path('checks')
for folder in ['posters','templates','prompts','desktop']: (dest/folder).mkdir(exist_ok=True)
extra=['weekly','brief','cost','outage','cache','bundle']
pages=['lab','pr','issue','compare','tech']+extra
fail=[]; result={}
def check(value,label):
 if not value:fail.append(label);print('Fail',label)
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 result['version']=browser.version
 ctx=browser.new_context(viewport={'width':1440,'height':970},permissions=['clipboard-read','clipboard-write'])
 page=ctx.new_page()
 page.on('pageerror',lambda e:(fail.append(str(e)),print('ERR',e)))
 page.on('console',lambda c:print(c.text[:320]) if c.type=='error' else None)
 page.set_default_timeout(16000)
 page.route('**/*',lambda r:r.fulfill(status=200,body=base,content_type='text/html;charset=utf-8'))
 page.goto('http://localhost:3000/')
 page.evaluate('document.fonts.ready')
 def click(op,value=None):
  if op=='nav' and value!='library' and page.locator(f'#sections [data-v="{value}"]:visible').count()==0:
   if not page.locator('.shelf').first.is_visible():page.click('#browse')
   page.locator(f'.book[data-v="{value}"]').click()
   return
  page.locator(f'[data-op="{op}"]'+(f'[data-v="{value}"]' if value is not None else '')).first.click()
 def download(op):
  page.click('#export')
  with page.expect_download(timeout=15000) as f:page.locator(f'#menu [data-op="{op}"]').click()
  return f.value.path()
 result['views']=[]
 check(page.locator('.book').count()==11,'library is the home page')
 check(page.locator('.libraryTools [download]').get_attribute('href')=='https://bwly999.github.io/prism-reports/Prism-skill.zip', 'skill download')
 check(page.locator('.libraryTools a').nth(1).get_attribute('href')=='https://github.com/Bwly999/prism-reports#安装-prism-skill', 'skill guide')
 check(not page.is_visible('#back') and page.is_visible('#repo'),'no previous report on first visit')
 page.evaluate("Promise.all([...document.images].map(x=>x.decode()))")
 page.screenshot(path=str(dest/'library.png'),full_page=True)
 for category,n in [('评测研究',4),('项目沟通',3),('问题诊断',2),('工程决策',2),('全部',11)]:
  click('filter',category)
  check(page.locator('.book').count()==n,'library filter '+category)
 click('display','paper')
 check(page.locator('.shelf.thumbpaper .book').count()==11,'paper view')
 page.evaluate("Promise.all([...document.images].map(x=>x.decode()))")
 for w in [320,390,768,1024,1440]:
  page.set_viewport_size({'width':w,'height':970})
  check(page.evaluate('document.body.scrollWidth<=innerWidth'),'library width '+str(w))
 check(page.url.endswith('#library/poster'),'poster gallery link')
 page.locator('.book[data-v="issue/poster"]').click()
 page.wait_for_selector('.imgStage img')
 check(page.url.endswith('#issue/poster'),'poster deep link')
 click('close')
 page.wait_for_url('**/#issue')
 page.click('#browse')
 click('display','web')
 click('nav','pr')
 page.click('#browse')
 click('back')
 check(page.locator('#reader.pr').count()==1,'exit library')
 for key in pages:
  print(key,flush=True)
  click('nav',key)
  page.wait_for_timeout(120)
  page.evaluate('Promise.all([...document.images].map(x=>x.decode()))')
  title=page.inner_text('h1')
  check(key==page.eval_on_selector('#reader','e=>e.className'),key+' nav')
  page.screenshot(path=str(dest/f'desktop/{key}.png'),full_page=True)
  if key=='lab':
   page.screenshot(path='checks/first.png')

  if '--quick' not in sys.argv:
   out=download('png')
   target=dest/f'posters/{key}.png'
   target.write_bytes(out.read_bytes())
   with Image.open(target) as im:
    im.load()
    check(im.width==1350 and im.height>1800,key+' PNG pixels')
    check(max(ImageStat.Stat(im.crop((0,im.height-340,im.width,im.height))).stddev[:3])>1,key+' PNG bottom')
    result[key]=[im.width,im.height]
   check(page.evaluate('''()=>{const node=posterNode();document.body.append(node);let ok=[node,...node.querySelectorAll('section,.pTable,.iBench,.pTake,.miniRanks,.pGoals,.iTitle,.iBench,.day,.matrix,.scoreLines,.billLines,.accountMini,.paperEnd,.paperHeading,.zipBars,.capTable')].every(e=>e.scrollWidth<=e.clientWidth+1);node.remove();return ok}'''),key+' contents stay inside image')
   page.click('#reuse')
   click('copy')
   prompt=page.input_value('#promptText')
   check(page.evaluate('navigator.clipboard.readText()')==prompt,key+' clipboard')
   (dest/f'prompts/{key}.txt').write_text(prompt)
   with page.expect_download() as ref:click('reference')
   file=dest/f'templates/{key}.html'
   file.write_bytes(ref.value.path().read_bytes())
   view=ctx.new_page()
   view.set_content(file.read_text())
   check(title==view.inner_text('h1') and view.locator('script').count()==0,key+' standalone')
   with page.expect_download() as pref:click('paperRef')
   f=dest/f'templates/{key}-poster.html'
   f.write_bytes(pref.value.path().read_bytes())
   view.set_viewport_size({'width':450,'height':1200})
   view.set_content(f.read_text())
   view.evaluate('document.fonts.ready')
   check(view.locator('script,button,input,select').count()==0,key+' static paper')
   check(abs(view.locator('.paper').bounding_box()['height']*3-result[key][1])<4,key+' paper height')
   view.close()
   click('close')
   data=download('csv')
   (dest/(key+'.csv')).write_bytes(data.read_bytes())
  for w,h in [(1440,970),(1280,768),(1100,840),(1024,780),(900,720),(768,900),(560,760),(430,930),(390,844),(360,780),(320,700)]:
   page.set_viewport_size({'width':w,'height':h})
   page.wait_for_timeout(70)
   dims=page.evaluate('''()=>[...document.querySelectorAll('body,.limit,#reader,.metrics,.box,.hero,.stat,.duo,nav,.heroArt,.tablewrap,.tracebody,.legrow,.tLegend,.dotgrid,.outcome,.resultBlocks,.compLayout,.contrastRows,.contrastRow,.values,.compPair,.compKey,.prIntro,.actions,.goals,.sizeSelect,.metadata,.folio,.narrative,.day,.cacheOpts,.matrix,.matName,.zipStory,.billLines,.rateRail,.snippetNav,.ledger,.bookHero,.reviewBody,.pulseTicks,.mast,.postscript,.zipHero,.weekHero,.billingHero,.capTable,.scoreLines,.cacheResults,.eventPicker')].filter(e=>e.scrollWidth>e.clientWidth+2).map(e=>[e.className,e.scrollWidth,e.clientWidth])''')
   dims=[t for t in dims if t[0] not in ('limit hero','heroArt','lab','tech','limit pagehero techhero') and not t[0].startswith('limit prSheet')]
   check(not dims,[key,w,dims])
   if w==390:page.screenshot(path=str(evidence/f'{key}390.png'),full_page=True)
   if w==1280:page.screenshot(path=str(evidence/f'{key}1280.png'))
   result['views'].append([key,w,h,dims])
  page.set_viewport_size({'width':1440,'height':970})
 click('nav','lab')
 for m in ['qps','recall','p95']:
  click('metric',m)
  page.locator('.graph').hover(position={'x':65,'y':52})
  check(page.is_visible('.tooltip'),'tooltip '+m)
  page.locator('.graph').press('ArrowRight')
  check(page.evaluate('''()=>[...document.querySelectorAll('.pt')].every(i=>parseFloat(i.style.top)>=0&&parseFloat(i.style.top)<=100)'''),'markers '+m)
 click('nav','pr')
 check(page.locator('.ordinal').all_text_contents()==['01背景','02目标','03优化效果'],'pr headings')
 check('77.8%' in page.inner_text('.prIntro') and '0.96 pp' in page.inner_text('.resultBlocks'),'pr metrics')
 click('comparePR')
 check(page.input_value('#cohort')=='19' and page.inner_text('.kHead')=='P95 延迟降低','compare link')
 if '--quick' not in sys.argv:
  result['previews']=[]
  for key in pages:
   click('nav',key)
   page.click('#viewPNG')
   print('preview',key,flush=True)
   try:page.wait_for_selector('.imgStage img',timeout=16000)
   except Exception:
    print(page.evaluate("[location.hash,modal.open,modal.className,modal.innerText, document.querySelectorAll('.frame').length]"))
    raise
   check(page.eval_on_selector('.imgStage img','img=>[img.naturalWidth,img.naturalHeight]')==result[key],key+' scaled image')
   large=page.locator('.imgStage img').bounding_box()
   click('zoomImage')
   small=page.locator('.imgStage.fit img').bounding_box()
   check(small['height']<=.90*970-165 and large['width']>=small['width'],key+' fit image')
   click('zoomImage')
   check(page.locator('.imgStage img').bounding_box()==large,key+' reading size')
   with page.expect_download() as preview:click('saveImage')
   check(preview.value.path().read_bytes()==(dest/f'posters/{key}.png').read_bytes(),key+' same PNG in preview')
   result['previews'].append(key)
   click('close')
  result['mobile_posters']=[]
  page.set_viewport_size({'width':390,'height':844})
  for key in [*FOCUS,*extra]:
   click('nav',key)
   mobile=download('png')
   check(mobile.read_bytes()==(dest/f'posters/{key}.png').read_bytes(),key+' mobile PNG matches desktop')
   result['mobile_posters'].append(key)
  page.set_viewport_size({'width':1440,'height':970})
 click('nav','issue')
 check('5 / 10' in page.inner_text('.tHead'),'baseline rank')
 click('recover');check('10 / 10' in page.inner_text('.tHead'),'recover')
 click('trace','1');check('8 / 10' in page.inner_text('.tHead'),'trace 76')
 page.focus('#probe');page.keyboard.press('End')
 check('10 / 10' in page.inner_text('.tHead'),'probe control')
 check(page.evaluate("posterNode().querySelector('.iTitle').innerText.includes('64 个分区')"),'issue poster state')
 click('nav','compare')
 rows=list(csv.DictReader(open('data/raw.csv')))
 result['num_pairings']=len(rows)
 result['quantiles']=[]
 for i in range(20):
  page.select_option('#cohort',str(i))
  raw=rows[i*480:(i+1)*480]
  assert len(raw)==480 and all(int(x['size'])==(i+1)*5000 for x in raw)
  a,b=[np.array([float(t[k]) for t in raw])/1e6 for k in ['flat_ns','ivf8_ns']]
  for quant in [50,90,95,99]:
   page.locator(f'[data-op=percentile][data-v="{quant}"]').evaluate('e=>e.click()')
   desc=page.evaluate("""()=>[...document.querySelectorAll('.curveFlag span,.giant,.compKey p b')].map(t=>t.innerText)""")
   qa,qb=np.percentile(a,quant),np.percentile(b,quant)
   expected=[f'{qa:.2f}',f'{qb:.2f}',f'{abs(100*(qa-qb)/qa):.1f}%',str((a>b).sum())]
   check(desc==expected,(i,quant,desc,expected))
   synced=page.evaluate('''q=>{
    const sheet=posterNode(), row=document.querySelector('.contrastRow.fields+div')
    const data=sheet.querySelector('.pTable>div:nth-child(2)')
    const b=Array.from(data.children,x=>x.textContent)
    const separate=parent=>{
      const [a,b]=[...parent.querySelectorAll('.curveFlag span')].map(e=>e.getBoundingClientRect())
      return a.bottom+4<=b.top || b.bottom+4<=a.top || a.right+4<=b.left || b.right+4<=a.left
    }
    const clearPlot=separate(document.getElementById('comparison'))
    document.body.append(sheet)
    const clearPaper=separate(sheet)
    sheet.remove()
    return clearPlot && clearPaper && row.children[0].textContent.includes('P'+q+' 延迟') && b[0]==='P'+q+' / ms'
      && row.children[1].textContent.trim().startsWith(b[1]+' ')
      && row.children[2].textContent.trim().startsWith(b[2]+' ')
      && sheet.querySelector('.pTake span').textContent.includes('P'+q)
      && sheet.querySelector('.pTake div').textContent===document.querySelector('.giant').textContent
      && [...sheet.querySelectorAll('.curveFlag span')].every((v,i)=>v.textContent===b[i+1])
   }''',quant)
   check(synced,('chart-table-poster',i,quant))
   result['quantiles'].append([int(raw[0]['size']),quant,*desc])
 if '--quick' not in sys.argv:
  page.select_option('#cohort','6')
  click('percentile',90)
  check(len(list(csv.reader(download('csv').read_text().splitlines())))==481,'comparison CSV')
  live=download('live')
  view=ctx.new_page()
  view.set_content(live.read_text())
  check(view.input_value('#cohort')=='6' and view.inner_text('.kHead').startswith('P90'),'compare state')
  view.close()
 click('nav','tech')
 click('jump','5');check('99.56' in page.inner_text('#techRead'),'tech nprobe16')
 page.focus('#techRange');page.keyboard.press('End')
 check('超过' in page.inner_text('#techRead'),'tech exceeds')
 click('techReset');check(page.inner_text('#nvalue')=='8','tech reset')
 click('jump','7')
 if '--quick' not in sys.argv:
  live=download('live')
  view=ctx.new_page()
  view.on('pageerror',lambda e:fail.append('web '+str(e)))
  view.set_content(live.read_text())
  check(view.inner_text('#nvalue')=='32','interactive html reload')
  view.close()
 result['extra_states']={}
 def cycle(k,choices):
  for n in choices:click('choose',k+':'+str(n))
  result['extra_states'][k]=len(choices)
 click('nav','weekly')
 cycle('day',range(5))
 check('周五记录' in page.inner_text('.dayNote'),'week last day')
 click('nav','brief')
 cycle('snippet',range(12))
 check('列表排序' in page.inner_text('.excerpt'),'brief last sample')
 click('nav','cost')
 for n in range(0,101,20):
  click('choose','rate:'+str(n))
  check(page.inner_text('.sumLine b:last-child')==f'¥{int(8064-37.8*n):,}', 'pricing '+str(n))
 result['extra_states']['rate']=6
 if '--quick' not in sys.argv:
  live=download('live')
  view=ctx.new_page()
  view.set_content(live.read_text())
  check(view.inner_text('.sumLine b:last-child')=='¥4,284','cost state')
  view.close()
 click('nav','outage')
 cycle('minute',[5,10,17,23])
 check('恢复服务' in page.inner_text('.eventDetail'),'recovered')
 click('nav','cache')
 cache=json.load(open('data/cases.json'))['cache']
 for t in range(3):
  click('choose','traffic:'+str(t))
  for i in range(4):
   click('choose','capacity:'+str(i))
   hit=cache[t]['hits'][i]
   check(page.inner_text('.winner .matName').startswith(['FIFO','LRU','LFU'][hit.index(max(hit))]),'cache leader')
   check(page.locator('.winner .full').count()==int(max(hit)/120+.5),'matrix')
 result['extra_states']['traffic_capacity']=12
 click('nav','bundle')
 cycle('level',range(3))
 check('118,570 B' in page.inner_text('.zipBars'),'Gzip 9')
 if '--quick' not in sys.argv:
  print('Reading and reuse checks',flush=True)
  result['reading']=check_reading(browser,base)
  check(not result['reading']['failures'],result['reading']['failures'])
 browser.close()
result['failures']=fail
Path('checks/'+('quick.json' if '--quick' in sys.argv else 'validation.json')).write_text(json.dumps(result,indent=2,ensure_ascii=False))
print('failures',fail)
if fail:sys.exit(1)
