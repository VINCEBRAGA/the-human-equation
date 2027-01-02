"""Prototype 11 regression suite. Offline Chromium, synthetic inputs only.

Usage: python scripts/test_prototype_11.py [page.html] [--json results.json]
Without a page it tests beta/index.html, then the single-file build.
"""
import itertools
import os
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
ROUTES = ['home', 'life', 'profile', 'profiles', 'ai', 'science', 'summary']
WIDTHS = [320, 375, 390, 428, 430, 768, 1081, 1440]
NOTE = 'Synthetic note'
RESULTS = []


def check(name, ok, detail=''):
    RESULTS.append({'check': name, 'result': 'PASS' if ok else 'FAIL', 'detail': str(detail)[:400]})
    if not ok:
        print('FAIL', name, detail)


class Site:
    def __init__(self, browser, url, width=390, height=844):
        self.page = browser.new_page(offline=True, viewport={'width': width, 'height': height}, accept_downloads=True)
        self.page.set_default_timeout(6000)
        self.errors, self.requests = [], []
        self.page.on('pageerror', lambda e: self.errors.append(str(e)))
        self.page.on('request', lambda r: self.requests.append(r.url[:120]) if r.url.startswith(('http', 'ws')) else None)
        self.page.goto(url)
        self.page.wait_for_selector('html[data-ready]', state='attached')

    @property
    def frame(self):
        return self.page.frame_locator('#profileFrame')

    def visit(self, route):
        self.page.evaluate('h => { location.hash = h }', route)
        self.page.wait_for_selector('#' + route + ':visible')

    def quiz(self, answers):
        self.visit('profile')
        for letter in answers:
            self.frame.locator('.option').nth('ABC'.index(letter)).click()

    def settle(self, *wanted):
        """Answer tie-breakers, preferring the priorities given in order."""
        frame = self.page.frames[1]
        while ids := frame.evaluate("mode === 'tie' ? contenders() : []"):
            choice = next((i for i in wanted if i in ids), ids[0])
            self.frame.locator('.option').nth(ids.index(choice)).click()

    def unfold(self):
        self.page.frames[1].evaluate("document.querySelectorAll('.fold').forEach(d => { d.open = true })")

    def save(self, locator):
        story = locator.get_attribute('id') in ('summaryExport', 'summaryText')
        if story:
            locator.click()
            dialog = self.page.locator('#storySave[open]')
            assert dialog.locator('#storySaveHint').inner_text().strip()
            locator = dialog.locator('#storyLink')
        with self.page.expect_download() as event:
            locator.click()
        if story:
            self.page.click('#storyClose')
        return event.value.suggested_filename, event.value.path().read_bytes()

    def text(self):
        self.visit('summary')
        return self.save(self.page.locator('#summaryText'))[1].decode()


def png(data):
    return data[:8] == b'\x89PNG\r\n\x1a\n' and struct.unpack('>I', data[16:20])[0] == 1080


