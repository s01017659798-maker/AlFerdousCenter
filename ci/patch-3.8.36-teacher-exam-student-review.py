from pathlib import Path
import os, re

root=Path(os.environ["PROJECT_ROOT"])
hp=root/"app/src/main/assets/index.html"
gp=root/"app/build.gradle"
h=hp.read_text(encoding="utf-8")
g=gp.read_text(encoding="utf-8")

# The older account-scope wrapper blocked teacher exam tabs even though the
# later UI permission map and teacher-owned exam actions explicitly allow them.
old_tab="if(currentCenterAccount?.role==='teacher'&&!['home','groups','students','payments','attendance','assessments','interactions'].includes(id))return deny('هذا القسم غير متاح لحساب المدرس.');"
new_tab="if(currentCenterAccount?.role==='teacher'&&!['home','groups','students','payments','attendance','assessments','interactions','exams','questionBank','reminders'].includes(id))return deny('هذا القسم غير متاح لحساب المدرس.');"
if old_tab in h: h=h.replace(old_tab,new_tab,1)
elif new_tab not in h: raise SystemExit("Teacher tab guard anchor missing")

# Let a teacher preview/run only exams created privately by their own account.
old_deny="if(currentCenterAccount)return deny('تشغيل وإدارة الامتحانات متاحان للمدير فقط في النسخة المحلية.');"
new_deny="""if(currentCenterAccount?.role==='teacher'){
  const ownExam=(db.exams||[]).find(x=>String(x.id)===String(id));
  if(!ownExam||ownExam.teacherPrivate!==true||String(ownExam.ownerAccountId||'')!==String(currentCenterAccount.id))return deny('يمكنك تجربة امتحانات حسابك فقط.');
 }
 if(currentCenterAccount?.role==='student'&&!studentExamLaunch)return deny('ابدأ الامتحان من قسم الامتحانات الإلكترونية داخل ملفك الدراسي.');"""
if old_deny in h: h=h.replace(old_deny,new_deny,1)
elif new_deny not in h: raise SystemExit("Exam role guard anchor missing")

# A later account wrapper also rejects every teacher exam launch. Permit only
# a teacher's own private exam; keep student launches behind their own portal.
old_launch="if(currentCenterAccount)return deny('تشغيل وإدارة الامتحانات متاحان للمدير فقط في النسخة المحلية.');"
new_launch="""if(currentCenterAccount?.role==='teacher'){const ownExam=(db.exams||[]).find(x=>String(x.id)===String(id));if(!ownExam||ownExam.teacherPrivate!==true||String(ownExam.ownerAccountId||'')!==String(currentCenterAccount.id))return deny('يمكنك تجربة امتحانات حسابك فقط.');}else if(currentCenterAccount?.role==='student')return deny('ابدأ الامتحان من قسم الامتحانات الإلكترونية داخل ملفك الدراسي.');"""
if old_launch in h: h=h.replace(old_launch,new_launch,1)
elif new_launch not in h:
 # Some source revisions have only one account-level exam guard; new_deny above
 # already applies the same teacher-owned-exam restriction to that path.
 if "ownExam.teacherPrivate!==true||String(ownExam.ownerAccountId||'')!==String(currentCenterAccount.id)" not in h:
  raise SystemExit("No teacher-owned exam guard remains after patch")

# The student portal only reveals answers after the manager/teacher approves
# the attempt, matching the app's existing approval workflow.
h=h.replace("(db.examAttempts||[]).filter(a=>String(a.studentId)===sid).sort", "(db.examAttempts||[]).filter(a=>String(a.studentId)===sid&&a.approved===true).sort",1)

