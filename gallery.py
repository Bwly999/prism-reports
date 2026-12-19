"""Render gallery thumbnails from the actual desktop and mobile compositions."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import subprocess,os
os.chdir(Path(__file__).resolve().parent)
for mode in ('web','paper'):
 Path('assets/gallery',mode).mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 a=b.new_page(viewport={'width':1440,'height':1060})
 a.route('**/*',lambda r:r.fulfill(content_type='text/html;charset=utf-8',body=Path('build/index.html').read_bytes()))
 a.goto('http://prism.test/')
 for k in a.evaluate('libraryKeys'):
  a.evaluate('''async k=>{
    navigate(k)
    await Promise.all([...document.images].map(el=>el.decode()))
    await document.fonts.ready
  }''',k)
  y=a.locator('#reader').bounding_box()['y']
  screen=a.screenshot(clip={'x':0,'y':y,'width':1440,'height':873})
  a.evaluate("""async()=>{let page=posterNode();page.id="sample";document.body.prepend(page);await Promise.all([...page.querySelectorAll("img")].map(el=>el.decode()));await document.fonts.ready}""")
  paper=a.locator('#sample').screenshot()
  a.evaluate("document.querySelector('#sample').remove()")
  for mode,img,target in [('web',screen,870),('paper',paper,420)]:
   subprocess.run(['convert','-','-resize',str(target),'-quality','90','assets/gallery/'+mode+'/'+k+'.webp'],input=img,check=True)
 b.close()
