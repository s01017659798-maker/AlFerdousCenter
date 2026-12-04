#!/usr/bin/env python3
"""Align plain and regex-escaped release metadata assertions for 3.8.28."""
from pathlib import Path
import os

root = Path(os.environ["PROJECT_ROOT"])
tests = root / "tests"
if not tests.is_dir():
    raise SystemExit("Regression tests directory is missing")

changed = []
for path in sorted(tests.glob("*.test.cjs")):
    source = path.read_text(encoding="utf-8")
    updated = source
    # Plain literal expectations.
    updated = updated.replace("versionName '3.8.27'", "versionName '3.8.28'")
    updated = updated.replace("versionCode 407", "versionCode 408")
    # JavaScript regular expressions store escaped dots in the source text.
    updated = updated.replace(r"versionName '3\.8\.27'", r"versionName '3\.8\.28'")
    updated = updated.replace(r"versionCode 407", r"versionCode 408")
    if updated != source:
        path.write_text(updated, encoding="utf-8")
        changed.append(path.name)

if not changed:
    raise SystemExit("No stale 3.8.27/407 release assertions were found; inspect the test sources")

print("Updated stale release assertions in: " + ", ".join(changed))
