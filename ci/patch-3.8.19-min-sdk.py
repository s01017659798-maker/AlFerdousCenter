from pathlib import Path
import os, re, sys

root = Path(os.environ["PROJECT_ROOT"])
gradle = root / "app" / "build.gradle"
if not gradle.is_file():
    raise SystemExit(f"App Gradle file not found: {gradle}")
source = gradle.read_text()
patterns = [
    re.compile(r"(\bminSdkVersion\s+)(\d+)"),
    re.compile(r"(\bminSdkVersion\s*=\s*)(\d+)"),
    re.compile(r"(\bminSdk\s*=\s*)(\d+)"),
]
matches = []
for pattern in patterns:
    matches.extend(list(pattern.finditer(source)))
if not matches:
    raise SystemExit("Could not find a numeric minSdk setting; refusing to guess or alter the wrong Gradle value.")
old_values = sorted({int(m.group(2)) for m in matches})
if any(v < 23 for v in old_values):
    print(f"Minimum SDK already below Android 6.0/API 23: {old_values}")
else:
    for pattern in patterns:
        source = pattern.sub(lambda m: m.group(1) + "23" if int(m.group(2)) > 23 else m.group(0), source)
    gradle.write_text(source)
    print(f"Lowered app minSdk from {old_values} to API 23 (Android 6.0).")
check = gradle.read_text()
remaining = []
for pattern in patterns:
    remaining.extend(int(m.group(2)) for m in pattern.finditer(check))
if not remaining or min(remaining) > 23:
    raise SystemExit(f"minSdk verification failed: {remaining}")
print(f"Verified app minSdk setting(s): {remaining}")
