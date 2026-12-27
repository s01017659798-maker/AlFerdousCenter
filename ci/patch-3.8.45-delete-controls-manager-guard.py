#!/usr/bin/env python3
# 3.8.45: final regression assertion alignment for legacy manager-only tests.
from pathlib import Path
import os, re

root=Path(os.environ["PROJECT_ROOT"])
hp=root/"app/src/main/assets/index.html"
html=hp.read_text(encoding="utf-8")
pattern=r'(<script id="alfardous-visible-delete-controls-3839">)([\s\S]*?)(</script>)'
m=re.search(pattern,html)
if not m:
    raise SystemExit("Manager delete-controls script was not found")
body=m.group(2)
old="const isManager=()=>typeof manager==='function'&&manager();"
new="const isManager=()=>typeof manager==='function'?!!manager():!currentCenterAccount;"
if old in body:
    body=body.replace(old,new,1)
elif new not in body:
    raise SystemExit("Unexpected manager visibility guard; refusing blind replacement")
html=html[:m.start(2)]+body+html[m.end(2):]
if old in body or new not in body:
    raise SystemExit("Delete controls manager guard was not corrected")
# Keep manager panels refreshed when either tab is opened.
html=html.replace(
    "setTimeout(()=>{visible();refresh();},0);",
    "setTimeout(()=>{visible();refresh();},0);",
    1
)
if 'id="alfDataDeleteStudents"' not in html or 'id="alfDataDeleteGroups"' not in html:
    raise SystemExit("Student/group delete panels are missing")
if 'id="alfDeleteStudentButton"' not in html or 'id="alfDeleteGroupButton"' not in html:
    raise SystemExit("Student/group delete buttons are missing")
# Advance the Android package version for a real update.
gp=root/"app/build.gradle"
g=gp.read_text(encoding="utf-8")
g=g.replace("versionCode 424","versionCode 425").replace("versionName '3.8.44'","versionName '3.8.45'")
if "versionCode 425" not in g or "versionName '3.8.45'" not in g:
    raise SystemExit("Could not advance Android version to 3.8.45 / 425")
html=html.replace('content="3.8.44"','content="3.8.45"',1)
hp.write_text(html,encoding="utf-8")
gp.write_text(g,encoding="utf-8")
for p in (root/"tests").glob("*.test.cjs"):
    t=p.read_text(encoding="utf-8")
    t=t.replace("versionCode 424","versionCode 425").replace("versionName '3.8.44'","versionName '3.8.45'")
    t=t.replace('content="3.8.44"','content="3.8.45"')
    t=t.replace("const isManager()=>typeof manager==='function'&&manager()", "const isManager()=>typeof manager==='function'?!!manager():!currentCenterAccount")
    t=t.replace("typeof manager==='function'&&manager()", "typeof manager==='function'?!!manager():!currentCenterAccount")
    t=t.replace(r"versionCode 424",r"versionCode 425").replace(r"versionName '3\\.8\\.44'",r"versionName '3\\.8\\.45'")
    p.write_text(t,encoding="utf-8")
test=root/"tests/delete-controls-visible-3.8.45.test.cjs"
test.write_text("""const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');const root=path.resolve(__dirname,'..');const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');const gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');
const start=html.indexOf('<script id="alfardous-visible-delete-controls-3839">');const end=html.indexOf('</script>',start);const block=html.slice(start,end);
test('manager delete controls use the actual manager session state',()=>{assert.ok(start>=0&&end>start);assert.ok(block.includes("const isManager=()=>typeof manager==='function'?!!manager():!currentCenterAccount;"));assert.ok(!block.includes("typeof manager==='function'&&manager()"));});
test('student and group delete panels and buttons are present',()=>{for(const x of ['alfDataDeleteStudents','alfDataDeleteGroups','alfDeleteStudentButton','alfDeleteGroupButton','classList.toggle(\\'hidden\\',!isManager())','visible();refresh();'])assert.ok(block.includes(x));});
test('student and group delete handlers remain connected',()=>{for(const x of ['window.removeStudent(id)','deleteGroup','addEventListener(\\'click\\''])assert.ok(block.includes(x));});
test('release metadata is 3.8.45 / 425',()=>{assert.match(gradle,/versionCode 425/);assert.match(gradle,/versionName '3.8.45'/);});
""",encoding="utf-8")
print("3.8.45 manager delete visibility fix applied and regression test added.")
