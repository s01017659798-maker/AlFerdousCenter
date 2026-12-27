#!/usr/bin/env python3
from pathlib import Path
import os

root=Path(os.environ["PROJECT_ROOT"])
hp=root/"app/src/main/assets/index.html"
html=hp.read_text(encoding="utf-8")
old="const isManager=()=>typeof manager==='function'&&manager();"
new="const isManager=()=>typeof manager==='function'?!!manager():!currentCenterAccount;"
if old not in html:
    raise SystemExit("Original broken manager visibility guard not found")
html=html.replace(old,new,1)
# Re-run visibility and populate controls after account state is initialized and whenever manager opens either tab.
html=html.replace(
    "document.addEventListener('click',e=>{if(e.target.closest('[data-tab=\"students\"],[data-tab=\"groups\"]'))setTimeout(refresh,0);});",
    "document.addEventListener('click',e=>{if(e.target.closest('[data-tab=\"students\"],[data-tab=\"groups\"]'))setTimeout(()=>{visible();refresh();},0);});",
    1
)
if "const isManager=()=>typeof manager==='function'?!!manager():!currentCenterAccount;" not in html:
    raise SystemExit("Manager guard replacement failed")
if "alfardous-visible-delete-controls-3839" not in html:
    raise SystemExit("Delete controls script missing")
# Bump release metadata.
gp=root/"app/build.gradle"
g=gp.read_text(encoding="utf-8").replace("versionCode 422","versionCode 423").replace("versionName '3.8.42'","versionName '3.8.43'")
if "versionCode 423" not in g or "versionName '3.8.43'" not in g:
    raise SystemExit("Could not advance release metadata")
gp.write_text(g,encoding="utf-8")
html=html.replace('content="3.8.42"','content="3.8.43"',1)
hp.write_text(html,encoding="utf-8")
for p in (root/"tests").glob("*.test.cjs"):
    t=p.read_text(encoding="utf-8").replace("versionCode 422","versionCode 423").replace("versionName '3.8.42'","versionName '3.8.43'").replace('content="3.8.42"','content="3.8.43"')
    p.write_text(t,encoding="utf-8")
test=root/"tests/delete-controls-visible-3.8.43.test.cjs"
test.write_text("""const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');const root=path.resolve(__dirname,'..');const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');const gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');
test('manager delete panels use the actual manager account state when legacy manager() is absent',()=>{assert.ok(html.includes("const isManager=()=>typeof manager==='function'?!!manager():!currentCenterAccount;"));assert.ok(!html.includes("const isManager=()=>typeof manager==='function'&&manager();"));});
test('student and group delete controls remain mounted and are refreshed when their tabs open',()=>{for(const x of ['alfDataDeleteStudents','alfDataDeleteGroups','alfDeleteStudentButton','alfDeleteGroupButton','visible();refresh();'])assert.ok(html.includes(x));});
test('student delete action and group cascade delete remain connected',()=>{for(const x of ['window.removeStudent(id)','function deleteGroup()','if(!confirm(message))return','restoreDb(snapshot)'])assert.ok(html.includes(x));});
test('release metadata is 3.8.43 / 423',()=>{assert.match(gradle,/versionCode 423/);assert.match(gradle,/versionName '3.8.43'/);});
""",encoding="utf-8")
print("3.8.43 delete-control visibility fix applied.")
