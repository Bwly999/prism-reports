"""Build and test Prism. Only --push publishes the allowlisted Pages files."""
import argparse
import json
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
FILES = {
    'index.html': 'build/index.html',
    'Prism-skill.zip': 'build/Prism-skill.zip',
    'icons-license.txt': 'assets/icons-license.txt',
    'inter-license.txt': 'assets/inter-license.txt',
}


def git(*args, cwd=ROOT):
    return subprocess.run(['git', *args], cwd=cwd, check=True, text=True,
                          stdout=subprocess.PIPE).stdout.strip()


def publish():
    report = json.loads((ROOT / 'checks/sections.json').read_text())
    assert not report['failures'] and len(report['poster_pixels']) == 6
    for name, digest in report['sha256'].items():
        assert hashlib.sha256((ROOT / 'build/sections' / name).read_bytes()).hexdigest() == digest
    names = ['index.html', 'Prism-sections.zip']
    for key in report['poster_pixels']:
        names.append(f'poster-{key}.png')
        names.extend(f'{kind}-{key}.html' for kind in ('hero','metrics','compare','poster'))
    files = {**FILES, **{f'sections/{name}': f'build/sections/{name}' for name in names}}
    charts = json.loads((ROOT / 'checks/charts.json').read_text())
    assert not charts['errors'] and len(charts['sha256']) == 101
    assert charts['gallery_checks'] == 64 and charts['page_checks'] == 128
    for name, digest in charts['sha256'].items():
        assert Path(name).name == name
        assert hashlib.sha256((ROOT / 'build/charts' / name).read_bytes()).hexdigest() == digest
        files['charts/' + name] = 'build/charts/' + name
    dense = json.loads((ROOT / 'checks/dense.json').read_text())
    assert not dense['failures'] and dense['layout_checks'] == 5 * len(dense['widths'])
    assert len(dense['sha256']) == 21
    for name, digest in dense['sha256'].items():
        assert Path(name).name == name
        assert hashlib.sha256((ROOT / 'build/dense' / name).read_bytes()).hexdigest() == digest
        files['dense/' + name] = 'build/dense/' + name
    skill = json.loads((ROOT / 'checks/skill.json').read_text())
    views = skill['rendered']
    assert not views['errors'] and views['standalone_svg'] == 32
    assert views['matching_embedded_views'] == views['responsive_and_poster_views'] == 90
    assert skill['sha256'] == hashlib.sha256((ROOT / FILES['Prism-skill.zip']).read_bytes()).hexdigest()
    git('fetch', 'origin', 'refs/heads/gh-pages')
    with tempfile.TemporaryDirectory(dir=ROOT / 'checks') as tmp:
        site = Path(tmp) / 'site'
        git('worktree', 'add', '--detach', str(site), 'FETCH_HEAD')
        try:
            (site / 'sections').mkdir(exist_ok=True)
            (site / 'charts').mkdir(exist_ok=True)
            (site / 'dense').mkdir(exist_ok=True)
            for name, source in files.items():
                shutil.copyfile(ROOT / source, site / name)
            (site / '.nojekyll').touch()
            git('add', '--', '.nojekyll', *files, cwd=site)
            if not git('diff', '--cached', '--name-only', cwd=site):
                print('Pages is up to date.')
                return
            print(git('commit', '-m', 'Publish tested Prism gallery and template kit', cwd=site))
            git('push', 'origin', 'HEAD:refs/heads/gh-pages', cwd=site)
        finally:
            git('worktree', 'remove', str(site))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--push', action='store_true', help='Update origin/gh-pages after tests')
    args = parser.parse_args()
    for script in ('build.py', 'audit.py', 'test.py', 'sections/render.py', 'charts/render.py', 'dense/render.py', 'package.py', 'test_skill.py'):
        subprocess.run([sys.executable, script], cwd=ROOT, check=True)
    if args.push:
        publish()
