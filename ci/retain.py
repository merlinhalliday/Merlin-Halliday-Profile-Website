"""Only prune numbered packages managed by this pipeline."""
from pathlib import Path
import shutil

base = Path('/srv/profile')
keep = {(base / link).resolve().name for link in ('current', 'previous')}
# Unrelated deployments keep the existing AMO process and its files.
keep.add((base / "amo-current").resolve().parent.name)
packages = [p for p in (base / 'packages').iterdir() if p.name.isdigit() and p.is_dir()]
for package in sorted(packages, key=lambda p: int(p.name), reverse=True)[10:]:
    if package.name in keep:
        continue
    release = base / 'releases' / package.name
    if release.is_dir():
        shutil.rmtree(release)
    shutil.rmtree(package)
