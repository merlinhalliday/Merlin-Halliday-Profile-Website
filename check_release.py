"""Run from a staged release, with site/ and games/ alongside each other."""
from pathlib import Path
import shutil
from zipfile import ZipFile

from main import app, build, posts

games = Path("games")
source = games / "mars"
compile((source / "Mars_Escape.py").read_bytes(), "Mars_Escape.py", "exec")
archive = shutil.make_archive(str(source), "zip", source)
with ZipFile(archive) as package:
    for required in ("Mars_Escape.py", "requirements.txt", "data/player.png"):
        package.getinfo(required)
    assert package.testzip() is None
shutil.rmtree(source)

for name in ("pipes/pipes.png", "pipes/pipe_data.json", "voyage/ship.png",
             "voyage/player.png", "voyage/terrain.png", "voyage/lookup.json", "pipes/experiments.css",
             "voyage/experiments.css",
             "start/assets/starfield.jpg", "start/assets/mask.png", "start/assets/cannon.png",
             "start/assets/bomb.png", "start/assets/bullet.png", "start/assets/flares.png",
             "start/assets/flares.json"):
    assert (games / name).stat().st_size > 0, name

app.testing = True
client = app.test_client()
assert not Path("site/static/cv.md").exists()
assert b"/static/Merlin-Halliday-CV.pdf" in client.get("/cv").data
assert client.get("/static/Merlin-Halliday-CV.pdf").data.startswith(b"%PDF-")
with app.app_context():
    for path in ["/", "/cv", "/projects", "/about", "/build", "/waid/", "/waid/assets/app.js",
                 "/104/", "/104/friends/", "/104/assets/year.js", "/104/assets/year.css"]:
        assert client.get(path).status_code == 200, path
    for post in posts:
        assert client.get("/projects/" + post.path).status_code == 200
        if "data-flow=" in post.html:
            assert client.get("/static/flow.js").status_code == 200
        assert Path("site/static", post["cover"] + "." + post.meta.get("format", "webp")).is_file()
        if post.path == "amo":
            assert post["app"] == "/amo/"
            assert b'href="/amo/"' in client.get("/projects/amo").data
        if "play" in post.meta:
            for filename in ("index.html", "game.js", "phaser.min.js"):
                assert (games / post["play"] / filename).is_file()
            # Give each release fresh URLs at the CDN, including standalone game pages.
            page = games / post["play"] / "index.html"
            markup = page.read_text()
            for asset in ("game.js", "experiments.css", "phaser.min.js"):
                markup = markup.replace(asset + '"', f'{asset}?v={build}"')
            page.write_text(markup)
        if "download" in post.meta:
            assert (games / (post["download"] + ".zip")).is_file()
