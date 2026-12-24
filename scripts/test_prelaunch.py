"""Offline checks for public beta review. No issues or feedback are submitted."""
import os
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def check(browser, width):
    page = browser.new_page(offline=True, viewport={"width": width, "height": 844})
    page.set_default_timeout(5000)
    requests = []
    page.on("request", lambda r: requests.append(r.url) if r.url.startswith("http") else None)
    page.goto((ROOT / "beta/index.html").as_uri())
    expect(page.locator(".landscape .wrap")).to_have_css("background-color", "rgb(24, 60, 52)")
    page.locator("#visitorFeedback summary").press("Enter")
    expect(page.locator("#feedbackPrivacy")).to_contain_text("will be public")
    link = page.locator("#visitorFeedback a")
    target = urlsplit(link.get_attribute("href"))
    assert (target.scheme, target.netloc, target.path) == (
        "https", "github.com", "/VINCEBRAGA/the-human-equation/issues/new")
    assert "noreferrer" in link.get_attribute("rel")
    assert target.query == "template=beta-feedback.yml" and not target.fragment
    draft = page.locator("#feedbackText")
    copy = page.locator("#feedbackCopy")
    status = page.locator("#feedbackStatus")
    expect(link).to_be_hidden()
    page.evaluate("""() => {
        window.writes = [];
        Object.defineProperty(navigator, 'clipboard', {configurable: true,
          value: {writeText: async text => window.writes.push(text)}});
    }""")
    for empty in ("", "   ", "...", "Page: \nWhat I expected: \nWhat could improve:"):
        draft.fill(empty)
        copy.press("Enter")
        expect(draft).to_be_focused()
        expect(draft).to_have_attribute("aria-invalid", "true")
        expect(link).to_be_hidden()
    assert page.evaluate("window.writes") == []
    note = "My Story was easy to find."
    draft.fill(note)
    copy.press("Space")
    expect(status).to_contain_text("Nothing has been posted")
    expect(link).to_be_visible()
    assert link.get_attribute("href") == target.geturl()
    assert page.evaluate("window.writes") == [note]
    page.locator("#feedbackSelect").click()
    assert draft.evaluate("el => el.selectionStart === 0 && el.selectionEnd === el.value.length")
    draft.fill("I used the Back button.")
    expect(link).to_be_hidden()
    page.evaluate("navigator.clipboard.writeText = () => Promise.reject(new Error('denied'))")
    copy.click()
    expect(status).to_contain_text("Automatic copying is unavailable")
    expect(draft).to_be_focused()
    expect(link).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.locator("#feedbackClear").click()
    expect(draft).to_have_value("")
    expect(link).to_be_hidden()
    expect(page.locator("#feedbackSelect")).to_be_hidden()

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

    page.evaluate("location.hash='science'")
    page.locator("#modelGuide summary").press("Enter")
    for version in ("v1", "v2", "v3"):
        expect(page.locator("#modelGuide")).to_contain_text(version)
    page.locator("#featured summary").press("Enter")
    expect(page.locator("#experiment52")).not_to_contain_text("57.5%")
    page.locator("#researchSearch").fill("52")
    expect(page.locator("#researchList")).to_contain_text("Standard fees (1×)")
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
