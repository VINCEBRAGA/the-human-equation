"""Verify that Prototype 06.5 opens the original research dashboard."""
import os
import shutil
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import expect, sync_playwright

REPO = Path(__file__).resolve().parents[1]
PREFIX = "/the-human-equation/"
ROUTES = {
    "production/index.html": "index.html",
    "beta/index.html": "beta/index.html",
    "dashboard/index.html": "research/index.html",
    "research-beta/index.html": "research-beta/index.html",
}
VIEWPORTS = [(375, 812), (768, 1024), (1440, 900)]


def main():
    with TemporaryDirectory() as directory:
        for source, route in ROUTES.items():
            destination = Path(directory) / PREFIX.strip("/") / route
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPO / source, destination)

        handler = partial(SimpleHTTPRequestHandler, directory=directory)
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            root = f"http://127.0.0.1:{server.server_port}{PREFIX}"
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                with sync_playwright() as playwright:
                    browser = playwright.chromium.launch(
                        executable_path=os.getenv("PLAYWRIGHT_CHROMIUM_EXECUTABLE")
                    )
                    for width, height in VIEWPORTS:
                        page = browser.new_page(viewport={"width": width, "height": height})
                        page.goto(root + "research-beta/")
                        page.get_by_role("link", name="Research", exact=True).click()
                        dashboard = page.get_by_role("link", name="Open full research dashboard")
                        expect(dashboard).to_have_attribute("href", PREFIX + "research/")
                        dashboard.click()
                        expect(page).to_have_url(root + "research/")
                        expect(page.get_by_role("searchbox", name="Search experiments")).to_be_visible()
                        page.close()
                        print(f"PASS: research beta dashboard link at {width} × {height}")
                    browser.close()
            finally:
                server.shutdown()
                thread.join()


if __name__ == "__main__":
    main()
