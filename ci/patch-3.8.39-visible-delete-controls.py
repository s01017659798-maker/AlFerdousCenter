#!/usr/bin/env python3
from pathlib import Path
import os, re

root = Path(os.environ["PROJECT_ROOT"])
hp = root / "app/src/main/assets/index.html"
html = hp.read_text(encoding="utf-8")
marker = "alfardous-visible-delete-controls-3839"
if marker not in html:
    panels = {
      "students": r'''
<div id="alfDataDeleteStudents" class="panel" style="margin:14px 0;border-right:4px solid #b33b3b" dir="rtl">
 <h3>إدارة حذف الطلاب</h3>
 <p class="hint">للمدير فقط. لا يمكن حذف طالب لديه حضور أو غياب أو تقييمات أو سجلات امتحانات مرتبطة به.</p>
 <div class="row"><div style="flex:1"><label for="alfDeleteStudentSelect">اختر الطالب</label><select id="alfDeleteStudentSelect" style="width:100%"></select></div>
 <div style="align-self:end"><button type="button" id="alfDeleteStudentButton" class="btn danger">حذف الطالب المحدد</button></div></div>
</div>''',
      "groups": r'''
<div id="alfDataDeleteGroups" class="panel" style="margin:14px 0;border-right:4px solid #b33b3b" dir="rtl">
 <h3>إدارة حذف المجموعات</h3>
 <p class="hint">للمدير فقط. لا يمكن حذف مجموعة بها طلاب أو حضور أو تحصيل أو امتحانات أو أي سجلات مرتبطة.</p>
 <div class="row"><div style="flex:1"><label for="alfDeleteGroupSelect">اختر المجموعة</label><select id="alfDeleteGroupSelect" style="width:100%"></select></div>
 <div style="align-self:end"><button type="button" id="alfDeleteGroupButton" class="btn danger">حذف المجموعة المحددة</button></div></div>
</div>'''
    }
    for section_id, panel in panels.items():
        m = re.search(r'(<section\b(?=[^>]*\bid=["\']' + section_id + r'["\'])[^>]*>)', html, re.I)
        if not m:
            raise SystemExit("Could not find main section: " + section_id)
        html = html[:m.end()] + "\n" + panel + "\n" + html[m.end():]
    js = r'''
<script id="alfardous-visible-delete-controls-3839">
(function(){
 'use strict';
 const $=id=>document.getElementById(id);
 const isManager=()=>typeof manager==='function'&&manager();
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const groupName=g=>String(g.name||g.groupName||g.title||'مجموعة');
 function visible(){
   const a=$('alfDataDeleteStudents'),b=$('alfDataDeleteGroups');
   if(a)a.classList.toggle('hidden',!isManager());
   if(b)b.classList.toggle('hidden',!isManager());
 }
 function refresh(){
   visible();
   const ss=$('alfDeleteStudentSelect'),gs=$('alfDeleteGroupSelect');
   if(!ss||!gs||!isManager())return;
   const oldS=ss.value,oldG=gs.value;
   const students=(db.students||[]).filter(s=>!s.archived).slice().sort((a,b)=>String(a.name||'').localeCompare(String(b.name||''),'ar'));
   ss.innerHTML='<option value="">اختر الطالب</option>'+students.map(s=>'<option value="'+esc(s.id)+'">'+esc(s.name||'طالب')+' — '+esc(s.grade||'')+'</option>').join('');
   if(students.some(s=>String(s.id)===oldS))ss.value=oldS;
   const groups=(db.groups||[]).slice().sort((a,b)=>groupName(a).localeCompare(groupName(b),'ar'));
   gs.innerHTML='<option value="">اختر المجموعة</option>'+groups.map(g=>'<option value="'+esc(g.id)+'">'+esc(groupName(g))+' — '+esc(g.grade||'')+'</option>').join('');
   if(groups.some(g=>String(g.id)===oldG))gs.value=oldG;
 }
 function linkedGroupRecords(id){
   const same=x=>String(x?.groupId??x?.targetGroupId??'')===String(id);
   const students=(db.students||[]).filter(s=>!s.archived&&String(s.groupId)===String(id));
   const keys=['attendance','assessments','lessonAssessments','interactionRecords','examAttempts','payments','fees','exams'];
   const linked={students};
   keys.forEach(k=>{linked[k]=(db[k]||[]).filter(same);});
   return linked;
 }
 function deleteGroup(){
   if(!isManager()){alert('حذف المجموعات متاح للمدير فقط.');return;}
   const id=$('alfDeleteGroupSelect')?.value;
   if(!id){alert('اختر المجموعة أولًا.');return;}
   const i=(db.groups||[]).findIndex(g=>String(g.id)===String(id));if(i<0){refresh();return;}
   const g=db.groups[i],links=linkedGroupRecords(id),count=Object.values(links).reduce((n,a)=>n+a.length,0);
   if(count){const names=Object.entries(links).filter(([,a])=>a.length).map(([k,a])=>({students:'طلاب مسجلون',attendance:'حضور وغياب',assessments:'تقييمات',lessonAssessments:'تقييمات الدروس',interactionRecords:'تفاعلات الحصص',examAttempts:'محاولات امتحانات',payments:'مدفوعات',fees:'رسوم',exams:'امتحانات'}[k]+' ('+a.length+')'));alert('لا يمكن حذف المجموعة لوجود بيانات مرتبطة بها: '+names.join('، ')+'. انقل الطلاب أو احتفظ بالمجموعة حتى لا تضيع السجلات.');return;}
   if(!confirm('حذف المجموعة «'+groupName(g)+'» نهائيًا؟'))return;
   db.groups.splice(i,1);
   if(!save()){db.groups.splice(i,0,g);alert('تعذر حفظ الحذف؛ لم يتم حذف المجموعة.');return;}
   if(typeof logCenterAction==='function')logCenterAction('حذف مجموعة',groupName(g));
   if(typeof renderGroups==='function')renderGroups();
   if(typeof render==='function')render();
   refresh();alert('تم حذف المجموعة الفارغة.');
 }
 function init(){
   visible();refresh();
   $('alfDeleteStudentButton')?.addEventListener('click',()=>{
     if(!isManager()){alert('حذف الطلاب متاح للمدير فقط.');return;}
     const id=$('alfDeleteStudentSelect')?.value;
     if(!id){alert('اختر الطالب أولًا.');return;}
     if(typeof window.removeStudent!=='function'){alert('وظيفة الحذف الآمن غير متاحة في هذه النسخة.');return;}
     window.removeStudent(id);refresh();
   });
   $('alfDeleteGroupButton')?.addEventListener('click',deleteGroup);
   document.addEventListener('click',e=>{if(e.target.closest('[data-tab="students"],[data-tab="groups"]'))setTimeout(refresh,0);});
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
</script>
'''
    pos = html.lower().rfind("</body>")
    if pos < 0: raise SystemExit("HTML body close missing")
    html = html[:pos] + js + "\n" + html[pos:]
    hp.write_text(html, encoding="utf-8")

