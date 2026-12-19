"""Generate an independent reader, reusable single reports and dedicated long-image layouts."""
import shutil
from reports import *

def nav():
    navlinks=''.join(f'<a href="#{k}">{ic(icon,16)}{name}</a>'for k,name,icon in zip(keys,names,icons))
    return f'''<header class="bar"><div class="top"><a href="#pr" class="logo" aria-label="Prism Dense 首页">{logo}<em>Dense</em></a>
    <nav aria-label="报告类型">{navlinks}</nav><div class="actions"><div class="modes">
    <a href="#pr">{ic("Monitor",15)}网页</a><a href="#pr/poster">{ic("Image",15)}一图流</a></div>
    <button type="button" class="download" aria-expanded="false" aria-controls="downloads" aria-label="下载与更多">{ic("Download",15)}<span>下载</span>{ic("ChevronDown",14)}</button>
    <div class="menu" id="downloads" hidden>
    <a href="pr.html" download data-file=".html">{ic("FileCode2")}网页 HTML</a>
    <a href="pr.png" download data-file=".png">{ic("FileImage")}长图 PNG</a>
    <a href="pr-paper.html" download data-file="-paper.html">{ic("FileText")}长图版式 HTML</a>
    <a href="raw.csv" download>{ic("TableProperties")}配对计时 CSV</a>
    <a href="bench.json" download>{ic("Braces")}实验参数 JSON</a>
    <hr><a href="Prism-Dense.zip" download>{ic("Download")}高密版离线合集</a>
    <a href="https://bwly999.github.io/prism-reports/#pr" id="classic">{ic("ArrowUpRight")}查看经典版</a></div></div></div></header>'''

def zoom():
    return f'''<template id="poster"><div class="poster-stage"><img alt="一图流"></div><div class="zoom">
    <button data-zoom="read" aria-pressed="true">{ic('ZoomIn')}阅读</button>
    <button data-zoom="fit" aria-pressed="false">{ic('Expand')}全图</button>
    <a download href="pr.png">{ic('Download')}下载 PNG</a></div></template>'''

def write(file,title,body,interactive=True,paper=False):
    script=''
    if interactive:
        config=dict(keys=keys,names=names)
        if file in ('index.html','tech.html'):
            config.update(sweep=sweep,ranks=[u[2] for u in traces[0]['neighbors']])
        if file!='tech.html':
            config.update(rows=records)
        if file in ('index.html','pr.html','lab.html'):
            config.update(scales=[[f'{x:.2f}', f'{y:.2f}', f'{z:.2f}', f'{g:.1f}'] for x,y,z,g in zip(pa,pb,rec,gain)])
        script='<div class="tip" hidden></div><script>const DATA='+json.dumps(config,ensure_ascii=False,separators=(',',':'))+';\n'+(DIR/'site.js').read_text()+'</script>'
    meta='496' if paper else 'device-width, initial-scale=1'
    s=f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width={meta}"><title>{title} · Prism Dense</title>
<style>{css}</style></head>
<body>{body}{script}</body></html>'''
    (OUT/file).write_text(s)

css=(DIR/'design.css').read_text().replace('@@font@@',uri('assets/inter.woff2','font/woff2'))
records=np.array([[int(row[k]) for k in ['query','flat_ns','ivf8_ns','hits_at_10','candidates']] for row in raw]).reshape(20,480,5).tolist()
def build():
    book=nav()+'<main id="app"></main>'+zoom()
    for key,title in zip(keys,names):
        page=render(key)
        book+=f'<template id="web-{key}">{page}</template>'
        write(f'{key}.html',title,page)
        write(f'{key}-paper.html',title+'一图流',render(key,True),False,True)
    write('index.html','高密版',book)
    for file in ['data/raw.csv','data/bench.json','assets/inter-license.txt','assets/icons-license.txt']:
        shutil.copy(ROOT/file,OUT)
    print('Built',OUT)

if __name__=='__main__':build()
