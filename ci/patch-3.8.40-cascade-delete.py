#!/usr/bin/env python3
from pathlib import Path
import os, re

root = Path(os.environ["PROJECT_ROOT"])
html_path = root / "app/src/main/assets/index.html"
html = html_path.read_text(encoding="utf-8")
marker = "alfardous-cascade-delete-3840"

if marker not in html:
    js = r'''
<script id="alfardous-cascade-delete-3840">
(function(){
 'use strict';
 const $=id=>document.getElementById(id);
 const isManager=()=>typeof manager==='function'?manager():!currentCenterAccount;
 const cloneDb=()=>JSON.parse(JSON.stringify(db));
 const restoreDb=snapshot=>{Object.keys(db).forEach(k=>delete db[k]);Object.assign(db,snapshot);};
 const matchStudent=(x,id)=>String(x?.studentId??x?.id??'')===String(id);
 const matchGroup=(x,id)=>String(x?.groupId??'')===String(id);
 const refresh=()=>{
   const ss=$('alfDeleteStudentSelect'),gs=$('alfDeleteGroupSelect');
   if(!ss||!gs||!isManager())return;
   const oldS=ss.value,oldG=gs.value;
   const students=(db.students||[]).filter(s=>!s.archived).slice().sort((a,b)=>String(a.name||'').localeCompare(String(b.name||''),'ar'));
   ss.innerHTML='<option value="">اختر الطالب</option>'+students.map(s=>'<option value="'+esc(s.id)+'">'+esc(s.name||'طالب')+' — '+esc(s.grade||'')+'</option>').join('');
   if(students.some(s=>String(s.id)===oldS))ss.value=oldS;
   const groups=(db.groups||[]).slice().sort((a,b)=>String(a.name||'').localeCompare(String(b.name||''),'ar'));
   gs.innerHTML='<option value="">اختر المجموعة</option>'+groups.map(g=>'<option value="'+esc(g.id)+'">'+esc(g.name||'مجموعة')+' — '+esc(g.grade||'')+'</option>').join('');
   if(groups.some(g=>String(g.id)===oldG))gs.value=oldG;
 };
 window.removeStudent=function(id){
   if(!isManager()){alert('حذف الطلاب متاح للمدير فقط.');return;}
   const i=(db.students||[]).findIndex(s=>String(s.id)===String(id));
   if(i<0)return;
   const st=db.students[i],sid=String(st.id);
   const keys=['attendance','assessments','lessonAssessments','interactionRecords','examAttempts','homeworkSubmissions','centerReminders','notifications'];
   const counts={};keys.forEach(k=>counts[k]=(db[k]||[]).filter(x=>matchStudent(x,sid)).length);
   const linked=Object.values(counts).reduce((n,x)=>n+x,0);
   const payments=(db.payments||[]).filter(p=>String(p.studentId??'')===sid).length;
   const details=Object.entries(counts).filter(([,n])=>n).map(([k,n])=>({attendance:'حضور وغياب',assessments:'تقييمات',lessonAssessments:'تقييمات الدروس',interactionRecords:'تفاعلات الحصص',examAttempts:'محاولات الامتحانات',homeworkSubmissions:'تسليمات الواجبات',centerReminders:'تذكيرات',notifications:'إشعارات'}[k]+' '+n));
   const message='حذف الطالب «'+st.name+'» نهائيًا؟\nسيتم حذف '+(details.length?details.join('، '):'السجلات الدراسية المرتبطة')+' المرتبطة به، وحذف حساب دخوله.\nسيتم الاحتفاظ بإيصالاته المالية كحركات تاريخية مع فصلها عن حساب الطالب.\n'+(payments?'عدد الإيصالات المحفوظة: '+payments+'.':'لا توجد إيصالات مالية مرتبطة.')+'\nلا يمكن التراجع بعد الحفظ.';
   if(!confirm(message))return;
   const snapshot=cloneDb();
   try{
     db.students.splice(i,1);
     keys.forEach(k=>{if(Array.isArray(db[k]))db[k]=db[k].filter(x=>!matchStudent(x,sid));});
     db.accounts=(db.accounts||[]).filter(a=>!(a.role==='student'&&String(a.personId)===sid));
     db.archivedStudents=(db.archivedStudents||[]).filter(x=>String(x.id)!==sid);
     (db.payments||[]).forEach(p=>{if(String(p.studentId??'')===sid){p.formerStudentName=p.formerStudentName||p.name||st.name;delete p.studentId;p.studentDetachedAt=new Date().toISOString();}});
     if(typeof logCenterAction==='function')logCenterAction('حذف طالب مع معالجة السجلات',String(st.studentCode||'')+' — '+st.name+' — سجلات دراسية '+linked);
     if(!save())throw new Error('save');
     if(typeof render==='function')render();
     refresh();
     alert('تم حذف الطالب ومعالجة سجلاته. تم الاحتفاظ بالإيصالات المالية في السجل.');
   }catch(err){restoreDb(snapshot);alert('تعذر إتمام الحذف أو حفظه. تمت استعادة البيانات كما كانت.');}
 };
 function deleteGroup(){
   if(!isManager()){alert('حذف المجموعات متاح للمدير فقط.');return;}
   const id=$('alfDeleteGroupSelect')?.value;
   if(!id){alert('اختر المجموعة أولًا.');return;}
   const i=(db.groups||[]).findIndex(g=>String(g.id)===String(id));
   if(i<0){refresh();return;}
   const g=db.groups[i],gid=String(g.id),name=String(g.name||'مجموعة');
   const students=(db.students||[]).filter(s=>String(s.groupId)===gid).length;
   const keys=['attendance','assessments','lessonAssessments','interactionRecords','examAttempts','payments','homework','homeworkSubmissions','lessonReminders','onlineLessons','centerReminders'];
   const counts={};keys.forEach(k=>counts[k]=(db[k]||[]).filter(x=>matchGroup(x,gid)).length);
   const total=Object.values(counts).reduce((n,x)=>n+x,0);
   if(!confirm('حذف المجموعة «'+name+'» نهائيًا؟\nعدد الطلاب الذين سيصبحون بلا مجموعة: '+students+'.\nعدد السجلات المرتبطة التي سيتم الاحتفاظ بها كسجلات تاريخية: '+total+'.\nسيتم فصل الطلاب والسجلات عن المجموعة، ولن تُحذف إيصالات التحصيل أو التقييمات التاريخية.\nلا يمكن التراجع بعد الحفظ.'))return;
   const snapshot=cloneDb();
   try{
     (db.students||[]).forEach(st=>{if(String(st.groupId)===gid){st.previousGroupName=st.previousGroupName||st.group||name;st.groupId=null;st.group='';}});
     keys.forEach(k=>(db[k]||[]).forEach(x=>{if(matchGroup(x,gid)){x.deletedGroupName=x.deletedGroupName||x.groupName||x.group||name;x.groupId=null;}}));
     (db.exams||[]).forEach(ex=>{if(String(ex.targetGroupId??'')===gid){ex.deletedTargetGroupName=name;ex.targetGroupId='__deleted_group__:'+gid;ex.published=false;}});
     (db.lessonReminders||[]).forEach(r=>{if(String(r.groupId??'')===gid){r.active=false;r.cancelledAt=new Date().toISOString();}});
     if(db.classWhatsAppGroups&&typeof db.classWhatsAppGroups==='object')delete db.classWhatsAppGroups[gid];
     db.groups.splice(i,1);
     if(typeof logCenterAction==='function')logCenterAction('حذف مجموعة مع فصل الارتباطات',name+' — طلاب '+students+' — سجلات '+total);
     if(!save())throw new Error('save');
     if(typeof render==='function')render();
     if(typeof renderGroups==='function')renderGroups();
     refresh();
     alert('تم حذف المجموعة. الطلاب ما زالوا محفوظين دون مجموعة، والسجلات التاريخية لم تُحذف.');
   }catch(err){restoreDb(snapshot);alert('تعذر إتمام حذف المجموعة أو حفظه. تمت استعادة البيانات كما كانت.');}
 }
 function init(){
   if(!isManager())return;
   const old=$('alfDeleteGroupButton');
   if(old){const fresh=old.cloneNode(true);old.replaceWith(fresh);fresh.addEventListener('click',deleteGroup);}
   $('alfDeleteStudentButton')?.addEventListener('click',()=>{const id=$('alfDeleteStudentSelect')?.value;if(!id){alert('اختر الطالب أولًا.');return;}window.removeStudent(id);});
   refresh();
   document.addEventListener('click',e=>{if(e.target.closest('[data-tab="students"],[data-tab="groups"]'))setTimeout(refresh,0);});
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
</script>
'''
    pos = html.lower().rfind("</body>")
    if pos < 0:
        raise SystemExit("HTML body close missing")
    html = html[:pos] + js + "\n" + html[pos:]
    html_path.write_text(html, encoding="utf-8")

