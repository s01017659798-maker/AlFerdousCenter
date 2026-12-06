#!/usr/bin/env python3
"""Align legacy regression assertions without mutating app release metadata."""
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
    # Normalize only legacy test expectations. Release metadata is owned by
    # the dedicated 3.8.30 workflow step and must not be changed here.
    updated = updated.replace("versionName '3.8.27'", "versionName '3.8.29'")
    updated = updated.replace("versionCode 407", "versionCode 409")
    updated = updated.replace(r"versionName '3\\.8\\.27'", r"versionName '3\\.8\\.29'")
    updated = updated.replace(r"versionCode 407", r"versionCode 409")
    updated = updated.replace("versionName '3.8.28'", "versionName '3.8.29'")
    updated = updated.replace("versionCode 408", "versionCode 409")
    updated = updated.replace(r"versionName '3\\.8\\.28'", r"versionName '3\\.8\\.29'")
    updated = updated.replace(r"versionCode 408", r"versionCode 409")
    if updated != source:
        path.write_text(updated, encoding="utf-8")
        changed.append(path.name)

print("Legacy regression alignment complete; updated: " + (", ".join(changed) if changed else "none"))
