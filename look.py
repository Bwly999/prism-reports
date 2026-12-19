from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 a=b.new_page(viewport={'width':1440,'height':996})
 a.on('pageerror',lambda e:print('ERROR',e))
 a.route('**/*',lambda r:r.fulfill(content_type='text/html;charset=utf-8',body=Path('build/index.html').read_text()))
 for page in (sys.argv[1:] or ['lab']):
  a.goto('http://prism.test/'+page+'#'+page)
  a.evaluate("document.fonts.ready")
  for w in (1440,390):
   a.set_viewport_size({'width':w,'height':996})
   a.wait_for_timeout(150)
   print(page,w,a.title(),a.evaluate('document.body.scrollHeight'))
   a.screenshot(path=f'checks/{page}{w}.png',full_page=True)
 b.close()
