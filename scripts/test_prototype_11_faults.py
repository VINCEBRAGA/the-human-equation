"""Offline Prototype 11 regressions for partial loads, cleared results and exports.

Run from the repository root with python scripts/test_prototype_11_faults.py.
The synthetic HTTPS origin is intercepted locally. No server or external files are used.
"""
import base64
import json
import os
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

BETA = Path(__file__).resolve().parents[1] / 'beta'
VERSIONS = {
    'app.js': 'v=17',
    'assets/cards-0.js': 'v=17',
    'assets/cards-1.js': 'v=17',
    'assets/cards-2.js': 'v=17',
    'assets/cards-3.js': 'v=17',
    'base.css': 'v=14',
    'brand.css': 'v=19',
    'brand.js': 'v=15',
    'choices.js': 'v=14',
    'data/observations.js': 'v=14',
    'data/people.js': 'v=14',
    'data/population.js': 'v=14',
    'discovery.css': 'v=19',
    'engagement.js': 'v=6',
    'feedback.js': 'v=17',
    'late.js': 'v=14',
    'life-chart.css': 'v=21',
    'life-chart.js': 'v=21',
    'profile-browser.js': 'v=22',
    'profile-research.css': 'v=22',
    'profile-research.js': 'v=22',
    'profile.css': 'v=22',
    'profile.js': 'v=26',
    'profiles-data.js': 'v=22',
    'science-notes.js': 'v=1',
}
CARDS = []
for bundle in sorted((BETA / 'assets').glob('cards-*.js')):
    CARDS.extend(json.loads(bundle.read_text().split('push(...')[1].strip()[:-2]))


def download(page, button):
    with page.expect_download() as event:
        button.click()
    return event.value.path().read_bytes()


def fixture(browser, missing='', slow=False):
    page = browser.new_page(viewport={'width': 375, 'height': 812}, service_workers='block')
    page.set_default_timeout(10000)
    errors, held, requests = [], {}, []
    page.on('pageerror', lambda exc: errors.append(str(exc)))

    def local(route):
        url = urlsplit(route.request.url)
        name = url.path.lstrip('/') or 'index.html'
        path = (BETA / name).resolve()
        version = VERSIONS.get(name)
        if (url.netloc != 'fixture.test' or url.query not in ('', version) or route.request.method != 'GET'
                or BETA not in path.parents or not path.is_file()):
            errors.append('Unexpected request')
            return route.abort()
        requests.append(name)
        if name == missing:
            return route.abort()
        if slow and name in ('assets/cards-0.js', 'data/observations.js'):
            held[name] = route
            return
        route.fulfill(path=path)

    page.route('**/*', local)
    return page, requests, errors, held


def check_mobile(browser):
    cards = sorted(name for name in VERSIONS if name.startswith('assets/cards-'))
    science = sorted(name for name in VERSIONS if name.startswith('data/'))
    for entry in ('', '#card-28', '#experiment-52'):
        page, requests, errors, _ = fixture(browser)
        page.goto('https://fixture.test/' + entry)
        page.wait_for_selector('html[data-ready]', state='attached')
        if not entry:
            page.evaluate('() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))')
            assert not set(requests).intersection(cards + science), requests
            assert requests.count('assets/crossroads.webp') == 1
            page.locator('#profileStrip').scroll_into_view_if_needed()
            page.wait_for_selector('html[data-cards]', state='attached')
            assert not set(requests).intersection(science)
            assert page.evaluate('artFiles') == CARDS
            for route in ('science', 'profiles', 'science'):
                page.evaluate('hash => location.hash = hash', route)
                page.locator('#' + route).wait_for()
            page.wait_for_selector('html[data-science]', state='attached')
            assert page.locator('#population option').count() == 1000
            assert page.locator('#researchList article').count() == 52
            expected = cards + science
        elif entry == '#card-28':
            page.locator('#cardShare #sharePreview').wait_for()
            assert page.locator('#sharePreview').get_attribute('src') == 'data:image/png;base64,' + CARDS[27]
            expected = cards
        else:
            page.wait_for_selector('html[data-science]', state='attached')
            assert page.locator('#study-title-52').count() == page.locator('#researchList article').count() == 1
            expected = science
        assert sorted(n for n in requests if n in cards + science) == expected, requests
        assert not errors, errors
        page.close()
        print('PASS mobile loading', entry or 'homepage, scroll and revisit')


