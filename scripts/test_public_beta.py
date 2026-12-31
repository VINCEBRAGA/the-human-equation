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
HOST = 'www.lifny.com'
PATH = '/'
URL = 'https://' + HOST + PATH
PREVIEW = 'assets/lifny-ai-c1248607.jpg'


def check_assets():
    preview = (BETA / PREVIEW).read_bytes()
    assert preview.startswith(b'\xff\xd8') and preview.endswith(b'\xff\xd9')
    assert len(preview) < 100_000
    # Link previews read the initial HTML without running the quiz.
    head = (BETA / 'index.html').read_text(encoding='utf-8').split('<script', 1)[0]
    for key in ('property="og:image"', 'property="og:image:secure_url"', 'name="twitter:image"'):
        assert head.count(key) == 1 and f'{key} content="{URL}{PREVIEW}"' in head
    assert '<meta property="og:title" content="Lifny | My Life with AI">' in head
    assert 'Being better at being human.' in head
    cards = []
    for file in sorted((BETA/'assets').glob('cards-*.js')):
        cards.extend(json.loads(file.read_text().split('push(...')[1].strip()[:-2]))
    assert len(set(cards)) == len(cards) == 28
    for i, card in enumerate(cards, 1):
        data = (BETA/f'cards/{i:02d}.png').read_bytes()
        assert data == b64decode(card)
        assert struct.unpack('>II', data[16:24]) == (1080, 1350)
    deck = []
    for part, file in enumerate(sorted((BETA/'assets').glob('deck-*.js'))):
        payload = file.read_text().strip()
        start = f'window.deckFiles.splice({part * 7},7,...'
        assert payload.startswith(start) and payload.endswith(');')
        group = json.loads(payload[len(start):-2])
        assert len(group) == 7
        deck.extend(group)
    assert len(set(deck)) == len(deck) == 28
    stories = json.loads(re.search(r'deckStories=(\[.*?\n\]);', (BETA/'share.js').read_text(), re.S)[1])
    profiles = json.loads(re.search(r'heProfiles = (\[.*?\n\]);', (BETA/'profiles-data.js').read_text(), re.S)[1])
    assert len(stories) == len(profiles) == 28
    assert len({row[2] for row in stories}) == len({row[1] for row in stories}) == 28
    for i, (encoded, (name, story, question), profile) in enumerate(zip(deck, stories, profiles), 1):
        assert name == profile['name'] and len(story.split()) >= 25 and len(question.split()) >= 7
        assert question.endswith('?') and question.count('?') == 1
        data = (BETA/f'deck/{i:02d}.png').read_bytes()
        assert data == b64decode(encoded) and data.startswith(b'\x89PNG')
        assert struct.unpack('>II', data[16:24]) == (1080, 1512)
        x, y, unit = struct.unpack_from('>IIB', data, data.index(b'pHYs')+4)
        assert unit == 1 and max(abs(x-17008), abs(y-17008)) <= 1
    print('PASS 28 original posters, 28 expanded downloads, offline bundles and social preview')


