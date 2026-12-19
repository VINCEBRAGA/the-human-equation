from playwright.sync_api import sync_playwright
from pathlib import Path
import json
p=Path(__file__).resolve().parent; out=[]
with sync_playwright() as pw:
 for engine in ['chromium','firefox','webkit']:
  try:
   b=getattr(pw,engine).launch(**({'executable_path':'/usr/bin/chromium','args':['--no-sandbox']} if engine=='chromium' and Path('/usr/bin/chromium').exists() else {}))
  except Exception as e:out.append({'engine':engine,'status':'unavailable','reason':str(e).splitlines()[0]});continue
  for width,height in [(1440,900),(768,1024),(390,844),(320,700)]:
   page=b.new_page(viewport={'width':width,'height':height}); errors=[];page.on('pageerror',lambda e:errors.append(str(e))); checks={}
   try:
    page.set_content((p/'index.html').read_text());checks['52 experiments']=page.locator('#weeks button').count()==52;checks['1000 people']=page.locator('#person option').count()==1000
    for i in range(52):
     page.locator('#weeks button').nth(i).click();assert page.locator('#experiment .tag').inner_text().startswith(f'WEEK {i+1} ·');assert 'NaN' not in page.locator('#experiment').inner_text()
    checks['all 52 render']=True
    page.locator('#search').fill('privacy');checks['search']=page.locator('#weeks button').count()==1;page.locator('#search').fill('');page.locator('#chapter').select_option('0');checks['chapter']=page.locator('#weeks button').count()==8;page.locator('#chapter').select_option('all');page.locator('#person').select_option('999');page.locator('#scope').select_option('Selected person');checks['person']= '1 imagined person' in page.locator('#experiment').inner_text();page.locator('#scope').select_option('Population');page.locator('#stage').select_option('18–29');checks['age']='204 imagined people' in page.locator('#experiment').inner_text();before=page.locator('#gaps').inner_text();page.locator('#weights input').first.evaluate('(e)=>{e.value=100;e.dispatchEvent(new Event("input"))}');checks['slider']=before!=page.locator('#gaps').inner_text();page.get_by_text('Replay comparison').click();page.wait_for_timeout(100);checks['replay']=page.locator('#experiment .fill').count()==8;checks['no horizontal overflow']=page.evaluate('document.documentElement.scrollWidth <= innerWidth');checks['no JS errors']=not errors
   except Exception as e:checks['exception']=str(e)
   out.append({'engine':engine,'version':b.version,'viewport':f'{width}x{height}','checks':checks});page.close()
  b.close()
(p/'browser-test-results.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))

if any(r.get("status")=="unavailable" or not all(v is True for v in r.get("checks",{}).values()) for r in out): raise SystemExit(1)
