#!/usr/bin/env python3
from pathlib import Path
import os, re
root=Path(os.environ["PROJECT_ROOT"])
hp=root/"app/src/main/assets/index.html"
h=hp.read_text(encoding="utf-8")
marker="alfardous-confirmed-hard-delete-3847"
if marker not in h:
    js=r"""
<script id="alfardous-confirmed-hard-delete-3847">
(function(){
'use strict';
const $=id=>document.getElementById(id);
const managerOnly=()=>typeof manager==='function'?!!manager():!currentCenterAccount;
const snapshot=()=>JSON.parse(JSON.stringify(db));
const rollback=s=>{Object.keys(db).forEach(k=>delete db[k]);Object.assign(db,s);};
const idOf=x=>String(x?.studentId??x?.student_id??x?.personId??'');
const groupOf=x=>String(x?.groupId??x?.targetGroupId??x?.group_id??'');
const removeByStudent=(sid)=> {
 const keys=['attendance','assessments','lessonAssessments','interactionRecords','examAttempts','homework','homeworkSubmissions','centerReminders','notifications','payments','fees','studentPayments','receipts','installments','debts'];
 let removed=0;
 for(const k of keys){if(Array.isArray(db[k])){const before=db[k].length;db[k]=db[k].filter(x=>idOf(x)!==sid);removed+=before-db[k].length;}}
 for(const k of ['accounts','archivedStudents']) if(Array.isArray(db[k])) db[k]=db[k].filter(x=>String(x.personId??x.id??'')!==sid || (k==='accounts'&&x.role!=='student'));
 if(Array.isArray(db.exams)) db.exams.forEach(ex=>{if(Array.isArray(ex.questions))ex.questions.forEach(q=>{if(Array.isArray(q.answers))q.answers=q.answers.filter(a=>idOf(a)!==sid);});});
 return removed;
};
window.removeStudent=async function(id){
 if(!managerOnly()){alert('الحذف متاح للمدير فقط.');return;}
 const i=(db.students||[]).findIndex(s=>String(s.id)===String(id));if(i<0)return;
 const st=db.students[i],sid=String(st.id);
 const related=['attendance','assessments','lessonAssessments','interactionRecords','examAttempts','homeworkSubmissions','payments','fees','debts','receipts'];
 const counts=related.map(k=>[k,(db[k]||[]).filter(x=>idOf(x)===sid).length]).filter(x=>x[1]);
 const total=counts.reduce((n,x)=>n+x[1],0);
 const detail=counts.map(([k,n])=>k+': '+n).join('، ')||'لا توجد سجلات مرتبطة';
 if(!confirm('تحذير: حذف الطالب «'+(st.name||'')+'» سيحذف نهائيًا الطالب وحسابه وكل البيانات المرتبطة به، بما فيها الحضور والغياب والتقييمات والامتحانات والمدفوعات والديون.\n'+detail+'\nقد تفقد هذه البيانات نهائيًا. هل أنت متأكد؟'))return;
 const before=snapshot();
 try{
   db.students.splice(i,1);const deleted=removeByStudent(sid);
   if(typeof logCenterAction==='function')logCenterAction('حذف نهائي لطالب مع جميع الارتباطات',(st.name||'')+' — سجلات محذوفة '+deleted);
   if(!save())throw Error('save');
   await lastSavePromise;
   if(typeof render==='function')render();
   if(typeof renderGroups==='function')renderGroups();
   alert('تم حذف الطالب وجميع بياناته المرتبطة نهائيًا.');
 }catch(e){rollback(before);alert('فشل الحفظ؛ تمت استعادة البيانات ولم يتم اعتماد الحذف.');}
};
async function deleteGroup(){
 if(!managerOnly()){alert('حذف المجموعات متاح للمدير فقط.');return;}
 const id=$('alfDeleteGroupSelect')?.value;if(!id){alert('اختر المجموعة أولًا.');return;}
 const i=(db.groups||[]).findIndex(g=>String(g.id)===String(id));if(i<0)return;
 const g=db.groups[i],gid=String(g.id),students=(db.students||[]).filter(s=>String(s.groupId)===gid);
 const studentIds=new Set(students.map(s=>String(s.id)));
 const keys=['attendance','assessments','lessonAssessments','interactionRecords','examAttempts','homework','homeworkSubmissions','payments','fees','debts','receipts','studentPayments','installments','lessonReminders','onlineLessons','centerReminders','notifications','exams'];
 const counts=keys.map(k=>[k,(db[k]||[]).filter(x=>groupOf(x)===gid||studentIds.has(idOf(x))||(k==='exams'&&String(x.targetGroupId??'')===gid)).length]).filter(x=>x[1]);
 const total=counts.reduce((n,x)=>n+x[1],0);
 const details=counts.map(([k,n])=>k+': '+n).join('، ')||'لا توجد سجلات مرتبطة';
 if(!confirm('تحذير: حذف المجموعة «'+(g.name||'')+'» سيحذف نهائيًا المجموعة وكل الطلاب المسجلين بها ('+students.length+') وجميع سجلاتهم المرتبطة.\n'+details+'\nقد تفقد هذه البيانات نهائيًا. هل توافق على الحذف؟'))return;
 const before=snapshot();
 try{
   for(const sid of studentIds)removeByStudent(sid);
   db.students=(db.students||[]).filter(s=>!studentIds.has(String(s.id)));
   for(const k of keys){if(Array.isArray(db[k]))db[k]=db[k].filter(x=>groupOf(x)!==gid&&!studentIds.has(idOf(x))&&!(k==='exams'&&String(x.targetGroupId??'')===gid));}
   db.groups.splice(i,1);
   if(db.classWhatsAppGroups&&typeof db.classWhatsAppGroups==='object')delete db.classWhatsAppGroups[gid];
   if(typeof logCenterAction==='function')logCenterAction('حذف نهائي لمجموعة وجميع ارتباطاتها',(g.name||'')+' — طلاب '+students.length+' — سجلات '+total);
   if(!save())throw Error('save');
   await lastSavePromise;
   if(typeof render==='function')render();
   if(typeof renderGroups==='function')renderGroups();
   alert('تم حذف المجموعة والطلاب والسجلات المرتبطة بها نهائيًا.');
 }catch(e){rollback(before);alert('فشل الحفظ؛ تمت استعادة البيانات ولم يتم اعتماد الحذف.');}
}
function init(){
 if(!managerOnly())return;
 const b=$('alfDeleteGroupButton');if(b){const n=b.cloneNode(true);b.replaceWith(n);n.addEventListener('click',deleteGroup);}
 const s=$('alfDeleteStudentButton');if(s){const n=s.cloneNode(true);s.replaceWith(n);n.addEventListener('click',()=>{const id=$('alfDeleteStudentSelect')?.value;if(!id){alert('اختر الطالب أولًا.');return;}window.removeStudent(id);});}
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
</script>
"""
    pos=h.lower().rfind("</body>")
    if pos<0: raise SystemExit("HTML body close missing")
    h=h[:pos]+js+"\n"+h[pos:]
    hp.write_text(h,encoding="utf-8")