def check_week(page):
    """Run against local files with network requests intercepted and a fake clipboard."""
    def saved():
        return page.evaluate("JSON.parse(localStorage.getItem('the-human-equation.week.v1'))")

    page.goto(URL)
    page.wait_for_selector('html[data-ready]', state='attached')
    expect(page).to_have_title(re.compile(r'^Lifny \| My Life with AI – Free Life Priorities Quiz$'))
    expect(page.locator('.lifnyName .nameRow')).to_have_text('Lifny')
    expect(page.locator('.lifnyName .byline')).to_have_text('My Life with AI')
    expect(page.locator('.landscape .promise')).to_have_text('7–10 questions · No sign-up')
    expect(page.locator('.landscape .also')).to_have_attribute('href', '#profiles')
    expect(page.locator('.landscape h1')).to_have_text('Being better at being human.')
    expect(page.locator('footer > strong')).to_have_text('Being better at being human.')
    page.locator('.landscape .begin').click()
    expect(page).to_have_title('My Profile | Lifny · My Life with AI')
    frame = page.frame_locator('#profileFrame')
    for letter in 'CBCABAB':
        frame.locator('.option').nth('ABC'.index(letter)).click()
    frame.locator('.option').filter(has_text='Lunch with someone I miss').click()
    expect(frame.locator('h1')).to_have_text('The Open Invitation')
    day = frame.locator('#tryDate')
    expect(day.locator('option')).to_have_count(8)
    chosen, = day.select_option(index=3)
    frame.locator('.friendDraft summary').click()
    draft = frame.locator('#inviteText')
    assert day.locator('option:checked').inner_text() in draft.input_value()
    assert frame.locator('html').evaluate('e => e.scrollWidth <= e.clientWidth + 1')
    draft.fill('Lunch? WEEKLY_TEST')
    frame.locator('#copyInvite').click()
    expect(frame.locator('#inviteStatus')).to_contain_text('Invitation copied')
    assert draft.evaluate('el => el.ownerDocument.defaultView.copied') == 'Lunch? WEEKLY_TEST'
    assert saved() is None
    frame.locator('#keep .go').click()
    record = saved()
    assert record['on'] == chosen and 'WEEKLY_TEST' not in str(record)
    expect(draft).to_have_value('Lunch? WEEKLY_TEST')
    revised, = day.select_option(index=4)
    frame.locator('#saveDate').press('Enter')
    expect(frame.locator('#dateStatus')).to_have_text('Day updated.')
    assert saved()['on'] == revised and saved()['at'] == record['at']
    frame.locator('#keep .planTime').click()
    label = page.evaluate("""iso => new Date(iso+'T12:00:00').toLocaleDateString(
        'en',{weekday:'long',day:'numeric',month:'long'})""", revised)
    expect(page.locator('#whenStep')).to_contain_text(label)
    page.locator('#findMinutes').click()
    page.locator('#sample').click()
    expect(page.locator('#balance')).to_contain_text('1 h 30 min back each week')
    assert page.evaluate("calls.length === 0 && document.documentElement.scrollWidth <= innerWidth + 1")
    page.goto(URL)
    welcome = page.locator('#welcomeBack')
    expect(welcome).to_contain_text(label)
    welcome.get_by_role('button', name='Forget this').click()
    expect(welcome).to_be_hidden()
    assert saved() is None and page.evaluate("calls.length") == 0
    print('PASS weekly plan, invitation privacy, minutes, return and deletion', page.viewport_size)


