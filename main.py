import json
import os
import secrets
from functools import lru_cache
from pathlib import Path
from time import monotonic
from urllib.request import urlopen

from flask import Flask, render_template
from flask_flatpages import FlatPages

from waid import waid
from hundredandfour import planner

app = Flask(__name__)
app.register_blueprint(waid)
app.register_blueprint(planner)
app.config.update(
    SECRET_KEY=os.environ.get("WAID_SESSION_KEY") or secrets.token_hex(32),
    SESSION_COOKIE_NAME="waid",
    SESSION_COOKIE_PATH="/waid",
    SESSION_COOKIE_SECURE=bool(os.environ.get("WAID_SESSION_KEY")),
    SESSION_COOKIE_SAMESITE="Lax",
    MAX_CONTENT_LENGTH=256 * 1024,
    FLATPAGES_ROOT="posts",
    FLATPAGES_EXTENSION=".md",
    FLATPAGES_MARKDOWN_EXTENSIONS=["fenced_code", "tables"],
)
posts = FlatPages(app)
release = Path(app.root_path, "release.json")
metadata = json.loads(release.read_text()) if release.exists() else {
    "build": "local", "projects": {}, "revision": "local"
}
build = metadata["build"]


app.jinja_env.globals["build"] = build


@app.get("/")
@app.get("/projects")
def home():
    listed = [post for post in posts if post.meta.get("listed", True)]
    articles = sorted(listed, key=lambda post: post["order"])
    return render_template("index.html", articles=articles)


@app.get("/projects/<slug>")
def article(slug):
    return render_template("article.html", post=posts.get_or_404(slug))


@lru_cache(maxsize=1)
def hever_embed_url(ten_minute_window):
    # Strava returns 403 when it won't display the activity to signed-out visitors.
    url = "https://strava-embeds.com/activity/20336679614?style=standard"
    try:
        with urlopen(url, timeout=2) as response:
            if response.status == 200 and response.url == url:
                return url
    except OSError:
        pass
    return None


@app.get("/embeds/hever-2026")
def hever_embed():
    return {"url": hever_embed_url(int(monotonic() // 600))}


@app.get("/cv")
@app.get("/about")
def cv():
    return render_template("cv.html")


@app.get("/health")
def health():
    return {"build": build, "revision": metadata["revision"]}


@app.get("/build")
def build_info():
    return render_template("build.html", release=metadata)


if __name__ == "__main__":
    app.run()
