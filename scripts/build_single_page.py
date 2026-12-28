"""Build one self-contained page from beta/ for hosts that accept a single file. Usage: build_single_page.py OUTPUT.html"""
import base64
import html
from pathlib import Path
import re
import sys

beta = Path(__file__).resolve().parent.parent / 'beta'
read = lambda name: (beta / name.split('?')[0]).read_text(encoding='utf-8')  # drop the ?v= cache version
MIME = {'.json': 'application/json', '.webp': 'image/webp', '.jpg': 'image/jpeg'}


def data(name):
    return 'data:' + MIME[Path(name).suffix] + ';base64,' + base64.b64encode((beta / name).read_bytes()).decode()


def script(name):
    text = read(name)
    assert '</script' not in text.lower(), name
    return '<script>' + text


def inline(page):
    page = re.sub(r'<link rel="stylesheet" href="([^"]+)">', lambda m: '<style>' + read(m[1]) + '</style>', page)
    # Only the opening tag is swapped. The page's own closing tag stays in place.
    return re.sub(r'<script(?: defer)? src="([^"]+)">', lambda m: script(m[1]), page)


page = read('index.html')
# The standalone page already includes this image through the embedded CSS.
page = page.replace('<link rel="preload" as="image" href="assets/crossroads.webp" fetchpriority="high">', '')
frame = re.search(r'srcdoc="([^"]*)"', page)
page = page[:frame.start(1)] + html.escape(inline(html.unescape(frame[1]))) + page[frame.end(1):]
page = inline(page)
# Embed each picture once. The hero is a CSS variable, so its three uses share one copy.
page = page.replace('--hero:url(assets/crossroads.webp)', '--hero:url(' + data('assets/crossroads.webp') + ')')
page = page.replace('src="assets/friends.jpg"', 'src="' + data('assets/friends.jpg') + '"')
page = page.replace('href="data/observations.json"', 'href="' + data('data/observations.json') + '"')
left = re.findall(r'(?:src|href)="(?!https?:|#|data:)[^"$\'+]+"|url\(assets[^)]*\)', page)
assert not left, left
Path(sys.argv[1]).write_text(page, encoding='utf-8')
print(sys.argv[1], len(page.encode()), 'bytes')
