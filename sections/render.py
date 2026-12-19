"""Test the 18 component files and 6 poster compositions, then render the PNGs."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo
from hashlib import sha256
import json
import subprocess
from playwright.sync_api import sync_playwright
from build import OUT,ROOT,STYLES,TYPES,build

QA=ROOT/'checks/sections'
QA.mkdir(parents=True,exist_ok=True)
URL='http://prism.test/sections/'
KIT='Prism-sections.zip'
FILES=['index.html']+[f'{k}-{s}.html' for k in TYPES for s in STYLES]+[f'poster-{s}.png' for s in STYLES]

def measure(page):
    return page.evaluate('''()=>{
        let issues=[]
        if(document.documentElement.scrollWidth>innerWidth)issues.push('page')
        for (const el of document.querySelectorAll('.module,.module h1,.module h2,.module p,.module td,.module strong,.module figcaption,.module b,.credit,.module .over')){
            const box=el.getBoundingClientRect()
            if(!box.width)continue
            if(el.scrollHeight>el.clientHeight+2 && el.clientHeight && el.matches('.module'))issues.push([el.className,'height',el.scrollHeight,el.clientHeight])
            if(el.scrollWidth>el.clientWidth+2 && el.clientWidth && !el.matches('.silver.hero,.glass.hero,.glass.metrics'))issues.push([el.className,'width',el.scrollWidth,el.clientWidth])
            if(!el.matches('.module,.credit')){
                const parent=el.closest('.module').getBoundingClientRect()
                if(box.bottom>parent.bottom+2 || box.right>parent.right+2 || box.left<parent.left-2)issues.push([el.innerText,'out of bounds'])
            }
        }
        return issues
    }''')

def start(page):
    page.route(URL+'**',lambda r:r.fulfill(path=OUT/(r.request.url.split('/')[-1] or 'index.html')))
    page.set_default_timeout(12000)
def ready(page):
    page.evaluate('document.fonts.ready')
    page.evaluate('Promise.all([...document.images].map(i=>i.decode()))')
    page.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')

def pack():
    with ZipFile(OUT/KIT,'w') as z:
        files={name:OUT/name for name in FILES}
        files.update({name:ROOT/'assets'/name for name in ['icons-license.txt','inter-license.txt']})
        files['README.md']=ROOT/'sections/README.md'
        for name,path in files.items():
            info=ZipInfo('Prism-sections/'+name)
            info.external_attr=0o100644<<16
            z.writestr(info,path.read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=6)
    with ZipFile(OUT/KIT) as z:
        assert z.testzip() is None and len(z.namelist())==34

def verify():
    build()
    report={'widths':[320,390,450,640,768,1160,1440],'poster_pixels':{},'component_checks':0,'gallery_checks':0}
    failures=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        page=browser.new_page()
        start(page)
        page.on('pageerror',lambda e:failures.append(str(e)))
        for kind in TYPES:
            print(kind,flush=True)
            for key in STYLES:
                name=f'{kind}-{key}'
                page.goto(URL+name+'.html')
                ready(page)
                assert not page.locator('script').count()
                assert page.locator('.module').count()==(3 if kind=='poster' else 1)
                for w in report['widths']:
                    page.set_viewport_size({'width':w,'height':920})
                    issues=measure(page)
                    if issues:failures.append((name,w,issues))
                    report['component_checks']+=1
        for key in STYLES:
            phone=browser.new_page(viewport={'width':450,'height':1000},device_scale_factor=3)
            start(phone)
            phone.goto(URL+'poster-'+key+'.html')
            ready(phone)
            if key in ['glass','silver']:
                assert phone.locator('.hero img').evaluate('e=>e.complete && e.naturalWidth === 1250')
            shot=OUT/f'poster-{key}.png'
            phone.locator('main').screenshot(path=shot)
            buf=shot.read_bytes()
            width,height=(int.from_bytes(buf[k:k+4],'big') for k in [16,20])
            assert width==1350 and height>2200
            report['poster_pixels'][key]=[width,height]
            phone.close()
        for w in [1440,390]:
            page.set_viewport_size({'width':w,'height':950})
            page.goto(URL+'index.html')
            ready(page)
            for kind in TYPES:
                page.goto(URL+'index.html#'+kind)
                page.wait_for_selector(f'.sample[href="#{kind}/silver"]')
                ready(page)
                assert page.locator('.sample').count()==6
                page.screenshot(path=QA/f'{kind}-{w}.png',full_page=True)
                if w==1440:
                    page.locator('#collection').screenshot(path=QA/f'gallery-{kind}.png')
                for key in STYLES:
                    page.goto(URL+f'index.html#{kind}/{key}')
                    page.wait_for_selector(f'.files a[href="{kind}-{key}.html"]')
                    assert page.locator('.stage .module').count()==(3 if kind=='poster' else 1)
                    issues=measure(page)
                    if issues:failures.append((w,kind,key,issues))
                    if kind=='poster':
                        assert page.locator('.files a').last.get_attribute('href')==f'poster-{key}.png'
                    else:
                        for button in ['mobile','desktop']:
                            page.locator(f'[data-screen="{button}"]').evaluate('button=>button.click()')
                            assert page.locator('.stage.'+button).count()==1
                            issues=measure(page)
                            if issues:failures.append((w,kind,key,button,issues))
                    report['gallery_checks']+=1
                page.keyboard.press('Escape')
                page.wait_for_selector('.sample')
        browser.close()
    report['failures']=failures
    (QA/'results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps(report,ensure_ascii=False)[:1700])
    assert not failures
    pack()
    for kind in TYPES:
        subprocess.run(['convert',str(QA/f'gallery-{kind}.png'),'-resize','1160','-quality','94',
                        str(ROOT/'docs'/f'sections-{kind}.webp')],check=True)
    report['sha256']={name:sha256((OUT/name).read_bytes()).hexdigest() for name in ['index.html',KIT]}
    (ROOT/'checks/sections.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':verify()
