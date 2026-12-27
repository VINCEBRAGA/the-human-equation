from playwright.sync_api import sync_playwright
from pathlib import Path
import json, shutil
p=Path(__file__).parent; results=[]
with sync_playwright() as pw:
 for engine in ['chromium','firefox','webkit']:
  try:
   b=getattr(pw,engine).launch(**({'args':['--no-sandbox'], **({'executable_path':shutil.which('chromium')} if shutil.which('chromium') else {})} if engine=='chromium' else {}))
   for width in [390,768,1440]:
    page=b.new_page(viewport={'width':width,'height':900}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    try:
     page.set_content((p/'index.html').read_text(),timeout=20000); page.select_option('#person',index=999); page.select_option('#outcome',value='wellbeing'); page.fill('#search','Bayes'); filtered=page.locator('#count').inner_text();page.fill('#search',''); r=page.evaluate('''()=>({people:document.querySelector('#person').options.length,charts:Array.from({length:52},(_,i)=>document.querySelector('#experiment-'+(i+1)+' figure')).filter(Boolean).length,count:document.querySelector('#count').textContent,overflow:document.documentElement.scrollWidth>innerWidth})'''); results.append(dict(engine=engine,width=width,filtered=filtered,errors=errors,**r));
    except Exception as e:results.append(dict(engine=engine,width=width,error=str(e)))
    page.close()
   b.close()
  except Exception as e:results.append(dict(engine=engine,error=str(e)))
(p/'browser-results.json').write_text(json.dumps(results,indent=2)); print(json.dumps(results,indent=2))

# The public site also serves beta/ at its root. Exercise its profile cards
# in the same three installed engines and propagate any failure to CI.
if __name__ == "__main__":
    import subprocess
    import sys
    subprocess.run([sys.executable, str(p.parent / "scripts/test_profile_browser.py")], check=True)

    # Public beta checks use local files and intercepted requests only.
    failures = []
    for test in ("test_public_beta.py", "test_life_chart.py", "test_prelaunch.py",
                 "test_prototype_11_faults.py"):
        if subprocess.run([sys.executable, str(p.parent / "scripts" / test)]).returncode:
            failures.append(test)
    subprocess.run(["node", "--test", str(p.parent / "scripts/test_engagement.cjs")], check=True)
    if failures:
        raise SystemExit("Failed public beta suites " + ", ".join(failures))
