"""Windows scheduled task. Store only encrypted files outside the VPS."""
from datetime import date
from pathlib import Path
from hashlib import sha256
import subprocess
import sys

ssh = Path.home() / ".ssh"
host = (ssh / "profile-backup-host").read_text().strip()
destination = Path(sys.argv[1])
destination.mkdir(parents=True, exist_ok=True)
target = destination / f"profile-{date.today()}.tar.gz.age"
partial = target.with_suffix(".part")
options = ["-o", "BatchMode=yes", "-o", "ConnectTimeout=15", "-i", ssh / "merlin-vps"]
source = "/var/backups/merlin/latest.age"
digest = subprocess.check_output(["ssh", *options, host, "sha256sum", source], text=True).split()[0]
subprocess.run(["scp", "-q", *options, f"{host}:{source}", partial], check=True)
if sha256(partial.read_bytes()).hexdigest() != digest:
    raise ValueError("Snapshot checksum mismatch")
partial.replace(target)
