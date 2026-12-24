"""Offline browser check of routes, layout and saved files. Run from repository root with Playwright Chromium."""
from pathlib import Path
import struct
from playwright.sync_api import sync_playwright

ROUTES = ['home', 'life', 'profile', 'profiles', 'ai', 'science', 'summary']
REFLECTION = 'Fictional test reflection'


def main():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(offline=True, viewport={'width': 390, 'height': 844})
        page.set_default_timeout(5000)
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('requestfailed', lambda r: errors.append(r.url[:120]))
        page.goto(Path('beta/index.html').resolve().as_uri())

        def visit(route):
            page.evaluate('hash => location.hash = hash', route)
            page.wait_for_selector('#' + route + ':visible')

        def save(selector, name, frame=page):
            with page.expect_download(timeout=30000) as event:  # offline emulation can delay local saves
                frame.locator(selector).first.click()
            assert event.value.suggested_filename == name, event.value.suggested_filename
            data = event.value.path().read_bytes()
            if name.endswith('.png'):
                assert data[:8] == b'\x89PNG\r\n\x1a\n'
                assert struct.unpack('>I', data[16:20])[0] == 1080
            return data

        for route in ROUTES:
            visit(route)
            for width in [320, 390, 768, 1081, 1440]:
                page.set_viewport_size({'width': width, 'height': 844})
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (route, width)
            page.set_viewport_size({'width': 390, 'height': 844})
        assert page.is_visible('#summaryEmpty') and page.is_hidden('#summaryTools')
        visit('home')
        page.click('#menu')
        page.click('#links a[href="#life"]')
        page.wait_for_selector('#life:visible')
        page.locator('#people button').nth(2).click()
        page.locator('#priorities button', has_text='Growth').click()
        page.locator('#decisions input').nth(1).check()
        visit('summary')
        shown = page.inner_text('#discoverySummary')
        for absent in ['0 hours', 'Not enabled', 'Not entered', 'My reflection']:
            assert absent not in shown, absent
        visit('life')
        page.fill('#reflection', REFLECTION + ' ' + 'long' * 60)
        save('#export', 'the-human-equation-reflection.png')
        page.locator('#allocationDetails > summary').click()
        assert page.is_disabled('#exportPlan')
        page.click('#plus1')
        save('#exportPlan', 'the-human-equation-allocation.png')
        visit('profile')
        frame = page.frames[1]
        for _ in range(7):
            frame.locator('.option').first.click()
        if frame.locator('.option').count():
            frame.locator('.option').first.click()
        save('a[download]', 'the-human-equation-the-table-maker.png', frame)
        visit('summary')
        assert 'The Table Maker' in page.inner_text('#discoverySummary')
        visit('profile')
        page.emulate_media(media='print')
        style = frame.evaluate('''() => {
            const h = document.querySelector('section h1'), s = document.querySelector('section');
            return [getComputedStyle(h).color, getComputedStyle(s).backgroundColor, getComputedStyle(document.querySelector('.printbrand')).display];
        }''')
        assert style == ['rgb(24, 60, 52)', 'rgb(227, 234, 225)', 'flex'], style
        page.emulate_media(media='screen')
        visit('profiles')
        assert page.locator('#profiles img').count() == 28
        visit('ai')
        if page.is_hidden('#form08'):
            page.click('#demo08')
        for i in range(6):
            page.select_option(f'#day08{i}', str(i))
        save('#save08', 'the-human-equation-my-week-connection.png')
        page.locator('details:has(#week) > summary').click()
        page.click('#sample')
        save('#saveWeek', 'the-human-equation-my-ai-week.png')
        visit('summary')
        save('#summaryExport', 'the-human-equation-my-discovery.png')
        text = save('#summaryText', 'the-human-equation-my-discovery.txt').decode()
        for expected in ['One life. A thousand possibilities.', 'Not a prediction of your future.', 'Jordan \u00b7 Use AI as a tutor', REFLECTION, '1 hour.', 'Last week: 0 days', '1 h 30 min back each week']:
            assert expected in text, expected
        visit('science')
        assert page.locator('#population option').count() == 1000
        assert save('#populationExport', 'the-human-equation-fictional-people.csv') == Path('science-v4/people.csv').read_bytes()
        assert page.evaluate('Object.keys(embeddedObservations).length') == 52
        for route in ROUTES:  # opening or refreshing directly on each page
            fresh = browser.new_page(viewport={'width': 390, 'height': 844})
            fresh.on('pageerror', lambda e: errors.append(str(e)))
            fresh.goto(Path('beta/index.html').resolve().as_uri() + '#' + route)
            fresh.wait_for_selector('#' + route + ':visible')
            assert fresh.locator('#population option').count() == 1000, route
            if route == 'summary':
                assert fresh.is_visible('#summaryEmpty') and fresh.is_hidden('#summaryTools')
            fresh.close()
        assert not errors, errors
        browser.close()
    print('Offline check passed: 7 routes at 5 widths, 7 personal saves and the population CSV.')


if __name__ == '__main__':
    main()