def check(browser, device, simulate_consent=False, week_only=False):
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
          window.shared=[Object.keys(payload),payload.files.length,payload.files[0].type,payload.files[0].size,payload.text];
        }});
        Object.defineProperty(navigator,'canShare',{value:()=>true});
        Object.defineProperty(navigator,'clipboard',{value:{writeText:async s=>window.copied=s}});
    """)
    if not simulate_consent:
        check_week(page)
        assert not errors, errors
        if week_only:
            page.close()
            return
    page.goto(URL + '?utm_source=linkedin&utm_campaign=he003&private=SECRET')
    page.wait_for_selector('html[data-ready]', state='attached')
    # The first screen belongs to the introduction, regardless of privacy signals.
    assert page.evaluate("""() => {
        const bottom = selector => document.querySelector(selector).getBoundingClientRect().bottom;
        const start = document.querySelector('.landscape').getBoundingClientRect().top;
        return Math.abs(start - bottom('header')) < 2 && bottom('.begin') <= innerHeight;
    }""")
    intro = page.locator('#usageIntro')
    menu = page.locator('#menu')
    privacy = page.locator('#links #usageSummary')
    dialog = page.locator('#usageSettings')
    receipt = page.locator('#usageStatus')
    change = page.locator('#usageChange')
    info = page.locator('#usageInfo summary')

    def open_settings():
        menu.tap()
        expect(privacy).to_be_visible()
        privacy.press('Enter')
        expect(menu).to_have_attribute('aria-expanded', 'false')
        expect(dialog).to_be_visible()

    def check_closed():
        expect(intro).to_be_hidden()
        expect(dialog).to_be_hidden()
        expect(privacy).to_be_hidden()
        expect(change).to_be_hidden()
        expect(receipt).to_be_hidden()
        expect(menu).to_have_attribute('aria-expanded', 'false')
        assert page.evaluate("!document.body.innerText.includes('Umami')")

    expect(dialog).to_be_hidden()
    if simulate_consent:
        expect(intro).to_be_visible()
        open_settings()
        page.keyboard.press('Escape')
        expect(menu).to_be_focused()
        expect(intro).to_be_visible()
        # The dialog's queued close handler moves this same button back into
        # the introduction. A visible container alone does not make it usable.
        decline = intro.locator('#usageDecline')
        expect(decline).to_be_visible()
        decline.press('Enter')
        check_closed()
        expect(page.locator('#peekTitle')).to_be_focused()
        page.reload()
        check_closed()
        assert page.evaluate('calls.length') == 0
    else:
        expect(intro).to_be_hidden()
        menu.tap()
        expect(privacy).to_be_hidden()
        menu.tap()
    page.locator('.landscape .begin').tap()
    expect(page.locator('#profile')).to_be_visible()
    for field in ('title', 'description', 'image', 'image:alt'):
        expected = page.locator(f'meta[property="og:{field}"]').get_attribute('content')
        assert expected and page.locator(f'meta[name="twitter:{field}"]').get_attribute('content') == expected
    assert page.locator('meta[name="twitter:card"]').get_attribute('content') == 'summary_large_image'
    image_url = URL + PREVIEW
    assert page.locator('link[rel="canonical"]').get_attribute('href') == URL
    for field, value in {'url': URL, 'image': image_url, 'image:secure_url': image_url,
                         'image:type': 'image/jpeg', 'image:width': '1200', 'image:height': '630'}.items():
        assert page.locator(f'meta[property="og:{field}"]').get_attribute('content') == value
    assert page.evaluate("""async url => {
        const preview = new Image();
        preview.src = url;
        await preview.decode();
        return [preview.naturalWidth, preview.naturalHeight];
    }""", image_url) == [1200, 630]
    assert page.evaluate('calls.length') == 0
    if simulate_consent:
        open_settings()
        expect(page.locator('#usageState')).to_have_text('Off')
        info.press('Space')
        expect(page.locator('#usageInfo a')).to_be_visible()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
        assert page.evaluate('calls.length') == 0
        page.locator('#usageAllow').press('Space')
        expect(menu).to_be_focused()
        expect(receipt).to_have_text('Umami received this visit.')
        check_closed()
        assert page.evaluate('calls.length') == 1
    frame = page.frame_locator('#profileFrame')
    for letter in 'BCAAAAA':
        frame.locator('.option').nth('ABC'.index(letter)).tap()
    expect(frame.locator('h1')).to_have_text('The Cushion Builder')
    frame.locator('.ways > summary').tap()
    frame.get_by_role('button', name='Copy as text', exact=True).press('Enter')
    copied = page.locator('#profileFrame').element_handle().content_frame().evaluate('window.copied')
    assert copied.endswith(URL+'#profile') and 'SECRET' not in copied and 'utm_' not in copied
    frame.get_by_role('button', name='Share card', exact=True).first.tap()
    expect(page.locator('#cardShare')).to_be_visible()
    expect(page.locator('#saveImage')).to_have_attribute('href', './deck/02.png?v=3')
    expect(page.locator('#sharePreview')).to_have_attribute('alt', re.compile('The Cushion Builder.*washer.*A question worth asking.*My Life with AI.*Being better at being human'))
    page.locator('#openSheet').tap()
    assert page.evaluate('window.shared') == [['files', 'text'], 1, 'image/png', (BETA/'deck/02.png').stat().st_size,
        'I got The Cushion Builder. Try Lifny’s My Life with AI quiz. ' + URL + '#profile']
    expect(page.locator('#shareDone')).to_have_text('All set. Need the link again? Tap Copy quiz link.')
    assert page.evaluate("""() => { const d = document.querySelector('#cardShare').getBoundingClientRect(),
      r = document.querySelector('#shareDone').getBoundingClientRect(); return r.top >= d.top && r.bottom <= d.bottom && r.bottom <= innerHeight }""")
    page.locator('#copyLink').tap()
    assert page.evaluate('window.copied') == URL + '#profile'
    page.keyboard.press('Escape')
    expect(page.locator('#cardShare')).to_be_hidden()
    page.locator('#lifeChartFold > summary').tap()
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
            assert re.fullmatch(r'/(profile|science)\?utm_source=linkedin&utm_campaign=he003',
                                event['payload']['url'])
            assert 'SECRET' not in str(event) and 'Cushion' not in str(event)
        check_closed()
        open_settings()
        expect(page.locator('#usageState')).to_have_text('On')
        expect(change).to_be_visible()
        expect(receipt).to_be_hidden()
        info.press('Enter')
        expect(receipt).to_be_visible()
        change.press('Enter')
        expect(menu).to_be_focused()
        check_closed()
        expect(receipt).to_be_empty()
    page.evaluate("location.hash='summary'")
    expect(page.locator('#discoverySummary')).to_contain_text('I chose no increase for now')
    assert page.evaluate('calls.length') == (len(calls) if simulate_consent else 0)
    if simulate_consent:
        page.goto(URL)
        check_closed()
        assert page.evaluate('calls.length') == 0
        open_settings()
        page.locator('#usageAllow').press('Enter')
        salt = page.evaluate('calls[0][1].payload.salt')
        page.reload()
        check_closed()
        assert page.evaluate('calls.length') == 1
        assert page.evaluate('calls[0][1].payload.salt') != salt
        open_settings()
        change.press('Enter')
        page.reload()
        check_closed()
        assert page.evaluate('calls.length') == 0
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

        if 'firefox' in os.getenv('HE_BROWSER', 'chromium firefox webkit').split():
            browser = pw.firefox.launch()
            check(browser, {'viewport': {'width': 1280, 'height': 800}}, week_only=True)
            browser.close()
