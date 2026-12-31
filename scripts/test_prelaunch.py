"""Offline checks for public beta review. No issues or feedback are submitted."""
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def check_palette(page):
    forest, ivory = "rgb(24, 60, 52)", "rgb(245, 241, 232)"
    plum, gold = "rgb(105, 70, 120)", "rgb(193, 161, 109)"
    expect(page.locator(".landscape .wrap")).to_have_css("background-color", ivory)
    expect(page.locator("header")).to_have_css("background-color", forest)
    expect(page.locator(".nameRow svg")).to_have_css("color", gold)
    expect(page.locator(".landscape h1")).to_have_text("Being better at being human.")
    expect(page.locator(".landscape h1 em")).to_have_css("color", forest)
    expect(page.locator(".landscape .aiPrompt")).to_have_css("color", plum)
    expect(page.locator(".landscape .begin")).to_have_css("background-color", forest)
    expect(page.locator(".landscape .begin")).to_have_css("color", ivory)
    expect(page.locator("#findMinutes")).to_have_css("color", plum)
    expect(page.locator("#fiveWays summary").first).to_have_css("color", plum)


def check(browser, width):
    page = browser.new_page(offline=True, viewport={"width": width, "height": 844})
    page.set_default_timeout(5000)
    requests = []
    page.on("request", lambda r: requests.append(r.url) if r.url.startswith("http") else None)
    page.goto((ROOT / "beta/index.html").as_uri())
    check_palette(page)
    # Measure the text itself so centering inside a left-aligned box fails.
    assert page.evaluate("""() => {
        const rect = selector => document.querySelector(selector).getBoundingClientRect();
        const left = rect('.landscape h1').left;
        const aligned = ['.nameRow', '.byline'].every(selector => {
            const range = document.createRange();
            range.selectNodeContents(document.querySelector(selector).firstChild);
            return Math.abs(range.getBoundingClientRect().left - left) < 1;
        });
        return aligned && ['.kicker', '.intro', '.begin', '.also'].every(selector =>
            Math.abs(rect('.landscape ' + selector).left - left) < 1
        ) && rect('.begin').bottom <= innerHeight && rect('.also').height >= 44;
    }""")
    if width <= 760:
        menu = page.locator('#menu')
        menu.click()
        expect(menu).to_have_attribute('aria-expanded', 'true')
        assert page.locator('#links a').evaluate_all("""links => {
            const [a, b] = links.map(el => el.getBoundingClientRect());
            return a.top === b.top && a.right < b.left &&
                links.every(el => el.getBoundingClientRect().height >= 44);
        }""")
        page.keyboard.press('Escape')
        expect(menu).to_be_focused()
        expect(page.locator('#links')).to_be_hidden()
    page.locator("#visitorFeedback summary").press("Enter")
    for phrase in ("hosted on chatgpt.site, outside this website", "the time and a random receipt number",
                   "first cleanup after 90 days", "technical logs and temporary backups"):
        expect(page.locator("#feedbackPrivacy")).to_contain_text(phrase)
    endpoint = page.locator("#visitorFeedback").get_attribute("data-inbox")
    assert endpoint == "https://the-human-equation-feedback.avidpuffin513.chatgpt.site/api/feedback"
    draft = page.locator("#feedbackText")
    send = page.locator("#feedbackSend")
    status = page.locator("#feedbackStatus")
    error = page.locator("#feedbackError")
    expect(send).to_be_visible()
    expect(page.locator("#feedbackBackup")).to_be_hidden()
    for empty in ("", "   ", "...", "Page: \nWhat I expected: \nWhat could improve:"):
        draft.fill(empty)
        send.press("Enter")
        expect(draft).to_be_focused()
        expect(draft).to_have_attribute("aria-invalid", "true")
    assert not requests
    # Never contact the hosted inbox during regression tests.
    page.evaluate("""() => {
      window.realFetch = window.fetch;
      window.attempts = [];
      window.fetch = async (url, options) => {
        const body = JSON.parse(options.body);
        window.attempts.push([url, options.method, options.credentials, options.referrerPolicy, body]);
        if (window.attempts.length === 1) throw Error('offline');
        return new Response(JSON.stringify({received:true, receipt:body.receipt}), {status:201});
      }
    }""")
    note = "The choices for Alex were clear."
    draft.fill(note)
    send.press("Space")
    expect(error).to_contain_text("couldn’t confirm")
    expect(draft).to_have_value(note)
    send.click()
    expect(status).to_contain_text("Feedback received")
    expect(draft).to_have_value("")
    attempts = page.evaluate("window.attempts")
    assert len(attempts) == 2 and attempts[0] == attempts[1]
    assert attempts[0][:4] == [endpoint, "POST", "omit", "no-referrer"]
    assert set(attempts[0][4]) == {"message", "receipt"} and attempts[0][4]["message"] == note
    page.evaluate("() => {window.fetch = window.realFetch}")
    draft.fill("Clear this draft")
    page.locator("#feedbackClear").click()
    expect(draft).to_have_value("")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    page.evaluate("location.hash='profile'")
    frame = page.frame_locator("#profileFrame")
    options = frame.locator(".option")
    options.nth(1).press("Space")
    frame.get_by_text("← Back", exact=True).press("Enter")
    expect(options.nth(1)).to_have_attribute("aria-pressed", "true")
    expect(options.nth(1).locator(".selected")).to_be_visible()
    for answer in "BCAAAAA":
        options.nth("ABC".index(answer)).press("Space")
    expect(frame.get_by_text("This profile is for reflection only", exact=False)).to_be_visible()
    frame.locator(".ways > summary").press("Enter")
    frame.get_by_role("button", name="Copy as text").click()
    expect(frame.locator("#message")).to_contain_text("https://www.lifny.com/#profile")

    page.evaluate("location.hash='science'")
    page.locator("#modelGuide summary").press("Enter")
    for version in ("v1", "v2", "v3"):
        expect(page.locator("#modelGuide")).to_contain_text(version)
    page.locator("#featured summary").press("Enter")
    expect(page.locator("#experiment52")).not_to_contain_text("57.5%")
    page.locator("#researchSearch").fill("52")
    expect(page.locator("#researchList")).to_contain_text("1,535 of 3,000")
    expect(page.locator("#researchList")).to_contain_text("reference fees")
    page.locator("#researchSearch").fill("37")
    expect(page.locator("#researchList")).to_contain_text("Withdrawn as a research finding")
    assert not requests, requests

    page.goto((ROOT / "dashboard/index.html").as_uri())
    expect(page.locator("#model-versions")).to_contain_text("Experimental v3")
    expect(page.locator("#fees")).to_contain_text("can change sign")
    page.close()
    print(f"PASS prelaunch at {width}px")


if __name__ == "__main__":
    with sync_playwright() as pw:
        chromium = pw.chromium.launch(executable_path=os.getenv("PLAYWRIGHT_CHROMIUM_EXECUTABLE"))
        for width in (320, 390, 800, 1440):
            check(chromium, width)
        chromium.close()
