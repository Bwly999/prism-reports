"""Build, check the measurements and UI, render @3x mobile artboards and package offline."""
from build import *
from playwright.sync_api import sync_playwright
from urllib.parse import urlsplit
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from threading import Thread
import hashlib,sys,subprocess,zipfile
from PIL import Image

TEST=ROOT/'checks/dense'
TEST.mkdir(exist_ok=True, parents=True)
SITE='https://bwly999.github.io/prism-reports/dense/'
LOCAL='https://prism.test/dense/'
WIDTHS=[320,360,375,390,430,540,650,651,768,925,926,960,1024,1120,1152,1280,1440,1680]
BASEFILES=['index.html','raw.csv','bench.json','icons-license.txt','inter-license.txt']
FILES=BASEFILES+[k+ext for k in keys for ext in ['.html','-paper.html','.png']]
ARCHIVE='Prism-Dense.zip'
def digest(data):return hashlib.sha256(data).hexdigest()
def ready(page):
    page.evaluate("Promise.all([document.fonts.ready,...Array.from(document.images,i=>i.decode())])")
def route(r):
    name=Path(urlsplit(r.request.url).path).name
    if name in FILES+[ARCHIVE]:r.fulfill(path=OUT/name)
    else:r.abort()

def check_data():
    assert all(abs(rec[i]-p['b']['recall'])<1e-9 and abs(pa[i]-p['a']['p95'])<.000006 and abs(pb[i]-p['b']['p95'])<.000006 for i,p in enumerate(points))
    assert [int(sum(h==v)) for v in (5,8,9,10)]==[1,2,37,440]
    assert np.flatnonzero(a<=b).tolist()==[286,435] and (b*2<=a).sum()==476
    assert (100*(1-pb[-1]/pa[-1])).round(1)==77.8 and ((b<=2)&(h==10)).sum()==435
    assert (np.flatnonzero(b>2)+1).tolist()==[276,287,357,358,436]
    assert np.flatnonzero((rec>=99)&(gain>=50)).tolist()==[16,17,18,19]
    assert np.median(a-b).round(2)==3.06 and (b-a).max().round(2)==1.61
    assert [t['probes'] for t in sweep if t['recall']>=99 and t['p95']<=2]==[8,12,16]
    assert [max(x[2] for x in t['neighbors']) for t in traces]==[30,12,22]
    assert [sum(DB['ranks'][l:u]) for l,u in [(8,12),(12,16),(16,24),(24,32),(32,64)]]==[16,9,12,5,4]
    assert (np.round(gain.max(),1),np.round(gain.min(),1))==(81.8,51.6)
    assert (intervals[-1][1].round(1),intervals[-1][3].round(1))==(75.5,80.1)
    return dict(pairings=len(raw),faster=int((b<a).sum()),halved=int((2*b<=a).sum()),
      slow_ids=(np.flatnonzero(b>2)+1).tolist(),both_complete_and_under_limit=int(((b<=2)&(h==10)).sum()),
      missing=int((10-h).sum()),affected=int((h<10).sum()),sweep_configs=len(sweep),bootstrap_draws_per_size=3000)

LAYOUT="""()=>{
 const issues=[], root=document.querySelector('article'),rect=root.getBoundingClientRect()
 const inspect='h1,.bar,.top,nav,.web,.paper,.hero,.facts>div,.blockhead,.block,.inspect,.inspect td,.pipeline,.goal,.tracker label,.notes,.steps,.sign,.rankrow,.meta,.lead,td,th,footer'
 for(const el of document.querySelectorAll(inspect)){
   if(el.clientWidth&&el.scrollWidth>el.clientWidth+2)issues.push([el.className||el.tagName,el.scrollWidth-el.clientWidth])
 }
 const box=e=>e.getBoundingClientRect()
 const overlap=(a,b)=>a.left<b.right-.5 && b.left<a.right-.5 && a.top<b.bottom-.5 && b.top<a.bottom-.5
 const range=document.createRange()
 for (const e of document.querySelectorAll('.spark,.glyph img,.glyph svg')){
    const span=e.closest('.hero')?.querySelector('h1')||e.parentElement.querySelector('strong')
    range.selectNodeContents(span)
    if(Array.from(range.getClientRects()).some(r=>overlap(r,box(e))))issues.push(['overlap',span.innerText])
 }
 for (const svg of document.querySelectorAll('svg.chart')){
    const labels=[...svg.querySelectorAll('text')]
    labels.forEach((e,i)=>{
       if(labels.slice(i+1).some(l=>overlap(box(e),box(l))))issues.push(['chart collision',e.textContent])
       const b=box(e)
       if(b.left<rect.left-2||b.right>rect.right+2)issues.push(['chart overflow',e.textContent])
    })
 }
 if(document.documentElement.scrollWidth>innerWidth+1)issues.push('horizontal scroll')
 return issues
}"""
def inspect(page,tag,result):
    ready(page)
    problems=page.evaluate(LAYOUT)
    if problems:
        print(tag,problems[:4],flush=True)
        result['failures'].append([tag,problems])
        page.screenshot(path=TEST/(tag+'.png'),full_page=True)

