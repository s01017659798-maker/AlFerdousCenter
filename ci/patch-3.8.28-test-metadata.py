#!/usr/bin/env python3
"""Align legacy regression assertions with the 3.8.30 release metadata."""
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
    # Update only test expectations; the actual app metadata is set separately.
    for old, new in (("3.8.27", "3.8.30"), ("3.8.28", "3.8.30"), ("3.8.29", "3.8.30")):
        updated = updated.replace(f"versionName '{old}'", f"versionName '{new}'")
        escaped_old = old.replace(".", r"\\.")
        escaped_new = new.replace(".", r"\\.")
        updated = updated.replace(f"versionName '{escaped_old}'", f"versionName '{escaped_new}'")
    for old, new in ((407, 410), (408, 410), (409, 410)):
        updated = updated.replace(f"versionCode {old}", f"versionCode {new}")
    if updated != source:
        path.write_text(updated, encoding="utf-8")
        changed.append(path.name)

print("3.8.30 regression metadata alignment complete; updated: " + (", ".join(changed) if changed else "none"))