def check_plan_downloads(browser, url, downloads=True):
    """Use the real planner, synthetic actions only. Never send or persist an entry."""
    site = Site(browser, url)
    p = site.page
    assert not p.evaluate('Boolean(window.lifnyPlanType)')
    p.click('#readWeek')
    def act(name):
        p.locator(f'#weekly [data-w="{name}"]:visible').first.click()

    for i, mode in enumerate(['m2', 'm0']):
        if i:
            p.locator('#weekPlans [data-w=shelf]').click()
        act('list')
        p.locator(f'#results [data-w=s{i}]').click()
        act('pick')
        act(mode)
        assert not p.is_checked('#wKeep')
        p.select_option('#wProfile', '0')
        act('add')
        p.locator('#weekPlans [data-w^=proof]').click()
        p.wait_for_function('document.querySelector("#planPaper canvas") && !document.querySelector("[data-w=pdf]").disabled')
        label = p.locator('#planPaper canvas').get_attribute('aria-label')
        assert 'Being better at being human.' in label
        assert ('2 of 2' in label) == bool(i)
        assert ('Human Only' if i else 'AI First') in label
        assert p.locator('#planPaper a').get_attribute('href') == [
            'https://pubmed.ncbi.nlm.nih.gov/37440646/', 'https://pubmed.ncbi.nlm.nih.gov/37015964/'][i]
        assert p.evaluate('Array.from(document.fonts).filter(f => f.family.includes("LifnyPlan") && f.status === "loaded").length') == 4
        for width in [375, 390, 428, 430]:
            p.set_viewport_size({'width': width, 'height': 844})
            assert p.evaluate('document.querySelector("#weekly").scrollWidth <= document.querySelector("#weekly").clientWidth + 1')
        if downloads:
            for action, count in ([('pdf', 1), ('pdfAll', 2)] if i else [('pdf', 1)]):
                filename, blob = site.save(p.locator(f'#weekly [data-w="{action}"]'))
                assert filename == ('Lifny-Plans.pdf' if count == 2 else f'Lifny-Week-0{i+1}.pdf')
                assert blob.startswith(b'%PDF-1.7') and blob.rstrip().endswith(b'%%EOF')
                assert blob.count(b'/Type /Page ') == blob.count(b'/Subtype /Link') == count
                assert blob.count(b'/FontFile2 ') == 4 and blob.count(b'/MediaBox [0 0 410 699]') == count
                assert (b'37440646' in blob) == (not i or count == 2)
                assert (b'37015964' in blob) == bool(i)
        act('close')
    assert not site.requests and not site.errors, (site.requests, site.errors)
    p.close()