def preview(image,output,width,clip=''):
    cmd=['convert','-']
    if clip:cmd+=['-gravity','North','-crop',clip,'+repage']
    subprocess.run(cmd+['-resize',str(width),'-quality','90',str(output)],input=image,check=True)

def artboards(browser,result):
    page=browser.new_page(viewport={'width':496,'height':900},device_scale_factor=3)
    page.route('**/*',route)
    classic=browser.new_page(viewport={'width':450,'height':862})
    count="e=>e.innerText.replace(/\\s/g,'').length"
    for k in keys:
        page.goto(LOCAL+k+'-paper.html')
        inspect(page,k+'-paper',result)
        root=page.locator('.paper')
        assert not root.locator('button,input,select,a').count()
        png=root.screenshot(path=OUT/(k+'.png'))
        im=Image.open(OUT/(k+'.png'))
        assert im.width==1488 and 3800<im.height<9500
        assert abs(im.height/3-root.bounding_box()['height'])<1.1
        preview(png,TEST/(k+'-export.jpg'),390)
        preview(png,DIR/(k+'-paper.webp'),450)
        data=dict(pixels=list(im.size),nonspace_chars=root.evaluate(count),blocks=root.locator('h2').count(),table_rows=root.locator('tbody tr').count())
        ref=ROOT/'build/templates'/(k+'-poster.html')
        if ref.exists():
            classic.set_content(ref.read_text())
            ready(classic)
            old=classic.locator('.paper')
            oldchars=old.evaluate(count)
            ratio=data['nonspace_chars']/oldchars
            data.update(classic_chars=oldchars,text_ratio=round(ratio,2),normalized_height_ratio=round((im.height/im.width)/(old.bounding_box()['height']/450),2))
        result['posters'][k]=data
        print('Artboard',k,data,flush=True)
    page.close()
    classic.close()

def verify_controls(page,key,result):
    if key=='tech':
        for t in sweep:
            n=t['probes']
            page.locator(f'[data-count="{n}"]').click()
            assert page.locator('.grid64 .on').count()==n
            assert int(page.inner_text('#hits'))==sum(w[2]<=n for w in traces[0]['neighbors'])
            assert page.inner_text('#p95')==f'{t["p95"]:.3f} ms'
            assert page.inner_text('#recall')==f'{t["recall"]:.2f}%'
            assert ('两项达标' in page.inner_text('#verdict'))==(8<=n<=16)
            result['tech_checks']+=1
        return
    for j in range(20):
        for fidx,mask in enumerate([np.ones(480,dtype=bool),H[j]<10,B[j]>A[j],B[j]>2]):
            count=int(mask.sum())
            record=page.evaluate("""([n,f])=>{
                const [a,b]=document.querySelectorAll('.inspect select')
                a.value=n;b.value=f;b.dispatchEvent(new Event('change'))
                return [document.querySelector('.pager small').innerText,document.querySelector('.inspect tbody td').innerText,document.querySelector('.tracker span')?.innerText]
            }""",[j,fidx])
            assert record[0].endswith(f'/ {count} 条') or (count==0 and record[0]=='0 条记录'), (record,count)
            if count:assert record[1]==f'#{np.flatnonzero(mask)[0]+1:03d}'
            if key in ('lab','pr'):
                assert f'{pa[j]:.2f}' in record[2] and f'{pb[j]:.2f}' in record[2] and f'{gain[j]:.1f}%' in record[2]
            result['filter_checks']+=1
    page.locator('.inspect select').last.select_option('0')
    page.locator('.pager button').last.click()
    assert '#007' in page.inner_text('.inspect tbody')
    page.locator('.pager button').first.click()
    assert '#001' in page.inner_text('.inspect tbody')
    if key in ('lab','pr'):
        page.locator('input').first.press('Home')
        assert page.locator('.inspect select').first.input_value()=='0'
        if key=='lab':assert '93.71%' in page.locator('.tracker span').last.inner_text()
    if key=='issue':
        assert page.locator('.dots i').count()==480 and page.locator('.rankrow .lost').count()==9
        page.locator('.hit5').hover()
        assert '#003' in page.inner_text('.tip')

