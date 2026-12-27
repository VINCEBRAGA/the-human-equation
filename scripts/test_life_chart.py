"""Check the spider chart in the public beta. Offline; nothing is submitted."""
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def answer(page, now, want):
    page.locator('[data-set=now]').nth(now).click()
    page.locator('[data-set=want]').nth(want).click()
    page.locator('#lifeChartNext').click()


def check(browser, width):
    page = browser.new_page(offline=True, viewport={'width': width, 'height': 844})
    page.set_default_timeout(5000)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto((ROOT / 'beta/index.html').as_uri() + '#profile')
    assert page.evaluate('lifeChart.summary().length') == 0
    page.locator('#lifeChartStart').click()
    page.locator('#lifeChartNext').click()
    expect(page.locator('#lifeChartError')).to_have_text('Pick one answer for each question.')
    # Meaning is Nearly always + A lot more, so its goal must stop at 10.
    for i in range(7):
        answer(page, 3 if i == 0 else 1, 2 if i in (0, 2) else 0)
    expect(page.locator('#lifeChartStep')).to_have_text('Your widest gap is in Wellbeing')
    expect(page.locator('#lifeChartPicture svg')).to_be_visible()
    # One widest gap: it is the suggested target. Three hours add 1.5 points.
    expect(page.locator('#lifeChartWords')).to_contain_text('move Wellbeing from 4 to 5.5. Your goal is 8.')
    page.locator('#lifeChartHours').fill('10')
    expect(page.locator('#lifeChartWords')).to_contain_text('That leaves 2 hours for something else.')
    page.locator('#lifeChartHours').fill('3')
    # Shared out, the gaps are 1 + 4, so 1.5 points close 30%.
    page.locator('[data-pick=""]').click()
    expect(page.locator('#lifeChartWords')).to_contain_text('about 30%')
    scores = page.locator('#lifeChartScores')
    expect(scores).to_contain_text('Meaning today 9, with saved time 9.3, goal 10')
    expect(scores).to_contain_text('Wellbeing today 4, with saved time 5.2, goal 8')
    page.locator('#lifeChartHours').fill('10')
    expect(page.locator('#lifeChartWords')).to_contain_text('about 100%')
    expect(scores).to_contain_text('Wellbeing today 4, with saved time 8, goal 8')
    page.locator('#lifeChartHours').fill('0')
    expect(page.locator('#lifeChartWords')).to_contain_text('No saved time right now')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.evaluate("location.hash='summary'")
    expect(page.locator('#discoverySummary')).to_contain_text('Where I am and where I want to be')
    page.evaluate("location.hash='profile'")
    page.locator('[data-pick=Wellbeing]').click()
    page.locator('#lifeChartPlan').click()
    expect(page.locator('#goal08')).to_have_value('Wellbeing')
    expect(page.locator('#ai')).to_be_visible()
    page.evaluate("location.hash='profile'")
    page.locator('#lifeChartClear').click()
    assert page.evaluate('lifeChart.summary().length') == 0
    # No gaps: no plan button and no division by zero.
    page.locator('#lifeChartStart').click()
    for _ in range(7):
        answer(page, 0, 0)
    expect(page.locator('#lifeChartStep')).to_have_text('You chose no increase for now')
    expect(page.locator('#lifeChartWords')).to_contain_text('Your goals match your current ratings')
    expect(page.locator('#lifeChartHours')).to_have_count(0)
    assert page.locator('#lifeChartScores').text_content().count('today 2, goal 2') == 7
    assert 'happy' not in page.locator('#lifeChartBody').inner_text().lower()
    page.evaluate("location.hash='summary'")
    expect(page.locator('#discoverySummary')).to_contain_text('I chose no increase for now')
    page.evaluate("location.hash='profile'")
    expect(page.locator('#lifeChartPlan')).to_have_count(0)
    assert 'NaN' not in page.locator('#lifeChart').inner_html()
    # The quiz result links to the chart.
    frame = page.frame_locator('#profileFrame')
    for _ in range(7):
        frame.locator('.option').first.click()
    if frame.get_by_text('It’s a tie').count():
        frame.locator('.option').first.click()
    frame.get_by_role('button', name='Draw my spider chart').click()
    expect(page.locator('#lifeChartTitle')).to_be_focused()
    # With both a quiz result and a chart, the profile card stays first in My Story.
    page.locator('#lifeChartStart').count() or page.locator('#lifeChartClear').click()
    page.locator('#lifeChartStart').click()
    for _ in range(7):
        answer(page, 1, 1)
    # Every gap is equal, so no single area may be named the widest.
    expect(page.locator('#lifeChartStep')).to_have_text('7 areas share your widest gap')
    expect(page.locator('[data-pick=""]')).to_have_attribute('aria-pressed', 'true')
    assert page.evaluate('''() => {const s=document.querySelector('#lifeChartPicture svg');
      return parseFloat(getComputedStyle(s.querySelector('text')).fontSize)*s.getBoundingClientRect().width/440}''') >= 11
    assert page.evaluate('''() => {const s=document.querySelector('#lifeChartPicture svg').getBoundingClientRect();
      return [...document.querySelectorAll('#lifeChartPicture text')].every(t=>{const r=t.getBoundingClientRect();
        return r.left>=s.left-1&&r.right<=s.right+1&&r.top>=s.top-1&&r.bottom<=s.bottom+1})}'''), 'clipped label'
    page.evaluate("location.hash='summary'")
    kickers = page.evaluate('discoverySections().map(x=>x.kicker)')
    assert kickers[:2] == ['My profile today', 'My spider chart'], kickers
    expect(page.locator('#discoverySummary > :first-child .storyCard')).to_have_count(1)
    assert not errors, errors
    page.close()
    print('PASS life chart at', width)


if __name__ == '__main__':
    with sync_playwright() as pw:
        chromium = pw.chromium.launch(executable_path=os.getenv('PLAYWRIGHT_CHROMIUM_EXECUTABLE'))
        for size in (320, 390, 800, 1440):
            check(chromium, size)
        chromium.close()