def suite(browser, url, label):
    say = lambda name, ok, detail='': check(label + ' · ' + name, ok, detail)

    check_plan_downloads(browser, url)
    print(f"PASS {label} weekly and multiweek PDF downloads")

    # Layout, menu and touch targets
    s = Site(browser, url)
    p = s.page
    wide, small = [], []
    for route in ROUTES:
        s.visit(route)
        for w in WIDTHS + [844]:
            p.set_viewport_size({'width': w, 'height': 390 if w == 844 else 844})
            for scope in [p] + ([p.frames[1]] if route == 'profile' else []):
                if scope.evaluate('document.documentElement.scrollWidth > innerWidth'):
                    wide.append((route, w))
            if w == 390:
                probe = '''() => [...document.querySelectorAll('button,.btn,select,summary,#links a,input:not([type=radio]):not([type=checkbox]):not([type=range]):not([type=file])')]
                    .filter(e => e.checkVisibility() && e.getBoundingClientRect().height < 43.5).map(e => (e.id || e.textContent).slice(0, 30) + ' ' + Math.round(e.getBoundingClientRect().height))'''
                small += p.evaluate(probe) + (p.frames[1].evaluate(probe) if route == 'profile' else [])
    say('AT16 no horizontal overflow: 7 routes at 8 widths plus phone landscape', not wide, wide)
    say('Touch targets at least 44 px high at 390 px', not small, small)
    p.set_viewport_size({'width': 390, 'height': 844})
    s.visit('home')
    p.click('#menu')
    links = p.locator('#links a')
    say('AT02 menu opens with five links', links.count() == 5 and links.first.is_visible())
    p.keyboard.press('Escape')
    say('AT02 Escape closes the menu and returns focus', p.evaluate('document.activeElement.id') == 'menu' and not links.first.is_visible())
    for i, route in enumerate(['home', 'profile', 'life', 'ai', 'summary']):
        p.click('#menu')
        links.nth(i).click()
        p.wait_for_selector('#' + route + ':visible')
    say('AT02 every menu link reaches its page', True)
    p.click('footer a[href="#science"]')
    p.wait_for_selector('#science:visible')
    say('AT02 the footer reaches The Science', True)

    # Fictional choices
    seen = []
    for i in range(4):
        s.visit('home')
        p.locator('#quick button').nth(i).click()
        p.wait_for_selector('#result:visible')
        seen.append(p.inner_text('#resultTitle'))
    say('AT03 Alex’s four choices show their trade-offs', seen == ['Extra work', 'Family time', 'Learn AI skills', 'Rest and exercise'], seen)
    p.locator('#people button').nth(1).click()
    say('AT03 no reflection step before a choice', p.is_hidden('#result'))
    p.locator('#decisions input').nth(2).check()
    p.locator('#people button').nth(0).click()
    say('AT03 Alex’s choice is remembered after meeting Sam', p.locator('#decisions input').nth(3).is_checked())
    text = s.text()
    say('AT07 both fictional choices reach My Story', 'Alex · Rest and exercise' in text and 'Sam · Take a break' in text)
    say('No page errors in navigation', not s.errors, s.errors)
    p.close()

    # Mandatory regression: B C A A A A A
    s = Site(browser, url)
    p, f = s.page, s.frame
    s.visit('summary')
    say('My Story starts empty with a next step', p.is_visible('#summaryEmpty') and p.is_hidden('#summaryTools'))
    s.quiz('BCAAAAA')
    s.visit('summary')
    shown = p.inner_text('#discoverySummary')
    say('REG My Story has the profile at once', 'The Cushion Builder' in shown and p.locator('.storyCard').count() == 1 and p.evaluate("document.querySelector('.storyCard').naturalWidth") == 1080)
    s.visit('ai')
    say('REG planner suggests Money', p.input_value('#goal08') == 'Money' and 'The Cushion Builder' in p.inner_text('#storyHint'))
    say('REG optional minutes estimate also starts with Money', p.evaluate("document.querySelector('#focusOne').selectedOptions[0].text") == 'Money')
    before = s.text()
    say('REG download includes the profile', 'The Cushion Builder' in before and 'My priority\nMoney' in before)
    s.visit('profile')
    f.locator('header button').click()
    for i in range(7):
        f.locator('.illustrated').nth(i).click()
        f.get_by_text('← All profiles').click()
    s.visit('summary')
    say('REG browsing profiles keeps the original result', 'The Cushion Builder' in p.inner_text('#discoverySummary'))
    s.visit('profile')
    f.get_by_text('Pick up where I left off').click()
    say('REG a clear single profile needs no tie-breaker', f.locator('.led').inner_text() == 'Led by Money' and p.evaluate("myStory().card") == 1)
    names = set()
    for k, name in ((2, 'The Getaway Fund'), (6, 'The Careful Collector')):
        f.get_by_text('Clear quiz').click()
        f.get_by_text('Find my profile').click()
        s.quiz('BCCBCAA')
        s.settle(k)
        say('ONE result, card, story and share window agree: ' + name, f.locator('h1').inner_text() == name and name in f.locator('.postcard').get_attribute('alt') and p.evaluate('myStory().name') == name)
        f.get_by_role('button', name='Share card').click()
        say('ONE share window names ' + name, p.inner_text('#cardName') == name and p.is_visible('#copyLink'))
        p.click('#closeShare')
        text = s.text()
        say('REG tie-breaker sets the blend: ' + name, name in text and 'What came next' in text)
        s.visit('profile')
    f.get_by_text('Clear quiz').click()
    f.get_by_text('Find my profile').click()
    s.quiz('BCAAAAA')
    name = 'The Cushion Builder'
    p.emulate_media(media='print')
    style = p.frames[1].evaluate('''() => ['section h1', '.printbrand', '.printfoot', '.ways', '#keep'].map(q => { const c = getComputedStyle(document.querySelector(q)); return c.display === 'none' ? 'none' : c.color })''')
    p.emulate_media(media='screen')
    say('AT11 printed profile is dark on light, branded and free of controls', style[0] == 'rgb(24, 60, 52)' and 'none' not in style[:3] and style[3:] == ['none', 'none'], style)
    f.get_by_text('Review choices').click()
    s.visit('summary')
    say('Looking back at answers keeps the result', 'The Cushion Builder' in p.inner_text('#discoverySummary'))
    s.visit('profile')
    f.locator('.option').first.click()
    say('Same final answer returns the same blend', f.locator('h1').inner_text() == name)
    s.unfold()
    f.get_by_text('Pass to a friend').click()
    f.get_by_text('Take my turn').click()
    for _ in range(7):
        f.locator('.option').first.click()
    s.settle()
    say('A friend’s turn does not replace my story', 'The Cushion Builder' in s.text())
    s.visit('profile')
    f.get_by_text('Compare our answers').click()
    f.get_by_text('Finish, back to player one').click()
    say('Player one’s result returns after comparing', f.locator('h1').inner_text() == 'The Cushion Builder' and p.evaluate('myStory().name') == name)
    s.unfold()
    f.get_by_text('Use my priorities').click()
    say('AT07 priorities carry into the fictional choice', 'Money' in p.inner_text('#priorityStatus'), p.inner_text('#priorityStatus'))
    s.visit('profile')
    f.get_by_text('Clear quiz').click()
    s.visit('summary')
    say('REG clearing the quiz removes the result', p.is_visible('#summaryEmpty') and p.is_hidden('#discoverySummary article'))
    s.visit('ai')
    say('REG planner forgets the cleared profile', p.input_value('#goal08') == 'Connection' and 'Cushion' not in p.inner_text('#storyHint'))

    # Planner
    s.visit('ai')
    say('AT08 optional tools start closed', p.locator('#ai details[open]').count() == 0)
    say('AT08 planner opens with an empty week, day counts closed', p.is_visible('#form08') and p.locator('#counts11[open]').count() == 0 and p.is_disabled('#save08'))
    p.fill('#cost08', NOTE)
    p.select_option('#goal08', 'Growth')
    p.fill('#human08', NOTE + ' two')
    s.visit('science')
    s.visit('ai')
    say('AT08 notes survive navigation', p.input_value('#goal08') == 'Growth' and p.input_value('#human08') == NOTE + ' two')
    p.select_option('#goal08', 'Connection')
    say('AT08 each priority keeps its own notes', p.input_value('#cost08') == NOTE)
    name, data = s.save(p.locator('#save08'))
    say('AT09 a note alone can be saved', png(data) and name == 'the-human-equation-my-week-connection.png', name)
    p.locator('#counts11 > summary').click()
    p.select_option('#day080', '2')
    say('AT09 the picture button keeps one label', p.inner_text('#save08') == 'Save this plan as a picture')
    text = s.text()
    say('AT09 partial check-in reaches My Story', '· PARTIAL' in text.upper() and 'Last week: 2 days' in text and 'My target: Not set' in text)
    s.visit('ai')
    outcomes = {}
    for counts in ['250000', '550000', '254633', '333333', '253300']:
        for i, v in enumerate(counts):
            p.select_option(f'#day08{i}', v)
        outcomes[counts] = p.inner_text('#read08')
    say('AT09 complete check-in: AI-free week, goal missed', 'kept your week AI-free' in outcomes['250000'])
    say('AT09 complete check-in: AI-free week, goal met', 'without AI' in outcomes['550000'])
    say('AT09 more AI is questioned when the goal slips', 'before adding another AI day' in outcomes['254633'])
    say('AT09 zero planned AI days is a valid plan', 'Try a week without AI' in outcomes['250000'])
    text = s.text()
    say('AT11 summary matches the counts entered', 'Last week: 2 days\nMy target: 5 days\nNext week: 3 days' in text and 'Last week: 3 days\nMy target: 0 days\nNext week: 0 days' in text)
    s.visit('ai')
    if not p.locator('#counts11[open]').count():
        p.click('#counts11 > summary')
    p.click('#demo08')
    p.click('#demo08')
    say('AT08 the example never replaces my entries', p.input_value('#cost08') == NOTE)
    p.locator('details:has(#week) > summary').click()
    p.click('#sample')
    say('Minutes estimate arithmetic (120 saved... net 90)', '1 h 30 min back each week' in p.inner_text('#balance'), p.inner_text('#balance'))
    say('AT11 weekly plan saves', png(s.save(p.locator('#saveWeek'))[1]))
    s.visit('life')
    p.locator('#decisions input').nth(1).check()
    p.fill('#reflection', NOTE + ' ' + 'long' * 60)
    say('AT11 reflection saves', png(s.save(p.locator('#export'))[1]))
    p.locator('#allocationDetails > summary').click()
    say('An empty split cannot be saved', p.is_disabled('#exportPlan'))
    p.click('#plus1')
    say('AT11 split saves', png(s.save(p.locator('#exportPlan'))[1]))
    s.visit('summary')
    say('AT11 My Story saves as an image', png(s.save(p.locator('#summaryExport'))[1]))

    # Back button and refresh
    s.visit('science')
    p.go_back()
    p.wait_for_selector('#summary:visible')
    p.go_back()
    p.wait_for_selector('#life:visible')
    say('AT13 Back returns through pages with entries intact', NOTE in p.input_value('#reflection'))
    stored = p.evaluate('[localStorage.length, sessionStorage.length, document.cookie.length]')
    p.reload()
    p.wait_for_selector('html[data-ready]', state='attached')
    s.visit('summary')
    say('AT14 refresh clears every entry', p.is_visible('#summaryEmpty'))
    say('AT14 nothing stored: local, session, cookies', stored == [0, 0, 0], stored)
    say('AT14 no network requests of any kind', not s.requests, s.requests[:3])
    say('No page errors in the journey', not s.errors, s.errors)
    p.close()

    # Every answer path, computed by the page's own code
    s = Site(browser, url)
    p, inner = s.page, s.page.frames[1]
    paths = inner.evaluate('''() => {
      const single = {}, blends = {}; let ties = 0, bad = [];
      for (let n = 0; n < 2187; n++) {
        let k = n; const a = []; for (let j = 0; j < 7; j++) { a.push(k % 3); k = Math.floor(k / 3); }
        answers.length = 0; a.forEach((x, j) => answers.push(questions[j][x + 1][0]));
        const top = leaders(); if (top.length > 1) ties++;
        for (const i of top) {
          single[heProfiles[i].name] = (single[heProfiles[i].name] || 0) + 1;
          for (const j of runners(i)) {
            const b = heProfiles[cardID(i, j)], want = [profiles[i].picks[0], profiles[j].picks[0]].sort().join();
            if (j === i || b.picks.slice().sort().join() !== want) bad.push([a, i, j]);
            blends[b.name] = (blends[b.name] || 0) + 1;
          }
        }
      }
      answers.length = 0; return {single, blends, ties, bad};
    }''')
    say('AT05 all 7 profiles reachable across 2,187 answer paths', len(paths['single']) == 7, paths['single'])
    say('AT06 all 21 blends reachable and correctly paired', len(paths['blends']) == 21 and not paths['bad'], paths['blends'])
    RESULTS[-1]['ties'] = paths['ties']

    # Drive each profile and blend through the real interface
    todo = inner.evaluate('''() => {
      const find = (i, j) => { for (let n = 0; n < 2187; n++) { let k = n; const a = []; for (let q = 0; q < 7; q++) { a.push(k % 3); k = Math.floor(k / 3); }
        answers.length = 0; a.forEach((x, q) => answers.push(questions[q][x + 1][0])); if (leaders().includes(i) && runners(i).includes(j)) { answers.length = 0; return a.map(x => 'ABC'[x]).join(''); } } };
      const out = []; for (let i = 0; i < 7; i++) for (let j = i + 1; j < 7; j++) out.push([i, j, find(i, j) || null, find(j, i) || null]); answers.length = 0; return out; }''')
    data = p.evaluate('heProfiles')
    todo.append([6, 0, None, None])
    todo[-1][2] = next(t[3] for t in todo if t[0] == 0 and t[1] == 6) or ''
    todo = [t for t in todo if t[2] or t[3]]
    s.visit('profiles')
    say('Field guide lists 28 profiles', p.locator('.pcard').count() == 28)
    matrix, done = [], set()
    f = s.frame
    for i, j, path, other in todo:
        if not path:
            i, j, path = j, i, other
        s.quiz(path)
        s.settle(i, j)
        s.unfold()
        blend = next(k for k, x in enumerate(data) if k > 6 and sorted(x['picks']) == sorted(data[i]['picks'] + data[j]['picks']))
        ok = f.locator('h1').inner_text() == data[blend]['name']
        name, card = s.save(f.get_by_text('Save card'))
        text = s.text()
        ok = ok and png(card) and name.startswith('the-human-equation-') and all(x in text for x in [data[blend]['name'], data[blend]['step'], data[blend]['notice']])
        s.visit('ai')
        ok = ok and p.input_value('#goal08') == data[i]['picks'][0]
        for n, kind in ((blend, 'blend'),):
            if n not in done:
                done.add(n)
                x = data[n]
                full = all(len(x[k]) > 8 for k in ('name', 'quote', 'story', 'notice', 'step', 'ai'))
                matrix.append({'id': n + 1, 'type': kind, 'name': x['name'], 'priorities': ' + '.join(x['picks']), 'answers': path, 'path': ok, 'content': full})
        s.visit('profile')
        f.get_by_text('Clear quiz').click()
        f.get_by_text('Find my profile').click()
    # The seven single profiles come from answers where nothing else came up twice.
    singles = inner.evaluate('''() => { const out = {}; for (let n = 0; n < 2187; n++) { let k = n; const a = []; for (let q = 0; q < 7; q++) { a.push(k % 3); k = Math.floor(k / 3); }
      answers.length = 0; a.forEach((x, q) => answers.push(questions[q][x + 1][0])); if (solo()) out[leaders()[0]] ??= a.map(x => 'ABC'[x]).join(''); } answers.length = 0; return out; }''')
    for i, path in singles.items():
        x = data[int(i)]
        s.quiz(path)
        ok = f.locator('h1').inner_text() == x['name'] and x['name'] in s.text()
        s.visit('ai')
        ok = ok and p.inner_text('#weekStep') == x['step']
        matrix.append({'id': int(i) + 1, 'type': 'profile', 'name': x['name'], 'priorities': x['picks'][0], 'answers': path, 'path': ok, 'content': all(len(x[k]) > 8 for k in ('name', 'quote', 'story', 'notice', 'step', 'ai'))})
        s.visit('profile')
        f.get_by_text('Clear quiz').click()
        f.get_by_text('Find my profile').click()
    s.visit('profiles')
    for m in matrix:
        card = p.locator('.pcard').nth(m['id'] - 1)
        card.locator('summary').click()
        name, blob = s.save(card.get_by_role('button', name='card'))
        m['card'] = png(blob) and struct.unpack('>I', blob[20:24])[0] == 1512 and blob == (ROOT / 'beta' / 'deck' / f"{m['id']:02d}.png").read_bytes()
        m['file'] = name
        card.locator('summary').click()
    matrix.sort(key=lambda m: m['id'])
    say('AT05 AT06 AT10 28 of 28 outcomes driven through quiz, card, story and planner', len(matrix) == 28 and all(m['path'] and m['content'] and m['card'] for m in matrix), [m['name'] for m in matrix if not (m['path'] and m['content'] and m['card'])])
    s.visit('profiles')
    p.locator('.pcard').nth(12).locator('summary').click()
    p.locator('.pcard').nth(12).get_by_role('button', name='Plan').click()
    p.wait_for_selector('#ai:visible')
    say('Field guide choice reaches the planner', p.input_value('#goal08') == 'Connection' and 'Connection and Meaning' in p.inner_text('#from08'), p.inner_text('#from08'))

    # Experiments
    bad = []
    for n in range(1, 53):
        p.evaluate('h => { location.hash = h }', f'experiment-{n}')
        card = p.locator('#researchList article')
        card.first.wait_for()
        if card.count() != 1 or not card.locator('h3').inner_text().startswith(f'{n} · '):
            bad.append(n)
            continue
        for d in card.locator('details').all():
            d.locator('summary').click()
        if not card.locator('svg').count() or not card.locator('table tr').count() or 'Simulation evidence' not in card.inner_text():
            bad.append(n)
        if not card.locator('a').get_attribute('href').endswith(f'#experiment-{n}'):
            bad.append(n)
    say('AT12 52 of 52 experiments open with chart, data and assumptions', not bad, bad)
    p.click('#clearResearch')
    for _ in range(8):
        if p.is_visible('#moreStudies'):
            p.click('#moreStudies')
    say('AT12 “Show more” reaches all 52', p.locator('#researchList article:visible').count() == 52)
    name, csv = s.save(p.locator('#populationExport'))
    say('AT12 population CSV is byte-identical to the research file', csv == (ROOT / 'science-v4/people.csv').read_bytes())
    same = p.evaluate('JSON.stringify(embeddedObservations)') == json.dumps(json.loads((ROOT / 'dashboard/observations.json').read_text()), separators=(',', ':'), ensure_ascii=False)
    loaded = p.evaluate('embeddedObservations') == json.loads((ROOT / 'dashboard/observations.json').read_text())
    say('Research observations match the repository', same or loaded)
    say('No page errors in profiles and science', not s.errors, s.errors)
    p.close()

    # Arrival from a shared link
    s = Site(browser, url)
    p, f = s.page, s.frame
    s.visit('profile')
    say('ARR question 1 says what the quiz is and offers no exits', f.locator('.welcome').is_visible() and f.locator('header button').is_hidden() and f.get_by_text('← Back').count() == 0)
    f.locator('.option').first.click()
    say('ARR question 2 has the guide and Back', f.locator('.welcome').is_hidden() and f.locator('header button').is_visible() and f.get_by_text('← Back').is_visible())
    p.close()

    # Opt-in return visit
    s = Site(browser, url)
    p, f = s.page, s.frame
    s.quiz('BCCBCAA')
    s.settle(2)
    say('RET nothing is kept before the visitor asks', p.evaluate('localStorage.length') == 0)
    f.get_by_text('Try this for a week').click()
    say('RET one record is kept after the visitor asks', p.evaluate('Object.keys(localStorage)') == ['the-human-equation.week.v1'] and 'Kept in this browser' in f.locator('#keep').inner_text())
    name, ics = s.save(f.get_by_text('Add a calendar reminder'))
    rows = ics.decode().split('\r\n')
    say('RET calendar reminder is well formed and leaves answers out', name.endswith('check-in.ics') and rows[0] == 'BEGIN:VCALENDAR' and rows[-2] == 'END:VCALENDAR' and all(len(r.encode()) <= 75 for r in rows) and 'paycheck' not in ics.decode(), rows)
    p.reload()
    p.wait_for_selector('html[data-ready]', state='attached')
    s.visit('home')
    say('RET home greets a returning visitor', 'You were The Getaway Fund' in p.inner_text('#welcomeBack') and p.locator('#welcomeBack button').count() == 3)
    p.get_by_role('button', name='See my last result').click()
    say('RET the kept result reopens', f.locator('h1').inner_text() == 'The Getaway Fund')
    step = f.locator('.week h2').inner_text()
    s.visit('ai')
    say('ADV AI & Me gives the same small change as the result', p.inner_text('#weekStep') == step == p.evaluate("heProfiles.find(x => x.name === 'The Getaway Fund').step"))
    say('CHK AI & Me shows the same weekly check-in', 'Kept in this browser' in p.inner_text('#weekKeep'))
    before = p.evaluate("JSON.parse(localStorage['the-human-equation.week.v1']).at")
    p.fill('#cost08', NOTE)
    p.get_by_role('button', name='Update my plan').click()
    kept = p.evaluate("JSON.parse(localStorage['the-human-equation.week.v1'])")
    say('CHK updating the plan keeps one record and its date', kept['at'] == before and kept['time'] == NOTE and p.evaluate('localStorage.length') == 1)
    say('ADV planner examples suit the small change', 'budget' not in p.inner_text('#timeHint') + p.inner_text('#humanHint'))
    say('ADV My Story repeats the same small change', step in s.text() and 'Review spending' not in s.text())
    s.visit('ai')
    p.select_option('#goal08', 'Growth')
    say('ADV another priority gets its own idea', p.inner_text('#weekStep') == 'Practice a skill on your own.')
    s.visit('home')
    say('CHK the welcome banner includes the plan', NOTE in p.inner_text('#welcomeBack'))
    age = "d => { const k = 'the-human-equation.week.v1', r = JSON.parse(localStorage[k]); r.at -= d * 864e5; localStorage[k] = JSON.stringify(r) }"
    p.evaluate(age, 7)
    p.reload()
    p.wait_for_selector('html[data-ready]', state='attached')
    s.visit('home')
    say('RET a week later it asks how it went', 'How did your week go?' in p.inner_text('#welcomeBack'))
    p.get_by_role('button', name='I did part of it').click()
    say('RET the check-in is acknowledged', 'part of it' in p.inner_text('#welcomeTitle') and p.evaluate('document.activeElement.id') == 'welcomeTitle')
    p.get_by_role('button', name='Take the quiz again').click()
    for _ in range(7):
        f.locator('.option').first.click()
    s.settle()
    say('RET a new result is compared with the last one', 'you were The Getaway Fund.' in f.locator('.past').inner_text())
    s.visit('home')
    wide = []
    for w in WIDTHS:
        p.set_viewport_size({'width': w, 'height': 844})
        if p.evaluate('document.documentElement.scrollWidth > innerWidth'):
            wide.append(w)
    say('RET no horizontal overflow with the banner', not wide, wide)
    p.get_by_role('button', name='Forget this').click()
    say('RET Forget removes the record and the banner', p.evaluate('localStorage.length') == 0 and p.is_hidden('#welcomeBack'))
    for junk in ['{', 'null', '{"v":1}', '{"v":1,"at":1,"answers":[9,9,9,9,9,9,9],"extra":[],"lead":0,"card":0,"said":null}', '{"v":1,"at":9e99,"answers":[0,0,0,0,0,0,0],"extra":[],"lead":0,"card":0,"said":null}']:
        p.evaluate("v => localStorage.setItem('the-human-equation.week.v1', v)", junk)
        p.reload()
        p.wait_for_selector('html[data-ready]', state='attached')
        if p.locator('#welcomeBack').is_visible():
            say('RET damaged record ignored', False, junk)
    p.evaluate('localStorage.clear()')
    say('RET no errors or requests on the return path', not s.errors and not s.requests, s.errors or s.requests[:3])
    p.close()

    # Large text
    s = Site(browser, url)
    p = s.page
    wide = []
    for scale, sizes in ((200, (390, 640, 768)), (400, (1280,))):
        for w in sizes:
            p.set_viewport_size({'width': w, 'height': 844})
            p.evaluate("v => { for (const d of [document, document.querySelector('#profileFrame').contentDocument]) d.documentElement.style.zoom = v / 100 }", scale)
            for route in ROUTES:
                s.visit(route)
                if p.evaluate('document.documentElement.scrollWidth > document.documentElement.clientWidth + 1'):
                    wide.append((route, w, scale))
    say('AT15 no horizontal overflow at 200% zoom, or 400% on desktop', not wide, wide)
    p.close()
    return matrix


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    out = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None
    pages = {'page': Path(args[0]).resolve()} if args and args[0] != out else {'beta': ROOT / 'beta/index.html'}
    if 'beta' in pages:
        subprocess.run([sys.executable, 'scripts/test_story_navigation.py'], cwd=ROOT, check=True)
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as playwright:
        if 'beta' in pages:
            single = Path(tmp) / 'index.html'
            subprocess.run([sys.executable, str(ROOT / 'scripts/build_single_page.py'), str(single)], check=True)
            pages['single file'] = single
        # The Pages runner installs all three engines. Keep local Chromium-only runs available.
        if 'beta' in pages and (os.getenv('GITHUB_ACTIONS') == 'true' or os.getenv('LIFNY_PALETTE_BROWSERS')):
            from test_prelaunch import check_palette
            engines = ('chromium', 'firefox', 'webkit') if os.getenv('GITHUB_ACTIONS') == 'true' else os.environ['LIFNY_PALETTE_BROWSERS'].split()
            for name in engines:
                with getattr(playwright, name).launch() as engine:
                    page = engine.new_page(offline=True)
                    page.goto(pages['beta'].as_uri())
                    for width, height in [(320, 568), (390, 844), (844, 390), (1440, 900)]:
                        page.set_viewport_size({'width': width, 'height': height})
                        check_palette(page)
                        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                    if name != 'chromium':
                        check_plan_downloads(engine, pages['beta'].as_uri(), downloads=False)
                    print(f'PASS {name} palette, tagline and width at four sizes')
        browser = playwright.chromium.launch()
        matrix = [suite(browser, page.as_uri(), label) for label, page in pages.items()][0]
        version = browser.version
        browser.close()
    failed = [r for r in RESULTS if r['result'] == 'FAIL']
    if out:
        Path(out).write_text(json.dumps({'browser': 'Chromium ' + version + ' headless', 'passed': len(RESULTS) - len(failed), 'failed': len(failed), 'checks': RESULTS, 'profiles': matrix}, indent=1, ensure_ascii=False))
    print(len(RESULTS) - len(failed), 'passed,', len(failed), 'failed')
    sys.exit(bool(failed))


if __name__ == '__main__':
    main()
