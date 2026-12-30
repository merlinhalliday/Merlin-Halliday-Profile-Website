"""Run from a clean checkout. The output is disposable, the inputs are not."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tarfile

from render_cv import render_cv

projects = json.loads(Path("projects.json").read_text())
work = Path("work")
out = Path("out")
site = out / "site"
games = out / "games"


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def checkout():
    if set(projects) != {"mars", "start", "pipes", "voyage", "waid", "hundredandfour", "amo"}:
        raise ValueError("Unexpected project list")
    work.mkdir(exist_ok=True)
    for slug, project in projects.items():
        repo, commit = project["repository"], project["commit"]
        if not re.fullmatch("merlinhalliday/[a-zA-Z0-9_-]+", repo) or not re.fullmatch("[a-f0-9]{40}", commit):
            raise ValueError(slug)
        # AMO is built by its private push workflow. No GitHub credentials on the agent.
        if slug == "amo":
            if repo != "merlinhalliday/AMO" or not re.fullmatch("[a-f0-9]{64}", project["sha256"]):
                raise ValueError("Invalid AMO pin")
            continue
        dest = work / slug
        git("init", "-q", str(dest))
        git("-C", str(dest), "fetch", "--quiet", "--depth=1", "https://github.com/" + repo + ".git", commit)
        git("-C", str(dest), "checkout", "--quiet", "--detach", commit)
        if git("-C", str(dest), "rev-parse", "HEAD") != commit:
            raise ValueError("Wrong revision for " + slug)
        print(repo, commit)


def unpack_amo(private):
    pin = projects["amo"]
    package = private / "amo" / (pin["sha256"] + ".tar.gz")
    with package.open("rb") as source:
        if sha256(source.read()).hexdigest() != pin["sha256"]:
            raise ValueError("AMO package checksum mismatch")
        source.seek(0)
        with tarfile.open(fileobj=source, mode="r:gz") as archive:
            archive.extractall(out / "amo", filter="data")
    if (out / "amo/revision").read_text().strip() != pin["commit"]:
        raise ValueError("AMO revision mismatch")
    if not os.access(out / "amo/AMO", os.X_OK) or not (out / "amo/wwwroot/index.html").is_file():
        raise ValueError("Incomplete AMO server or client")


def assemble(private):
    site.mkdir(parents=True)
    games.mkdir()
    for folder in ["templates", "posts", "static"]:
        shutil.copytree(folder, site / folder, ignore=shutil.ignore_patterns(
            "lift.jpg", "cv.html", "hever.webp", "hockey.webp", "freedive.webp", "*.pdf"))
    shutil.copy("main.py", site)
    shutil.copy("requirements.lock", out)
    for slug in projects:
        if slug == "amo":
            if private:
                unpack_amo(private)
            continue
        dest = site / slug if slug in {"waid", "hundredandfour"} else games / slug
        shutil.copytree(work / slug, dest, ignore=shutil.ignore_patterns(
            ".git*", "__pycache__", ".pytest_cache", "*.sqlite*", "test*.*", "demo.py"))
    if private:
        subprocess.run(["sha256sum", "--check", "media.sha256"], cwd=private, check=True)
        source = (private / "cv.md").read_text(encoding="utf-8-sig")
        for cover in ["hever", "freedive", "hockey"]:
            shutil.copy(private / "static" / (cover + ".webp"), site / "static")
    else:
        # Public checks never receive personal files.
        source = "Sample role\n\n# Example candidate\n\n## Experience\n\nSample project."
        for cover in ["hever", "freedive", "hockey"]:
            shutil.copy(site / "static/voyage.webp", site / "static" / (cover + ".webp"))
    render_cv(source, site)
    revision = git("rev-parse", "HEAD")
    metadata = dict(build=os.getenv("BUILD_NUMBER", "preview"), revision=revision,
                    projects=projects, created=datetime.now(timezone.utc).strftime("%d %b %Y %H:%M UTC"),
                    site=dict(repository="merlinhalliday/Merlin-Halliday-Profile-Website", commit=revision),
                    python=platform.python_version(), flask=version("Flask"))
    (site / "release.json").write_text(json.dumps(metadata, indent=2))
    env = dict(os.environ, PYTHONPATH=str(site.resolve()), PYTHONDONTWRITEBYTECODE="1")
    subprocess.run([sys.executable, "-P", "../check_release.py"], cwd=out, env=env, check=True)


def package():
    with (out / "checksums.sha256").open("w") as manifest:
        for file in sorted(out.rglob("*")):
            if file.is_file() and file.name != "checksums.sha256":
                print(sha256(file.read_bytes()).hexdigest(), " " + file.relative_to(out).as_posix(), file=manifest)
    shutil.make_archive("release", "gztar", out)
    Path("release.sha256").write_text(sha256(Path("release.tar.gz").read_bytes()).hexdigest() + "  release.tar.gz\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["checkout", "assemble", "package"])
    parser.add_argument("--private", type=Path)
    args = parser.parse_args()
    if args.stage == "checkout":
        checkout()
    elif args.stage == "assemble":
        assemble(args.private)
    else:
        package()
