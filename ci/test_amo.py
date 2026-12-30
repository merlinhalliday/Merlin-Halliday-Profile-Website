"""Jenkins runs the real private Linux package on an isolated port before archiving."""
import json
import os
from pathlib import Path
import subprocess
from time import sleep
from urllib.error import URLError
from urllib.request import urlopen

from playwright.sync_api import sync_playwright, expect


def verify():
    url = "http://127.0.0.1:18150"
    revision = json.loads(Path("projects.json").read_text())["amo"]["commit"]
    env = dict(os.environ, AMO_ORIGIN=url, AMO_LISTEN=url, AMO_FIXTURE="0")
    with subprocess.Popen(["./AMO"], cwd="out/amo", env=env) as server:
        try:
            for _ in range(60):
                if server.poll() is not None:
                    raise RuntimeError("AMO exited before readiness")
                try:
                    with urlopen(url + "/ready", timeout=2):
                        break
                except URLError:
                    sleep(0.25)
            else:
                raise TimeoutError("AMO did not become ready")
            with urlopen(url + "/health", timeout=2) as response:
                assert json.load(response)["revision"] == revision
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(args=["--enable-unsafe-swiftshader"])
                page = browser.new_page()
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.goto(url)
                expect(page.locator("#overlay")).to_be_hidden(timeout=15000)
                expect(page.locator("#world canvas")).to_be_visible()
                page.keyboard.press("m")
                expect(page.locator("#plan")).to_be_visible()
                page.keyboard.press("Escape")
                page.keyboard.press("Enter")
                page.locator("#msg").fill("Beta shift check")
                page.keyboard.press("Enter")
                expect(page.locator("#log")).to_contain_text("Beta shift check")
                assert not errors, errors
                browser.close()
        finally:
            server.terminate()
            try:
                server.wait(timeout=8)
            except subprocess.TimeoutExpired:
                server.kill()


if __name__ == "__main__":
    verify()
