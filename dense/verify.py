"""Verify published HTML, PNGs, data, archives and mobile/desktop entry points."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import time
from urllib.request import urlopen
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
SITE='https://bwly999.github.io/prism-reports/'
BASE=SITE+'dense/'
expected=json.loads((ROOT/'checks/dense.json').read_text())
classic=json.loads((ROOT/'checks/pages.json').read_text())['390']['sha256']

def verify_file(name):
    for i in range(4):
        try:
            with urlopen(BASE+name,timeout=45) as r:
                assert sha256(r.read()).hexdigest()==expected['sha256'][name],name
            return name
        except (OSError,AssertionError):
            if i==3:raise
            time.sleep(2**i)

def browse(browser,width,height):
    page=browser.new_page(viewport={'width':width,'height':height},accept_downloads=True)
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    seen=[]
    page.set_default_timeout(25000)
    for k in expected['posters']:
        for suffix in ('/poster',''):
            target=BASE+'#'+k+suffix
            page.goto(target, timeout=50000)
            page.locator('nav a[aria-current][href="#'+k+suffix+'"]').wait_for()
            if suffix:
                img=page.locator('.poster-stage img')
                img.wait_for()
                assert img.evaluate("async e=>{await e.decode();return [e.naturalWidth,e.naturalHeight]}")==expected['posters'][k]['pixels']
                assert img.bounding_box()['width']==min(564,width)
                if width==390:
                    with page.expect_download() as dl:page.click('.zoom a')
                    assert sha256(dl.value.path().read_bytes()).hexdigest()==expected['sha256'][k+'.png']
            else:
                page.locator('.web.'+k).wait_for()
                page.evaluate("document.fonts.ready")
                assert page.locator('.web h1').count()==1
                if k=='tech':
                    page.click('[data-count="16"]')
                    assert page.inner_text('#p95')=='1.988 ms'
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            assert target in (ROOT/'README.md').read_text()
            seen.append(target)
    assert not errors,errors
    page.close()
    return seen

if __name__=='__main__':
    with urlopen(SITE,timeout=45) as r:
        assert sha256(r.read()).hexdigest()==classic
    with ThreadPoolExecutor(max_workers=4) as pool:
        names=list(pool.map(verify_file,expected['sha256']))
    print('Classic home unchanged. Verified files:',len(names),flush=True)
    record={'classic_home_sha256':classic,'files':names,'checksums':'dense.json','views':{}}
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        for width,height in ((390,844),(1440,940)):
            record['views'][str(width)]=browse(browser,width,height)
            print('Verified both modes',width,flush=True)
        browser.close()
    record['png_downloads_at_390']=list(expected['posters'])
    (ROOT/'checks/dense-live.json').write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n')
