from pathlib import Path
import os
root=Path(os.environ["PROJECT_ROOT"])
hp=root/"app/src/main/assets/index.html"; gp=root/"app/build.gradle"
h=hp.read_text(encoding="utf-8"); g=gp.read_text(encoding="utf-8")
old="if(db.students.some(s=>!s.archived&&s.name.trim()===name&&String(s.grade)===String(g.grade)&&String(s.groupId)===String(g.id))){alert('هذا الطالب مسجل بالفعل في المجموعة نفسها');return}"
new="if(db.students.some(s=>!s.archived&&s.name.trim().replace(/\\s+/g,' ').toLocaleLowerCase('ar')===name.toLocaleLowerCase('ar')&&String(s.grade)===String(g.grade)&&String(s.groupId)===String(g.id))){alert('هذا الطالب مسجل بالفعل في المجموعة نفسها');return}const sameName=db.students.filter(s=>!s.archived&&s.name.trim().replace(/\\s+/g,' ').toLocaleLowerCase('ar')===name.toLocaleLowerCase('ar'));if(sameName.length&&!confirm('يوجد طالب أو أكثر بالاسم نفسه في سجل المركز. هل تريد تسجيله في هذه المجموعة رغم ذلك؟'))return;"
if old in h: h=h.replace(old,new,1)
elif new not in h: raise SystemExit("Duplicate-name check anchor missing")
script=r'''<script id="student-delete-global-search-3-8-35">
(function(){
'use strict';
const $=id=>document.getElementById(id), norm=v=>String(v??'').toLocaleLowerCase('ar').replace(/[\u064B-\u065F\u0670]/g,'').replace(/\s+/g,' ').trim();
const safe=v=>typeof esc==='function'?esc(String(v??'')):String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function records(id){const byId=x=>String(x?.studentId??x?.id??'')===String(id);return {attendance:(db.attendance||[]).filter(byId),assessments:(db.assessments||[]).filter(x=>String(x.studentId)===String(id)),lessons:(db.lessonAssessments||[]).filter(x=>String(x.studentId)===String(id)),interactions:(db.interactionRecords||[]).filter(x=>String(x.studentId)===String(id)),attempts:(db.examAttempts||[]).filter(x=>String(x.studentId)===String(id))};}
window.removeStudent=function(id){
 if(currentCenterAccount){alert('حذف الطلاب متاح للمدير فقط.');return;}
 const i=(db.students||[]).findIndex(s=>String(s.id)===String(id));if(i<0)return;
 const st=db.students[i],r=records(st.id),n=Object.values(r).reduce((a,x)=>a+x.length,0);
 if(n){const labels=[];if(r.attendance.length)labels.push('الحضور والغياب');if(r.assessments.length||r.lessons.length)labels.push('التقييمات');if(r.interactions.length)labels.push('تفاعل الحصص');if(r.attempts.length)labels.push('محاولات الامتحانات');alert('لا يمكن حذف '+st.name+' لوجود سجلات مرتبطة به: '+labels.join('، ')+'. يمكنك أرشفته بدلًا من الحذف.');return;}
 if(!confirm('حذف الطالب «'+st.name+'» نهائيًا؟ ستظل إيصالات التحصيل السابقة محفوظة في السجل المالي.'))return;
 db.students.splice(i,1);const old=db.accounts||[];db.accounts=old.filter(a=>!(a.role==='student'&&String(a.personId)===String(st.id)));
 if(!save()){db.students.splice(i,0,st);db.accounts=old;return;}
 if(typeof logCenterAction==='function')logCenterAction('حذف طالب بدون سجلات',String(st.studentCode||'')+' — '+st.name);
 renderStudents();if(typeof render==='function')render();alert('تم حذف الطالب.');
};
const bar=$('quickSearchBar');if(bar&&!$('quickAllSearch')){const w=document.createElement('div');w.style.marginTop='10px';w.innerHTML='<label for="quickAllSearch"><strong>بحث شامل في السنتر</strong></label><input id="quickAllSearch" type="search" autocomplete="off" placeholder="طالب، مدرس، مجموعة، امتحان، دفعة، تقييم، حضور أو تذكير"><div id="quickAllResults" aria-live="polite"></div>';bar.appendChild(w);}
const input=$('quickAllSearch'),out=$('quickAllResults');
function teacherGroup(g){return currentCenterAccount?.role!=='teacher'||(typeof accountGroupIds==='function'&&accountGroupIds().map(String).includes(String(g?.id)));}
function find(q){const a=[],add=(kind,label,detail,section,record)=>a.push({kind,label,detail,section,record});
const students=(db.students||[]).filter(s=>!s.archived&&(currentCenterAccount?.role!=='teacher'||teacherGroup((db.groups||[]).find(g=>String(g.id)===String(s.groupId)))));
students.forEach(s=>{if(norm([s.name,s.studentCode,s.phone,s.guardian,s.grade,s.group].join(' ')).includes(q))add('طالب',s.name,(s.grade||'')+' — '+(s.group||''),'student',s);});
(db.teachers||[]).forEach(t=>{if(currentCenterAccount?.role==='teacher')return;if(norm([t.name,t.phone].join(' ')).includes(q))add('مدرس',t.name,t.phone||'','finance',t);});
(db.groups||[]).filter(teacherGroup).forEach(x=>{if(norm([x.name,x.grade,x.teacher,x.subjectName].join(' ')).includes(q))add('مجموعة',x.name,(x.grade||'')+' — '+(x.teacher||''),'groups',x);});
(db.exams||[]).filter(x=>currentCenterAccount?.role!=='teacher'||(x.teacherPrivate&&String(x.ownerAccountId)===String(currentCenterAccount.id))).forEach(x=>{if(norm([x.title,x.grade,x.subjectName].join(' ')).includes(q))add('امتحان',x.title,x.grade||'','exams',x);});
(db.payments||[]).filter(()=>currentCenterAccount?.role!=='teacher').forEach(x=>{if(norm([x.name,x.receiptNo,x.month,x.method].join(' ')).includes(q))add('دفعة',x.name||'دفعة',String(x.amount||0)+' جنيه — '+(x.month||''),'payments',x);});
(db.assessments||[]).filter(x=>currentCenterAccount?.role!=='teacher'||students.some(s=>String(s.id)===String(x.studentId))).forEach(x=>{if(norm([x.name,x.title,x.subjectName,x.lesson,x.month].join(' ')).includes(q))add('تقييم',x.name||'تقييم',x.title||x.month||'','assessments',x);});
(db.attendance||[]).filter(x=>currentCenterAccount?.role!=='teacher'||students.some(s=>String(s.id)===String(x.studentId??x.id))).forEach(x=>{if(norm([x.name,x.studentName,x.group,x.status,x.date].join(' ')).includes(q))add('حضور/غياب',x.name||x.studentName||'سجل حضور',(x.status||'')+' — '+(x.date||''),'attendance',x);});
(db.centerReminders||[]).filter(x=>currentCenterAccount?.role!=='teacher'||String(x.ownerAccountId||'')===String(currentCenterAccount.id)).forEach(x=>{if(norm([x.title,x.text,x.note,x.date].join(' ')).includes(q))add('تذكير',x.title||x.text||'تذكير',x.date||'','reminders',x);});
return a.slice(0,40);}
if(input&&out){input.addEventListener('input',()=>{const q=norm(input.value);if(q.length<2){out.innerHTML='';return;}const a=find(q);out._hits=a;out.innerHTML=a.length?a.map((x,i)=>'<button type="button" class="panel" data-global-hit="'+i+'" style="display:block;width:100%;text-align:right;margin:6px 0;padding:9px"><strong>'+safe(x.kind)+' — '+safe(x.label)+'</strong><div class="hint">'+safe(x.detail)+'</div></button>').join(''):'<p class="hint">لا توجد نتائج مطابقة في السجلات المتاحة لهذا الحساب.</p>';});out.addEventListener('click',e=>{const b=e.target.closest('[data-global-hit]');if(!b)return;const x=out._hits?.[Number(b.dataset.globalHit)];if(!x)return;if(x.section==='student'){openStudentFile(x.record.id);return;}if(x.section==='finance'&&currentCenterAccount)return;tab(x.section);const ids={groups:'groupRows',exams:'examRows',payments:'paymentRows',assessments:'assessmentRows',attendance:'attendanceRows',reminders:'centerReminderRows'};$(ids[x.section])?.scrollIntoView({behavior:'smooth',block:'center'});});}
})();
</script>
'''
if 'id="student-delete-global-search-3-8-35"' not in h:
 i=h.rfind('</body></html>')
 if i<0: raise SystemExit("HTML close missing")
 h=h[:i]+script+'\n'+h[i:]