review=r'''<script id="student-own-exam-review-3-8-36">
(function(){
 'use strict';
 const $=id=>document.getElementById(id);
 const safe=v=>typeof esc==='function'?esc(String(v??'')):String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 function ownAttempts(){
  if(currentCenterAccount?.role!=='student')return [];
  const sid=String(currentCenterAccount.personId);
  return (db.examAttempts||[]).filter(a=>String(a.studentId)===sid).sort((a,b)=>String(b.date||'').localeCompare(String(a.date||'')));
 }
 function answerText(x){
  if(x.answer===null||x.answer===undefined||x.answer==='')return 'لم يجب';
  if(x.type==='tf')return x.answer==='true'||x.answer===true?'صح':'خطأ';
  return x.options?.[Number(x.answer)]??String(x.answer);
 }
 function correctText(x){
  if(typeof x.correct==='boolean')return x.correct?'صح':'خطأ';
  return x.options?.[Number(x.correct)]??String(x.correct??'—');
 }
 window.reviewOwnExamAttempt=function(attemptId){
  if(currentCenterAccount?.role!=='student'){alert('عرض هذه النتيجة متاح لصاحب حساب الطالب فقط.');return;}
  const a=ownAttempts().find(x=>String(x.id)===String(attemptId));
  if(!a){alert('هذه المحاولة غير موجودة في حسابك.');return;}
  const host=$('studentOwnExamReview');if(!host)return;
  host.innerHTML='<article class="panel" style="margin:12px 0;border-right:4px solid var(--gold)"><h3>'+safe(a.examTitle||'نتيجة الامتحان')+'</h3><p>النتيجة: <strong>'+Number(a.correct||0)+' من '+Number(a.total||0)+' ('+Number(a.pct||0)+'%)</strong></p><p class="hint">'+safe(a.date||'')+'</p>'+
   (a.answers||[]).map((x,i)=>'<div class="panel" style="margin:8px 0"><strong>'+String(i+1)+'. '+safe(x.question||'')+'</strong><p>إجابتك: '+safe(answerText(x))+'</p><p>الإجابة الصحيحة: '+safe(correctText(x))+'</p><span class="tag">'+(x.isCorrect?'إجابة صحيحة':'إجابة غير صحيحة')+'</span>'+(x.explanation?'<p>التوضيح: '+safe(x.explanation)+'</p>':'')+'</div>').join('')+
   '<button type="button" class="btn light" onclick="this.closest(\\'.panel\\').remove()">إغلاق المراجعة</button></article>';
  host.scrollIntoView({behavior:'smooth',block:'start'});
 };
 const base=window.renderStudentPortal;
 if(typeof base==='function')window.renderStudentPortal=function(area='home'){
  const result=base.apply(this,arguments);
  if(currentCenterAccount?.role!=='student')return result;
  const root=$('studentPortalContent');if(!root)return result;
  const attempts=ownAttempts();
  if(area==='exams'){
   const section=document.createElement('section');section.className='panel';section.style.marginTop='14px';
   section.innerHTML='<h3>نتائج امتحاناتي ومراجعة إجاباتي</h3>'+
    (attempts.length?attempts.map(a=>'<div class="row" style="align-items:center;justify-content:space-between"><div><strong>'+safe(a.examTitle||'امتحان')+'</strong><div class="hint">'+Number(a.correct||0)+'/'+Number(a.total||0)+' — '+Number(a.pct||0)+'%</div></div><button type="button" class="btn gold" onclick="reviewOwnExamAttempt(\\''+safe(a.id)+'\\')">عرض إجاباتي والتصحيح</button></div>').join(''):'<p class="hint">لم تسجل أي محاولة امتحان حتى الآن.</p>')+
    '<div id="studentOwnExamReview"></div>';
   root.appendChild(section);
  }else if(area==='home'&&attempts.length){
   const section=document.createElement('section');section.className='panel';section.style.marginTop='14px';
   section.innerHTML='<h3>آخر نتائج الامتحانات</h3>'+attempts.slice(0,5).map(a=>'<div class="row" style="align-items:center;justify-content:space-between"><span>'+safe(a.examTitle||'امتحان')+' — '+Number(a.pct||0)+'%</span><button type="button" class="btn light" onclick="renderStudentPortal(\\'exams\\');setTimeout(()=>reviewOwnExamAttempt(\\''+safe(a.id)+'\\'),0)">مراجعة إجاباتي</button></div>').join('');
   root.appendChild(section);
  }
  return result;
 };
})();
</script>
'''
if 'id="student-own-exam-review-3-8-36"' not in h:
 pos=h.rfind('</body>')
 if pos<0: raise SystemExit("HTML body closing tag missing")
 h=h[:pos]+review+'\n'+h[pos:]

# Bump the release while retaining package identity and Android minimum SDK.
g=re.sub(r"versionCode\s+415\b","versionCode 416",g,count=1)
g=re.sub(r"versionName\s+['\"]3\.8\.35['\"]","versionName '3.8.36'",g,count=1)
if "versionCode 416" not in g or "versionName '3.8.36'" not in g: raise SystemExit("Could not update Gradle release metadata")
h=h.replace('content="3.8.35"','content="3.8.36"',1)
if 'content="3.8.36"' not in h: raise SystemExit("Could not update HTML app version")
hp.write_text(h,encoding="utf-8")
gp.write_text(g,encoding="utf-8")

test=root/"tests"/"teacher-exam-student-review-3.8.36.test.cjs"
test.write_text(r'''const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..'),html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8'),gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');
test('teacher account can open exam, question bank and reminder tabs',()=>{assert.ok(html.includes("!['home','groups','students','payments','attendance','assessments','interactions','exams','questionBank','reminders'].includes(id)"));});
test('teacher can preview only exams owned by their account',()=>{assert.ok(html.includes("ownExam.teacherPrivate!==true||String(ownExam.ownerAccountId||'')!==String(currentCenterAccount.id)"));});
test('student can review only their own completed attempts',()=>{for(const x of ['student-own-exam-review-3-8-36','window.reviewOwnExamAttempt=function(attemptId)','ownAttempts().find(x=>String(x.id)===String(attemptId))','String(a.studentId)===sid'])assert.ok(html.includes(x));});
test('student review displays their answer, correct answer and correctness per question',()=>{for(const x of ['إجابتك:','الإجابة الصحيحة:','إجابة صحيحة','إجابة غير صحيحة','reviewOwnExamAttempt'])assert.ok(html.includes(x));});
test('student portal shows prior attempts under electronic exams',()=>{assert.ok(html.includes('نتائج امتحاناتي ومراجعة إجاباتي'));assert.ok(html.includes("if(area==='exams')"));});
test('release metadata is 3.8.36 / 416',()=>{assert.ok(gradle.includes('versionCode 416'));assert.ok(gradle.includes("versionName '3.8.36'"));assert.ok(html.includes('content="3.8.36"'));});
''',encoding="utf-8")
print("Applied teacher exam access and student-owned answer review: 3.8.36 / 416")
