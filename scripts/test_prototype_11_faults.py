"""Offline Prototype 11 regressions for partial loads, cleared results and exports.

Run from the repository root with python scripts/test_prototype_11_faults.py.
Faults use an intercepted origin. A loopback-only server exercises real browser downloads.
"""
import base64
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from time import sleep
import os
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

BETA = Path(__file__).resolve().parents[1] / 'beta'
VERSIONS = {
    'app.js': 'v=15',
    'weeks.css': 'v=2',
    'weeks.js': 'v=4',
    'plan-layout.js': 'v=1',
    'assets/plan-type.js': 'v=1',
    'assets/cards-0.js': 'v=18',
    'assets/cards-1.js': 'v=18',
    'assets/cards-2.js': 'v=18',
    'assets/cards-3.js': 'v=18',
    'base.css': 'v=14',
    'brand.css': 'v=26',
    'brand.js': 'v=18',
    'choices.js': 'v=15',
    'data/observations.js': 'v=14',
    'data/people.js': 'v=14',
    'data/population.js': 'v=14',
    'discovery.css': 'v=19',
    'engagement.js': 'v=7',
    'feedback.js': 'v=18',
    'load.js': 'v=3',
    'life-chart.css': 'v=22',
    'life-chart.js': 'v=22',
    'profile-browser.js': 'v=22',
    'profile-research.css': 'v=22',
    'profile-research.js': 'v=22',
    'profile.css': 'v=27',
    'profile.js': 'v=32',
    'profiles-data.js': 'v=22',
    'return.js': 'v=5',
    'science-notes.js': 'v=1',
    'share.js': 'v=7',
}
CARDS = [base64.b64encode((BETA / f'deck/{i:02d}.png').read_bytes()).decode() for i in range(1, 29)]


def download(page, button):
    with page.expect_download() as event:
        button.click()
    return event.value.path().read_bytes()


def fixture(browser, missing='', slow=''):
    page = browser.new_page(viewport={'width': 375, 'height': 812}, service_workers='block')
    page.set_default_timeout(10000)
    errors, held, requests = [], [], []
    page.on('pageerror', lambda exc: errors.append(str(exc)))

    def local(route):
        url = urlsplit(route.request.url)
        name = url.path.lstrip('/') or 'index.html'
        path = (BETA / name).resolve()
        version = 'v=3' if name.startswith(('cards/', 'deck/')) else VERSIONS.get(name)
        if (url.netloc != 'fixture.test' or url.query not in ('', version) or route.request.method != 'GET'
                or BETA not in path.parents or not path.is_file()):
            errors.append('Unexpected request')
            return route.abort()
        requests.append(name)
        if name == missing:
            return route.abort()
        if name == slow:
            held.append(route)
            return
        route.fulfill(path=path)

    page.route('**/*', local)
    return page, requests, errors, held


def heavy(requests):
    return [n for n in requests if n.startswith(('assets/cards-', 'assets/deck-', 'data/', 'cards/', 'deck/'))]