g=g.replace("versionCode 414","versionCode 415",1).replace("versionName '3.8.34'","versionName '3.8.35'",1)
if "versionCode 415" not in g or "versionName '3.8.35'" not in g: raise SystemExit("Release metadata update failed")
h=h.replace('content="3.8.34"','content="3.8.35"',1)
hp.write_text(h,encoding="utf-8");gp.write_text(g,encoding="utf-8")
(root/"tests"/"student-delete-global-search-3.8.35.test.cjs").write_text(r'''const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');const root=path.resolve(__dirname,'..'),html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8'),gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');
test('safe student deletion checks all linked educational and attendance records',()=>{for(const x of ['window.removeStudent=function(id)','attendance:(db.attendance||[])','assessments:(db.assessments||[])','lessons:(db.lessonAssessments||[])','interactions:(db.interactionRecords||[])','attempts:(db.examAttempts||[])','لا يمكن حذف'])assert.ok(html.includes(x));});
test('same-name student in another group requires confirmation',()=>assert.ok(html.includes('يوجد طالب أو أكثر بالاسم نفسه في سجل المركز')));
test('global search includes student teacher group exam payment assessment attendance and reminders',()=>{for(const x of ['quickAllSearch','بحث شامل في السنتر','مدرس','مجموعة','امتحان','دفعة','تقييم','حضور/غياب','تذكير','db.centerReminders'])assert.ok(html.includes(x));});
test('release metadata is 3.8.35 / 415',()=>{assert.ok(gradle.includes('versionCode 415'));assert.ok(gradle.includes("versionName '3.8.35'"));assert.ok(html.includes('content="3.8.35"'));});
''',encoding="utf-8")
print("3.8.35 safe deletion and global search patch applied")
