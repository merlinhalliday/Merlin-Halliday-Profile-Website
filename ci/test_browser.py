"""Exercise the assembled site against a disposable task database."""
import os
from pathlib import Path
import sys
from threading import Thread

from flask import send_from_directory
from playwright.sync_api import sync_playwright, expect
from werkzeug.serving import make_server

root = Path("out").resolve()
sys.path.insert(0, str(root / "site"))
os.environ["WAID_DATABASE"] = str(Path("reports/sandbox.sqlite").resolve())
from main import app, build, posts


@app.route("/games/<path:name>")
def games(name):
    return send_from_directory(root / "games", name + "index.html" if name.endswith("/") else name)


def test_release():
    server = make_server("127.0.0.1", 0, app, threaded=True)
    Thread(target=server.serve_forever, daemon=True).start()
    url = "http://127.0.0.1:" + str(server.server_port)
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--disable-dev-shm-usage"])
        page = browser.new_page()
        # Keep third-party availability independent of our release checks.
        page.route("https://www.instagram.com/**", lambda route: route.fulfill(body="Instagram"))
        page.route("**/embeds/hever-2026", lambda route: route.fulfill(json={"url": None}))
        page.route("**/observatory/", lambda route: route.fulfill(body="Candle Observatory"))
        page.set_default_timeout(6000)
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
        try:
            page.goto(url)
            with app.app_context():
                paths = ["/projects/" + post.path for post in posts]
                listed = ["/projects/" + post.path for post in posts if post.meta.get("listed", True)]
            cards = page.locator(".card").evaluate_all("links => links.map(link => link.pathname)")
            assert sorted(cards) == sorted(listed)
            assert page.evaluate("[...document.images].every(i=>i.naturalWidth)")
            for path in paths:
                link = url + path
                page.goto(link)
                for w in (320, 375, 1280):
                    page.set_viewport_size({"width":w,"height":840})
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), link
                if page.locator("figure[data-flow]").count():
                    page.locator(".next").click()
                    expect(page.locator(".steps span")).to_contain_text("2 /")
                    if link.endswith("/mars"):
                        trace = page.get_by_role("button", name="Trace parents")
                        trace.click()
                        expect(page.locator(".readout strong")).to_contain_text("moves 10")
                        page.locator(".change").click()
                        trace.click()
                        expect(page.locator(".readout strong")).to_contain_text("moves 6")
                if link.endswith("/open-water-swimming"):
                    expect(page.locator(".hever-result a")).to_have_attribute(
                        "href", "https://www.strava.com/activities/20336679614")
                    expect(page.locator(".hever-result iframe")).to_have_count(0)
                    expect(page.locator(".swim-post iframe")).to_have_attribute(
                        "src", "https://www.instagram.com/p/Db2rctnjHlz/embed/")
                if link.endswith("/amo"):
                    expect(page.get_by_role("link", name="Open AMO")).to_have_attribute("href", "/amo/")
                    assert page.locator("article img.cover").evaluate("img => img.naturalWidth > 0")
                    expect(page.locator("article")).to_contain_text("twenty-minute shift")
                if link.endswith("/outpost"):
                    routes = page.locator("#outpost-routes")
                    expect(routes.locator("span")).to_have_text(["Arrived in 65", "40 steps left"])
                    routes.get_by_role("button", name="Finish").click()
                    expect(routes.locator("span").last).to_have_text("Arrived in 105")
                    page.get_by_role("button", name="Next building phase").click()
                    expect(page.locator("#outpost-eras output")).to_have_text("Phase 2 of 5")
                if link.endswith("/runner"):
                    expect(page.locator("iframe.observatory")).to_have_attribute("src", "/observatory/")
                if page.locator("iframe[src^='/games/']").count():
                    frame = page.frame_locator("iframe[src^='/games/']")
                    expect(frame.locator("canvas")).to_be_visible()
                    if link.endswith("/voyage"):
                        frame.locator("#world").select_option("land")
                        frame.locator("button").click()
                        expect(frame.locator("output")).to_contain_text("Walking")
                        frame.locator("#world").select_option("sea")
                        frame.locator("button").click()
                        expect(frame.locator("output")).to_contain_text("Sailing")
                    if link.endswith("/pipes"):
                        frame.locator("#step").click()
                        expect(frame.locator("#pause")).to_have_text("Resume")
            page.goto(url + "/build")
            expect(page.locator("h1")).to_have_text("Build " + build)
            assert page.locator('a[href*="/commit/"]').count() == 7
            expect(page.locator("tr", has_text="AMO")).to_contain_text("private")
            page.goto(url + "/104/")
            assert page.evaluate("[...document.querySelectorAll('#planner .brand img')].every(i => i.naturalWidth)")
            for w,h in [(1440,900), (1280,800), (768,1024), (667,375), (390,844), (320,568)]:
                page.set_viewport_size({"width":w, "height":h})
                page.evaluate("new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))")
                assert page.locator(".pair").count() in (52,53)
                assert page.evaluate("calendar.offsetHeight <= space.clientHeight && document.body.scrollWidth <= innerWidth")
                assert page.evaluate("""[...calendar.querySelectorAll('.block')].every(b => {
                    const date = b.parentNode.querySelector('time')
                    return !b.textContent || b.offsetTop + b.offsetHeight - parseFloat(getComputedStyle(b).lineHeight)
                        >= date.offsetTop + date.offsetHeight
                })""")
            assert page.evaluate("""[...document.querySelectorAll('.day.busy')].every(day => {
                const bands = [...day.querySelectorAll('.block')]
                const total = bands.reduce((sum, band) => sum + parseFloat(band.style.height), 0)
                return Math.abs(total - 100) < 0.01
            })""")
            page.click("#filter")
            page.locator("#choices input").first.check()
            page.locator("#choices input").last.check()
            page.click("#applyFilter")
            expect(page.locator(".available").first).to_be_visible()
            expect(page.locator(".unavailable").first).to_be_visible()
            assert page.locator(".available, .unavailable").count() == page.locator(".day").count()
            assert page.evaluate("calendar.offsetHeight <= space.clientHeight && document.body.scrollWidth <= innerWidth")
            page.click("#previous")
            page.click("#account")
            page.fill("#email", "weekends@example.org")
            page.click("#loginForm button")
            expect(page.locator("#people")).to_be_visible()
            year, weekday, day = page.evaluate("() => {const d = new Date(); return [d.getFullYear(), d.getDay(), d.getDate()]}")
            expect(page.locator("#year")).to_have_text(str(year))
            if weekday in (0, 6):
                expect(page.locator(".day.today time")).to_have_text(str(day))
            page.click("#people")
            expect(page.locator("#sharing")).to_be_visible()
            page.click("#back")
            expect(page.locator("#owner")).to_have_text("My year")
            page.locator(".day").first.click()
            page.select_option("#endDay", index=1)
            page.check("#allDay")
            page.fill("#title", "Camping")
            page.click("#save")
            expect(page.locator(".day.busy")).to_have_count(2)
            page.locator(".day").nth(1).click()
            page.fill("#title", "Reading")
            page.fill("#start", "14:00")
            page.fill("#end", "15:00")
            page.click("#save")
            expect(page.locator(".block")).to_have_count(3)
            assert page.locator(".block").evaluate_all("bands => bands.map(b => parseFloat(b.style.height))") == [100,4,96]
            # Both halves open the same record. An overlapping plan stays separate.
            page.locator(".day").nth(1).click()
            page.locator(".editLabel").nth(1).click()
            expect(page.locator("#title")).to_have_value("Camping")
            page.fill("#title", "Discard me")
            page.click("#cancelEdit")
            page.locator("button.event").first.press("Enter")
            expect(page.locator("#title")).to_have_value("Camping")
            page.fill("#title", "Sam's camping trip")
            page.click("#save")
            expect(page.locator("#weekend")).not_to_be_visible()
            page.reload()
            page.locator(".day").first.click()
            expect(page.locator("button.event b")).to_have_text(["Sam's camping trip", "Sam's camping trip", "Reading"])
            page.set_viewport_size({"width":1280,"height":840})
            page.goto(url + "/waid/")
            page.fill("input[type=email]", "qa@example.org")
            page.press("input[type=email]", "Enter")
            for name in ("Report", "Investigation"):
                page.fill("#editor input:first-child", name)
                page.click("#editor .primary")
            page.click("#timer")
            expect(page.locator("#time")).not_to_have_text("00:00:00")
            page.get_by_label("Prioritise Investigation").click()
            expect(page.locator("#focus")).to_have_text("Investigation")
            with page.expect_response(lambda r: r.url.endswith("/tasks") and r.request.method=="PUT"):
                page.click("#timer")
            page.evaluate("saving")
            page.reload()
            expect(page.locator("#focus")).to_have_text("Investigation")
            assert not errors, errors
        except Exception:
            page.screenshot(path="reports/browser-failure.png")
            raise
        finally:
            browser.close()
            server.shutdown()