gp=root/"app/build.gradle";g=gp.read_text(encoding="utf-8")
g=g.replace("versionCode 426","versionCode 427").replace("versionName '3.8.46'","versionName '3.8.47'")
if "versionCode 427" not in g or "versionName '3.8.47'" not in g: raise SystemExit("Release metadata update failed")
gp.write_text(g,encoding="utf-8")
h=hp.read_text(encoding="utf-8")
h=re.sub(r'(<meta[^>]+name=["\']app-version["\'][^>]+content=["\'])3\.8\.46(["\'])',r'\g<1>3.8.47\2',h,count=1,flags=re.I)
hp.write_text(h,encoding="utf-8")
for p in (root/"tests").glob("*.test.cjs"):
 t=p.read_text(encoding="utf-8").replace("versionCode 426","versionCode 427").replace("versionName '3.8.46'","versionName '3.8.47'").replace('content="3.8.46"','content="3.8.47"')
 p.write_text(t,encoding="utf-8")
(root/"tests/confirmed-hard-delete-3.8.47.test.cjs").write_text(r'''const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');const root=path.resolve(__dirname,'..');const h=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');const g=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');
test('student hard delete requires manager and explicit warning',()=>{for(const s of ['alfardous-confirmed-hard-delete-3847','window.removeStudent=async function(id)','if(!confirm(','الحضور والغياب والتقييمات والامتحانات والمدفوعات والديون'])assert.ok(h.includes(s));});
test('group hard delete removes enrolled students and linked data only after confirmation',()=>{for(const s of ['async function deleteGroup()','studentIds','db.students=(db.students||[]).filter','db.groups.splice(i,1)','جميع سجلاتهم المرتبطة'])assert.ok(h.includes(s));});
test('failed persistence restores database snapshot after async local storage confirmation',()=>{assert.ok(h.includes('rollback(before)'));assert.ok(h.includes("if(!save())throw Error('save')"));assert.ok(h.includes('await lastSavePromise'));});
test('delete controls exist in the original app and are wired by the patch',()=>{for(const s of ['alfDeleteGroupSelect','alfDeleteGroupButton','alfDeleteStudentSelect','alfDeleteStudentButton'])assert.ok(h.includes(s));});
test('release is 3.8.47 / 427',()=>{assert.ok(g.includes('versionCode 427'));assert.ok(g.includes("versionName '3.8.47'"));});
''',encoding="utf-8")
print("hard-delete patch created");
