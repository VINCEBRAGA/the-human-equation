"""Run with Python and Playwright Chromium from the repository root."""
import os
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

root = Path('beta').resolve()
base = 'https://www.lifny.com/'


def local(route):
    url = urlsplit(route.request.url)
    path = (root / url.path.strip('/')).resolve()
    if path.is_dir():
        path /= 'index.html'
    if url.hostname == 'www.lifny.com' and path.is_relative_to(root) and path.is_file():
        route.fulfill(path=path)
    else:
        route.abort()


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROME'))
    page = browser.new_page(permissions=['clipboard-read', 'clipboard-write'])
    page.route('**/*', local)
    page.set_default_timeout(4000)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(base + 'stories/')
    for width in [320, 375, 390, 1280]:
        page.set_viewport_size({'width': width, 'height': 844})
        page.evaluate("""() => {
          for (const el of document.querySelectorAll('details')) el.open=true;
          for (const img of document.images) img.loading='eager';
        }""")
        page.wait_for_function('Array.from(document.images).every(i=>i.complete)', timeout=15000)
        assert page.evaluate("""() => {
          const images=Array.from(document.images);
          return images.length===105 && images.every(i=>i.naturalWidth && i.alt)
            && document.querySelectorAll('article').length===105
            && document.documentElement.scrollWidth<=innerWidth
            && [...document.querySelectorAll('.links>*,.sunday .row a')].every(el=>
              el.getBoundingClientRect().height>=48 && el.scrollWidth<=el.clientWidth)
        }"""), width
    for n in range(1, 53):
        week = f'week-{n:02}'
        group = page.locator('#'+week)
        assert group.locator('.try').get_attribute('href') == base + f'?sunday={n:02}#home'
        for i in range(2):
            group.locator('button').nth(i).evaluate('b=>b.click()')
            assert group.locator('article').nth(i).evaluate('a=>document.activeElement===a')
        group.locator('.links button').last.click()
        group.get_by_text('Week link copied.').wait_for()
        assert page.evaluate('navigator.clipboard.readText()') == base + 'stories/#' + week
    page.locator('#query').fill('waiting room')
    assert page.locator('details:visible').count() == 1
    page.locator('#clear').click()
    assert page.locator('details:visible').count() == 53
    page.reload()
    page.goto(base + 'stories/#week-02')
    page.locator('#week-02[open]').wait_for()
    page.evaluate("Object.defineProperty(navigator,'clipboard',{value:undefined})")
    page.locator('#week-02 .links button').last.click()
    assert page.locator('#week-02 input:focus').input_value() == base + 'stories/#week-02'
    from build_story_links import pages
    links = dict(pages())
    assert len(links) == 105
    for name, content in links.items():
        assert (root / 'stories' / name).read_text() == content
    assert page.locator('.explore').count() == 52
    assert page.locator('.shareStory').count() == 105
    assert 'Weekly stories → All 52' not in page.locator('body').inner_text()
    for w,h in [(320,568),(375,667),(390,844),(1280,800)]:
        page.set_viewport_size({'width':w,'height':h})
        page.goto(base+'stories/')
        page.locator('#week-02 summary').click()
        assert page.url.endswith('#week-02')
        assert page.evaluate("""()=>{
           const heights=[...document.querySelectorAll('#week-02 .links>*')].map(el=>el.getBoundingClientRect().height);
           return new Set(heights).size===1 && heights[0]>=48 && document.documentElement.scrollWidth<=innerWidth;
        }""")
        page.locator('#week-02 .links button').nth(1).click()
        assert page.url.endswith('#lifny-02')
        page.locator('#lifny-02 .shareStory').click()
        page.get_by_text('Story link copied.').wait_for()
        assert page.evaluate('navigator.clipboard.readText()') == base+'stories/lifny-02.html'
        page.evaluate("""() => {
            Object.defineProperty(navigator,'share',{value:async data=>{window.payload=data}});
        }""")
        page.locator('#lifny-02 .shareStory').click()
        assert page.evaluate('window.payload.url') == base+'stories/lifny-02.html'
        assert page.evaluate('Object.keys(window.payload).sort()') == ['title','url']
        page.goto(base+'stories/lifny-02.html')
        page.locator('#lifny-02:focus').wait_for()
        page.locator('#kind').select_option('lifny')
        page.locator('#dim').select_option('Connection')
        page.locator('#approach').select_option('AI Enabled')
        assert page.locator('#lifny-02').is_visible()
        assert not page.locator('#orchestrator-02').is_visible()
        assert not page.locator('#week-02 .sunday').is_visible()
        page.locator('#kind').select_option('sunday')
        assert page.locator('#week-02 .sunday').is_visible()
        page.locator('#clear').click()
        for mode, count in [('AI First',10),('AI Enabled',10),('Native AI',11),('Human Only',11),('Combination',10)]:
            page.locator('#approach').select_option(mode)
            assert page.locator('details:visible').count()==count
        page.locator('#clear').click()
        page.locator('#lifny-02 .explore').click()
        page.locator('#weekly [data-w=pick]').click()
        page.locator('#weekly [data-w=m4]').click()
        assert not page.locator('#wKeep').is_checked()
        page.locator('#weekly [data-w=add]').click()
        page.get_by_text('Did AI make your life better this week?').wait_for()
        page.locator('#weekPlans [data-w=review]').click()
        page.locator('#wReview').fill('Synthetic reflection')
        page.locator('#weekly [data-w=add]').click()
        page.locator('#weekPlans [data-w=nextStory]').click()
        assert 'Week 03' in page.locator('#weekly').inner_text() or 'WEEK 03' in page.locator('#weekly').inner_text()
        assert 'Synthetic reflection' not in page.url
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        print('V2.2 filters, sharing, reflection and next week passed', w)
    assert not errors, errors
    print('Archive checks passed')
    page.goto(base)
    page.wait_for_function("document.fonts.status==='loaded'")
    for width in [320, 375, 390, 768, 1280]:
        page.set_viewport_size({'width': width, 'height': 844})
        assert page.evaluate("""() => document.documentElement.scrollWidth<=innerWidth &&
          [...document.querySelectorAll('.weekActions > *, .storyRoutes a')].every(el=>
            el.getBoundingClientRect().height>=48 && el.scrollWidth<=el.clientWidth)"""), width
    page.locator('.storyRoutes a[href="#ai"]').click()
    page.locator('#weekPlans').wait_for()
    assert not errors, errors
    print('Homepage checks passed')
    browser.close()