gradle_path = root / "app/build.gradle"
gradle = gradle_path.read_text(encoding="utf-8")
gradle = gradle.replace("versionCode 419", "versionCode 420").replace("versionName '3.8.39'", "versionName '3.8.40'")
if "versionCode 420" not in gradle or "versionName '3.8.40'" not in gradle:
    raise SystemExit("Could not advance Android release metadata to 3.8.40")
gradle_path.write_text(gradle, encoding="utf-8")

html = html_path.read_text(encoding="utf-8")
html = re.sub(r'(<meta[^>]+name=["\']app-version["\'][^>]+content=["\'])3\.8\.39(["\'])', r'\g<1>3.8.40\2', html, count=1, flags=re.I)
html_path.write_text(html, encoding="utf-8")

tests = root / "tests"
for p in tests.glob("*.test.cjs"):
    t = p.read_text(encoding="utf-8")
    t = t.replace("versionCode 419", "versionCode 420")
    t = t.replace("versionName '3.8.39'", "versionName '3.8.40'")
    t = t.replace('content="3.8.39"', 'content="3.8.40"')
    p.write_text(t, encoding="utf-8")

test_path = tests / "data-cascade-delete-3.8.40.test.cjs"
test_path.write_text(r'''const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..');
const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');
const gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');
test('manager can delete a student with linked academic records after explicit confirmation',()=>{for(const s of ['alfardous-cascade-delete-3840','window.removeStudent=function(id)','if(!confirm(message))return','attendance','lessonAssessments','homeworkSubmissions','examAttempts'])assert.ok(html.includes(s));});
test('student deletion preserves payment history detached from the deleted student',()=>{assert.ok(html.includes('formerStudentName'));assert.ok(html.includes('delete p.studentId'));assert.ok(html.includes('studentDetachedAt'));});
test('manager can delete a group while keeping students and historical records detached',()=>{for(const s of ['function deleteGroup()','previousGroupName','deletedGroupName','__deleted_group__:','سيتم الاحتفاظ بها كسجلات تاريخية'])assert.ok(html.includes(s));});
test('deletion controls remain manager-only and rollback on save failure',()=>{assert.ok(html.includes('const isManager=()=>typeof manager'));assert.ok(html.includes('restoreDb(snapshot)'));assert.ok(html.includes('if(!save())throw new Error'));});
test('release metadata advances to 3.8.40 / 420',()=>{assert.ok(gradle.includes('versionCode 420'));assert.ok(gradle.includes("versionName '3.8.40'"));});
''', encoding="utf-8")
print("3.8.40 cascade deletion patch applied.")
