"""Lay out illustrated 2.5 by 3.5 inch cards. Run from the repo root:
python editorial/illustrations/playing_cards.py OUT_DIR FONT_ROOT
FONT_ROOT contains the inter and lora static TTF subdirectories. Requires
ReportLab, PyMuPDF, Inkscape, Poppler (pdftocairo) and ImageMagick (convert).
The original SVG scenes and existing profile names, priorities and quotes are reused.
"""
from pathlib import Path
import json, sys, subprocess, re, io
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
import fitz
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as fonts
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from scenes import scenes
ROOT=Path(__file__).resolve().parents[2]
out, fontroot=map(Path,sys.argv[1:])
out.mkdir(exist_ok=True,parents=True)
vectors=out/'vector'
vectors.mkdir(exist_ok=True)
for key,face in [('Body','Inter_400Regular'),('Bold','Inter_700Bold'),('Title','Lora_400Regular'),('Quote','Lora_400Regular_Italic')]:
    fonts.registerFont(TTFont(key,str(fontroot/face.split('_')[0].lower()/(face+'.ttf'))))
profiles=json.loads(re.search(r'heProfiles = (\[.*?\n\]);',(ROOT/'beta/profiles-data.js').read_text(),re.S)[1])
readings=json.loads(re.search(r'deckStories=(\[.*?\n\]);',(ROOT/'beta/share.js').read_text(),re.S)[1])
assert len(readings)==len(profiles)==len(scenes)==28
def vector(i):
    svg=vectors/f'{i+1:02}.svg'
    pdf=svg.with_suffix('.pdf')
    source=f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="860" viewBox="0 0 1080 860">{scenes[i]}</svg>'
    if not pdf.exists() or not svg.exists() or svg.read_text()!=source:
        svg.write_text(source)
        subprocess.run(['inkscape',str(svg),'--export-area-page','--export-filename='+str(pdf)],check=True,stderr=subprocess.PIPE)
    return pdf
with ThreadPoolExecutor(4) as pool:
    images=list(pool.map(vector,range(28)))
forest='#183C34'
ink='#252C2A'
gold='#7A5F33'
ivory='#F5F1E8'
cream='#FFFDF8'
measure=fonts.stringWidth
def wrap(s,f,size,w,balance=False):
    words=s.split()
    @lru_cache(None)
    def solve(i):
        if i==len(words): return 0,[]
        best=(1e12,[])
        for j in range(i+1,len(words)+1):
            row=' '.join(words[i:j])
            delta=w-measure(row,f,size)
            if delta<0:break
            cost,lines=solve(j)
            penalty=delta**2
            if j==len(words) and not balance:penalty=0 if len(row)>12 else 1800
            if cost+penalty<best[0]:best=(cost+penalty,[row]+lines)
        return best
    val,lines=solve(0)
    assert lines
    return lines
def fit(s,f,w,n,top,minimum):
    size=top
    while size>=minimum-0.01:
        lines=wrap(s,f,size,w,f=='Quote')
        if len(lines)<=n:return size,lines
        size=round(size-.1,2)
    raise ValueError(s)
def fill(col): c.setFillColor(HexColor(col))
def rect(x,y,w,h,col):
    fill(col);c.rect(x,252-y-h,w,h,stroke=0,fill=1)
def text(x,y,s,f,size,col,align='left',space=0):
    wid=measure(s,f,size)+space*(len(s)-1)
    if align=='right':x-=wid
    if align=='center':x-=wid/2
    assert x>=0 and x+wid<=180,(s,x,wid)
    fill(col)
    t=c.beginText(x,252-y);t.setFont(f,size);t.setCharSpace(space);t.textOut(s);t.setCharSpace(0);c.drawText(t)
def mark(x,y,k):
    c.saveState();c.translate(x,252-y);c.scale(k,-k)
    c.setLineWidth(1.7);c.setStrokeColor(HexColor(forest));fill(forest)
    c.circle(22,22,20,stroke=1,fill=0);c.circle(22,13,4,stroke=0,fill=1)
    for a,b,h,j,e,f in [(2,20,20,19,28,41),(3,25,15,24,22,42),(6,33,12,32,15,41),(42,20,30,19,22,29),(41,26,32,26,25,34),(39,32,31,33,28,40)]:
        c.bezier(a,b,(a+2*h)/3,(b+2*j)/3,(e+2*h)/3,(f+2*j)/3,e,f)
    c.restoreState()
