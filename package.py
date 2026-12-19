import os,shutil,zipfile,json
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
out=Path('build')
validation=json.loads(Path('checks/validation.json').read_text())
assert not validation['failures'] and len(validation['previews'])==11
assert len(list((out/'templates').glob('*.html')))==22
refs=Path('skill/prism-reports/references')
refs.mkdir(parents=True,exist_ok=True)
shutil.copy(out/'library.png',refs)
def add(tree):
 return [(p,p) for p in Path(tree).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='.gitkeep']
keys=sorted(p.stem for p in Path('assets/gallery/web').glob('*.webp'))
assert len(keys)==11
kit=[Path('skill/prism-reports/SKILL.md'),refs/'library.png']
for key in keys:
 for folder,suffix in [('prompts','.txt'),('templates','.html'),('templates','-poster.html')]:
  f=out/folder/(key+suffix)
  kit.append(Path(shutil.copy(f,refs)))
for n in ['assets/icons-license.txt','assets/inter-license.txt','验证记录.md']:kit.append(Path(shutil.copy(n,refs)))
def write(path,pairs,base):
 with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for p,n in pairs:
   # Identical documents should not trigger a new Pages deployment due to mtimes.
   info=zipfile.ZipInfo((Path(base)/n).as_posix())
   info.external_attr=0o100644 << 16
   z.writestr(info,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
 with zipfile.ZipFile(path) as z:
  print(path,len(z.namelist()),z.testzip(),os.stat(path).st_size)
  assert z.testzip()==None
write(out/'Prism-skill.zip',[(p,p.relative_to('skill')) for p in kit],'')
files='README.md checks/charts.json checks/dense.json checks/dense-live.json checks/sections.json checks/pages.json check_pages.py publish.py 验证记录.md checks/validation.json checks/test.log build.py test.py reading_tests.py art.cjs prism_art.py audit.py checks/data-audit.log package.py case_art.py gallery.py look.py'.split()
pairs=[(Path(n),Path(n))for n in files]+add('src')+add('data')+add('assets')+add('docs')+add('sections')+add('charts')+add('dense')+[(p,p) for p in kit]
pairs+=[(p,p.relative_to(out))for p,n in add(out) if (p.suffix not in ('.zip','.bundle') or p.name=='Prism-Dense.zip') and p.name!='verification.md']
write(out/'Prism.zip',pairs,'Prism')
shutil.copy('验证记录.md',out/'verification.md')

