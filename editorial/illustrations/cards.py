"""Render the 28 cards at 1080x1350 as PNG. Usage: python editorial/illustrations/cards.py OUT_DIR
Text comes from beta/profiles-data.js. Needs Playwright Chromium plus the Inter and Lora fonts (both SIL OFL).
The published files were then reduced to 96 colors with pngquant."""
import json, os, re, sys
from pathlib import Path
from scenes import scenes
from playwright.sync_api import sync_playwright
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
source=(Path(__file__).resolve().parents[2]/'beta/profiles-data.js').read_text()
data=[(' + '.join(x['picks']),x['name'],x['caption']) for x in json.loads(re.search(r'heProfiles = (\[.*?\n\]);',source,re.S)[1])]
MARK='<g fill="none" stroke="currentColor" stroke-width="1.7"><circle cx="22" cy="22" r="20"/><circle cx="22" cy="13" r="4" fill="currentColor" stroke="none"/><path d="M2 20Q20 19 28 41M3 25Q15 24 22 42M6 33Q12 32 15 41M42 20Q30 19 22 29M41 26Q32 26 25 34M39 32Q31 33 28 40"/></g>'
CSS='''*{box-sizing:border-box}body{margin:0;width:1080px;height:1350px;background:#F5F1E8;color:#183C34;font-family:Inter}
.s{display:block;width:1080px;height:860px}.b{height:490px;padding:42px 72px 0;position:relative}
.k{font:600 25px Inter;letter-spacing:.17em;text-transform:uppercase;color:#7A5F33}
h1{font:400 90px/1.02 Lora;letter-spacing:-.035em;margin:12px 0 16px;text-wrap:balance}p{font:400 40px/1.3 Inter;margin:0;color:#252C2A}
.f{position:absolute;left:72px;right:72px;bottom:44px;border-top:2px solid #C1A16D;padding-top:22px;display:flex;align-items:center;gap:14px;font:400 27px Lora}
.f span:nth-of-type(1){font:600 25px Inter;letter-spacing:-.01em}.f svg{width:44px;color:#183C34}.f span:last-child{margin-left:auto;font:400 23px Inter;color:#4A5F57}'''
with sync_playwright() as pw:
    b=pw.chromium.launch(); g=b.new_page(viewport={'width':1080,'height':1350})
    for i,(kick,name,quote) in enumerate(data):
        g.set_content(f'<style>{CSS}</style><svg class="s" viewBox="0 0 1080 860">{scenes[i]}</svg><div class="b"><div class="k">{kick}</div><h1>{name}</h1><p>“{quote}”</p><div class="f"><svg viewBox="0 0 44 44">{MARK}</svg><span>vincebraga.github.io/the-human-equation</span><span>For reflection, not prediction</span></div></div>')
        g.evaluate('document.fonts.ready')
        over=g.evaluate("()=>{const p=document.querySelector('p').getBoundingClientRect(),f=document.querySelector('.f').getBoundingClientRect();return [Math.round(f.top-p.bottom),document.querySelector('h1').scrollWidth]}")
        if over[0]<14 or over[1]>940: print('tight',i,name,over)
        g.screenshot(path=f'{out}/{i:02}.png')
    b.close()
