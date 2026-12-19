import os,shutil,zipfile,json
from build_skill import build_references
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
out=Path('build')
validation=json.loads(Path('checks/validation.json').read_text())
assert not validation['failures'] and len(validation['previews'])==11
assert len(list((out/'templates').glob('*.html')))==22
def add(tree):
 return [(p,p) for p in Path(tree).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='.gitkeep']
kit=[p.relative_to(Path.cwd()) for p in build_references()]
def write(path,pairs,base):
 with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for p,n in pairs:
   # Identical documents should not trigger a new Pages deployment due to mtimes.
   info=zipfile.ZipInfo((Path(base)/n).as_posix())
   info.external_attr=(0o100755 if p.suffix=='.mjs' else 0o100644) << 16
   z.writestr(info,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
 with zipfile.ZipFile(path) as z:
  print(path,len(z.namelist()),z.testzip(),os.stat(path).st_size)
  assert z.testzip()==None
write(out/'Prism-skill.zip',[(p,p.relative_to('skill')) for p in kit],'')
files='README.md build_skill.py test_skill.py package.json bin/skill.mjs checks/charts.json checks/dense.json checks/dense-live.json checks/sections.json checks/pages.json check_pages.py publish.py 验证记录.md checks/validation.json checks/test.log build.py test.py reading_tests.py art.cjs prism_art.py audit.py checks/data-audit.log package.py case_art.py gallery.py look.py'.split()
pairs=[(Path(n),Path(n))for n in files]+add('src')+add('data')+add('assets')+add('docs')+add('sections')+add('charts')+add('dense')+[(p,p) for p in kit]
pairs+=[(p,p.relative_to(out))for p,n in add(out) if (p.suffix not in ('.zip','.bundle') or p.name=='Prism-Dense.zip') and p.name!='verification.md']
write(out/'Prism.zip',pairs,'Prism')
shutil.copy('验证记录.md',out/'verification.md')

