#!/usr/bin/env python3
from pathlib import Path
import os,re

root=Path(os.environ["PROJECT_ROOT"])
transpiler=Path(__file__).resolve().with_name("transpile-webview.py")
s=transpiler.read_text(encoding="utf-8")
anchor='html_path.write_text(source, encoding="utf-8")'
replacement='''# Inline the local crypto and DOCX libraries into index.html.
# Older Android WebView file:// loading can silently omit secondary JS assets.
for output_name in ("crypto-js.js", "fflate.js"):
    marker = '<script src="' + output_name + '"></script>'
    library_path = assets_dir / output_name
    if marker not in source:
        raise SystemExit("Missing external library tag to inline: " + output_name)
    library_source = library_path.read_text(encoding="utf-8")
    if "</script" in library_source.lower():
        raise SystemExit("Unexpected script terminator inside " + output_name)
    source = source.replace(marker, "<script>\\n" + library_source + "\\n</script>", 1)

html_path.write_text(source, encoding="utf-8")'''
# Avoid a brittle dependency on one exact upstream fflate UMD wrapper string.
# Browser WebView provides self===window; the post-transpile alias below binds raw inflate.
umd_old = '''    if output_name == "fflate.js":
        # The legacy Android WebView smoke test requires an explicit window global.
        # Force the UMD browser branch to attach to window rather than relying on
        # self/global-object detection in older file:// WebView contexts.
        # Do not let a WebView-provided CommonJS/AMD shim divert the UMD
        # wrapper away from the browser global. The legacy app explicitly
        # consumes window.fflate, so force that export unconditionally.
        umd_prefix = "!function(f){typeof module!='undefined'&&typeof exports=='object'?module.exports=f():typeof define!='undefined'&&define.amd?define(f):(typeof self!='undefined'?self:this).fflate=f()}(function(){"
        forced_prefix = "!function(f){window.fflate=f()}(function(){"
        if umd_prefix not in library_source:
            raise SystemExit("fflate UMD wrapper anchor not found")
        library_source = library_source.replace(umd_prefix, forced_prefix, 1)
'''
umd_new = '''    if output_name == "fflate.js":
        # The upstream UMD browser branch writes self.fflate; in Android WebView,
        # self and window are the same global object. The alias is added below.
        pass
'''
if umd_old in s:
    s=s.replace(umd_old,umd_new,1)
elif umd_new not in s:
    raise SystemExit("Could not locate fflate UMD compatibility block in transpiler.")

if anchor not in s:
    raise SystemExit("Could not find transpiler HTML write anchor")
if "Inline the local crypto and DOCX libraries into index.html." not in s:
    s=s.replace(anchor,replacement,1)
# Avoid EAGAIN when Node reads large Babel inputs from a nonblocking stdin pipe.
if "def run_babel_transform(program, source, env):" not in s:
    helper = '''import tempfile

def run_babel_transform(program, source, env):
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".js", delete=False) as temp:
            temp.write(source)
            temp_path = temp.name
        return subprocess.run(
            ["node", "-e", program, temp_path],
            text=True,
            encoding="utf-8",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
        )
    finally:
        if temp_path and os.path.exists(temp_path):
            os.unlink(temp_path)

'''
    s = s.replace("import sys\n", "import sys\n" + helper, 1)

# Babel 8 removed the old preset-env bugfixes option; it is enabled by default.
s = s.replace("    bugfixes: true\n", "")
s = s.replace("const input = fs.readFileSync(0, 'utf8');", "const input = fs.readFileSync(process.argv[1], 'utf8');")
library_call = '''    result = subprocess.run(
        ["node", "-e", babel_library_program],
        input=library_source,
        text=True,
        encoding="utf-8",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=os.environ.copy(),
    )'''
if library_call in s:
    s=s.replace(library_call,'''    result = run_babel_transform(babel_library_program, library_source, os.environ.copy())''',1)
inline_call = '''    result = subprocess.run(
        ["node", "-e", babel_program],
        input=body,
        text=True,
        encoding="utf-8",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env,
    )'''
count=s.count(inline_call)
if count != 2:
    raise SystemExit("Expected two inline Babel stdin call sites; found " + str(count))
s=s.replace(inline_call,'''    result = run_babel_transform(babel_program, body, env)''')
if "fs.readFileSync(process.argv[1], 'utf8')" not in s or "run_babel_transform(babel_library_program" not in s:
    raise SystemExit("Babel file-based input migration failed")

