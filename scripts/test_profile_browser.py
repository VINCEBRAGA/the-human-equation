"""Exercise all 28 homepage and field-guide readings offline with Playwright."""
import os
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

BETA = Path(__file__).resolve().parents[1] / "beta"


def check(browser, engine, width, touch):
    page = browser.new_page(viewport={"width": width, "height": 844},
                            has_touch=touch, service_workers="block", reduced_motion="reduce")
    page.set_default_timeout(8000)
    failures = []
    page.on("pageerror", lambda err: failures.append(str(err)))

    def local(route):
        url = urlsplit(route.request.url)
        path = (BETA / (url.path.lstrip("/") or "index.html")).resolve()
        if (url.netloc != "fixture.test" or route.request.method != "GET"
                or BETA not in path.parents or not path.is_file()):
            failures.append("Unexpected request " + url.path)
            return route.abort()
        route.fulfill(path=path)

    page.route("**/*", local)
    page.goto("https://fixture.test/")
    page.wait_for_selector("html[data-ready]", state="attached")
    rail = page.locator("#profileStrip")
    reader = page.locator("#profileReader")
    cards = rail.locator("button")

    def activate(control):
        if touch:
            control.tap()
        else:
            control.click()

    data = page.evaluate("heProfiles")
    assert len(data) == cards.count() == 28
    assert len(set(x["reflect"] for x in data)) == 28
    assert rail.evaluate("e => getComputedStyle(e).overflowX === 'auto' && e.scrollWidth > e.clientWidth")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    expect(page.locator("#peekBack")).to_be_disabled()
    rail.evaluate("e=>e.scrollIntoView({block:'center'})")
    if engine == "chromium" and not touch:
        rail.hover()
        # Wait for scroll snap to settle before reversing the wheel gesture.
        rail.evaluate("""e=>e.addEventListener('scrollend',()=>{
            e.dataset.stopped=String(e.scrollLeft)
        },{once:true})""")
        page.mouse.wheel(440, 0)
        page.wait_for_function("Number(document.getElementById('profileStrip').dataset.stopped) > 1")
        expect(reader).to_be_hidden()
        page.mouse.wheel(-1200, 0)
        page.wait_for_function("document.getElementById('profileStrip').scrollLeft <= 1")
        expect(page.locator("#peekBack")).to_be_disabled()
    activate(page.locator("#peekNext"))
    expect(page.locator("#peekBack")).to_be_enabled()
    activate(page.locator("#peekBack"))
    expect(page.locator("#peekBack")).to_be_disabled()

    # Test one real touch/click path, native keyboard controls and a short screen.
    activate(cards.first)
    expect(reader).to_be_visible()
    expect(reader.locator("#readerTitle")).to_have_text(data[0]["name"])
    page.wait_for_function("document.getElementById('readerImage').naturalHeight === 1350")
    page.set_viewport_size({"width": 740, "height": 340})
    expect(reader.locator("img")).to_be_visible()
    expect(reader.locator("img")).to_have_css("object-fit", "contain")
    activate(page.locator("#readerJump"))
    expect(page.locator("#readerTitle")).to_be_in_viewport()
    expect(page.locator("#readerStory")).to_be_in_viewport()
    reader.evaluate("d=>d.scrollTop=d.scrollHeight")
    expect(page.locator("#readerQuestion")).to_be_in_viewport()
    assert reader.evaluate("d=>d.scrollTop>0 && d.scrollWidth<=d.clientWidth+1")
    activate(page.locator("#readerNext"))
    expect(page.locator("#readerCount")).to_have_text("Profile 2 of 28")
    assert reader.evaluate("d=>d.scrollTop<1")
    page.keyboard.press("ArrowLeft")
    expect(page.locator("#readerCount")).to_have_text("Profile 1 of 28")
    page.keyboard.press("Escape")
    expect(cards.first).to_be_focused()
    page.set_viewport_size({"width": width, "height": 844})
    page.keyboard.press("End")
    expect(cards.last).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.locator("#readerCount")).to_have_text("Profile 28 of 28")
    activate(page.locator("#readerNext"))
    expect(page.locator("#readerCount")).to_have_text("Profile 1 of 28")
    activate(page.locator("#readerClose"))
    expect(cards.first).to_be_focused()
    assert not page.evaluate("myStory()")

    # Exhaustive matching on the rendered page, including the focus return path.
    for selector in ["#profileStrip button", ".pcard"]:
        if selector == ".pcard":
            activate(page.locator('.story a[href="#profiles"]'))
            page.locator("#profiles").wait_for()
            activate(page.locator(".pcard img").first)
            expect(reader).to_be_visible()
            activate(page.locator("#readerClose"))
            expect(page.locator(".guideOpen").first).to_be_focused()
        seen = page.evaluate("""async selector=>{
          const reader=document.getElementById('profileReader'), ids=[];
          for(const card of document.querySelectorAll(selector)){
            const id=Number(card.querySelector('img').dataset.art), data=heProfiles[id];
            const target=card.querySelector('.guideOpen') || card;
            target.click();
            if(!reader.open || reader.querySelector('h2').textContent!==data.name ||
               reader.querySelector('#readerPicks').textContent!==data.picks.join(' + ') ||
               reader.querySelector('#readerStory').textContent!==data.story ||
               reader.querySelector('#readerQuestion').textContent!==data.reflect ||
               reader.querySelector('img').src!=='data:image/png;base64,'+artFiles[id] ||
               reader.scrollWidth>reader.clientWidth+1) throw Error('Profile mismatch '+id);
            const closed=new Promise(resolve=>reader.addEventListener('close',resolve,{once:true}));
            reader.querySelector('#readerClose').click();
            await closed;
            if(document.activeElement!==target) throw Error('Focus mismatch '+id);
            ids.push(id);
          }
          return ids;
        }""", selector)
        assert sorted(seen) == list(range(28))
    activate(page.locator(".pcard summary").first)
    expect(page.locator(".pcard details p").first).to_have_text(data[0]["story"])
    assert not page.evaluate("myStory()")
    assert not failures, failures
    page.close()
    print("PASS", engine, width, "touch" if touch else "mouse", "all 28 in both views", flush=True)


if __name__ == "__main__":
    with sync_playwright() as pw:
        for engine in os.getenv("HE_BROWSER", "chromium firefox webkit").split():
            binary = os.getenv("PLAYWRIGHT_CHROMIUM_EXECUTABLE") if engine == "chromium" else None
            browser = getattr(pw, engine).launch(executable_path=binary)
            for width in (320, 428, 1440):
                check(browser, engine, width, width < 1000)
            browser.close()
