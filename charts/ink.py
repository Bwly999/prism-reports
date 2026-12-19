"""SVG primitives and shared source data. Layout is in typographic units."""
from pathlib import Path
from math import sin, cos, exp, log, pi, sqrt
from base64 import b64encode
import html, json, re
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
OUT=ROOT/'build/charts'
QA=ROOT/'checks/charts'
OUT.mkdir(parents=True,exist_ok=True)
QA.mkdir(parents=True,exist_ok=True)
DATA=json.loads((ROOT/'data/bench.json').read_text())
CASES=json.loads((ROOT/'data/cases.json').read_text())
RAW=np.genfromtxt(ROOT/'data/raw.csv',delimiter=',',skip_header=1).reshape(20,480,6)
A=RAW[:,:,2]/1e6
B=RAW[:,:,3]/1e6
H=RAW[-1,:,4].astype(int)
TRACE=DATA['traces'][0]
assert np.all(RAW[:,:,1]==np.arange(1,481)) and np.all(RAW[:,:,0]==np.arange(5000,100001,5000)[:,None])
assert (len(H),sum(H),sum(H<10))==(480,4754,40)
mono='ui-monospace,Consolas,Liberation Mono,monospace'
serif='Songti SC,STSong,Noto Serif CJK SC,SimSun,serif'
sans='Inter,Helvetica Neue,Arial,PingFang SC,Microsoft YaHei,Noto Sans CJK SC,sans-serif'
ink='#000'
gray='#666'
black='#000'
def n(v):
    return str(round(float(v),2)).removesuffix('.0')
def tx(x,y,t,s=20,w=450,c=ink,a='start',family=sans,ls=0,extra=''):
    return f'<text x="{n(x)}" y="{n(y)}" font-family="{family}" font-size="{s}" font-weight="{w}" fill="{c}" text-anchor="{a}" letter-spacing="{ls}" {extra}>{html.escape(str(t))}</text>'
def lines(x,y,rows,s=22,lead=34,**kw):
    return ''.join(tx(x,y+i*lead,row,s,**kw) for i,row in enumerate(rows))
def path(d,stroke='none',sw=1,fill='none',o=1,dash=''):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{o}" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{dash or "none"}"/>'
def line(x,y,X,Y,c=ink,sw=1,o=1,dash=''):
    return path(f'M{n(x)} {n(y)}L{n(X)} {n(Y)}',c,sw,o=o,dash=dash)
def circle(x,y,r,fill,stroke='none',sw=1,o=1):
    return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{o}"/>'
def rect(x,y,w,h,fill,r=0,stroke='none',sw=1,o=1):
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{r}" fill="{fill}" opacity="{o}" stroke="{stroke}" stroke-width="{sw}"/>'
def group(content,x=0,y=0,scale=1,extra=''):
    return f'<g transform="translate({n(x)} {n(y)}) scale({scale})" {extra}>{content}</g>'
def grad(id,colors,vert=False,radial=False):
    tag='radialGradient' if radial else 'linearGradient'
    dims='' if radial else (' x2="0%" y2="100%"' if vert else ' x2="100%" y2="0%"')
    stops=''.join(f'<stop offset="{i/(len(colors)-1):.3f}" stop-color="{color}"/>' for i,color in enumerate(colors))
    return f'<defs><{tag} id="{id}"{dims}>{stops}</{tag}></defs>'
def curve(xy):
    return 'M'+'L'.join(f'{n(x)} {n(y)}' for x,y in xy)
def pic(name,x,y,w,h):
    f=HERE/(name+'.webp')
    if not f.exists(): f=QA/(name+'.png')
    data=b64encode(f.read_bytes()).decode()
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" href="data:image/{f.suffix[1:]};base64,{data}"/>'
def cross(x,y,c='#999',r=6):
    return line(x-r,y,x+r,y,c)+line(x,y-r,x,y+r,c)
def grid(w,h,step=28,c='#999',r=1):
    return f'<defs><pattern id="dots" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'+circle(step/2,step/2,r,c)+'</pattern></defs>'+rect(0,0,w,h,'url(#dots)')
def mix(stops,t):
    u=max(0,min(1,t))*(len(stops)-1);i=min(int(u),len(stops)-2)
    return '#'+''.join(f'{round(int(stops[i][k:k+2],16)*(1-u+i)+int(stops[i+1][k:k+2],16)*(u-i)):02x}' for k in (0,2,4))

# Each plate has a desktop and a compact layout. Unlike a CSS zoom, the compact
# layout changes the reading order and moves the explanatory text below the art.
def featured(phone, *,label,title,desc,amount,unit,note,draw,bg='#fff',color='#000',accent='#ff8258',font=sans,extra='',size=62):
    w,h=(660,1050) if phone else (1080,720)
    x=42 if phone else 56
    muted='#ccc' if color=='#fff' else '#494949'
    s=rect(0,0,w,h,bg)+extra
    s+=group(draw,8 if phone else 382,157 if phone else 20,.947 if phone else 1)
    s+=rect(x,50 if phone else 61,12,12,accent,2)
    s+=tx(x+25,63 if phone else 73,label,19 if phone else 17,560,color,ls=1.5)
    if phone:
        s+=tx(x,135,''.join(title),48,650,color,family=font,ls=-1.7)
        s+=tx(x,850,amount,55,550,color,ls=-2.2)+tx(w-x,844,unit,23,500,color,'end')
        s+=line(x,875,w-x,875,color,1,.22)
        s+=lines(x,922,desc,25,37,c=color)+tx(x,1011,note,20,450,muted)
    else:
        top=220 if len(title)>1 else 255
        s+=lines(x,top,title,size,size*1.16,w=650,c=color,family=font,ls=-2.3)
        s+=lines(x,364,desc,21,34,w=420,c=muted)
        s+=tx(x,541,amount,62,550,color,ls=-2.6)+tx(x,582,unit,20,480,muted)
        s+=line(x,629,361,629,color,1,.25)+tx(x,670,note,17,450,muted)
    return w,h,s

def standard(phone, *,label,title,lead,metric,unit,graph,note,source,bg='#fff',accent='#ff8258',font=sans,number=0):
    w,h=(700,855) if phone else (1080,720)
    x=42 if phone else 58
    s=rect(0,0,w,h,bg)
    s+=rect(x,45,14,14,accent,2)+tx(x+27,58,label,18,570,ls=1.35)
    s+=tx(w-x,58,source,18,440,gray,'end')
    s+=tx(x,126,title,43 if phone else 45,650,ink,family=font,ls=-1.25)
    s+=tx(x,171,lead,22 if phone else 21,440,'#505050')
    if phone:
        s+=tx(x,267,metric,68,560,ls=-3)+tx(w-x,258,unit,24,520,ink,'end')
        # Increase chart labels on phones without stretching the plotted data.
        def enlarge(m):
            size=int(m[1])
            return f'font-size="{min(30,round(size*1.36)) if size<30 else size}"'
        graph=re.sub(r'font-size="(\d+)"',enlarge,graph)
        s+=group(graph,32,327,.664)
        s+=line(x,654,w-x,654,ink,1,.2)
        s+=lines(x,710,note,24,39,w=450)
        s+=tx(x,808,'PRISM    /    '+label.split('   ')[0],18,450,gray,family=mono)
    else:
        s+=tx(w-x,124,metric,57,560,ink,'end',ls=-2.55)+tx(w-x,167,unit,20,480,'#454545','end')
        s+=group(graph,60,212)
        s+=line(x,629,w-x,629,ink,1,.21)
        s+=tx(x,678,''.join(note),18,460,'#454545')
    return w,h,s