def check_on_demand(browser):
    """Nothing large may load before it is needed, and nothing twice."""
    page, requests, errors, _ = fixture(browser)
    page.add_init_script("""window.flash=false;const look=()=>{const home=document.getElementById('home');
        if(home&&home.getClientRects().length)window.flash=true;requestAnimationFrame(look)};look()""")
    page.goto('https://fixture.test/#profile')
    page.wait_for_selector('html[data-ready]', state='attached')
    quiz = page.frame_locator('#profileFrame')
    quiz.locator('.option').first.wait_for()
    page.wait_for_timeout(300)
    assert not heavy(requests) and 'assets/crossroads.webp' not in requests, requests
    assert not page.evaluate('window.flash')
    for letter in 'BCAAAAA':
        quiz.locator('.option').nth('ABC'.index(letter)).click()
    page.wait_for_function('artFiles[1]')
    assert set(heavy(requests)) == {'cards/02.png', 'deck/02.png'}, heavy(requests)
    quiz.get_by_role('button', name='Share card').click()
    assert page.locator('#sharePreview').get_attribute('src') == 'data:image/png;base64,' + CARDS[1]
    page.click('#closeShare')
    for _ in range(2):
        page.evaluate("location.hash='science'")
        page.wait_for_selector('html[data-science]', state='attached')
        page.evaluate("location.hash='ai'")
        page.locator('#ai').wait_for()
    assert sorted(n for n in requests if n.startswith('data/')) == ['data/observations.js', 'data/people.js', 'data/population.js']
    assert page.locator('#population option').count() == 1000
    assert not errors, errors
    page.close()

    page, requests, errors, _ = fixture(browser)
    page.goto('https://fixture.test/')
    page.wait_for_selector('html[data-ready]', state='attached')
    page.wait_for_timeout(300)
    assert not [n for n in requests if n.startswith(('assets/cards-', 'assets/deck-', 'data/', 'deck/'))], requests
    assert requests.count('assets/crossroads.webp') == 1
    # Every card in the field guide arrives as the visitor scrolls.
    page.evaluate("location.hash='profiles'")
    for i in range(28):
        image = page.locator(f'#profiles img[data-art="{i}"]')
        image.scroll_into_view_if_needed()
        page.wait_for_function('el => el.complete && el.naturalWidth === 1080', arg=image.element_handle())
    assert not errors, errors
    page.close()

    page, requests, errors, _ = fixture(browser)
    page.goto('https://fixture.test/#card-28')
    page.locator('#sharePreview').wait_for()
    assert page.locator('#sharePreview').get_attribute('src') == 'data:image/png;base64,' + CARDS[27]
    assert not errors, errors
    page.close()
    page, requests, errors, _ = fixture(browser)
    page.goto('https://fixture.test/#card-16')
    page.locator('#sharePreview').wait_for()
    assert 'The Quiet Payday' in page.locator('#sharePreview').get_attribute('alt')
    assert 'extra shift' in page.locator('#sharePreview').get_attribute('alt')
    alt = page.locator('#sharePreview').get_attribute('alt')
    assert 'For reflection' in alt and 'A question worth asking.' in alt
    assert 'Being better at being human.' in alt and 'Try this week' not in alt
    assert page.inner_text('#viewCard') == 'Read the full card'
    page.click('#viewCard')
    assert page.inner_text('#viewCard') == 'Back to save options'
    page.click('#viewCard')
    assert page.inner_text('#viewCard') == 'Read the full card'
    assert page.locator('#saveImage').get_attribute('href') == './deck/16.png?v=3'
    assert page.locator('#sharePreview').get_attribute('src') == 'data:image/png;base64,' + CARDS[15]
    assert not errors, errors
    page.close()
    print('PASS on-demand loading and The Quiet Payday preview')


def check_http_downloads(browser):
    # Chromium's download manager can bypass Playwright routing. Serve the exact
    # static files on loopback and compare the bytes actually written to disk.
    handler = partial(SimpleHTTPRequestHandler, directory=str(BETA))
    with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        page = browser.new_page(accept_downloads=True, service_workers='block')
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        try:
            page.goto(f'http://127.0.0.1:{server.server_port}/#card-16')
            page.locator('#sharePreview').wait_for()
            for i in [16] + [n for n in range(1, 29) if n != 16]:
                if i != 16:
                    # Space out saves so a fast runner cannot trigger Chromium’s
                    # burst download limit. Keep every file and byte assertion.
                    sleep(0.2)
                    page.evaluate('i => openCardShare(i - 1)', i)
                    page.locator('#sharePreview').wait_for()
                assert page.locator('#saveImage').get_attribute('href') == f'./deck/{i:02d}.png?v=3'
                data = download(page, page.locator('#saveImage'))
                assert data == (BETA / f'deck/{i:02d}.png').read_bytes()
                page.click('#closeShare')
                page.wait_for_function('!document.querySelector("#sharePreview").hasAttribute("src")')
            assert not errors, errors
        finally:
            page.close()
            server.shutdown()
            thread.join()
    print('PASS 28 full HTTP downloads matched their deck files')


def check_card_faults(browser):
    # A missing picture explains itself, and a later try can succeed.
    page, requests, errors, _ = fixture(browser, missing='deck/02.png')
    page.goto('https://fixture.test/#profile')
    page.wait_for_selector('html[data-ready]', state='attached')
    quiz = page.frame_locator('#profileFrame')
    for letter in 'BCAAAAA':
        quiz.locator('.option').nth('ABC'.index(letter)).click()
    assert quiz.locator('h1').inner_text() == 'The Cushion Builder'
    quiz.get_by_role('button', name='Share card').click()
    page.locator('#cardShare').wait_for()
    assert 'did not load' in page.inner_text('#shareStatus')
    page.click('#closeShare')
    page.route('**/deck/02.png?v=3', lambda r: r.fulfill(path=BETA / 'deck/02.png'))
    quiz.get_by_role('button', name='Share card').click()
    page.locator('#sharePreview').wait_for()
    assert not errors, errors
    page.close()
    # A slow picture opens the share window when it arrives, but not over another page.
    for leave in (False, True):
        page, _, errors, held = fixture(browser, slow='deck/01.png')
        page.goto('https://fixture.test/#ai')
        page.wait_for_selector('html[data-ready]', state='attached')
        page.evaluate('openCardShare(0)')
        page.wait_for_timeout(100)
        assert len(held) == 1 and page.is_hidden('#cardShare')
        if leave:
            page.evaluate("location.hash='life'")
            page.locator('#life').wait_for()
        held.pop().fulfill(path=BETA / 'deck/01.png')
        page.wait_for_function('artFiles[0]')
        page.wait_for_timeout(100)
        assert page.is_visible('#cardShare') != leave
        assert not errors, errors
        page.close()
    print('PASS missing and slow pictures')


