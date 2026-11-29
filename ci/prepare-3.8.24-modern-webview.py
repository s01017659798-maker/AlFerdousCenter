#!/usr/bin/env python3
from pathlib import Path
import os, re

root = Path(os.environ["PROJECT_ROOT"])
html_path = root / "app/src/main/assets/index.html"
assets = html_path.parent
node_modules = Path(os.environ["NODE_PATH"])

# Controlled A/B build: keep the two required libraries local and inline,
# but do not Babel-rewrite the app or vendor bundles and do not inject core-js.
libraries = {
    "crypto-js.js": node_modules / "crypto-js" / "crypto-js.js",
    "fflate.js": node_modules / "fflate" / "umd" / "index.js",
}
source = html_path.read_text(encoding="utf-8")
for name, source_path in libraries.items():
    if not source_path.is_file():
        raise SystemExit("Missing WebView library: " + str(source_path))
    library = source_path.read_text(encoding="utf-8")
    if "</script" in library.lower():
        raise SystemExit("Unexpected script terminator in " + name)
    (assets / name).write_text(library, encoding="utf-8")
    marker = '<script src="' + name + '"></script>'
    if marker not in source:
        source = source.replace('<script src="core-js-polyfills.js"></script>\n', '', 1)
        first = re.search(r"<script\\b", source, re.I)
        if not first:
            raise SystemExit("No script element found for local library insertion")
        source = source[:first.start()] + marker + "\\n" + source[first.start():]
    else:
        source = source.replace(marker, "<script>\\n" + library + "\\n</script>", 1)

# fflate's UMD browser build attaches to self (the WebView global).
# Keep the app's existing raw-DEFLATE API name as an explicit alias.
if "window.fflate.inflateRawSync=window.fflate.inflateSync" not in source:
    pos = source.lower().rfind("</body>")
    if pos < 0:
        raise SystemExit("HTML body closing tag not found")
    source = source[:pos] + '<script>window.fflate.inflateRawSync=window.fflate.inflateSync;</script>\\n' + source[pos:]

source = source.replace("appVersion:'3.8.23'", "appVersion:'3.8.24'")
source = source.replace('content="3.8.23"', 'content="3.8.24"')
html_path.write_text(source, encoding="utf-8")

gradle_path = root / "app/build.gradle"
gradle = gradle_path.read_text(encoding="utf-8")
gradle = re.sub(r"versionCode\\s+\\d+", "versionCode 404", gradle)
gradle = re.sub(r"""versionName\\s+['"][^'"]+['"]""", "versionName '3.8.24'", gradle)
if "versionName '3.8.24'" not in gradle or not re.search(r"versionCode\\s+404", gradle):
    raise SystemExit("Could not update Gradle metadata to 3.8.24 / 404")
gradle_path.write_text(gradle, encoding="utf-8")

readme = root / "README-AR.txt"
if readme.exists():
    readme.write_text(readme.read_text(encoding="utf-8").replace("3.8.23", "3.8.24") +
        "\\n\\nإصدار 3.8.24: اختبار عزل سبب انهيار WebView؛ تضمين مكتبات التشفير وWord محليًا دون إعادة تحويل JavaScript أو تحميل polyfills غير اللازمة على Android الحديث.\\n",
        encoding="utf-8")

for test_path in (root / "tests").glob("*.test.cjs"):
    test = test_path.read_text(encoding="utf-8")
    test = test.replace("3.8.23", "3.8.24").replace(r"3\\.8\\.23", r"3\\.8\\.24")
    test = re.sub(r"versionCode\\s+(?:403)\\b", "versionCode 404", test)
    test_path.write_text(test, encoding="utf-8")

print("Prepared 3.8.24 controlled WebView A/B build (no Babel transpilation or core-js injection).")