stream=io.BytesIO()
c=canvas.Canvas(stream,pagesize=(180,252),invariant=True)
for i,(name,story,question) in enumerate(readings):
    card=profiles[i]
    assert name==card['name']
    rect(0,0,180,252,ivory)
    rect(84,0,96,67,forest)
    qs,q=fit('“'+card['caption']+'”','Quote',78,4,11.7,8.0)
    lead=min(13.9,qs*1.18,56/len(q))
    for j,line in enumerate(q): text(132,33.45+qs*.31+(j-(len(q)-1)/2)*lead,line,'Quote',qs,cream,'center')
    text(10,79.8,' + '.join(card['picks']).upper(),'Bold',6.35,gold,space=.65)
    text(170,79.8,f'{i+1:02} / 28','Bold',6.35,gold,'right',.28)
    ts,t=fit(name,'Title',160,1,16.6,10)
    text(9.7,96.4-(16.6-ts)*.32,name,'Title',ts,forest)
    bs,b=fit(story,'Body',160,6,9.4,8.75)
    step=min(11.45,bs*1.218)
    for j,line in enumerate(b):text(10,110+j*step,line,'Body',bs,ink)
    bottom=110+(len(b)-1)*step+bs*.24
    assert bottom<170 and question.endswith('?')
    rule=174.5
    rect(10,rule,160,.55,'#C1A16D')
    text(10,rule+10.7,'A QUESTION WORTH ASKING','Bold',6.65,gold,space=.72)
    size,lines=fit(question,'Title',160,3,9.9,8.75)
    lead=size*1.16
    y=rule+23.2+(3-len(lines))*3
    for j,line in enumerate(lines):text(10,y+j*lead,line,'Title',size,forest)
    end=y+(len(lines)-1)*lead+size*.27
    assert end<224,(name,end)
    rect(0,227,180,25,'#E0E8DF')
    mark(9.4,231.7,.355)
    text(28,237.1,'The Human Equation','Bold',7.15,forest)
    text(28,246.1,'One life. A thousand possibilities.','Quote',6.95,forest)
    text(170,246.1,'lifny.com','Bold',6.75,forest,'right')
    text(170,237.1,'For reflection','Body',6.75,forest,'right')
    print(i+1,ts,qs,len(q),bs,len(b),size,len(lines),round(end,2))
    c.showPage()
c.save()
doc=fitz.open(stream=stream.getvalue(),filetype='pdf')
for i,pg in enumerate(doc):
    with fitz.open(images[i]) as src:pg.show_pdf_page(fitz.Rect(0,0,84.06,66.94),src,0,keep_proportion=False)
doc.set_metadata({'author':'Lifny · The Human Equation','title':'The Human Equation | 28 illustrated profile cards','subject':'For reflection, not prediction. Print each page at 2.5 × 3.5 inches.'})
doc.set_toc([[1,reading[0],idx+1] for idx,reading in enumerate(readings)])
doc.save(out/'Lifny-28-Profile-Cards.pdf',garbage=4,deflate=True)

# Render the print master at 432 ppi. Keep four offline bundles out of the
# hosted page's request path. No visitor data is needed to produce a card.
import base64
target=out/'deck'
target.mkdir(exist_ok=True)
def export(i):
    name=f'{i+1:02}'
    subprocess.run(['pdftocairo','-singlefile','-f',str(i+1),'-l',str(i+1),'-r','432','-png',
                    str(out/'Lifny-28-Profile-Cards.pdf'),str(out/name)],check=True)
    dest=target/(name+'.png')
    subprocess.run(['convert',str(out/(name+'.png')),'+dither','-colors','128',
                    '-units','PixelsPerInch','-density','432','-define','png:exclude-chunk=date,time,tEXt,iTXt,zTXt',
                    'PNG8:'+str(dest)],check=True)
    return base64.b64encode(dest.read_bytes()).decode()
with ThreadPoolExecutor(3) as pool:
    downloads=list(pool.map(export,range(28)))
for batch in range(4):
    cards=downloads[batch*7:batch*7+7]
    (out/f'deck-{batch}.js').write_text(f'window.deckFiles.splice({batch*7},7,...'+json.dumps(cards)+');\n')