def test(browser, missing='', slow=False):
    page, requests, errors, held = fixture(browser, missing, 'data/observations.js' if slow else '')
    page.goto('https://fixture.test/#profile')
    quiz = page.frame_locator('#profileFrame')
    page.wait_for_function("typeof saveCard === 'function'")
    if slow or not missing:
        for letter in 'BCAAAAA':
            quiz.locator('.option').nth('ABC'.index(letter)).click()
        assert quiz.locator('h1').inner_text() == 'The Cushion Builder'
        quiz.locator('.ways > summary').click()
    if slow:
        quiz.get_by_text('See my story').click()
        page.click('#summaryText')
        assert b'The Cushion Builder' in download(page, page.locator('#storyLink'))
        page.click('#storyClose')
        page.evaluate("location.hash='experiment-52'")
        page.locator('#science').wait_for()
        assert 'Loading' in page.inner_text('#researchCount')
        for name in ['loadEvidence', 'populationExport', 'population', 'importEvidence']:
            assert page.is_disabled('#' + name)
        assert len(held) == 1
        held.pop().fulfill(path=BETA / 'data/observations.js')
        page.wait_for_selector('html[data-science]', state='attached')
        assert page.locator('#study-title-52').count() == 1
        assert page.locator('#researchList article').count() == 1

    assert page.evaluate("document.documentElement.dataset.ready === 'true'")
    if not slow and missing != 'load.js':
        page.evaluate("location.hash='science'")
        page.wait_for_selector('html[data-science]', state='attached')
    if missing == 'load.js':
        # The page still works. Pictures and research explain that they did not load.
        assert page.evaluate("document.documentElement.dataset.ready === 'true'")
        assert 'reload' in page.text_content('#researchCount')
        assert not errors, errors
        page.close()
        print('PASS', missing)
        return
    assert page.is_disabled('#populationExport') == (missing == 'data/population.js')
    assert page.is_disabled('#population') == (missing == 'data/people.js')
    if missing == 'data/observations.js':
        assert 'reload' in page.text_content('#researchCount')
        assert page.is_disabled('#loadEvidence')
    else:
        assert page.locator('#researchList article').count() == (1 if slow else 52)
    if not slow and not missing:
        page.evaluate("location.hash='profile'")
        page.locator('#profile').wait_for()
        assert download(page, quiz.get_by_text('Save card')) == base64.b64decode(CARDS[1])
        quiz.get_by_text('Plan my week').click()
        page.locator('#ai').wait_for()
        page.evaluate("location.hash='profile'")
        quiz.get_by_text('Pass to a friend').click()
        quiz.get_by_text('Clear both').click()
        page.evaluate("location.hash='ai'")
        page.locator('#ai').wait_for()
        assert 'Money' not in page.text_content('#why')
        assert page.locator('#focusOne option:checked').text_content() == 'Connection'
        page.evaluate("location.hash='life'")
        page.locator('#decisions input').first.check()
        page.fill('#reflection', '<b>plain text</b>' + 'W' * 700)
        assert download(page, page.locator('#export')).startswith(b'\x89PNG')
        long_note = 'line\n' * 740 + 'final line'
        page.fill('#reflection', long_note)
        assert long_note.encode() in download(page, page.locator('#export'))
    assert not errors, errors
    page.close()
    print('PASS', missing or ('delayed research' if slow else 'clear, card and notes'))


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv('PLAYWRIGHT_CHROMIUM_EXECUTABLE'))
        check_on_demand(browser)
        check_http_downloads(browser)
        check_card_faults(browser)
        for name in ['load.js', 'data/observations.js', 'data/people.js', 'data/population.js']:
            test(browser, missing=name)
        test(browser, slow=True)
        test(browser)
        browser.close()
