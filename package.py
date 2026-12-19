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
for d in ['prompts','templates']:
 for f in (out/d).iterdir():shutil.copy(f,'skill/prism-reports/references/')
for n in ['assets/icons-license.txt','assets/inter-license.txt','验证记录.md']:shutil.copy(n,'skill/prism-reports/references/')
def write(path,pairs,base):
 with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for p,n in pairs:z.write(p,str(Path(base)/n))
 with zipfile.ZipFile(path) as z:
  print(path,len(z.namelist()),z.testzip(),os.stat(path).st_size)
  assert z.testzip()==None
write(out/'Prism-skill.zip',[(p,p.relative_to('skill'))for p,n in add('skill')],'')
files='README.md 验证记录.md checks/validation.json checks/test.log build.py test.py art.cjs prism_art.py audit.py checks/data-audit.log package.py case_art.py gallery.py look.py'.split()
pairs=[(Path(n),Path(n))for n in files]+add('src')+add('data')+add('assets')+add('skill')
pairs+=[(p,p.relative_to(out))for p,n in add(out) if p.suffix not in ('.zip','.bundle') and p.name!='verification.md']
write(out/'Prism.zip',pairs,'Prism')
shutil.copy('验证记录.md',out/'verification.md')