test = root / "tests/data-delete-controls-3.8.39.test.cjs"
test.write_text(r'''const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const html=fs.readFileSync(path.join(__dirname,'../app/src/main/assets/index.html'),'utf8');
test('visible manager-only delete controls exist in student and group sections',()=>{for(const s of ['alfDataDeleteStudents','alfDataDeleteGroups','alfDeleteStudentButton','alfDeleteGroupButton','alfDeleteStudentSelect','alfDeleteGroupSelect'])assert.ok(html.includes(s));});
test('student deletion uses the existing safe deletion guard',()=>{assert.ok(html.includes('window.removeStudent(id)'));assert.ok(html.includes('لا يمكن حذف طالب لديه حضور'));});
test('group deletion is blocked when linked student, attendance, assessment, fee or exam data exists',()=>{for(const s of ['linkedGroupRecords','lessonAssessments','interactionRecords','examAttempts','payments','لا يمكن حذف المجموعة لوجود بيانات مرتبطة بها'])assert.ok(html.includes(s));});
test('delete actions require manager permission and explicit confirmation',()=>{assert.ok(html.includes("typeof manager==='function'&&manager()"));assert.ok(html.includes("confirm('حذف المجموعة"));});
''', encoding="utf-8")
print("3.8.39 visible student/group delete controls added.")
