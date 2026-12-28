from pathlib import Path
from playwright.sync_api import sync_playwright
import os
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('HE_CHROME'),headless=True)
    print(b.version)
    pagefile=Path(__file__).with_name('walkthrough.html').resolve().as_uri()
    for width in [320,390,768,1280]:
        page=b.new_page(viewport=dict(width=width,height=860),java_script_enabled=False)
        out,errors=[],[]
        page.on('request',lambda r: out.append(r.url) if r.url.split('#')[0]!=pagefile else None)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(pagefile)
        assert page.locator('form,input,textarea,script,iframe').count()==0
        page.locator('a[href="#study"]').click()
        for s in page.locator('summary').all():
            s.focus()
            page.keyboard.press('Enter')
        assert page.locator('details[open]').count()==6
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.locator('a[href="#free"]').click()
        assert page.url.endswith('#free')
        page.locator('footer a').click()
        assert page.url.endswith('#start')
        if os.getenv('HE_CAPTURE'):
            page.screenshot(path=f'view-{width}.png',full_page=True)
        page.reload()
        assert 'Enrollment closed' in page.locator('header').text_content()
        assert not errors and not out,(errors,out)
        print('PASS', width)
        page.close()
    b.close()
