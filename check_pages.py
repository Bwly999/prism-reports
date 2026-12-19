"""Check the public gallery, every share link and the README against a local build."""
import hashlib
import json
from io import BytesIO
from urllib.request import urlopen
from zipfile import ZipFile
from pathlib import Path
from playwright.sync_api import sync_playwright
from build_skill import files as skill_files

SITE = 'https://bwly999.github.io/prism-reports/'
ROOT = Path(__file__).resolve().parent

def verify_kit():
    with urlopen(SITE + 'Prism-skill.zip', timeout=60) as response:
        data = response.read()
    assert data == (ROOT / 'build/Prism-skill.zip').read_bytes(), 'Online kit and tested archive differ'
    with ZipFile(BytesIO(data)) as archive:
        assert archive.testzip() is None
        expected = {p.relative_to(ROOT / 'skill').as_posix(): p for p in skill_files()}
        assert sorted(archive.namelist()) == sorted(expected)
        for name, path in expected.items():
            assert archive.read(name) == path.read_bytes(), name
        return {'files': len(expected), 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}


def verify(browser, width, height):
    page = browser.new_page(viewport={'width': width, 'height': height})
    page.set_default_timeout(20000)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    response = page.goto(SITE, timeout=60000)
    assert response.ok, response.status
    digest = hashlib.sha256(response.body()).hexdigest()
    assert digest == hashlib.sha256((ROOT / "build/index.html").read_bytes()).hexdigest(), 'Local build and public page differ'
    assert page.url == SITE + '#library'
    assert page.locator('#components').get_attribute('href') == SITE + 'sections/'
    assert page.locator('#charts').get_attribute('href') == SITE + 'charts/'
    assert page.locator('.libraryTools [download]').get_attribute('href') == SITE + 'Prism-skill.zip'
    assert page.locator('.libraryTools a').nth(1).get_attribute('href') == 'https://github.com/Bwly999/prism-reports#安装-prism-skill'
    keys = page.eval_on_selector_all('.book', 'cards=>cards.map(c=>c.dataset.v)')
    assert keys[:5] == ['pr', 'issue', 'lab', 'compare', 'tech']
    assert len(set(keys)) == len(keys) == 11
    readme = (ROOT / 'README.md').read_text()
    assert page.get_by_role('heading', level=1).is_visible()
    results = {}
    for suffix in ('', '/poster'):
        page.goto(SITE + '#library' + suffix)
        page.locator('.shelf.' + ('thumbpaper' if suffix else 'thumbweb')).first.wait_for()
        page.evaluate('Promise.all([...document.images].map(img=>img.decode()))')
        links = page.eval_on_selector_all('.book', 'cards=>cards.map(c=>c.href)')
        assert links == [SITE + '#' + key + suffix for key in keys]
        for key, link in zip(keys, links):
            variant = 'paper' if suffix else 'web'
            image_path = f'assets/gallery/{variant}/{key}.webp'
            assert (ROOT / image_path).is_file()
            assert any(f'href="{link}"' in line and f'src="{image_path}"' in line
                       for line in readme.splitlines()), link
            page.goto(link)
            page.locator('#reader.' + key).wait_for()
            page.evaluate('document.fonts.ready')
            assert page.url == link
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), link
            if suffix:
                img = page.locator('dialog[open] .imgStage img')
                img.wait_for()
                size = img.evaluate('el=>[el.naturalWidth, el.naturalHeight]')
                assert size[0] == 1350 and size[1] > 1800
                assert size == json.loads((ROOT / 'checks/validation.json').read_text())[key]
                assert img.bounding_box()['width'] >= min(width, 450)
                results[key]['png'] = size
                page.keyboard.press('Escape')
                page.wait_for_url(SITE + '#' + key)
            else:
                results[key] = {'title': page.title()}
                assert page.locator('#reader h1').count() == 1
            print(width, key + suffix, flush=True)
    assert not errors, errors
    page.close()
    return {'sha256': digest, 'reports': results}


