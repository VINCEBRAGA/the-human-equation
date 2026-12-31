"""Offline release check with the current mobile layout and a fictional date."""
import os
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect
from test_prelaunch import check_palette

BETA = Path(__file__).resolve().parents[1] / 'beta'


def check(browser, root):
    p = browser.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,
                         timezone_id='Europe/London', service_workers='block')
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    def local(r):
        u = urlsplit(r.request.url)
        file = (BETA / (u.path.removeprefix(root) or 'index.html')).resolve()
        if (u.netloc == 'www.lifny.com' and u.path.startswith(root) and
                r.request.method == 'GET' and BETA in file.parents and file.is_file()):
            return r.fulfill(path=file)
        errors.append('unexpected request')
        r.abort()
    p.route('**/*',local)
    p.clock.set_fixed_time('2027-03-21T13:00:00Z')
    p.add_init_script("""window.sent=[];window.fetch=async(url,o)=>{
        const data=JSON.parse(o.body);sent.push([url,data]);
        return new Response(JSON.stringify({received:true,receipt:data.receipt,sessionId:'test',visitId:'test'}))
    }""")
    url = 'https://www.lifny.com'+root
    p.goto(url)
    p.wait_for_selector('html[data-ready]',state='attached')
    for w,h in [(320,568),(360,640),(375,667),(390,844),(430,932),(768,1024),(844,390),(1024,768),(1280,720),(1440,900)]:
        p.set_viewport_size(dict(width=w,height=h))
        check_palette(p)
        assert p.evaluate("""()=>{let a=document.querySelector('.begin').getBoundingClientRect(),
        b=document.querySelector('#readWeek').getBoundingClientRect()
        return b.height>=44 && b.right<=innerWidth && b.left>=a.right && a.bottom<=innerHeight+1 &&
        document.documentElement.scrollWidth<=innerWidth}"""), (w,h)
    p.set_viewport_size(dict(width=390,height=844))
    def act(k):
        p.locator('[data-w="'+k+'"]:visible').first.click()
    assert not p.evaluate('sent.length')
    p.click('#usageAllow')
    p.wait_for_function('sent.length>0')
    p.click('#readWeek')
    p.select_option('#sProfile','7')
    expect(p.locator('.personal')).to_have_attribute('data-w','s6')
    act('s6')
    act('pick')
    act('m4')
    assert not p.is_checked('#wKeep') and p.input_value('#wProfile')=='7'
    p.fill('#wReview','Private <em>note</em> 37')
    p.check('#wKeep')
    act('add')
    expect(p.locator('#weekPlans')).to_contain_text('Saved in this browser')
    assert 'Private' not in str(p.evaluate('sent'))
    p.goto(url)
    p.reload()
    p.click('#readWeek')
    expect(p.locator('.personal')).to_have_attribute('data-w','s0')
    act('resume')
    assert p.input_value('#wReview')=='Private <em>note</em> 37'
    act('add')
    act('remove')
    act('confirm')
    assert not p.evaluate("Object.keys(localStorage).some(k=>k.startsWith('lifny.sundays.'))")
    assert 'Private' not in str(p.evaluate('sent'))
    p.click('#visitorFeedback summary')
    p.fill('#feedbackText','Fictional feedback for the intercepted test')
    p.click('#feedbackSend')
    expect(p.locator('#feedbackStatus')).to_contain_text('Feedback received')
    assert not errors, errors
    p.close()
    print('PASS',root,'palette, 10 screens, personalized stories, consent, private save, reload, deletion and simulated feedback')


if __name__=='__main__':
    with sync_playwright() as pw:
        with pw.chromium.launch(executable_path=os.getenv('PLAYWRIGHT_CHROMIUM_EXECUTABLE')) as browser:
            for root in ['/', '/beta/']:
                check(browser,root)
