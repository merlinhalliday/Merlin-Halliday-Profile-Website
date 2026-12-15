#!/bin/bash
set -euo pipefail
umask 077
cd /
dest=/var/backups/merlin
mkdir -p "$dest"
temp=$(mktemp -d)
trap 'rm -f "$temp/tasks.sqlite"; rmdir "$temp"' EXIT
python3 - "$temp/tasks.sqlite" <<'PY'
import sqlite3, sys
db = sqlite3.connect(sys.argv[1])
sqlite3.connect('file:/var/lib/waid/tasks.sqlite?mode=ro', uri=True).backup(db)
assert db.execute('pragma integrity_check').fetchone() == ('ok',)
PY
name="$dest/$(date -u +%F-%H%M%S).tar.gz.age"
tar czf - -C "$temp" tasks.sqlite -C / srv/profile-private etc/waid.env etc/caddy/Caddyfile etc/systemd/system/profile* etc/systemd/system/jenkins.service var/lib/jenkins/config.xml var/lib/jenkins/jobs/*/config.xml | age -R /etc/profile-backup.pub > "$name.part"
mv "$name.part" "$name"
ln -sfn "$name" "$dest/latest.age"
find "$dest" -maxdepth 1 -type f -name '*.tar.gz.age' -mtime +14 -delete