def verify_sections(browser):
    base = SITE + 'sections/'
    expected = json.loads((ROOT / 'checks/sections.json').read_text())
    readme = (ROOT / 'README.md').read_text()
    gallery = browser.new_page(viewport={'width': 1440, 'height': 970})
    errors = []
    gallery.on('pageerror', lambda error: errors.append(str(error)))
    response = gallery.goto(base)
    assert response.ok
    assert hashlib.sha256(response.body()).hexdigest() == expected['sha256']['index.html']
    assert gallery.locator(f'header a[href="{SITE}charts/"]').count() == 1
    with urlopen(gallery.locator('#kit').get_attribute('href'), timeout=60) as response:
        package = response.read()
    assert hashlib.sha256(package).hexdigest() == expected['sha256']['Prism-sections.zip']
    downloads = set()
    with ZipFile(BytesIO(package)) as archive:
        assert archive.testzip() is None
        for kind in ['hero', 'metrics', 'compare', 'poster']:
            gallery.goto(base + '#' + kind)
            gallery.locator(f'.sample[href="#{kind}/silver"]').wait_for()
            links = gallery.eval_on_selector_all('.sample', 'cards => cards.map(c=>c.href)')
            assert links == [base + '#' + kind + '/' + key for key in expected['poster_pixels']]
            for link in links:
                assert link in readme, link
                gallery.goto(link)
                key = link.split('/')[-1]
                gallery.locator(f'.files a[href="{kind}-{key}.html"]').wait_for()
                for name in gallery.locator('.files a').evaluate_all('els=>els.map(el=>el.getAttribute("href"))'):
                    with urlopen(base + name, timeout=30) as response:
                        assert response.read() == archive.read('Prism-sections/' + name), name
                    downloads.add(name)
            print(kind, 'validated', flush=True)
    assert len(downloads) == 30 and not errors, errors
    gallery.close()
    return {'views': 24, 'verified_files': sorted(downloads), 'sha256': expected['sha256']}

def verify_charts(browser):
    from concurrent.futures import ThreadPoolExecutor
    from time import sleep
    base = SITE + 'charts/'
    readme = (ROOT / 'README.md').read_text()
    expected = json.loads((ROOT / 'checks/charts.json').read_text())['sha256']
    kit = 'Prism-Charts.zip'

    def download(name):
        for attempt in range(3):
            try:
                with urlopen(base + name, timeout=65) as response:
                    data = response.read()
                assert hashlib.sha256(data).hexdigest() == expected[name], name
                return data if name == kit else name
            except (OSError, AssertionError):
                if attempt == 2:
                    raise
                sleep(2 ** attempt)

    package = download(kit)
    with ZipFile(BytesIO(package)) as archive:
        assert archive.testzip() is None
        for name, digest in expected.items():
            if name != kit:
                assert hashlib.sha256(archive.read('Prism-Charts/' + name)).hexdigest() == digest, name
    with ThreadPoolExecutor(max_workers=5) as workers:
        files = list(workers.map(download, [name for name in expected if name != kit]))
    print('Charts downloads verified', len(files) + 1, flush=True)
    errors = []
    views = 0
    for width in [1440, 390]:
        gallery = browser.new_page(viewport={'width': width, 'height': 950})
        gallery.on('pageerror', lambda error: errors.append(str(error)))
        response = gallery.goto(base, timeout=60000)
        assert response.ok and hashlib.sha256(response.body()).hexdigest() == expected['index.html']
        assert gallery.locator('.kit').get_attribute('href') == kit
        keys = gallery.locator('#grid a').evaluate_all('els=>els.map(a=>a.hash.slice(1))')
        assert len(set(keys)) == len(keys) == 16
        for key in keys:
            url = base + '#' + key
            assert url in readme
            gallery.goto(url)
            gallery.locator(f'#links a[href="{key}.html"]').wait_for()
            file = key + ('-mobile' if width == 390 else '')
            assert gallery.locator('#visual').get_attribute('src') == file + '.svg'
            assert gallery.locator('#visual').evaluate('async e=>{await e.decode();return e.naturalWidth>0}')
            assert gallery.locator('#expand').get_attribute('href') == file + '.png'
            assert gallery.evaluate('document.documentElement.scrollWidth <= innerWidth'), url
            views += 1
        gallery.close()
        print('Charts verified at', width, flush=True)
    assert not errors, errors
    return {'views': views, 'verified_files': len(files) + 1, 'archive_content_checks': len(files),
            'kit_bytes': len(package), 'sha256': {name: expected[name] for name in ('index.html', kit)}}


if __name__ == '__main__':
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
        report = {str(w): verify(browser, w, h) for w, h in [(1440, 970), (390, 844)]}
        report['charts'] = verify_charts(browser)
        report['sections'] = verify_sections(browser)
        browser.close()
    assert report['1440'] == report['390']
    report['kit'] = verify_kit()
    (ROOT / 'checks/pages.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
