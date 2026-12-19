"""Export raster editions, test layouts, make the offline kit and README contact sheets."""
import json, subprocess,sys
from hashlib import sha256
from zipfile import ZIP_DEFLATED,ZipInfo,ZipFile
from playwright.sync_api import sync_playwright
from build import HERE,ROOT,OUT,QA,WORKS,GROUPS,KIT,build,gallery

BASE='https://prism.test/charts/'
def local(b,width=1440,height=930,dpr=1):
    page=b.new_page(viewport={'width':width,'height':height},device_scale_factor=dpr)
    page.route(BASE+'**',lambda r:r.fulfill(path=OUT/(r.request.url.split('/')[-1] or 'index.html')))
    page.set_default_timeout(15000)
    return page

def settle(page):
    page.evaluate('document.fonts.ready')
    page.evaluate('Promise.all([...document.images].filter(i=>i.hasAttribute("src")).map(i=>i.decode()))')
    page.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')

def picture(browser,report):
    page=local(browser,1080,720,2)
    page.on('pageerror',lambda err:report['errors'].append(str(err)))
    for key,cat,_,title,kind,*_ in WORKS:
        print('Plate',key,flush=True)
        page.goto(BASE+key+'.html')
        settle(page)
        assert not page.locator('script').count()
        assert page.locator('svg image').evaluate_all('es=>es.every(e=>e.href.baseVal.startsWith("data:"))')
        for w in [1080,1440,768,681,680,450,390,320]:
            page.set_viewport_size({'width':w,'height':1000})
            assert page.locator('body>svg:visible').count()==1
            bad=page.evaluate('''()=>{
                const svg=[...document.querySelectorAll('svg')].find(e=>e.clientWidth)
                const rect=svg.getBoundingClientRect()
                let errors=[...svg.querySelectorAll('text')].filter(t=>{
                    const r=t.getBoundingClientRect()
                    return r.x<rect.x-1||r.right>rect.right+1||r.y<rect.y-1||r.bottom>rect.bottom+1
                }).map(t=>t.textContent)
                if(document.documentElement.scrollWidth>innerWidth)errors.push('overflow')
                return errors
            }''')
            if bad:report['errors'].append([key,w,bad])
            report['page_checks']+=1
        for suffix,width in [('',1080),('-mobile',680)]:
            page.set_viewport_size({'width':width,'height':1180})
            settle(page)
            target=OUT/(key+suffix+'.png')
            page.locator('body>svg:visible').screenshot(path=target)
            data=target.read_bytes()
            dims=[int.from_bytes(data[k:k+4],'big') for k in (16,20)]
            assert dims[0]==2*width
            report['png'][target.name]=dims
            if not suffix:
                subprocess.run(['convert',str(target),'-resize','990x660','-quality','94',str(OUT/(key+'-thumb.webp'))],check=True)
    page.close()

def make_zip():
    names=['index.html','fan.webp','lens.webp','waves.svg']
    names.extend(key+suffix for key,*_ in WORKS for suffix in ['.html','.svg','.png','-mobile.svg','-mobile.png','-thumb.webp'])
    with ZipFile(OUT/KIT,'w') as z:
        files={n:OUT/n for n in names}
        files.update({n:ROOT/'assets'/n for n in ('icons-license.txt','inter-license.txt')})
        files['README.md']=HERE/'README.md'
        for name,file in files.items():
            header=ZipInfo('Prism-Charts/'+name)
            header.external_attr=0o100644<<16
            z.writestr(header,file.read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=6)
    with ZipFile(OUT/KIT) as z:assert z.testzip() is None
    return {name:sha256((OUT/name).read_bytes()).hexdigest() for name in [*names,KIT]}

def test_gallery(b,report):
    gallery()
    for w,h in [(1440,940),(390,850)]:
        page=local(b,w,h)
        page.on('pageerror',lambda err:report['errors'].append(str(err)))
        page.goto(BASE)
        settle(page)
        assert page.locator('.plate').count()==len(WORKS)
        page.screenshot(path=QA/f'home-{w}.png')
        for cat in GROUPS:
            page.goto(BASE+'#'+cat)
            page.wait_for_selector(f'[href="#{cat}"][aria-current]')
            assert page.locator('.plate').count()==sum(1 for row in WORKS if row[1]==cat)
            settle(page)
            if w==1440:
                page.locator('#grid').screenshot(path=QA/f'{cat}.png')
                subprocess.run(['convert',str(QA/f'{cat}.png'),'-resize','1200','-quality','95',str(ROOT/'docs'/f'charts-{cat}.webp')],check=True)
        for key,*args in WORKS:
            page.goto(BASE+'#'+key)
            page.wait_for_selector(f'#links [href="{key}.html"]')
            for view in ['mobile','desktop']:
                page.locator('[data-edition="'+view+'"]').click()
                settle(page)
                suffix='-mobile' if view=='mobile' else ''
                assert page.locator('#visual').get_attribute('src')==key+suffix+'.svg'
                assert page.locator('#visual').evaluate('e=>e.naturalWidth>0')
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                for dest in [key+'.html',key+suffix+'.svg',key+suffix+'.png']:
                    assert page.locator(f'#links a[href="{dest}"]').count()==1
                report['gallery_checks']+=1
        page.close()

if __name__=='__main__':
    report={'errors':[],'page_checks':0,'gallery_checks':0,'png':{}}
    with sync_playwright() as lib:
        browser=lib.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        if 'gallery' in sys.argv:report=json.loads((QA/'plates.json').read_text())
        else:
            build()
            picture(browser,report)
            (QA/'plates.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
            print('Viewports',report['page_checks'],report['errors'][:5],flush=True)
        if 'plates' not in sys.argv:
            test_gallery(browser,report)
            assert not report['errors'],report['errors'][:5]
            report['sha256']=make_zip()
            (ROOT/'checks/charts.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
            print('Views',report['gallery_checks'],'kit',(OUT/KIT).stat().st_size)
        browser.close()
