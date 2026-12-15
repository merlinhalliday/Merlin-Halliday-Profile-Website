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


def rollback(base):
    # Simulate a failed service against the real switch and recovery script.
    app = Flask(__name__)
    for number in ["1", "2"]:
        (base / "releases" / number).mkdir(parents=True)
    current = base / "current"
    current.symlink_to(base / "releases/1")

    @app.get("/health")
    @app.get("/")
    def health():
        if current.resolve().name == "2":
            abort(503)
        return {"build": "1"}

    server = make_server("127.0.0.1", 0, app)
    Thread(target=server.serve_forever, daemon=True).start()
    env = dict(os.environ, PROFILE_ROOT=str(base), PROFILE_PORT=str(server.server_port))
    try:
        expect_failure("rollback", ["bash", "release.sh", "2"], "Rollback verified", env=env)
        assert current.resolve() == base / "releases/1"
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
