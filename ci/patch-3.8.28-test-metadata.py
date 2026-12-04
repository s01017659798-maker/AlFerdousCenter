#!/usr/bin/env python3
"""Align release metadata assertions after the 3.8.28 reminder/contact patch."""
from pathlib import Path
import os

root = Path(os.environ["PROJECT_ROOT"])
tests = root / "tests"
if not tests.is_dir():
    raise SystemExit("Regression tests directory is missing")

changed = []
for path in sorted(tests.glob("*.test.cjs")):
    source = path.read_text(encoding="utf-8")
    updated = source.replace("versionName '3.8.27'", "versionName '3.8.28'")
    updated = updated.replace("versionCode 407", "versionCode 408")
    if updated != source:
        path.write_text(updated, encoding="utf-8")
        changed.append(path.name)

if not changed:
    raise SystemExit("No stale 3.8.27/407 release assertions were found; refusing a silent no-op")

print("Updated stale release assertions in: " + ", ".join(changed))
