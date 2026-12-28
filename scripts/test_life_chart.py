"""Offline regression for Spider Chart V2.1 on the current public-site baseline."""
import os
from pathlib import Path
from playwright.sync_api import expect, sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def answer(page,now,want):
    page.locator('[data-set=now]').nth(now).check()
    page.locator('[data-set=want]').nth(want).check()
    page.locator('#lifeChartNext').click()

def check(browser,width):
    p=browser.new_page(offline=True,viewport=dict(width=width,height=844))
    p.set_default_timeout(4000)
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto((ROOT/'beta/index.html').as_uri()+'#profile')
    assert p.evaluate('lifeChart.summary().length')==0
    p.click('#lifeChartFold > summary')
    p.click('#lifeChartStart')
    p.click('#lifeChartNext')
    expect(p.locator('#lifeChartError')).to_contain_text('Choose an answer')
    for i in range(7):
        answer(p,3 if i==0 else 1,2 if i in (0,2) else 0)
    expect(p.locator('#lifeChartStep')).to_have_text('Your widest chart gap is in Wellbeing')
    expect(p.locator('#lifeChartPicture svg')).to_be_visible()
    expect(p.locator('#lifeChartHours')).to_have_value('0')
    p.locator('[data-pick=Wellbeing]').check()
    p.fill('#lifeChartHours','3')
    expect(p.locator('#lifeChartWords')).to_contain_text('from 4 to 5.5')
    p.fill('#lifeChartHours','10')
    expect(p.locator('#lifeChartWords')).to_contain_text('2 hours remain unallocated')
    p.fill('#lifeChartHours','3')
    p.locator('[data-pick=""]').check()
    expect(p.locator('#lifeChartWords')).to_contain_text('30%')
    expect(p.locator('#lifeChartScores li').first).to_contain_text('example 9.3 · 0.6 h')
    expect(p.locator('#lifeChartScores li').nth(2)).to_contain_text('example 5.2 · 2.4 h')
    p.fill('#lifeChartHours','10')
    expect(p.locator('#lifeChartWords')).to_contain_text('100%')
    expect(p.locator('#lifeChartScores li').nth(2)).to_contain_text('example 8 · 8 h')
    p.fill('#lifeChartHours','0')
    expect(p.locator('#lifeChartWords')).to_contain_text('No hours allocated')
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    p.evaluate("location.hash='summary'")
    expect(p.locator('#discoverySummary')).to_contain_text('Your widest chart gap is in Wellbeing')
    assert 'Time illustration' not in p.locator('#discoverySummary').inner_text()
    p.evaluate("location.hash='profile'")
    p.click('#lifeChartPlan')
    expect(p.locator('#ai')).to_be_visible()
    p.evaluate("location.hash='profile'")
    p.locator('[data-pick=Wellbeing]').check()
    p.click('#lifeChartPlan')
    expect(p.locator('#goal08')).to_have_value('Wellbeing')
    expect(p.locator('#ai')).to_be_visible()
    p.evaluate("location.hash='profile'")
    p.click('#lifeChartClear')
    assert p.evaluate('lifeChart.summary().length')==0
    for level in range(4):
        p.click('#lifeChartStart')
        for _ in range(7):answer(p,level,0)
        expect(p.locator('#lifeChartStep')).to_have_text('You chose no increase for now')
        expect(p.locator('#lifeChartPlan,#lifeChartHours,[data-pick]')).to_have_count(0)
        assert all(s not in p.locator('#lifeChart').inner_text().lower() for s in ['happy','satisfied','nan','infinity'])
        assert 'happy' not in p.evaluate('JSON.stringify(lifeChart.summary())')
        expect(p.locator('#lifeChartBody')).to_contain_text('Your goals match your current ratings')
        assert p.locator('#lifeChartScores').text_content().count(f'Today {[2,4,7,9][level]}, goal {[2,4,7,9][level]}')==7
        p.evaluate("location.hash='summary'")
        expect(p.locator('#discoverySummary')).to_contain_text('I chose no increase for now')
        p.evaluate("location.hash='profile'")
        p.click('#lifeChartClear')
    frame=p.frame_locator('#profileFrame')
    for _ in range(7):frame.locator('.option').first.click()
    while frame.locator('.option').count():frame.locator('.option').first.click()
    p.click('#lifeChartFold > summary')
    frame.locator('.ways > summary').click()
    frame.get_by_role('button',name='Draw my spider chart').click()
    expect(p.locator('#lifeChartTitle')).to_be_focused()
    p.click('#lifeChartStart')
    for _ in range(7):answer(p,1,1)
    expect(p.locator('#lifeChartStep')).to_have_text('7 areas share your widest chart gap')
    expect(p.locator('[data-pick=""]')).to_be_checked()
    assert p.evaluate('''()=>{const s=document.querySelector('#lifeChartPicture svg').getBoundingClientRect();
      return [...document.querySelectorAll('#lifeChartPicture text')].every(t=>{const r=t.getBoundingClientRect();
       return parseFloat(getComputedStyle(t).fontSize)*s.width/440>=11&&r.left>=s.left-1&&r.right<=s.right+1&&r.top>=s.top-1&&r.bottom<=s.bottom+1})}''')
    p.evaluate("location.hash='summary'")
    assert p.evaluate('discoverySections().map(x=>x.kicker)')[:2]==['My profile today','My spider chart']
    expect(p.locator('#discoverySummary > :first-child .storyCard')).to_have_count(1)
    assert not errors,errors
    p.close()
    print('PASS integrated life chart at',width,flush=True)
if __name__=='__main__':
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=os.getenv('PLAYWRIGHT_CHROMIUM_EXECUTABLE'))
        for width in (320,390,800,1440):check(b,width)
        b.close()
