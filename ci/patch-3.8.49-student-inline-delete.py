from pathlib import Path
import os

root = Path(os.environ.get("PROJECT_ROOT", "."))
p = root / "app/src/main/assets/index.html"
s = p.read_text(encoding="utf-8")
old = '<button type="button" class="btn light" onclick="editStudent(${JSON.stringify(st.id)})">تعديل</button><button type="button" class="btn light" onclick="archiveStudent(${JSON.stringify(st.id)})">أرشفة</button>'
new = '<button type="button" class="btn light" onclick="editStudent(${JSON.stringify(st.id)})">تعديل</button><button type="button" class="btn danger" onclick="removeStudent(${JSON.stringify(st.id)})">حذف</button><button type="button" class="btn light" onclick="archiveStudent(${JSON.stringify(st.id)})">أرشفة</button>'
if new not in s:
    if s.count(old) != 1:
        raise SystemExit(f"Expected exactly one student row action sequence, found {s.count(old)}")
    s = s.replace(old, new, 1)
    p.write_text(s, encoding="utf-8")

g = root / "app/build.gradle"
gs = g.read_text(encoding="utf-8")
if "versionCode 428" not in gs or "versionName '3.8.48'" not in gs:
    raise SystemExit("Expected 3.8.48 release metadata")
gs = gs.replace("versionCode 428", "versionCode 429", 1)
gs = gs.replace("versionName '3.8.48'", "versionName '3.8.49'", 1)
g.write_text(gs, encoding="utf-8")

# Keep the HTML app-version marker in sync with the Android package version.
html_path = root / "app/src/main/assets/index.html"
html = html_path.read_text(encoding="utf-8")
html = re.sub(r'(<meta[^>]+name=["\\\']app-version["\\\'][^>]+content=["\\\'])3\\.8\\.\\d+(["\\\'])', r"\\g<1>3.8.49\\g<2>", html)
html = html.replace('content="3.8.48"', 'content="3.8.49"')
html_path.write_text(html, encoding="utf-8")

# Advance all inherited release assertions to the current build metadata.
import re
tests_dir = root / "tests"
for old_test in tests_dir.glob("*.test.cjs"):
    if old_test.name == "student-inline-delete-3.8.49.test.cjs":
        continue
    body = old_test.read_text(encoding="utf-8")
    body = re.sub(r"versionCode\\s+4\\d+", "versionCode 429", body)
    body = re.sub(r"versionName '3\\.8\\.\\d+'", "versionName '3.8.49'", body)
    body = re.sub(r"content=\\\"3\\.8\\.\\d+\\\"", 'content="3.8.49"', body)
    old_test.write_text(body, encoding="utf-8")
test = root / "tests/student-inline-delete-3.8.49.test.cjs"
test.write_text("""const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const root=path.resolve(__dirname,'..');
const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');
const gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');
test('student rows show direct delete beside edit and archive',()=>{
 const at=html.indexOf('function renderStudents(){',html.indexOf('3.4.2'));
 const end=html.indexOf('\\nfunction renderStudentFilters()',at);
 const row=html.slice(at,end);
 assert.ok(row.includes('onclick="editStudent(${JSON.stringify(st.id)})">تعديل</button>'));
 assert.ok(row.includes('onclick="removeStudent(${JSON.stringify(st.id)})">حذف</button>'));
 assert.ok(row.includes('onclick="archiveStudent(${JSON.stringify(st.id)})">أرشفة</button>'));
 assert.ok(row.indexOf('>تعديل</button>')<row.indexOf('>حذف</button>'));
 assert.ok(row.indexOf('>حذف</button>')<row.indexOf('>أرشفة</button>'));
});
test('inline delete retains manager-only confirmed hard delete',()=>{
 assert.ok(html.includes('window.removeStudent=async function(id)'));
 assert.ok(html.includes("if(!managerOnly()){alert('الحذف متاح للمدير فقط.')"));
 assert.ok(html.includes('هل أنت متأكد؟'));
});
test('release is 3.8.49 / 429',()=>{
 assert.ok(gradle.includes('versionCode 429'));
 assert.ok(gradle.includes("versionName '3.8.49'"));
});
""",encoding="utf-8")