def check_share_focus(browser):
    page, _, errors, _ = fixture(browser)
    page.goto('https://fixture.test/#profile')
    page.wait_for_selector('html[data-cards]', state='attached')
    trigger = page.frame_locator('#profileFrame').locator('.option').first
    trigger.focus()
    # Closing normally should return to the quiz. Starting the chart in the
    # same task must keep focus on the new step after the queued close event.
    for start_chart in (False, True):
        page.evaluate("""async startChart => {
            const dialog = document.getElementById('cardShare');
            openCardShare(0);
            const closed = new Promise(done => dialog.addEventListener('close', done, {once:true}));
            dialog.close();
            if (startChart) document.getElementById('lifeChartStart').click();
            await closed;
        }""", start_chart)
        target = page.locator('#lifeChartStep') if start_chart else trigger
        assert target.evaluate('el => el === el.ownerDocument.activeElement')
    # The fallback uses the open attribute without native dialog APIs.
    assert page.evaluate("""() => {
        const dialog = document.getElementById('cardShare');
        for (const name of ['open', 'showModal', 'close']) {
            Object.defineProperty(dialog, name, {value:undefined});
        }
        openCardShare(0);
        const ready = !document.getElementById('sharePreview').hidden;
        document.getElementById('closeShare').click();
        return ready && !dialog.hasAttribute('open');
    }""")
    assert not errors, errors
    page.close()
    print('PASS sharing returns focus unless the visitor has moved on')


def test(browser, missing='', slow=False):
    page, requests, errors, held = fixture(browser, missing, slow)
    page.goto('https://fixture.test/#profile', wait_until='commit' if slow else 'load')
    quiz = page.frame_locator('#profileFrame')
    page.wait_for_function("typeof saveCard === 'function'")
    if slow or not missing:
        for letter in 'BCAAAAA':
            quiz.locator('.option').nth('ABC'.index(letter)).click()
        assert quiz.locator('h1').inner_text() == 'The Cushion Builder'
    if slow:
        quiz.get_by_text('Save card').click()
        assert 'loading' in quiz.locator('#notice').inner_text()
        quiz.get_by_text('See my story').click()
        page.click('#summaryText')
        assert b'The Cushion Builder' in download(page, page.locator('#storyLink'))
        page.click('#storyClose')
        page.evaluate("location.hash='experiment-52'")
        page.locator('#science').wait_for()
        assert 'Loading' in page.inner_text('#researchCount')
        for name in ['loadEvidence', 'populationExport', 'population', 'importEvidence']:
            assert page.is_disabled('#' + name)
        assert len(held) == 2
        held.pop('data/observations.js').fulfill(path=BETA / 'data/observations.js')
        page.wait_for_selector('html[data-science]', state='attached')
        assert page.locator('#study-title-52').count() == 1
        assert page.locator('#researchList article').count() == 1
        assert not page.is_disabled('#population')
        assert not page.evaluate('document.documentElement.dataset.cards')
        page.evaluate("location.hash='profiles'")
        page.locator('#profiles').wait_for()
        page.evaluate('openCardShare(0)')
        assert 'loading' in page.inner_text('#shareStatus')
        held.pop('assets/cards-0.js').fulfill(path=BETA / 'assets/cards-0.js')
        page.locator('#sharePreview').wait_for()
        assert page.locator('#sharePreview').get_attribute('src') == 'data:image/png;base64,' + CARDS[0]
        page.click('#closeShare')
        page.wait_for_load_state('load')
    else:
        assert 'data/observations.js' not in requests
        page.evaluate("location.hash='science'")
    page.wait_for_selector('html[data-science][data-cards]', state='attached')

    assert page.evaluate("document.documentElement.dataset.ready === 'true'")
    actual = page.evaluate('artFiles')
    for i, expected in enumerate(CARDS):
        image = actual[i] if i < len(actual) else None
        assert image == (None if missing == f'assets/cards-{i // 7}.js' else expected), i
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
        quiz.get_by_text('Can we do breakfast').click()
        assert quiz.locator('#reveal h2').inner_text() == 'The Quiet Payday'
        assert download(page, quiz.get_by_text('Save The Cushion Builder instead')) == base64.b64decode(CARDS[1])
        quiz.get_by_text('Plan one small change').click()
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
    print('PASS', missing or ('delayed bundle' if slow else 'clear, card and notes'))


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv('PLAYWRIGHT_CHROMIUM_EXECUTABLE'))
        check_mobile(browser)
        check_share_focus(browser)
        for i in range(4):
            test(browser, missing=f'assets/cards-{i}.js')
        for name in ['late.js', 'data/observations.js', 'data/people.js', 'data/population.js']:
            test(browser, missing=name)
        test(browser, slow=True)
        test(browser)
        browser.close()
