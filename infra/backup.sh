#!/bin/bash
set -euo pipefail
umask 077
cd /
dest=/var/backups/merlin
mkdir -p "$dest"
temp=$(mktemp -d)
trap 'rm -f "$temp/tasks.sqlite" "$temp/104.sqlite"; rmdir "$temp"' EXIT
python3 - "$temp" <<'PY'
import sqlite3, sys
from pathlib import Path
from contextlib import closing
for name in ["tasks.sqlite", "104.sqlite"]:
    source = Path("/var/lib/waid") / name
    if name == "104.sqlite" and not source.exists():
        continue
    with closing(sqlite3.connect(f"file:{source}?mode=ro", uri=True)) as live:
        with closing(sqlite3.connect(Path(sys.argv[1])/name)) as db:
            live.backup(db)
            assert db.execute('pragma integrity_check').fetchone() == ('ok',)
PY
name="$dest/$(date -u +%F-%H%M%S).tar.gz.age"
databases=(tasks.sqlite)
if [[ -f "$temp/104.sqlite" ]]; then databases+=(104.sqlite); fi
tar czf - -C "$temp" "${databases[@]}" -C / srv/profile-private etc/waid.env etc/caddy/Caddyfile etc/systemd/system/profile* etc/systemd/system/jenkins.service var/lib/jenkins/config.xml var/lib/jenkins/jobs/*/config.xml | age -R /etc/profile-backup.pub > "$name.part"
mv "$name.part" "$name"
ln -sfn "$name" "$dest/latest.age"
find "$dest" -maxdepth 1 -type f -name '*.tar.gz.age' -mtime +14 -delete
