from pathlib import Path
from playwright.sync_api import sync_playwright
import shutil, hashlib
root=Path('prototype06')
page=root/'index.html'
print('PREVIEW',hashlib.sha256(page.read_bytes()).hexdigest())
errors=[]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'))
    for width,height in [(390,844),(1366,860),(320,640),(768,1024)]:
        t=browser.new_page(viewport=dict(width=width,height=height),is_mobile=width<800,has_touch=width<800)
        t.on('pageerror',lambda e:errors.append(str(e)))
        t.set_default_timeout(4000)
        t.goto(page.absolute().as_uri())
        def snap(view):
            t.locator('#'+view).wait_for()
            t.screenshot(path=str(root/f'{width}-{view}.png'))
            info=t.evaluate("""() => [document.documentElement.scrollWidth,...Array.from(document.querySelectorAll('button,select,h1,h2,label,article,fieldset,nav,svg')).filter(e=>e.clientWidth && (e.scrollWidth>e.clientWidth+2||e.getBoundingClientRect().right>innerWidth+1)).map(e=>e.tagName+e.id+e.textContent.slice(0,15)).slice(0,8)]""")
            print('REVIEW',width,view,info,flush=True)
            if info[0]>width: errors.append((view,width,info))
        def go(v):
            t.locator('nav a[href="#'+v+'"]').click()
            t.locator('#'+v).wait_for()
        snap('home')
        if width in (320,390,1366):
            session=t.context.new_cdp_session(t)
            data=session.send("Page.captureScreenshot",dict(format="jpeg",quality=78,clip=dict(x=0,y=0,width=width,height=height,scale=min(1,720/width))))["data"]
            for ix in range(0,len(data),2500):
                print("HOMEIMG",width,data[ix:ix+2500])
            session.detach()
        first=t.locator('#quick button').first.bounding_box()
        if first['y']+first['height']>height: errors.append(('first action below fold',width,first))
        print('REVIEW first action y',t.locator('#quick button').first.bounding_box()['y'])
        for i in range(4):
            t.locator('#quick button').nth(i).click()
            t.locator('#life').wait_for()
            assert t.locator('#decisions input').nth(i).is_checked()
            print('REVIEW choice',i,t.locator('#resultTitle').inner_text())
            if i==1: t.screenshot(path=str(root/f'{width}-trade.png'))
            go('home')
        go('life')
        snap('life')
        for i in [1,2,3,0]:
            t.locator('#people button').nth(i).click()
            assert t.locator('#story').inner_text().startswith(['Alex','Sam','Jordan','Casey'][i])
        t.locator('#priorities button').nth(3).click()
        t.locator('#decisions label').nth(1).click()
        assert 'Connection' in t.locator('#trade').inner_text()
        t.locator('#finishDiscovery').click()
        snap('summary')
        assert 'Family time' in t.locator('#discoverySummary').inner_text()
        go('ai')
        snap('ai')
        for i in range(4):
            t.locator('#activity').select_option(index=i)
            assert t.locator('#policies article').count()==5
        go('science')
        snap('science')
        print('REVIEW science',t.locator('#researchCount').inner_text())
        assert t.locator('#researchCount').inner_text().startswith('52 of 52')
        t.close()
    browser.close()
assert not errors,errors
