from playwright.sync_api import sync_playwright
from pathlib import Path
import json,shutil
p=Path(__file__).parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']); page=b.new_page(viewport={'width':390,'height':900}); page.set_content((p/'index.html').read_text()); page.keyboard.press('Tab'); checks={'skip_first':page.evaluate("document.activeElement.className==='skip'")}; page.evaluate("dims.forEach(d=>{ $('w_'+d).value=0 }); sensitivity()"); checks['zero_weights_equal']=page.locator('#share_meaning').inner_text()=='14.3%'; page.click('#resetWeights'); checks['reset']=page.evaluate("dims.some(d=>+$('w_'+d).value>0)"); page.select_option('#outcome','daily_hours_released'); checks['units']=page.locator('#units').inner_text()=='Unit: hours per day'; checks['annual_rows']=page.locator('#futureTable tbody tr').count()==10; page.fill('#search','zzzz-no-match'); checks['empty_search']='No matching' in page.locator('#cards').inner_text(); page.fill('#search',''); checks['all_cards']=page.locator('#cards article').count()==52; b.close()
(p/'interaction-results.json').write_text(json.dumps(checks,indent=2)); print(checks); assert all(checks.values())