def pages(browser,result,base):
    page=browser.new_page(accept_downloads=True)
    page.on('pageerror',lambda e:result['failures'].append(str(e)))
    page.set_default_timeout(10000)
    for k in keys:
        page.goto(base+'index.html#'+k)
        page.locator('.web.'+k).wait_for()
        for w in WIDTHS:
            page.set_viewport_size({'width':w,'height':900})
            inspect(page,k+'-'+str(w),result)
            result['layout_checks']+=1
            if w==1440:
                screenshot=page.screenshot(path=TEST/(k+'-web.png'),full_page=True)
                preview(screenshot,DIR/(k+'-web.webp'),960,'1440x1190+0+0')
            if w==390:page.screenshot(path=TEST/(k+'-phone.png'),full_page=True)
        verify_controls(page,k,result)
        page.set_viewport_size({'width':390,'height':844})
        page.locator('.modes a').last.click()
        pic=page.locator('.poster-stage img')
        pic.wait_for()
        ready(page)
        assert pic.evaluate('e=>[e.naturalWidth,e.naturalHeight]')==result['posters'][k]['pixels']
        assert pic.bounding_box()['width']==390
        page.click('[data-zoom="fit"]')
        assert pic.bounding_box()['height']<700
        page.click('[data-zoom="read"]')
        assert pic.bounding_box()['width']==390
        with page.expect_download() as f:page.click('.zoom a')
        assert f.value.path().read_bytes()==(OUT/(k+'.png')).read_bytes()
        page.click('button.download')
        assert page.locator('#classic').get_attribute('href').endswith('#'+k+'/poster')
        for i,suffix in enumerate(['.html','.png','-paper.html']):
            assert page.locator('.menu a').nth(i).get_attribute('href')==k+suffix
        page.keyboard.press('Escape')
        page.locator('.modes a').first.click()
        page.locator('.web.'+k).wait_for()
        page.goto(base+k+'.html')
        inspect(page,k+'-solo',result)
        assert page.locator('article.'+k).count()==1
        print('Web, PNG, standalone',k,flush=True)
    page.close()

def package():
    with zipfile.ZipFile(OUT/ARCHIVE,'w') as z:
        for f in FILES:
            z.writestr(zipfile.ZipInfo('Prism-Dense/'+f),(OUT/f).read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(OUT/ARCHIVE) as z:
        assert z.testzip() is None
        for f in FILES:assert z.read('Prism-Dense/'+f)==(OUT/f).read_bytes()

if __name__=='__main__':
    build()
    result=dict(data=check_data(),posters={},widths=WIDTHS,layout_checks=0,filter_checks=0,tech_checks=0,failures=[])
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        artboards(browser,result)
        # Downloads use the browser network stack, so use a real ephemeral server.
        with ThreadingHTTPServer(('127.0.0.1',0), partial(SimpleHTTPRequestHandler,directory=OUT)) as server:
            Thread(target=server.serve_forever,daemon=True).start()
            try:
                pages(browser,result,f'http://127.0.0.1:{server.server_port}/')
            finally:
                server.shutdown()
        browser.close()
    (TEST/'inspect.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
    assert not result['failures'],result['failures'][:2]
    package()
    result['sha256']={name:digest((OUT/name).read_bytes()) for name in FILES+[ARCHIVE]}
    (ROOT/'checks/dense.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print('Verified',len(FILES)+1,'files.')
