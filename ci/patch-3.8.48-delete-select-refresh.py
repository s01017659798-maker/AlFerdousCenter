#!/usr/bin/env python3
from pathlib import Path
import os
root=Path(os.environ["PROJECT_ROOT"])
hp=root/"app/src/main/assets/index.html"
h=hp.read_text(encoding="utf-8")
marker="alfardous-delete-select-refresh-3848"
if marker not in h:
    js=r"""
<script id="alfardous-delete-select-refresh-3848">
(function(){
'use strict';
const $=id=>document.getElementById(id);
function managerOnly(){
 try{
  if(typeof manager==='function') return !!manager();
  return typeof currentCenterAccount==='undefined'||!currentCenterAccount;
 }catch(e){return false;}
}
function refreshDeleteLists(){
 if(!managerOnly()||typeof db==='undefined')return;
 const students=Array.isArray(db.students)?db.students:[];
 const groups=Array.isArray(db.groups)?db.groups:[];
 const ss=$('alfDeleteStudentSelect'),gs=$('alfDeleteGroupSelect');
 function fill(el,rows,kind){
  if(!el)return;
  const selected=String(el.value||'');
  const options=rows.map(x=>{
   const id=String(x.id??'');
   const group=kind==='student'?(x.group||groups.find(g=>String(g.id)===String(x.groupId))?.name||'بدون مجموعة'):'';
   const label=kind==='student'?(String(x.name||'اسم غير مسجل')+' — '+String(x.grade||'')+' — '+group+(x.archived?' — مؤرشف':'')):String(x.name||'مجموعة بدون اسم')+' — '+String(x.grade||'');
   return '<option value="'+id.replace(/&/g,'&amp;').replace(/"/g,'&quot;').replace(/</g,'&lt;')+'">'+label.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')+'</option>';
  }).join('');
  el.innerHTML='<option value="">اختر '+(kind==='student'?'الطالب':'المجموعة')+'</option>'+options;
  if(rows.some(x=>String(x.id)===selected))el.value=selected;
 }
 fill(ss,students,'student');
 fill(gs,groups,'group');
}
function init(){
 if(!managerOnly())return;
 refreshDeleteLists();
 const oldRender=window.render;
 if(typeof oldRender==='function'&&!oldRender.__alfDeleteRefresh){
  const wrapped=function(){const out=oldRender.apply(this,arguments);refreshDeleteLists();return out;};
  wrapped.__alfDeleteRefresh=true;window.render=wrapped;
 }
 window.addEventListener('focus',refreshDeleteLists);
 document.addEventListener('visibilitychange',()=>{if(!document.hidden)refreshDeleteLists();});
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})();
</script>
"""
    pos=h.lower().rfind("</body>")
    if pos<0: raise SystemExit("HTML body close missing")
    h=h[:pos]+js+"\n"+h[pos:]
    hp.write_text(h,encoding="utf-8")
gp=root/"app/build.gradle"
g=gp.read_text(encoding="utf-8").replace("versionCode 427","versionCode 428").replace("versionName '3.8.47'","versionName '3.8.48'")
if "versionCode 428" not in g or "versionName '3.8.48'" not in g: raise SystemExit("Could not update release metadata")
gp.write_text(g,encoding="utf-8")
h=hp.read_text(encoding="utf-8").replace('content="3.8.47"','content="3.8.48"')
hp.write_text(h,encoding="utf-8")
for p in (root/"tests").glob("*.test.cjs"):
 t=p.read_text(encoding="utf-8").replace("versionCode 427","versionCode 428").replace("versionName '3.8.47'","versionName '3.8.48'").replace('content="3.8.47"','content="3.8.48"')
 p.write_text(t,encoding="utf-8")
(root/"tests/delete-select-refresh-3.8.48.test.cjs").write_text(r'''const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');const root=path.resolve(__dirname,'..');const h=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');const g=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');
test('delete selectors refresh from the complete student and group arrays',()=>{for(const s of ['alfardous-delete-select-refresh-3848','const students=Array.isArray(db.students)?db.students:[]','const groups=Array.isArray(db.groups)?db.groups:[]','fill(ss,students,\'student\')','fill(gs,groups,\'group\')'])assert.ok(h.includes(s));});
test('delete list includes archived and active student names and their group labels',()=>{assert.ok(h.includes("String(x.name||'اسم غير مسجل')"));assert.ok(h.includes("x.archived?' — مؤرشف':''"));assert.ok(h.includes("groups.find(g=>String(g.id)===String(x.groupId))?.name"));});
test('delete selectors refresh after render and when app returns to foreground',()=>{assert.ok(h.includes('oldRender.apply(this,arguments)'));assert.ok(h.includes("window.addEventListener('focus',refreshDeleteLists)"));assert.ok(h.includes('document.addEventListener(\'visibilitychange\''));});
test('release is 3.8.48 / 428',()=>{assert.ok(g.includes('versionCode 428'));assert.ok(g.includes("versionName '3.8.48'"));});
''',encoding="utf-8")
print("3.8.48 delete selector refresh patch created")
