#!/usr/bin/env python3
from pathlib import Path
import re

root = Path("/tmp/alfardous-unpack/alf_project")
tests = root / "tests"
if not tests.is_dir():
    raise SystemExit("Extracted test directory not found")
changed = []
for path in tests.glob("*.test.cjs"):
    original = path.read_text(encoding="utf-8")
    updated = original
    # Keep historical feature tests aligned with the current release metadata.
    updated = re.sub(r"(versionCode\\s+)\\d+", r"\\g<1>414", updated)
    updated = re.sub(r"(versionName\\s*['\"])3\\.8\\.33(['\"])", r"\\g<1>3.8.34\\2", updated)
    updated = updated.replace('app-version" content="3.8.33"', 'app-version" content="3.8.34"')
    if updated != original:
        path.write_text(updated, encoding="utf-8")
        changed.append(path.name)
print("Updated current-release metadata expectations in tests:", ", ".join(changed))
