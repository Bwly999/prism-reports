"""Build and test Prism. Only --push publishes the allowlisted Pages files."""
import argparse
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
    git('fetch', 'origin', 'refs/heads/gh-pages')
    with tempfile.TemporaryDirectory(dir=ROOT / 'checks') as tmp:
        site = Path(tmp) / 'site'
        git('worktree', 'add', '--detach', str(site), 'FETCH_HEAD')
        try:
            for name, source in FILES.items():
                shutil.copyfile(ROOT / source, site / name)
            (site / '.nojekyll').touch()
            git('add', '--', '.nojekyll', *FILES, cwd=site)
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
    for script in ('build.py', 'audit.py', 'test.py', 'package.py'):
        subprocess.run([sys.executable, script], cwd=ROOT, check=True)
    if args.push:
        publish()
