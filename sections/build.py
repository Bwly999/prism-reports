"""Build the standalone design gallery and script-free HTML examples."""
from base64 import b64encode
from pathlib import Path
import json
from compositions import ROOT,icon
import compositions as c

HERE=Path(__file__).resolve().parent
OUT=ROOT/'build/sections'
TYPES={'hero':'报告首屏','metrics':'核心指标','compare':'前后对比','poster':'一图流'}
STYLES={
    'silver':('银色扭带','极简设计','让金属雕塑和关键数字各占半边，适合强调一次明确的性能提升。'),
    'glass':('八层折光','玻璃质感','八片玻璃呼应搜索的分区数。把一个读数放大，旁边保留实验条件。'),
    'journal':('实验手记','学术期刊','把图题、单位和统计口径放在图旁，适合需要同行复核的实验。'),
    'press':('逐条观察','数据新闻','点阵中的一个点代表一次查询。把总体指标下的例外单独挑出来。'),
    'grid':('黑黄构成','瑞士平面','用大字、几何形状和一致的网格安排信息，适合只讲一项核心变化。'),
    'ink':('山间留白','东方版画','把场景插画留给首屏，以刻度和面积解释搜索范围，适合概念性技术文章。')
}
def data(p,mime):
    return 'data:'+mime+';base64,'+b64encode(p.read_bytes()).decode()

def layout():
    return (HERE/'design.css').read_text().replace('@@font@@',data(ROOT/'assets/inter.woff2','font/woff2'))

def parts(style):
    blocks={key:f'<section class="module {style} {key}" aria-label="{TYPES[key]}">{body}</section>'
            for key,body in zip(TYPES,getattr(c,style)())}
    if style in ('silver','glass'):
        src=data(HERE/(style+'.webp'),'image/webp')
        blocks['hero']=blocks['hero'].replace('@@art@@',src)
    blocks['poster']=''.join(blocks.values())+'<footer class="credit">PRISM　/　向量检索实验<span>合成向量 · 单线程 CPU 实测</span></footer>'
    return blocks

def document(name,css,body):
    return f'<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{name} · Prism</title><style>{css}</style><body>{body}</body></html>'

def standalone(key,kind,html):
    name=STYLES[key][0]+' · '+TYPES[kind]
    width=450 if kind=='poster' else 1160
    css=layout()+f'body{{max-width:{width}px;margin:auto}}'
    return document(name,css,f'<main class="sheet">{html}</main>')

def build():
    OUT.mkdir(exist_ok=True,parents=True)
    blocks={}
    for name in STYLES:
        blocks[name]=parts(name)
        for kind,html in blocks[name].items():
            (OUT/f'{kind}-{name}.html').write_text(standalone(name,kind,html))
    shell=(HERE/'gallery.html').read_text()
    logos=(ROOT/'src/index.html').read_text().split('title="Prism 首页">')[1].split('</button>')[0]
    markup=''.join(f'<template id="{key}-{kind}">{sections[kind]}</template>'
                   for key,sections in blocks.items() for kind in list(TYPES)[:3])
    prefs={'kinds':TYPES,'styles':STYLES,'icons':{i:icon(i) for i in ('ChevronLeft','ChevronRight','ArrowUpRight','Monitor','Download','Image','X','ArrowRight')}}
    shell=shell.replace('@@brand@@',logos).replace('@@inc@@',markup).replace('@@prefs@@',json.dumps(prefs,ensure_ascii=False))
    shell=shell.replace('@@theme@@',layout()).replace('@@ui@@',(HERE/'gallery.css').read_text())
    (OUT/'index.html').write_text(shell)

if __name__=='__main__':
    build()
