#!/bin/bash
# Promote a verified package, or reactivate an existing release.
set -euo pipefail
base=${PROFILE_ROOT:-/srv/profile}
port=${PROFILE_PORT:-8100}
id=${1:?release number required}
[[ "$id" =~ ^[1-9][0-9]*$ ]] || exit 2
exec 9>"$base/lock"
flock -n 9 || exit 3
previous=$(readlink -f "$base/current" || true)
release="$base/releases/$id"
archive="$base/packages/$id"
if [[ ! -d "$release" ]]; then
    (cd "$archive" && sha256sum -c release.sha256)
    temp=$(mktemp -d "$base/releases/.prepare.XXXXXX")
    tar -xzf "$archive/release.tar.gz" -C "$temp"
    (cd "$temp" && sha256sum -c --quiet checksums.sha256)
    python3 -m venv "$temp/env"
    "$temp/env/bin/python" -m pip install -q --no-index --find-links="$temp/wheels" -r "$temp/requirements.lock"
    # Console entry points have absolute shebangs. Use the final path for gunicorn.
    sed -i "1c#!$release/env/bin/python" "$temp/env/bin/gunicorn"
    chmod 755 "$temp"
    mv "$temp" "$release"
fi
if [[ -f "$release/checksums.sha256" ]]; then
    (cd "$release" && sha256sum -c --quiet checksums.sha256)
fi
switch() {
    ln -sfn "$1" "$base/next"
    mv -Tf "$base/next" "$base/current"
    touch "$base/refresh"
    # Keep the running shift through site-only releases. Older builds lack AMO.
    if [[ -f "$1/amo/revision" ]]; then
        if ! cmp -s "$base/amo-current/revision" "$1/amo/revision" || ! amo_healthy "$1"; then
            ln -sfn "$1/amo" "$base/amo-next"
            mv -Tf "$base/amo-next" "$base/amo-current"
            touch "$base/amo-refresh"
        fi
    elif [[ -L "$base/amo-current" ]]; then
        unlink "$base/amo-current"
        touch "$base/amo-refresh"
    fi
}
amo_healthy() {
    [[ -f "$1/amo/revision" ]] || return 0
    local url="http://127.0.0.1:${AMO_PORT:-8150}"
    curl -fsS --max-time 2 "$url/ready" -o /dev/null &&
        curl -fsS --max-time 2 "$url/health" | grep -Fq "\"revision\":\"$(cat "$1/amo/revision")\""
}
healthy() {
    for attempt in {1..25}; do
        sleep 1
        if curl -fsS --max-time 3 "http://127.0.0.1:$port/health" | grep -Fq "\"build\":\"$1\"" &&
           curl -fsS --max-time 3 "http://127.0.0.1:$port/" -o /dev/null &&
           amo_healthy "$base/releases/$1"; then
            return 0
        fi
    done
    return 1
}
echo "Activating build $id"
switch "$release"
if healthy "$id"; then
    echo "Serving build $id"
    ln -sfn "$previous" "$base/previous"
    exit 0
fi
if [[ -d "$previous" && "$previous" != "$release" ]]; then
    echo "Restoring $previous"
    switch "$previous"
    healthy "$(basename "$previous")" && echo 'Rollback verified'
fi
exit 1
