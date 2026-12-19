"""Render the repository cover from local template previews."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import subprocess

here = Path(__file__).resolve().parent
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': 1320, 'height': 458}, device_scale_factor=1.5)
    page.route("http://prism.test/**", lambda r: r.fulfill(
        path=here.parent / r.request.url.removeprefix("http://prism.test/")))
    page.goto("http://prism.test/docs/cover.html")
    page.evaluate('document.fonts.ready')
    page.evaluate('Promise.all([...document.images].map(img=>img.decode()))')
    subprocess.run(['convert', '-', '-quality', '94', str(here / 'cover.webp')],
                   input=page.screenshot(omit_background=True), check=True)
    browser.close()
