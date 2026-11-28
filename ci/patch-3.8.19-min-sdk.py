from pathlib import Path
import os, re

root = Path(os.environ["PROJECT_ROOT"])
gradle = root / "app" / "build.gradle"
if not gradle.is_file():
    raise SystemExit(f"App Gradle file not found: {gradle}")

source = gradle.read_text(encoding="utf-8")
# Match the actual Groovy DSL syntax, including numeric and variable declarations.
pattern = re.compile(r"(?m)^(\s*)(?:minSdkVersion|minSdk)\s*(?:=\s*)?[^\r\n]+$")
matches = list(pattern.finditer(source))
if len(matches) > 1:
    raise SystemExit(f"Found {len(matches)} minimum SDK declarations; refusing an ambiguous rewrite.")

if matches:
    source = pattern.sub(lambda m: m.group(1) + "minSdkVersion 23", source, count=1)
else:
    default_config = re.search(r"(?m)^(\s*)defaultConfig\s*\{", source)
    if not default_config:
        raise SystemExit("No defaultConfig block found; refusing to guess where to add minSdkVersion.")
    indent = default_config.group(1) + "    "
    insert_at = default_config.end()
    source = source[:insert_at] + "\n" + indent + "minSdkVersion 23" + source[insert_at:]

gradle.write_text(source, encoding="utf-8")
verified = re.findall(r"(?m)^\s*minSdkVersion\s+23\s*(?:\n|$)", gradle.read_text(encoding="utf-8"))
if len(verified) != 1:
    raise SystemExit(f"Expected exactly one minSdkVersion 23 declaration; found {len(verified)}.")

# Guard against accidentally retaining a second minSdk/minSdkVersion declaration.
all_min_sdk = re.findall(r"(?m)^\s*minSdk(?:Version)?\s+", gradle.read_text(encoding="utf-8"))
if len(all_min_sdk) != 1:
    raise SystemExit(f"Expected exactly one minimum SDK declaration; found {len(all_min_sdk)}.")

print("Verified: minSdkVersion 23 (Android 6.0).")
