"""Render the 1200x630 link preview. Usage: python editorial/illustrations/preview.py CARDS_DIR OUTPUT.png
CARDS_DIR holds the PNGs written by cards.py. Needs Playwright Chromium plus the Inter and Lora fonts."""
import base64
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
cards, output = Path(sys.argv[1]), sys.argv[2]
card = lambda i: 'data:image/png;base64,' + base64.b64encode((cards / f'{i:02}.png').read_bytes()).decode()
CSS = '''*{box-sizing:border-box}body{margin:0;width:1200px;height:630px;background:#183C34;color:#F5F1E8;position:relative;overflow:hidden}
div{position:absolute;left:64px;width:450px}.n{top:64px;font:400 30px Lora;color:#C1A16D}
h1{position:absolute;left:64px;top:160px;width:450px;margin:0;font:400 82px/1.04 Lora;letter-spacing:-.03em}
.t{top:446px;font:400 29px/1.4 Inter}.d{top:540px;font:400 22px Inter;color:#8DAB98}
img{position:absolute;width:290px;border-radius:12px;box-shadow:0 14px 36px #0008}
img:nth-of-type(1){left:530px;top:150px;transform:rotate(-6deg)}img:nth-of-type(2){left:868px;top:150px;transform:rotate(6deg)}
img:nth-of-type(3){left:690px;top:112px;width:310px}'''
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width': 1200, 'height': 630})
    page.set_content(f'<style>{CSS}</style><div class="n">The Human Equation</div><h1>Which one are you?</h1><div class="t">Seven choices.<br>28 profiles.</div><div class="d">For reflection, not prediction</div><img src="{card(2)}"><img src="{card(4)}"><img src="{card(0)}">')
    page.evaluate('Promise.all([document.fonts.ready, ...[...document.images].map(i => i.decode())])')
    page.screenshot(path=output)
    browser.close()
