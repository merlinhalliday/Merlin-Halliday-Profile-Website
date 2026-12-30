"""Run intentional failures against a temporary copy. Never use the production link."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
from time import monotonic

from flask import Flask, abort
from werkzeug.serving import make_server


def expect_failure(name, cmd, evidence, **kwargs):
    started = monotonic()
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, **kwargs)
    Path("reports/" + name + ".log").write_text(result.stdout)
    if not result.returncode or evidence not in result.stdout:
        raise RuntimeError(f"Unexpected result for {name}: {result.stdout[-650:]}")
    print(f"{name}: expected failure verified in {monotonic() - started:.1f}s", flush=True)


def rollback(base, game_failure=False):
    # Simulate a failed service against the real switch and recovery script.
    app = Flask(__name__)
    for number in ["1", "2"]:
        (base / "releases" / number).mkdir(parents=True)
    # A healthy Flask revision must still roll back when the new game cannot start.
    if game_failure:
        candidate = base / "releases/2/amo"
        candidate.mkdir()
        (candidate / "revision").write_text("a" * 40)
    current = base / "current"
    current.symlink_to(base / "releases/1")

    @app.get("/health")
    @app.get("/")
    def health():
        if not game_failure and current.resolve().name == "2":
            abort(503)
        return {"build": current.resolve().name}

    @app.get("/ready")
    def unavailable():
        abort(503)

    server = make_server("127.0.0.1", 0, app)
    Thread(target=server.serve_forever, daemon=True).start()
    env = dict(os.environ, PROFILE_ROOT=str(base), PROFILE_PORT=str(server.server_port),
               AMO_PORT=str(server.server_port))
    try:
        name = "amo-rollback" if game_failure else "rollback"
        expect_failure(name, ["bash", "release.sh", "2"], "Rollback verified", env=env)
        assert current.resolve() == base / "releases/1"
        assert not (base / "amo-current").is_symlink()
    finally:
        server.shutdown()


with TemporaryDirectory() as temp:
    base = Path(temp)
    shutil.copytree("out", base / "out")
    missing = base / "out/games/voyage/ship.png"
    missing.unlink()
    shutil.copytree("work/mars", base / "out/games/mars", ignore=shutil.ignore_patterns(".git"))
    env = dict(os.environ, PYTHONPATH=str(base / "out/site"))
    expect_failure("sprite", [sys.executable, "-P", str(Path("check_release.py").resolve())],
                   "voyage/ship.png", cwd=base / "out", env=env)
    game = base / "out/games/voyage/game.js"
    game.write_text(game.read_text().replace("world = generate(mode,", "world = generate('sea',"))
    shutil.copy("out/games/voyage/ship.png", missing)
    (base / "reports").mkdir()
    expect_failure("controls", [sys.executable, "-m", "pytest", "-q", str(Path("ci/test_browser.py").resolve())],
                   "Walking", cwd=base)
    rollback(base)
    rollback(base / "game", game_failure=True)