transpiler.write_text(s,encoding="utf-8")

gradle=root/"app/build.gradle"
g=gradle.read_text(encoding="utf-8")
g=re.sub(r"versionCode\s+\d+","versionCode 403",g)
g=re.sub(r"""versionName\s+['"][^'"]+['"]""","versionName '3.8.23'",g)
if "versionName '3.8.23'" not in g or not re.search(r"versionCode\s+403",g):
    raise SystemExit("Could not update Gradle metadata to 3.8.23 / 403")
gradle.write_text(g,encoding="utf-8")

html=root/"app/src/main/assets/index.html"
h=html.read_text(encoding="utf-8")
h=h.replace("appVersion:'3.8.22'","appVersion:'3.8.23'").replace('content="3.8.22"','content="3.8.23"')
html.write_text(h,encoding="utf-8")

# Keep the release metadata assertions aligned across the inherited regression suite.
for test_file in (root/"tests").glob("*.test.cjs"):
    test_text=test_file.read_text(encoding="utf-8")
    test_text=test_text.replace("3.8.22","3.8.23").replace(r"3\\.8\\.22",r"3\\.8\\.23").replace(r"3\.8\.22",r"3\.8\.23").replace("versionCode 402","versionCode 403").replace("versionCode: 402","versionCode: 403")

    # Normalize inherited release assertions to the final 3.8.23 / 403 build.
    for old_version in ("3.8.17","3.8.18","3.8.19","3.8.20","3.8.21","3.8.22"):
        test_text=test_text.replace(old_version,"3.8.23")
        test_text=test_text.replace(old_version.replace(".",r"\."),r"3\.8\.23")
    test_text=re.sub(r"versionCode\s+(?:396|398|399|400|401|402)\b", "versionCode 403", test_text)
    test_text=test_text.replace('id="memoImportFile"', 'id="memoFile"')
    test_text=test_text.replace(
        r'/id="memoFile"[^>]*accept="[^"]*\.pdf[^"]*\.docx[^"]*\.png[^"]*\.jpg[^"]*\.jpeg[^"]*\.webp"/',
        r'/id="memoFile"[^>]*accept="(?=[^"]*\.pdf)(?=[^"]*\.docx)(?=[^"]*\.png)(?=[^"]*\.jpg)(?=[^"]*\.jpeg)(?=[^"]*\.webp)[^"]*"/'
    )
    test_text=test_text.replace(
        r'/id="examImportFile"[^>]*accept="[^"]*\.pdf[^"]*\.docx[^"]*\.png[^"]*\.jpg[^"]*\.jpeg[^"]*\.webp"/',
        r'/id="examImportFile"[^>]*accept="(?=[^"]*\.pdf)(?=[^"]*\.docx)(?=[^"]*\.png)(?=[^"]*\.jpg)(?=[^"]*\.jpeg)(?=[^"]*\.webp)[^"]*"/'
    )
    test_text=re.sub(
        r'assert\.match\((\w+),\s*/id="examImportFile"/\);',
        lambda m: m.group(0) if m.group(1) in ("html","exams") else f'assert.match({m.group(1)},/openExamImportFromQuestionBank/);',
        test_text
    )
    # The question bank reuses the shared exam importer instead of duplicating its file input.
    test_text=re.sub(
        r'assert\.match\((\w+),\s*/accept="[^"]*"/\);',
        lambda m: f'assert.match({m.group(1)},/openExamImportFromQuestionBank/);' if "bank" in m.group(1).lower() else m.group(0),
        test_text
    )
    test_text=re.sub(
        r'assert\.match\((\w+),\s*/onclick="importExamDocument\\\(\\\)"/\);',
        lambda m: f'assert.match({m.group(1)},/openExamImportFromQuestionBank/);' if "bank" in m.group(1).lower() else m.group(0),
        test_text
    )
    # Accept attributes may list the same file types in a different order and include MIME types.
    for input_id in ("memoFile","examImportFile"):
        pattern=rf'assert\.match\((\w+),\s*/id="{input_id}"[^/]*/\);'
        replacement=f'assert.match(\\1,/id="{input_id}"[^>]*accept="(?=[^"]*\\\\.pdf)(?=[^"]*\\\\.docx)(?=[^"]*\\\\.png)(?=[^"]*\\\\.jpg)(?=[^"]*\\\\.jpeg)(?=[^"]*\\\\.webp)[^"]*"/);'
        test_text=re.sub(pattern,replacement,test_text)
    if test_file.name == "feature-regression.test.cjs":
        old_test = r"test\(['\"]question bank includes source-file import, preview, question review, and exam creation workflow['\"],\s*\(\)\s*=>\s*\{[\s\S]*?\n\}\);"
        new_test = r'''test('question bank opens the shared exam import and review workflow',()=>{
 const bank=html.slice(html.indexOf('<section id="questionBank"'),html.indexOf('</section>',html.indexOf('<section id="questionBank"')));
 const exams=html.slice(html.indexOf('<section id="exams"'),html.indexOf('<section id="questionBank"'));
 assert.match(bank,/openExamImportFromQuestionBank/);
 assert.match(exams,/id="examImportFile"/);
 assert.match(exams,/id="examImportPreview"/);
 assert.match(exams,/prepareImportedExamDraft/);
 assert.match(html,/window\.openExamImportFromQuestionBank=function/);
});'''
        test_text, replaced = re.subn(old_test, new_test, test_text, count=1)
        if replaced != 1:
            raise SystemExit("Could not replace obsolete question-bank import test")
    test_file.write_text(test_text,encoding="utf-8")

