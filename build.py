from pathlib import Path
import os,base64,json,csv
os.chdir(Path(__file__).parent)
def uri(name,mime):
 return 'data:'+mime+';base64,'+base64.b64encode(Path('assets',name).read_bytes()).decode()
def src(f):return Path('src',f).read_text()
bench=json.load(open('data/bench.json'))
observations=list(csv.DictReader(open('data/raw.csv')))
for i,pt in enumerate(bench['points']):
 rows=observations[i*480:i*480+480]
 assert len(rows)==480 and all(int(r['size'])==pt['size'] for r in rows)
 pt['samples']=[[int(r['flat_ns']),int(r['ivf8_ns']),int(r['hits_at_10'])] for r in rows]
s=src('index.html')
js='\n'.join(src(f) for f in ['main.js','pages.js','reports.js','library.js','cases.js','posters.js','actions.js'])
style=''.join(src(f) for f in ['style.css','pages.css','reports.css','posters.css','library.css','cases.css']).replace('@@FONT@@',uri('inter.woff2','font/woff2'))
data=dict(hits=[r[2]for r in bench['points'][-1]['samples']],bench=bench,icons=json.load(open('assets/icons.json')),art=uri('field.webp','image/webp'),chip=uri('chip.png','image/png'))
data.update(cases=json.loads(Path('data/cases.json').read_text()),calendar=uri('calendar.webp','image/webp'),bundle=uri('bundle.webp','image/webp'))
data['thumb']={mode:{f.stem:'data:image/webp;base64,'+base64.b64encode(f.read_bytes()).decode() for f in sorted(Path('assets/gallery',mode).glob('*.webp'))} for mode in ['web','paper']}
p=s.replace('@@CSS@@',style).replace('@@SCRIPTS@@',js).replace('@@DATA@@',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
Path('build').mkdir(exist_ok=True)
Path('build/index.html').write_text(p)
