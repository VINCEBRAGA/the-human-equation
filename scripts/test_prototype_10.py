"""Offline regression check. Run from repository root with Playwright Chromium."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
from playwright.sync_api import sync_playwright


def exercise(browser, path, candidate):
    page = browser.new_page(offline=True, viewport={'width': 390, 'height': 844})
    page.set_default_timeout(5000)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('requestfailed', lambda r: errors.append(r.url[:120]))
    page.goto(path.resolve().as_uri())
    results = {}

    def visit(route):
        page.evaluate('hash => location.hash = hash', route)
        page.wait_for_selector('#' + route + ':visible')
        if candidate:
            for width in [320, 390, 768, 1081, 1440]:
                page.set_viewport_size({'width': width, 'height': 844})
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (route, width)
            page.set_viewport_size({'width': 390, 'height': 844})

    def download(selector, frame=page):
        with page.expect_download() as event:
            frame.locator(selector).first.click()
        results[selector] = event.value.path().read_bytes()

    visit('home')
    if candidate:
        page.click('#menu')
        page.click('#links a[href="#life"]')
        page.wait_for_selector('#life:visible')
        visit('home')
    page.locator('#quick button').nth(1).click()
    visit('life')
    results['trade'] = page.inner_text('#trade')
    page.fill('#reflection', 'Fictional test reflection')
    download('#export')
    visit('profile')
    frame = page.frames[1]
    for _ in range(7):
        frame.locator('.option').first.click()
    if frame.locator('.option').count():
        frame.locator('.option').first.click()
    download('a[download]', frame)
    visit('profiles')
    assert page.locator('#profiles img').count() == 28
    visit('ai')
    if page.is_hidden('#form08'):
        page.click('#demo08')
    for i in range(6):
        page.select_option(f'#day08{i}', str(i))
    download('#save08')
    page.locator('details:has(#week) > summary').click()
    page.click('#sample')
    results['balance'] = page.inner_text('#balance')
    download('#saveWeek')
    visit('summary')
    download('#summaryExport')
    assert b'Fictional test reflection' in results['#summaryExport']
    visit('science')
    assert page.locator('#population option').count() == 1000
    page.select_option('#population', 'P1000')
    download('#populationExport')
    assert results['#populationExport'] == Path('science-v4/people.csv').read_bytes()
    assert page.evaluate('Object.keys(embeddedObservations).length') == 52
    assert not errors, errors
    page.close()
    return results


with TemporaryDirectory() as tmp, sync_playwright() as playwright:
    old = Path(tmp)/'index.html'
    old.write_bytes(subprocess.check_output([
        'git', 'show', 'bf709b1d7c050a1827673e62feb3be06d34249a9:beta/index.html'
    ]))
    browser = playwright.chromium.launch()
    actual = exercise(browser, Path('beta/index.html'), True)
    expected = exercise(browser, old, False)
    for key in expected:
        assert actual[key] == expected[key], key
    print('Offline parity verified:', ', '.join(actual))
    browser.close()
