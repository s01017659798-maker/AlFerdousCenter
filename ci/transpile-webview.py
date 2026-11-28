#!/usr/bin/env python3
from pathlib import Path
import os
import re
import subprocess
import sys

root = Path(os.environ["PROJECT_ROOT"])
html_path = root / "app/src/main/assets/index.html"
esbuild = os.environ.get("ESBUILD_BIN", "esbuild")
source = html_path.read_text(encoding="utf-8")

pattern = re.compile(r"(<script\\b(?P<attrs>[^>]*)>)(?P<body>.*?)(</script\\s*>)", re.I | re.S)
matches = list(pattern.finditer(source))
if not matches:
    raise SystemExit("No inline script blocks found in the Android WebView page.")

replacements = []
transformed_count = 0
for match in matches:
    attrs = match.group("attrs") or ""
    body = match.group("body")
    if re.search(r"\\bsrc\\s*=", attrs, re.I):
        continue
    script_type = re.search(r"""\\btype\\s*=\\s*["']([^"']+)["']""", attrs, re.I)
    if script_type and script_type.group(1).lower() not in ("text/javascript", "application/javascript", "module"):
        continue
    if not body.strip():
        continue

    result = subprocess.run(
        [esbuild, "--target=chrome44", "--loader=js", "--charset=utf8", "--legal-comments=none"],
        input=body,
        text=True,
        encoding="utf-8",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if result.returncode:
        sys.stderr.write(result.stderr)
        raise SystemExit(f"Could not transpile inline script block at line {source.count(chr(10), 0, match.start()) + 1}.")

    replacements.append((match.start("body"), match.end("body"), result.stdout))
    transformed_count += 1

for start, end, output in reversed(replacements):
    source = source[:start] + output + source[end:]

if transformed_count == 0:
    raise SystemExit("No executable inline JavaScript was transpiled.")

# Refuse to ship if modern syntax remains in executable inline scripts.
check = re.compile(r"(<script\\b(?P<attrs>[^>]*)>)(?P<body>.*?)(</script\\s*>)", re.I | re.S)
for match in check.finditer(source):
    attrs = match.group("attrs") or ""
    if re.search(r"\\bsrc\\s*=", attrs, re.I):
        continue
    script_type = re.search(r"""\\btype\\s*=\\s*["']([^"']+)["']""", attrs, re.I)
    if script_type and script_type.group(1).lower() not in ("text/javascript", "application/javascript", "module"):
        continue
    body = match.group("body")
    result = subprocess.run(
        [esbuild, "--target=chrome44", "--loader=js", "--charset=utf8", "--legal-comments=none"],
        input=body,
        text=True,
        encoding="utf-8",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if result.returncode:
        sys.stderr.write(result.stderr)
        raise SystemExit("Transpiled inline JavaScript did not pass the Chrome 44 parser check.")

html_path.write_text(source, encoding="utf-8")
print(f"Transpiled {transformed_count} inline JavaScript blocks to Chrome 44-compatible syntax.")
