"""Offer one PR per project. Never merge, force-push or run project code."""
import json
from pathlib import Path
import subprocess
from urllib.request import urlopen


def fetch(path):
    with urlopen("https://api.github.com/repos/" + path, timeout=15) as response:
        return json.load(response)


def run(*args):
    return subprocess.check_output(args, text=True).strip()


manifest = Path("projects.json")
projects = json.loads(manifest.read_text())
run("git", "config", "user.name", "github-actions[bot]")
run("git", "config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")
for name, project in projects.items():
    if name == "amo":  # Private artifacts are paired with their digest by stage_amo.ps1.
        continue
    repo = project["repository"]
    head = fetch(repo + "/commits/main")["sha"]
    if head == project["commit"]:
        continue
    runs = fetch(repo + "/actions/workflows/test.yml/runs?branch=main&event=push&per_page=1")["workflow_runs"]
    if not runs or runs[0]["head_sha"] != head or runs[0]["conclusion"] != "success":
        continue
    branch = "update/" + name + "-" + head[:12]
    existing = run("gh", "pr", "list", "--state", "all", "--head", branch, "--json", "number")
    if json.loads(existing):
        continue
    branches = json.loads(run("gh", "pr", "list", "--state", "open", "--json", "headRefName"))
    if any(pr["headRefName"].startswith("update/" + name + "-") for pr in branches):
        continue
    run("git", "switch", "main")
    run("git", "switch", "-c", branch)
    update = json.loads(manifest.read_text())
    update[name]["commit"] = head
    manifest.write_text(json.dumps(update, indent=2) + "\n")
    title = f"Update {name} to {head[:12]}"
    run("git", "commit", "-am", title)
    run("git", "push", "origin", branch)
    diff = f"https://github.com/{repo}/compare/{project['commit']}...{head}"
    print(run("gh", "pr", "create", "--base", "main", "--head", branch, "--title", title,
              "--body", f"Project tests passed. [Review the changes]({diff}) and check integration before merging."))
