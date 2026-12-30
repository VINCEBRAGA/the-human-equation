"""Measure an unmodified beta folder over loopback, with no external requests.

python scripts/measure_mobile.py beta --runs 5
Use --chromium if the Playwright browser is installed elsewhere. For comparable
results run each revision with the same machine, Chromium version and options.
The connection starts locally and excludes public DNS, TLS and redirects.
"""
import argparse
import gzip
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
from pathlib import Path
from statistics import median
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        name = urlsplit(self.path).path.lstrip('/') or 'index.html'
        path = (self.server.root / name).resolve()
        if self.server.root not in path.parents or not path.is_file():
            self.send_error(404)
            return
        data = path.read_bytes()
        self.send_response(200)
        if path.suffix in {'.html', '.js', '.css'}:
            data = gzip.compress(data, compresslevel=6, mtime=0)
            self.send_header('Content-Encoding', 'gzip')
        self.send_header('Content-Type', mimetypes.guess_type(name)[0] or 'application/octet-stream')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def trial(browser, device, origin, entry=""):
    ctx = browser.new_context(**device, service_workers='block')
    page = ctx.new_page()
    errors, resources = [], []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.on('requestfailed', lambda r: errors.append(r.url))
    page.on('response', lambda r: resources.append((r.url, r.status, int(r.headers.get('content-length', 0)))))
    page.route('https://**/*', lambda r: r.abort())
    cdp = ctx.new_cdp_session(page)
    cdp.send('Network.enable')
    cdp.send('Network.emulateNetworkConditions', {
        'offline': False, 'latency': 100, 'downloadThroughput': 500000,
        'uploadThroughput': 125000, 'connectionType': 'cellular4g'})
    page.add_init_script("""
        new PerformanceObserver(list=>{
            const p = list.getEntries().at(-1);
            window.latestPaint = {time:p.startTime, element:p.element?.className || p.element?.tagName};
        }).observe({type:'largest-contentful-paint',buffered:true});
    """)
    page.goto(origin + entry, wait_until='load')
    page.wait_for_function("document.documentElement.dataset.ready === 'true'")
    # Keep the viewport untouched until the largest paint has settled.
    page.wait_for_timeout(750)
    timing = page.evaluate("""() => ({
        fcp_ms:performance.getEntriesByName('first-contentful-paint')[0].startTime,
        lcp_ms:window.latestPaint.time, largest:window.latestPaint.element,
        load_ms:Math.round(performance.getEntriesByType('navigation')[0].loadEventEnd)
    })""")
    assert not errors and all(s == 200 for _,s,_ in resources), (errors, resources)
    if not entry:
        assert page.locator('#home h1').is_visible() and page.locator('#quick button').count() == 4
    timing.update(requests=len(resources), body_bytes=sum(n for _,_,n in resources),
                  heavy_requests=sum('/assets/cards-' in u or '/data/' in u for u,_,_ in resources))
    ctx.close()
    return timing


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--chromium')
    parser.add_argument('--runs', type=int, default=5)
    parser.add_argument('--entry', default='', help="for example '#profile', where shared links open")
    args = parser.parse_args()
    assert (args.root / 'index.html').is_file() and args.runs > 0
    with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server, sync_playwright() as pw:
        server.root = args.root.resolve()
        Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(executable_path=args.chromium)
        origin = f'http://127.0.0.1:{server.server_port}/'
        print('Chromium', browser.version, 'Pixel 7, 4 Mbps down, 100 ms latency, cold contexts')
        samples = []
        for _ in range(args.runs):
            row = trial(browser, pw.devices['Pixel 7'], origin, args.entry)
            samples.append(row)
            print(json.dumps(row), flush=True)
        print('Medians', json.dumps({k: median(s[k] for s in samples) for k in samples[0] if k != 'largest'}))
        browser.close()
        server.shutdown()


if __name__ == '__main__':
    main()
