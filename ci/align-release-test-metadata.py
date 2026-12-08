#!/usr/bin/env python3
from pathlib import Path
import re

root = Path("/tmp/alfardous-unpack/alf_project")
tests = root / "tests"
if not tests.is_dir():
    raise SystemExit("Extracted test directory not found")
changed = []
for path in tests.rglob("*"):
    if not path.is_file() or path.suffix not in {".cjs", ".js", ".mjs"}:
        continue
    original = path.read_text(encoding="utf-8")
    updated = original
    for old in [
        "versionCode 415", "versionCode 414", "versionCode 413", "versionCode 412", "versionCode 411", "versionCode 410",
        "3.8.35", "3.8.34", "3.8.33", "3.8.32", "3.8.31", "3.8.30", "3.8.29", "3.8.28", "3.8.27",
        r"3\.8\.35", r"3\.8\.34", r"3\.8\.33", r"3\.8\.32", r"3\.8\.31", r"3\.8\.30", r"3\.8\.29"
    ]:
        new = "versionCode 416" if old.startswith("versionCode") else (r"3\.8\.36" if "\\" in old else "3.8.36")
        updated = updated.replace(old, new)
    updated = re.sub(r"versionCode\s+4\d+", "versionCode 416", updated)
    if updated != original:
        path.write_text(updated, encoding="utf-8")
        changed.append(path.name)

legacy = tests / "legacy-webview-crypto.test.cjs"
if legacy.exists():
    original = legacy.read_text(encoding="utf-8")
    updated = original.replace(
        "assert.doesNotMatch(html,/<script src=\"fflate\\.js\"><\\/script>/);",
        "assert.match(html,/<script src=\"fflate\\.js\"><\\/script>/);"
    )
    updated = updated.replace(
        "legacy WebView has inline fflate DOCX library",
        "legacy WebView loads bundled fflate DOCX library before use"
    )
    if updated != original:
        legacy.write_text(updated, encoding="utf-8")
        changed.append(legacy.name)

print("Aligned release metadata assertions for 3.8.36 / 416:", ", ".join(changed))
