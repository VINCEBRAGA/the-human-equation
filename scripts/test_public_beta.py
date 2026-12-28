"""Exercise the public beta offline. Device presets and Web Share are simulations."""
from base64 import b64decode
from pathlib import Path
from urllib.parse import urlsplit
import json
import os
import re
import struct
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
BETA = ROOT / 'beta'
HOST = 'vincebraga.github.io'
PATH = '/the-human-equation/'
URL = 'https://' + HOST + PATH


def check_assets():
    preview = (BETA/'assets/share-preview.png').read_bytes()
    assert struct.unpack('>II', preview[16:24]) == (1200, 630)
    cards = []
    for file in sorted((BETA/'assets').glob('cards-*.js')):
        cards.extend(json.loads(file.read_text().split('push(...')[1].strip()[:-2]))
    assert len(set(cards)) == len(cards) == 28
    for i, card in enumerate(cards, 1):
        data = (BETA/f'cards/{i:02d}.png').read_bytes()
        assert data == b64decode(card)
        assert struct.unpack('>II', data[16:24]) == (1080, 1350)
    print('PASS 28 card downloads, four bundles and social preview')


def check(browser, device, simulate_consent=False):
    page = browser.new_page(**device, service_workers='block', reduced_motion='reduce')
    page.set_default_timeout(7000)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))

    def local(route):
        req = route.request
        url = urlsplit(req.url)
        name = url.path.removeprefix(PATH) or 'index.html'
        src = (BETA/name).resolve()
        if (req.method != 'GET' or url.netloc != HOST or not url.path.startswith(PATH)
                or BETA not in src.parents or not src.is_file()):
            errors.append('Unexpected external request')
            return route.abort()
        route.fulfill(path=src)

    page.route('**/*', local)
    if not simulate_consent:
        page.add_init_script("Object.defineProperty(navigator,'globalPrivacyControl',{value:true})")
    page.add_init_script("""
        window.calls = [];
        window.fetch = async (url, init) => {
          window.calls.push([url, JSON.parse(init.body)]);
          return new Response('{"sessionId":"fixture","visitId":"fixture"}');
        };
        Object.defineProperty(navigator,'share',{value:async payload=>{
          window.shared=[Object.keys(payload),payload.files.length,payload.files[0].type,payload.files[0].size];
        }});
        Object.defineProperty(navigator,'canShare',{value:()=>true});
        Object.defineProperty(navigator,'clipboard',{value:{writeText:async s=>window.copied=s}});
    """)
    page.goto(URL + '?utm_source=linkedin&utm_campaign=he003&private=SECRET#profile')
    page.wait_for_selector('html[data-ready]', state='attached')
    assert page.locator('meta[property="og:image"]').get_attribute('content') == URL+'assets/share-preview.png'
    assert page.evaluate('calls.length') == 0
    panel = page.locator('#usageChoice')
    if simulate_consent:
        expect(panel).to_be_visible()
        page.locator('#usageDecline').press('Enter')
        assert page.evaluate('calls.length') == 0
        page.locator('#usageChange').press('Enter')
        page.locator('#usageAllow').press('Space')
        expect(page.locator('#usageStatus')).to_have_text('Umami received this visit.')
        assert page.evaluate('calls.length') == 1
    else:
        expect(panel).to_be_hidden()
    frame = page.frame_locator('#profileFrame')
    for letter in 'BCAAAAA':
        frame.locator('.option').nth('ABC'.index(letter)).tap()
    expect(frame.locator('h1')).to_have_text('The Cushion Builder')
    frame.get_by_role('button', name='Copy as text', exact=True).press('Enter')
    copied = page.locator('#profileFrame').element_handle().content_frame().evaluate('window.copied')
    assert copied.endswith(URL+'#profile') and 'SECRET' not in copied and 'utm_' not in copied
    frame.get_by_role('button', name='Share card', exact=True).first.tap()
    expect(page.locator('#cardShare')).to_be_visible()
    expect(page.locator('#saveImage')).to_have_attribute('href', './cards/02.png')
    page.locator('#openSheet').tap()
    assert page.evaluate('window.shared') == [['files'], 1, 'image/png', (BETA/'cards/02.png').stat().st_size]
    page.keyboard.press('Escape')
    expect(page.locator('#cardShare')).to_be_hidden()
    page.locator('#lifeChartStart').press('Enter')
    for _ in range(7):
        expect(page.locator('#lifeChartStep')).to_be_focused()
        page.locator('[data-set=now]').first.press('Space')
        page.locator('[data-set=want]').first.press('Space')
        expect(page.locator('[data-set=want]').first).to_be_checked()
        page.locator('#lifeChartNext').press('Enter')
    expect(page.locator('#lifeChartStep')).to_have_text('You chose no increase for now')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
    assert page.locator('#lifeChartPicture svg').evaluate('''svg => {
      const box = svg.getBoundingClientRect(), labels = [...svg.querySelectorAll('text')];
      return labels.length === 7 && labels.every(label => {
        const b = label.getBoundingClientRect();
        return b.left >= box.left - 1 && b.right <= box.right + 1 &&
               b.top >= box.top - 1 && b.bottom <= box.bottom + 1;
      });
    }'''), 'Chart label outside SVG'
    page.evaluate("location.hash='science'")
    page.locator('#researchSearch').fill('52')
    page.locator('summary[aria-label="View scientific chart for experiment 52"]').press('Enter')
    expect(page.locator('#study-title-52')).to_be_visible()
    if simulate_consent:
        page.wait_for_function("calls.some(([,e])=>e.payload.name==='chart-52')")
        calls = page.evaluate('calls')
        assert [e['payload']['name'] for _,e in calls if 'name' in e['payload']] == [
            'profile-start','profile-complete','chart-52']
        for url, event in calls:
            assert url == 'https://gateway.umami.is/api/send'
            assert event['payload']['website'] == '02456fda-012c-4d26-9626-be75878da9b7'
            assert set(event['payload']) <= {'website','hostname','name','url','salt'}
            assert re.fullmatch(r'/the-human-equation/(profile|science)\?utm_source=linkedin&utm_campaign=he003',
                                event['payload']['url'])
            assert 'SECRET' not in str(event) and 'Cushion' not in str(event)
        page.locator('#usageChange').press('Enter')
        expect(page.locator('#usageStatus')).to_be_empty()
    page.evaluate("location.hash='summary'")
    expect(page.locator('#discoverySummary')).to_contain_text('I chose no increase for now')
    assert page.evaluate('calls.length') == (len(calls) if simulate_consent else 0)
    assert not errors, errors
    print('PASS touch, keyboard, mocked sharing, chart and privacy', device['viewport'], simulate_consent)
    page.close()


if __name__ == '__main__':
    check_assets()
    with sync_playwright() as pw:
        for engine, model in [('chromium','Pixel 7'),('webkit','iPhone 13')]:
            if engine not in os.getenv('HE_BROWSER','chromium webkit').split():
                continue
            binary = os.getenv('PLAYWRIGHT_CHROMIUM_EXECUTABLE') if engine=='chromium' else None
            browser = getattr(pw,engine).launch(executable_path=binary)
            for simulate in (False,True):
                check(browser, pw.devices[model], simulate)
            browser.close()
