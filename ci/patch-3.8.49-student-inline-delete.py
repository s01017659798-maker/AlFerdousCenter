from pathlib import Path
import os
import re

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
gs, n1 = re.subn(r"versionCode\\s+428", "versionCode 429", gs, count=1)
gs, n2 = re.subn(r"versionName\\s+'3\\.8\\.48'", "versionName '3.8.49'", gs, count=1)
if n1 != 1 or n2 != 1:
    raise SystemExit(f"Could not update version metadata: code={n1}, name={n2}")
g.write_text(gs, encoding="utf-8")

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