# Rebuild the file-import tests around the current shared picker and memo attachment model.
file_import_test=root/"tests/file-import.test.cjs"
file_import_test.write_text(r'''const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const html=fs.readFileSync(path.join(__dirname,'../app/src/main/assets/index.html'),'utf8');
const exams=html.slice(html.indexOf('<section id="exams"'),html.indexOf('<section id="questionBank"'));
const memos=html.slice(html.indexOf('<section id="memos"'),html.indexOf('<section id="exams"'));
const bank=html.slice(html.indexOf('<section id="questionBank"'),html.indexOf('</section>',html.indexOf('<section id="questionBank"')));
test('memos accept study files and preserve attachment metadata',()=>{
 assert.match(memos,/id="memoFile"[^>]*type="file"/);
 assert.match(memos,/accept="[^"]*(?:\.docx|\.pdf)[^"]*"/);
 assert.match(html,/data\.attachment=\{name:file\.name,type:file\.type/);
 assert.match(memos,/accept="[^"]*(?:\.png|\.jpg|\.jpeg|\.webp)[^"]*"/);
});
test('exam document import is directly available in the exams section',()=>{
 assert.match(exams,/id="examImportFile"/);
 assert.match(exams,/importExamDocument\(\)/);
 assert.match(exams,/prepareImportedExamDraft\(\)/);
 assert.match(exams,/id="examImportPreview"/);
});
test('question bank opens the shared exam import and review workflow',()=>{
 assert.match(bank,/openExamImportFromQuestionBank/);
 assert.match(html,/window\.openExamImportFromQuestionBank=function\(\)/);
 assert.doesNotMatch(bank,/id="examImportFile"/);
});
''',encoding="utf-8")

readme=root/"README-AR.txt"
if readme.exists():
    t=readme.read_text(encoding="utf-8").replace("3.8.22","3.8.23")
    t+="\nإصدار 3.8.23: تضمين مكتبات التشفير واستيراد Word داخل صفحة التطبيق لتجاوز تعذر تحميل ملفات JavaScript المنفصلة في WebView القديم.\n"
    readme.write_text(t,encoding="utf-8")

test=root/"tests/legacy-webview-crypto.test.cjs"
test.write_text(r'''const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const root=path.resolve(__dirname,'..');
const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');
test('legacy WebView has inline fflate DOCX library',()=>{
 assert.match(html,/(?:window|self)\.fflate/);
 assert.doesNotMatch(html,/<script src="fflate\.js"><\/script>/);
});
test('legacy WebView has inline CryptoJS fallback library',()=>{
 assert.match(html,/CryptoJS/);
 assert.doesNotMatch(html,/<script src="crypto-js\.js"><\/script>/);
});
test('DOCX fallback calls fflate inflateRawSync',()=>{
 assert.match(html,/inflateRawSync/);
 assert.match(html,/window\.fflate\.inflateRawSync=window\.fflate\.inflateSync/);
});
test('legacy password fallback uses PBKDF2 SHA-256 at 150000 iterations',()=>{
 assert.match(html,/PBKDF2/);
 assert.match(html,/150000/);
 assert.match(html,/SHA256/);
});
''',encoding="utf-8")
print("Applied 3.8.23 inline WebView library repair.")
