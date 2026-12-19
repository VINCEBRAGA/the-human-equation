"""Verify the staged assumptions page and its links, without deployment."""
import csv
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright
from publish_assumptions import ROOT, render

@contextmanager
def serve(root):
    handler = partial(SimpleHTTPRequestHandler, directory=str(root))
    with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f'http://127.0.0.1:{server.server_port}/research/index.html'
        finally:
            server.shutdown()
            thread.join()


def main():
    source = ROOT / 'research/assumptions.csv'
    with source.open(encoding='utf-8', newline='') as f:
        expected = list(csv.reader(f))
    with TemporaryDirectory() as tmp, serve(tmp) as url, sync_playwright() as pw:
        public = Path(tmp) / 'research'
        render(public)
        assert (public / 'assumptions.csv').read_bytes() == source.read_bytes()
        for engine in ('chromium', 'firefox', 'webkit'):
            with getattr(pw, engine).launch() as browser:
                for width in (390, 768, 1440):
                    page = browser.new_page(viewport={'width': width, 'height': 900})
                    errors = []
                    page.on('pageerror', lambda error: errors.append(str(error)))
                    page.goto(url)
                    page.locator('#about a[href="assumptions.html"]').click()
                    assert page.url.endswith('/assumptions.html')
                    actual = page.locator('table tr').evaluate_all(
                        "(rows) => rows.map(r => Array.from(r.cells, c => c.textContent))")
                    assert actual == expected, (engine, width, 'table differs from CSV')
                    assert page.locator('thead th[scope="col"]').count() == 7
                    assert page.locator('tbody th[scope="row"]').count() == len(expected)-1
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                    region = page.get_by_role('region', name='Assumptions table')
                    region.focus()
                    assert region.evaluate('(e) => document.activeElement === e')
                    if width == 390:
                        assert region.evaluate('(e) => e.scrollWidth > e.clientWidth')
                        page.keyboard.press('ArrowRight')
                        page.wait_for_function("document.querySelector('.scroll').scrollLeft > 0")
                    with page.expect_download() as info:
                        page.get_by_role('link', name='Download register CSV').click()
                    assert info.value.path().read_bytes() == source.read_bytes()
                    page.get_by_role('link', name='Back to dashboard').click()
                    assert page.url == url + '#about'
                    assert not errors, errors
                    page.close()
                    print(f'PASS: {engine} {width}px, {len(expected)-1} rows, CSV and navigation')
if __name__ == '__main__':
    main()
