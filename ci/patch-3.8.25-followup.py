#!/usr/bin/env python3
from pathlib import Path
import os,re
root=Path(os.environ["PROJECT_ROOT"])
hp=root/"app/src/main/assets/index.html"
h=hp.read_text(encoding="utf-8")
def once(a,b,label):
 global h
 if a in h:h=h.replace(a,b,1)
 elif b not in h:raise SystemExit("Missing patch anchor: "+label)

once('<label>الاسم الرباعي للطالب</label><input id="name" required placeholder="اكتب الاسم رباعيًّا">','<label>اسم الطالب</label><input id="name" required placeholder="اكتب اسم الطالب كاملًا">','student name')
once("if(name.split(' ').filter(Boolean).length<4){alert('اكتب الاسم رباعيًّا قبل الحفظ');return}","if(!name){alert('اكتب اسم الطالب.');return}",'legacy name rule')
once("function validFourPartName(value){return String(value||'').trim().replace(/\\s+/g,' ').split(' ').filter(Boolean).length>=4;}","function validFourPartName(value){return String(value||'').trim().replace(/\\s+/g,' ').length>0;}",'name validator')
h=h.replace("alert('اكتب الاسم رباعيًّا (أربعة أسماء على الأقل).');return;","alert('اكتب اسم الطالب.');return;")

once("""<div><label>اسم المدرس</label><input id="teacherName" required placeholder="اسم المدرس"><label>رقم هاتف المدرس</label><input id="teacherPhone" inputmode="tel" placeholder="01xxxxxxxxx"></div><div><label>الأجر الشهري الثابت (جنيه)</label><input id="teacherSalary" type="number" min="0" required placeholder="مثال: 3000"></div><div><label>رقم هاتف المدرس</label><div class="row"><input id="teacherPhone" inputmode="tel" placeholder="01xxxxxxxxx"><button type="button" class="btn light" onclick="pickPhoneContact('teacherPhone')">اختيار من جهات الاتصال</button></div></div>""","""<div><label>اسم المدرس</label><input id="teacherName" required placeholder="اسم المدرس"><label>رقم هاتف المدرس</label><div class="row"><input id="teacherPhone" inputmode="tel" placeholder="01xxxxxxxxx"><button type="button" class="btn light" onclick="pickPhoneContact('teacherPhone')">اختيار من جهات الاتصال</button></div></div><div><label>الأجر الشهري الثابت (جنيه)</label><input id="teacherSalary" type="number" min="0" required placeholder="مثال: 3000"></div>""","duplicate teacher phone")

once('<div class="row"><div><label>نوع التذكير</label><select id="crType"><option>امتحان</option><option>تحصيل اشتراكات</option><option>اجتماع</option><option>مهمة إدارية</option><option>أخرى</option></select></div><div><label>عنوان التذكير</label><input id="crTitle" required maxlength="120" placeholder="اكتب عنوان التذكير"></div></div>','<div><label>اكتب التذكير كما تريد أن يظهر في المنبه</label><textarea id="crTitle" required maxlength="500" rows="3" placeholder="مثال: افتكر أكلم ولي أمر أحمد بخصوص الغياب"></textarea></div>','free reminder')
once('<div class="row"><div><label>التاريخ</label><input id="crDate" type="date" required></div><div><label>الوقت</label><input id="crTime" type="time" required></div><div><label>التنبيه قبل الموعد</label><select id="crBefore"><option value="15">15 دقيقة</option><option value="30">30 دقيقة</option><option value="60">60 دقيقة</option></select></div></div>','<div class="row"><div><label>التاريخ</label><input id="crDate" type="date" required></div><div><label>الوقت</label><input id="crTime" type="time" required></div><div><label>التنبيه قبل الموعد (بالدقائق)</label><input id="crBefore" type="number" min="0" max="525600" step="1" value="15" required></div></div>','reminder offset')
once('<label>ملاحظات (اختياري)</label><textarea id="crNote" rows="2" maxlength="500" placeholder="تفاصيل إضافية"></textarea>','<label>تفاصيل إضافية (اختياري)</label><textarea id="crNote" rows="2" maxlength="500" placeholder="تفاصيل إضافية"></textarea>','reminder notes')
once('<h2>التذكيرات العامة</h2>','<h2>مفكرتي وتنبيهاتي</h2><button class="btn light" type="button" onclick="enableLessonNotifications()">تفعيل إشعارات المنبه</button>','personal reminder notification permission')
once('<p class="hint">قسم مستقل لتذكيرك بمواعيد الامتحانات والتحصيل والاجتماعات والمهام، بجانب جدول الحصص الأسبوعي.</p>','<p class="hint">اكتب أي ملاحظة تريد تذكّرها وحدد التاريخ والوقت ومدة التنبيه قبل الموعد. تظل تذكيراتك خاصة بحسابك.</p>','personal reminder description')
once("type:el('crType').value,title:el('crTitle').value.trim(),date,time,before:Number(el('crBefore').value)||15,note:el('crNote').value.trim(),notified:","type:'تذكير شخصي',title:el('crTitle').value.trim(),date,time,before:Math.max(0,Number(el('crBefore').value)||0),note:el('crNote').value.trim(),ownerAccountId:old?.ownerAccountId||currentCenterAccount?.id||'manager',notified:",'reminder save')
once("el('crType').value=r.type||'أخرى';el('crTitle').value=r.title||'';","el('crTitle').value=r.title||'';",'reminder edit')
once("el('crBefore').value=String(r.before||15);","el('crBefore').value=String(r.before??15);",'zero reminder offset')
once("const msg=r.type+': '+r.title+' — '+r.time+(r.note?' — '+r.note:'');","const msg=r.title+' — '+r.time+(r.note?' — '+r.note:'');",'reminder message')
once("function render(){const body=el('centerReminderRows');if(!body)return;body.innerHTML=db.centerReminders.length?db.centerReminders.slice().sort((a,b)=>(a.date+a.time).localeCompare(b.date+b.time)).map(r=>","function render(){const body=el('centerReminderRows');if(!body)return;const visible=db.centerReminders.filter(r=>currentCenterAccount?.role==='teacher'?String(r.ownerAccountId||'manager')===String(currentCenterAccount.id):(!r.ownerAccountId||r.ownerAccountId==='manager'));body.innerHTML=visible.length?visible.slice().sort((a,b)=>(a.date+a.time).localeCompare(b.date+b.time)).map(r=>",'reminder visibility')
start=h.index("function render(){const body=el('centerReminderRows')")
end=h.index("\n window.editCenterReminder",start)
chunk=h[start:end]
needle="</button></div></td></tr>').join('')"
if needle not in chunk:raise SystemExit("Missing reminder action row in center reminders")
chunk=chunk.replace(needle,"</button><button class=\\\"btn light\\\" type=\\\"button\\\" onclick=\\\"postponeCenterReminder(&quot;'+String(r.id)+'&quot;)\\\">تأجيل 10 دقائق</button></div></td></tr>').join('')",1)
h=h[:start]+chunk+h[end:]
once("window.editCenterReminder=function(id){const r=db.centerReminders.find(x=>String(x.id)===String(id));if(!r)return;","window.editCenterReminder=function(id){const r=db.centerReminders.find(x=>String(x.id)===String(id));if(!r)return;if(currentCenterAccount?.role==='teacher'&&String(r.ownerAccountId||'manager')!==String(currentCenterAccount.id)){alert('هذا التذكير لا يخص حسابك.');return;}",'reminder edit scope')
once("window.deleteCenterReminder=function(id){const i=db.centerReminders.findIndex(x=>String(x.id)===String(id));if(i<0||!confirm('حذف هذا التذكير؟'))return;","window.postponeCenterReminder=function(id){const r=db.centerReminders.find(x=>String(x.id)===String(id));if(!r)return;if(currentCenterAccount?.role==='teacher'&&String(r.ownerAccountId||'manager')!==String(currentCenterAccount.id)){alert('هذا التذكير لا يخص حسابك.');return;}const d=new Date(r.date+'T'+r.time+':00');d.setMinutes(d.getMinutes()+10);r.date=[d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-');r.time=String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0');r.notified=false;r.updatedAt=new Date().toISOString();if(!save())return;render();if(window.syncAlfardousNativeReminders)window.syncAlfardousNativeReminders(true);};\n window.deleteCenterReminder=function(id){const i=db.centerReminders.findIndex(x=>String(x.id)===String(id));if(i<0)return;if(currentCenterAccount?.role==='teacher'&&String(db.centerReminders[i].ownerAccountId||'manager')!==String(currentCenterAccount.id)){alert('هذا التذكير لا يخص حسابك.');return;}if(!confirm('حذف هذا التذكير؟'))return;",'reminder snooze')
once("const i=db.centerReminders.findIndex(x=>String(x.id)===String(editingId)),old=i>=0?{...db.centerReminders[i]}:null;const r={","const i=db.centerReminders.findIndex(x=>String(x.id)===String(editingId)),old=i>=0?{...db.centerReminders[i]}:null;if(old&&currentCenterAccount?.role==='teacher'&&String(old.ownerAccountId||'manager')!==String(currentCenterAccount.id)){alert('هذا التذكير لا يخص حسابك.');return;}const r={",'reminder ownership')
once("function check(){const now=new Date(),key=todayKey(),mins=now.getHours()*60+now.getMinutes();let changed=false;db.centerReminders.forEach(r=>{if(r.date!==key||r.notified)return;","function check(){const now=new Date(),nowMs=now.getTime();let changed=false;db.centerReminders.forEach(r=>{if(r.notified)return;if(currentCenterAccount?.role==='teacher'&&String(r.ownerAccountId||'manager')!==String(currentCenterAccount.id))return;if(currentCenterAccount?.role!=='teacher'&&r.ownerAccountId&&r.ownerAccountId!=='manager')return;",'reminder notifications')
once("banner.textContent='المدرس: '+(t.name||currentCenterAccount.personName||'')+\n     ' — هاتف المدرس: '+(t.phone||'غير مسجل')+\n     ' — هاتف الإدارة: '+management+\n     ' — كود الدخول: '+(currentCenterAccount.code||'');","banner.innerHTML='<div style=\"text-align:right;line-height:1.9\"><strong>اسم المدرس:</strong> '+escText(t.name||currentCenterAccount.personName||'')+'<br><strong>رقم هاتف المدرس:</strong> <span dir=\"ltr\">'+escText(t.phone||'غير مسجل')+'</span><div class=\"panel\" style=\"margin-top:8px;padding:10px;border-right:3px solid var(--gold)\"><strong>تواصل الإدارة</strong><br><span dir=\"ltr\">'+escText(management)+'</span></div><small>كود الدخول: '+escText(currentCenterAccount.code||'')+'</small></div>';","teacher header")
once("new Set(['home','groups','students','studentFile','attendance','assessments','interactions','payments']).has(tabId)","new Set(['home','groups','students','studentFile','attendance','assessments','interactions','payments','exams','questionBank','reminders']).has(tabId)",'teacher tabs')
once("function renderExamGroupTargets(){const grade=$('examGrade')?.value;if(!$('examStudyGroup'))return;const gs=db.groups.filter(g=>g.grade===grade&&!g.teacherPrivate);","function renderExamGroupTargets(){const grade=$('examGrade')?.value;if(!$('examStudyGroup'))return;const gs=db.groups.filter(g=>g.grade===grade&&(currentCenterAccount?.role==='teacher'?accountGroupIds().includes(String(g.id)):!g.teacherPrivate));",'exam group scope')
once("questions:examDraftQuestions.slice()});examDraftQuestions=[];","questions:examDraftQuestions.slice(),ownerAccountId:currentCenterAccount?.role==='teacher'?currentCenterAccount.id:null,teacherPrivate:currentCenterAccount?.role==='teacher'});examDraftQuestions=[];",'exam owner')
once("let target=$('genTarget').value,groupId=target==='study'?$('genGroup').value:null;if(target==='study'&&!groupId){alert('اختر المجموعة المستهدفة.');return}let ex={id:Date.now(),title,grade,subjectId,start:'',end:'',duration:Math.max(1,Number($('genDuration').value)||30),maxAttempts:1,targetType:target,targetGroupId:groupId?String(groupId):null,questions:picked,generatedFromBank:true,createdAt:new Date().toISOString()};","let target=$('genTarget').value,groupId=target==='study'?$('genGroup').value:null;if(currentCenterAccount?.role==='teacher'&&(target!=='study'||!accountGroupIds().includes(String(groupId)))){alert('اختر مجموعة من مجموعاتك فقط.');return}if(target==='study'&&!groupId){alert('اختر المجموعة المستهدفة.');return}let ex={id:Date.now(),title,grade,subjectId,start:'',end:'',duration:Math.max(1,Number($('genDuration').value)||30),maxAttempts:1,targetType:target,targetGroupId:groupId?String(groupId):null,questions:picked,generatedFromBank:true,ownerAccountId:currentCenterAccount?.role==='teacher'?currentCenterAccount.id:null,teacherPrivate:currentCenterAccount?.role==='teacher',createdAt:new Date().toISOString()};",'generated exam ownership')
once("pool=(db.questions||[]).filter(q=>q.subjectId===subjectId&&q.grade===grade&&(!unit||q.unit===unit)&&(!lesson||q.lesson===lesson));","pool=(db.questions||[]).filter(q=>q.subjectId===subjectId&&q.grade===grade&&(!unit||q.unit===unit)&&(!lesson||q.lesson===lesson)&&(currentCenterAccount?.role==='teacher'?(q.teacherPrivate&&String(q.ownerAccountId)===String(currentCenterAccount.id)):!q.teacherPrivate));",'generated question pool privacy')
once("if($('examTargetGroup').value==='study'&&!$('examStudyGroup').value){alert('اختر المجموعة الدراسية المستهدفة.');return}\n let examId=now","if(currentCenterAccount?.role==='teacher'&&($('examTargetGroup').value!=='study'||!accountGroupIds().includes(String($('examStudyGroup').value)))){alert('اختر مجموعة من مجموعاتك فقط؛ لا يمكن للمدرس نشر امتحان عام للصف.');return}\n if($('examTargetGroup').value==='study'&&!$('examStudyGroup').value){alert('اختر المجموعة الدراسية المستهدفة.');return}\n let examId=now",'imported teacher exam')
once("bankQuestions.push({id:bankId,subjectId,grade,unit:","bankQuestions.push({id:bankId,ownerAccountId:currentCenterAccount?.role==='teacher'?currentCenterAccount.id:null,teacherPrivate:currentCenterAccount?.role==='teacher',subjectId,grade,unit:",'bank ownership')
once("let q={id:'q_'+Date.now()+'_'+Math.random().toString(36).slice(2,7),subjectId:","let q={id:'q_'+Date.now()+'_'+Math.random().toString(36).slice(2,7),ownerAccountId:currentCenterAccount?.role==='teacher'?currentCenterAccount.id:null,teacherPrivate:currentCenterAccount?.role==='teacher',subjectId:",'manual question ownership')
once("sourceFileName:$('examImportFile')?.files?.[0]?.name||'',createdAt:new Date().toISOString()};","sourceFileName:$('examImportFile')?.files?.[0]?.name||'',ownerAccountId:currentCenterAccount?.role==='teacher'?currentCenterAccount.id:null,teacherPrivate:currentCenterAccount?.role==='teacher',createdAt:new Date().toISOString()};",'imported exam ownership')
once("sourceType:'imported-exam',images:importedExamMedia.slice()};","sourceType:'imported-exam',images:importedExamMedia.slice(),ownerAccountId:currentCenterAccount?.role==='teacher'?currentCenterAccount.id:null,teacherPrivate:currentCenterAccount?.role==='teacher'};",'memo ownership')
once('<div class="actions"><button type="button" class="btn gold" onclick="importExamDocument()">قراءة الملف وتجهيز المعاينة</button>','<div id="examSelectedFilePreview" class="panel hidden" style="margin-top:10px;padding:10px"><strong>معاينة الملف قبل تأكيد الاستيراد</strong><div id="examSelectedFileInfo" class="hint"></div><div id="examSelectedFileVisual" style="max-height:420px;overflow:auto"></div><button type="button" class="btn gold" onclick="confirmExamFileImport()">تأكيد الملف وبدء القراءة</button></div><div class="actions"><button type="button" class="btn gold" onclick="importExamDocument()">قراءة الملف وتجهيز المعاينة</button>','file preview')
once("function clearExamImport(){importedExamText='';","function clearExamImport(){const pv=$('examSelectedFilePreview');if(pv)pv.classList.add('hidden');const vv=$('examSelectedFileVisual');if(vv)vv.innerHTML='';importedExamText='';",'clear preview')

h=h.replace('Number(r.before||15)','Number(r.before??15)').replace('Number(r.before)||15','Number(r.before??15)').replace('(Number(before)||15)*60000','(Number(before??15))*60000')
h=h.replace("const [h,m]=String(r.time||'00:00').split(':').map(Number),target=h*60+m-(Number(r.before??15));if(mins>=target&&mins<target+1){","const target=new Date(r.date+'T'+String(r.time||'00:00')+':00').getTime()-Number(r.before??15)*60000;if(Number.isFinite(target)&&nowMs>=target&&nowMs<target+60000){",1)
h=h.replace("(db.centerReminders||[]).forEach(r=>{if(!r||!r.date||!r.time)return;const at=atFor(r.date,r.time,r.before);","(db.centerReminders||[]).forEach(r=>{if(!r||!r.date||!r.time)return;if(currentCenterAccount?.role==='teacher'&&String(r.ownerAccountId||'manager')!==String(currentCenterAccount.id))return;if(currentCenterAccount?.role!=='teacher'&&r.ownerAccountId&&r.ownerAccountId!=='manager')return;const at=atFor(r.date,r.time,r.before);",1)

followup = r"""<script id="alfardous-3-8-25-followup">
(function(){
 'use strict';
 const $=id=>document.getElementById(id),file=$('examImportFile');
 if(currentCenterAccount?.role==='teacher'){const sec=$('reminders'),head=sec?.querySelector('h2'),lf=$('lessonReminderForm');if(head){head.classList.add('hidden');head.nextElementSibling?.classList.add('hidden');}if(lf){lf.classList.add('hidden');lf.nextElementSibling?.classList.add('hidden');lf.nextElementSibling?.nextElementSibling?.classList.add('hidden');}}
 window.confirmExamFileImport=function(){if(file&&file.files&&file.files[0])importExamDocument(file.files[0]);};
 function previewFile(){
  const f=file?.files?.[0],box=$('examSelectedFilePreview'),info=$('examSelectedFileInfo'),visual=$('examSelectedFileVisual');
  if(!box||!info||!visual)return;visual.innerHTML='';
  if(!f){box.classList.add('hidden');return;}box.classList.remove('hidden');
  info.textContent=f.name+' — '+(f.size/1024/1024).toFixed(2)+' MB';
  const url=URL.createObjectURL(f),ext=(f.name.split('.').pop()||'').toLowerCase();
  if(['png','jpg','jpeg','webp'].includes(ext)){const img=document.createElement('img');img.src=url;img.alt='معاينة الملف المختار';img.style.cssText='max-width:100%;max-height:400px;display:block;margin:8px auto';visual.appendChild(img);}
  else if(ext==='pdf'){const frame=document.createElement('iframe');frame.src=url;frame.title='معاينة ملف PDF';frame.style.cssText='width:100%;height:400px;border:1px solid var(--line)';visual.appendChild(frame);readPdfTextOffline(f).then(txt=>{if(file.files?.[0]!==f)return;const pre=document.createElement('pre');pre.textContent=txt||'لم يمكن استخراج نص من PDF؛ ستظل بحاجة لمراجعة الصفحات بعد التأكيد.';pre.style.cssText='white-space:pre-wrap;max-height:220px;overflow:auto;text-align:right';visual.appendChild(pre);}).catch(()=>{});}
  else if(ext==='docx'){visual.textContent='جارٍ تجهيز معاينة محتوى Word...';readDocxOffline(f).then(data=>{if(file.files?.[0]!==f)return;visual.innerHTML='';const pre=document.createElement('pre');pre.textContent=data.text||'لم يتم استخراج نص من الملف.';pre.style.cssText='white-space:pre-wrap;max-height:260px;overflow:auto;text-align:right';visual.appendChild(pre);(data.images||[]).forEach(item=>{const img=document.createElement('img');img.src=item.data;img.alt=item.name||'صورة من ملف Word';img.style.cssText='max-width:100%;max-height:240px;display:block;margin:8px auto';visual.appendChild(img);});}).catch(err=>{visual.textContent='تعذر عرض محتوى Word قبل التأكيد: '+(err.message||'خطأ في قراءة الملف');});}
  else visual.textContent='هذا النوع لا يدعم معاينة المحتوى هنا؛ راجع اسم الملف وحجمه قبل المتابعة.';
 }
 file?.addEventListener('change',previewFile);
 window.openExamImportFromQuestionBank=function(){tab('exams');if(!file){alert('أداة استيراد الامتحانات غير متاحة حاليًا.');return;}file.scrollIntoView({behavior:'smooth',block:'center'});file.click();};
 const baseBank=window.renderQuestionBank;
 if(typeof baseBank==='function')window.renderQuestionBank=function(){const all=db.questions;if(currentCenterAccount?.role==='teacher')db.questions=all.filter(q=>q.teacherPrivate&&String(q.ownerAccountId)===String(currentCenterAccount.id));else db.questions=all.filter(q=>!q.teacherPrivate);try{return baseBank.apply(this,arguments);}finally{db.questions=all;}};
 const baseExams=window.renderExams;
 if(typeof baseExams==='function')window.renderExams=function(){const all=db.exams;if(currentCenterAccount?.role==='teacher')db.exams=all.filter(q=>q.teacherPrivate&&String(q.ownerAccountId)===String(currentCenterAccount.id));else db.exams=all.filter(q=>!q.teacherPrivate);try{return baseExams.apply(this,arguments);}finally{db.exams=all;}};
 const baseTab=window.tab;
 if(typeof baseTab==='function')window.tab=function(id){const result=baseTab.apply(this,arguments);if(currentCenterAccount?.role==='teacher'&&(id==='exams'||id==='questionBank')){if(id==='exams')renderExamGroupTargets();if(id==='questionBank')renderQuestionBank();}return result;};
})();
</script>
"""
if 'id="alfardous-3-8-25-followup"' not in h:
 close=h.rfind('</body></html>')
 if close<0:raise SystemExit('HTML closing marker missing')
 h=h[:close]+followup+'\n'+h[close:]
h=h.replace('<meta name="app-version" content="3.8.24">','<meta name="app-version" content="3.8.27">').replace('<meta name="app-version" content="3.8.25">','<meta name="app-version" content="3.8.27">')
hp.write_text(h,encoding="utf-8")
gp=root/"app/build.gradle";g=gp.read_text(encoding="utf-8")
g=re.sub(r'versionCode\s+\d+','versionCode 407',g)
g=re.sub(r"versionName\s+['\"][^'\"]+['\"]","versionName '3.8.27'",g)
gp.write_text(g,encoding="utf-8")
readme=root/"README-AR.txt"
if readme.exists():readme.write_text(readme.read_text(encoding="utf-8")+"\n\nتحديث 3.8.25: قبول الاسم دون شرط أربعة أجزاء، ومعاينة الملفات، ورفع المدرس للامتحانات وبنك الأسئلة ضمن مجموعاته، وتذكيرات شخصية حرة، وبيانات تواصل منفصلة للمدرس والإدارة.\n",encoding="utf-8")
(root/"tests/teacher-followup-3.8.25.test.cjs").write_text(r'''const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const html=fs.readFileSync(path.join(__dirname,'../app/src/main/assets/index.html'),'utf8');
test('student names are required without a four-word minimum',()=>{
 assert.ok(html.includes('<label>اسم الطالب</label><input id="name" required'));
 assert.ok(html.includes("function validFourPartName(value){return String(value||'').trim().replace(/\\s+/g,' ').length>0;}"));
 assert.ok(!html.includes('length>=4')&&!html.includes("split(' ').filter(Boolean).length<4"));
});
test('teacher contact block is separate and phone input is unique',()=>{
 assert.equal((html.match(/id="teacherPhone"/g)||[]).length,1);
 assert.ok(html.includes('تواصل الإدارة')&&html.includes('رقم هاتف المدرس:'));
});
test('teacher exam and question-bank import is available and group scoped',()=>{
 assert.ok(html.includes("'exams','questionBank','reminders'"));
 assert.ok(html.includes('معاينة الملف قبل تأكيد الاستيراد'));
 assert.ok(html.includes('readDocxOffline(f)')&&html.includes('readPdfTextOffline(f)'));
 assert.ok(html.includes('accountGroupIds().includes(String(g.id))'));
 assert.ok(html.includes("teacherPrivate:currentCenterAccount?.role==='teacher'"));
 assert.ok(html.includes('pool=(db.questions||[]).filter(q=>q.subjectId===subjectId'));
 assert.ok(html.includes("ownerAccountId:currentCenterAccount?.role==='teacher'?currentCenterAccount.id:null,teacherPrivate:currentCenterAccount?.role==='teacher'"));
});
test('personal reminders accept arbitrary minutes and can be postponed',()=>{
 assert.ok(html.includes('id="crBefore" type="number" min="0"'));
 assert.ok(html.includes('window.postponeCenterReminder=function'));
 assert.ok(html.includes('تفعيل إشعارات المنبه'));
 assert.ok(html.includes('مفكرتي وتنبيهاتي'));
 assert.ok(html.includes("if(currentCenterAccount?.role==='teacher'){const sec=$('reminders')"));
 assert.ok(html.includes('تأجيل 10 دقائق'));
 assert.ok(html.includes("new Date(r.date+'T'+String(r.time||'00:00')+':00').getTime"));
 assert.ok(html.includes("ownerAccountId:old?.ownerAccountId||currentCenterAccount?.id||'manager'"));
});
test('release metadata increments without changing application identity',()=>{
 const gradle=fs.readFileSync(path.join(__dirname,'../app/build.gradle'),'utf8');
 assert.ok(html.includes('app-version" content="3.8.25"'));
 assert.ok(gradle.includes('versionCode 407')&&gradle.includes("versionName '3.8.27'"));
 assert.ok(gradle.includes("applicationId 'eg.alfardous.center.fresh'"));
});
''',encoding='utf-8')
print('Applied 3.8.25 follow-up changes and regression tests')


# Complete teacher memo workspace: preview before acceptance, and convert the same file to an electronic exam.
project_html = root / "app/src/main/assets/index.html"
html = project_html.read_text(encoding="utf-8")

teacher_tabs_old = "const TEACHER_TABS=new Set(['home','groups','students','payments','attendance','assessments','interactions']);"
teacher_tabs_new = "const TEACHER_TABS=new Set(['home','groups','students','payments','attendance','assessments','interactions','memos','exams','questionBank','reminders']);"
if teacher_tabs_old in html:
    html = html.replace(teacher_tabs_old, teacher_tabs_new, 1)
elif teacher_tabs_new not in html:
    raise SystemExit("Missing teacher tab permission anchor")

memo_submit = '<button class="btn gold" type="submit">حفظ المذكرة / المراجعة ورفع الملف</button>'
memo_preview_markup = (
    '<div id="teacherMemoFilePreview" class="panel hidden" style="margin-top:10px;padding:10px">'
    '<strong>معاينة ملف المذكرة قبل الموافقة والحفظ</strong>'
    '<div id="teacherMemoFilePreviewBody" style="max-height:420px;overflow:auto;margin-top:8px"></div>'
    '<div class="actions" style="margin-top:10px">'
    '<button id="teacherMemoFileAccept" type="button" class="btn gold" disabled>موافقة على الملف المعاين</button>'
    '<button id="teacherMemoFileConvert" type="button" class="btn light" disabled>تحويل الملف إلى امتحان إلكتروني</button>'
    '</div><p id="teacherMemoFileState" class="hint">لن يتم حفظ الملف قبل معاينته والموافقة عليه.</p></div>'
)
if memo_submit in html and 'id="teacherMemoFilePreview"' not in html:
    html = html.replace(memo_submit, memo_preview_markup + memo_submit, 1)
elif 'id="teacherMemoFilePreview"' not in html:
    raise SystemExit("Missing memo submit button for preview insertion")

# A teacher-private memo is visible only to students attached to that teacher.
html = html.replace(
    "const items=(db.memos||[]).filter(m=>String(m.grade||'')===String(st.grade||''));",
    "const items=(db.memos||[]).filter(m=>String(m.grade||'')===String(st.grade||'')&&(!m.teacherPrivate||String(m.ownerAccountId||'')===String(st.ownerAccountId||currentCenterAccount?.ownerAccountId||'')));"
)
html = html.replace(
    "const memos=(db.memos||[]).filter(m=>String(m.grade||'')===String(st.grade||''));",
    "const memos=(db.memos||[]).filter(m=>String(m.grade||'')===String(st.grade||'')&&(!m.teacherPrivate||String(m.ownerAccountId||'')===String(st.ownerAccountId||currentCenterAccount?.ownerAccountId||'')));"
)

# The original import button must not bypass the visible file preview and confirmation.
direct_import = '<button type="button" class="btn gold" onclick="importExamDocument()">قراءة الملف وتجهيز المعاينة</button>'
confirmed_import = '<button type="button" class="btn gold" onclick="confirmExamFileImport()">قراءة الملف بعد المعاينة والموافقة</button>'
if direct_import in html:
    html = html.replace(direct_import, confirmed_import, 1)
elif confirmed_import not in html:
    raise SystemExit("Missing exam import action button")

# Gate exam import until its image/PDF/DOCX preview has completed.
html = html.replace(
    "window.confirmExamFileImport=function(){if(file&&file.files&&file.files[0])importExamDocument(file.files[0]);};",
    "window.__examFilePreviewReady=false;window.confirmExamFileImport=function(){if(!window.__examFilePreviewReady){alert('انتظر اكتمال معاينة الملف أولًا قبل تأكيده.');return;}if(file&&file.files&&file.files[0])importExamDocument(file.files[0]);};",
    1
)
html = html.replace(
    "function previewFile(){\n  const f=file?.files?.[0]",
    "function previewFile(){\n  window.__examFilePreviewReady=false;\n  const f=file?.files?.[0]",
    1
)
html = html.replace(
    "visual.appendChild(img);}\n  else if(ext==='pdf')",
    "visual.appendChild(img);window.__examFilePreviewReady=true;}\n  else if(ext==='pdf')",
    1
)
html = html.replace(
    "visual.appendChild(frame);readPdfTextOffline(f)",
    "visual.appendChild(frame);window.__examFilePreviewReady=true;readPdfTextOffline(f)",
    1
)
html = html.replace(
    "visual.appendChild(img);});}).catch(err=>{visual.textContent='تعذر عرض محتوى Word قبل التأكيد:",
    "visual.appendChild(img);});window.__examFilePreviewReady=true;}).catch(err=>{visual.textContent='تعذر عرض محتوى Word قبل التأكيد:",
    1
)

teacher_memo_script = r'''<script id="teacher-memo-file-preview-3-8-25">
(function(){
 'use strict';
 const byId=function(id){return document.getElementById(id);};
 const isTeacher=function(){return currentCenterAccount&&currentCenterAccount.role==='teacher';};
 const owner=function(){return String(currentCenterAccount&&currentCenterAccount.id||'');};
 const input=byId('memoFile'),form=byId('memoForm'),panel=byId('teacherMemoFilePreview');
 const body=byId('teacherMemoFilePreviewBody'),accept=byId('teacherMemoFileAccept'),convert=byId('teacherMemoFileConvert'),state=byId('teacherMemoFileState');
 window.__teacherMemoFileApproved=false;
 window.__teacherMemoFileImages=[];
 if(input&&panel&&body&&accept&&convert){
  input.addEventListener('change',async function(){
   window.__teacherMemoFileApproved=false;window.__teacherMemoFileImages=[];
   accept.disabled=true;convert.disabled=true;body.innerHTML='';
   const f=input.files&&input.files[0];
   if(!f){panel.classList.add('hidden');return;}
   panel.classList.remove('hidden');state.textContent='جارٍ تجهيز المعاينة...';
   if(f.size>8*1024*1024){body.textContent='حجم الملف أكبر من 8 ميجابايت.';state.textContent='اختر ملفًا أصغر من 8 ميجابايت.';return;}
   const ext=(f.name.split('.').pop()||'').toLowerCase();
   try{
    if(['png','jpg','jpeg','webp'].includes(ext)){
     const url=URL.createObjectURL(f),img=document.createElement('img');
     img.src=url;img.alt='معاينة صورة المذكرة';img.style.cssText='display:block;max-width:100%;max-height:400px;object-fit:contain;margin:auto';
     body.appendChild(img);
     const data=await new Promise(function(resolve,reject){const r=new FileReader();r.onload=function(){resolve(String(r.result));};r.onerror=function(){reject(r.error||new Error('تعذرت قراءة الصورة'));};r.readAsDataURL(f);});
     window.__teacherMemoFileImages=[{name:f.name,data:data}];
    }else if(ext==='pdf'){
     const url=URL.createObjectURL(f),frame=document.createElement('iframe');
     frame.src=url;frame.title='معاينة ملف PDF';frame.style.cssText='width:100%;height:400px;border:1px solid var(--line)';
     body.appendChild(frame);
     if(typeof readPdfTextOffline==='function'){
      const text=await readPdfTextOffline(f);
      if(text&&!byId('memoContent').value.trim())byId('memoContent').value=text;
      if(text){const pre=document.createElement('pre');pre.textContent=text;pre.style.cssText='white-space:pre-wrap;max-height:220px;overflow:auto;text-align:right';body.appendChild(pre);}
     }
    }else if(ext==='docx'&&typeof readDocxOffline==='function'){
     const parsed=await readDocxOffline(f),pre=document.createElement('pre');
     pre.textContent=parsed.text||'لم يتم استخراج نص من الملف.';
     pre.style.cssText='white-space:pre-wrap;max-height:260px;overflow:auto;text-align:right';
     body.appendChild(pre);window.__teacherMemoFileImages=parsed.images||[];
     (parsed.images||[]).forEach(function(item){const img=document.createElement('img');img.src=item.data;img.alt=item.name||'صورة من المذكرة';img.style.cssText='display:block;max-width:100%;max-height:240px;margin:8px auto';body.appendChild(img);});
     if(parsed.text&&!byId('memoContent').value.trim())byId('memoContent').value=parsed.text;
    }else if(ext==='doc'){
     body.textContent='لا يمكن معاينة صيغة DOC القديمة داخل التطبيق. احفظ الملف بصيغة DOCX أو PDF ثم أعد اختياره.';
     state.textContent='المعاينة غير مكتملة؛ لم تتم الموافقة على الملف.';
     return;
    }else{
     body.textContent='نوع الملف غير مدعوم للمعاينة. اختر PDF أو DOCX أو صورة.';
     state.textContent='المعاينة غير متاحة لهذا النوع.';
     return;
    }
    accept.disabled=false;convert.disabled=false;state.textContent='راجع الملف، ثم وافق عليه أو حوّله إلى امتحان إلكتروني.';
   }catch(err){
    body.textContent='تعذرت معاينة الملف: '+(err&&err.message||'خطأ في القراءة');
    state.textContent='لم تتم الموافقة على الملف.';
   }
  });
  accept.addEventListener('click',function(){
   if(!input.files||!input.files[0])return;
   window.__teacherMemoFileApproved=true;state.textContent='تمت الموافقة على الملف المعاين. يمكنك الآن حفظ المذكرة.';
  });
  convert.addEventListener('click',function(){
   if(!input.files||!input.files[0]||!window.__teacherMemoFileApproved){alert('عاين الملف ووافق عليه أولًا قبل تحويله.');return;}
   const grade=byId('memoGrade'),title=byId('memoTitle'),examGrade=byId('examImportGrade'),examTitle=byId('examImportTitle');
   if(examGrade&&grade)examGrade.value=grade.value;
   if(examTitle)examTitle.value=(title&&title.value.trim())||input.files[0].name;
   if(typeof window.tab==='function')window.tab('exams');
   if(typeof window.importExamDocument==='function')window.importExamDocument(input.files[0]);
   else alert('أداة تحويل الملف إلى امتحان غير متاحة حاليًا.');
  });
 }
 if(form){
  const baseSubmit=form.onsubmit;
  if(typeof baseSubmit==='function')form.onsubmit=async function(e){
   const f=input&&input.files&&input.files[0];
   if(f&&!window.__teacherMemoFileApproved){e.preventDefault();alert('عاين الملف أولًا واضغط «موافقة على الملف المعاين» قبل حفظ المذكرة.');return;}
   const before=new Set((db.memos||[]).map(function(m){return String(m.id);}));
   const result=await baseSubmit.call(this,e);
   if(isTeacher()){
    (db.memos||[]).filter(function(m){return !before.has(String(m.id));}).forEach(function(m){m.teacherPrivate=true;m.ownerAccountId=owner();m.createdByAccountId=owner();if(window.__teacherMemoFileImages.length)m.images=window.__teacherMemoFileImages;});
    save();window.renderMemos&&window.renderMemos();
   }
   window.__teacherMemoFileApproved=false;window.__teacherMemoFileImages=[];
   if(panel)panel.classList.add('hidden');
   return result;
  };
 }
 const baseRender=window.renderMemos;
 if(typeof baseRender==='function')window.renderMemos=function(){
  const all=db.memos;
  db.memos=isTeacher()?all.filter(function(m){return m.teacherPrivate===true&&String(m.ownerAccountId||'')===owner();}):all.filter(function(m){return !m.teacherPrivate;});
  try{return baseRender.apply(this,arguments);}finally{db.memos=all;}
 };
 const guard=function(name){
  const base=window[name];if(typeof base!=='function')return;
  window[name]=function(id){
   if(isTeacher()){
    const m=(db.memos||[]).find(function(x){return String(x.id)===String(id);});
    if(!m||m.teacherPrivate!==true||String(m.ownerAccountId||'')!==owner()){alert('هذه المذكرة لا تخص حسابك.');return;}
   }
   return base.apply(this,arguments);
  };
 };
 ['editMemo','deleteMemo','viewMemo','printMemo','downloadMemoAttachment'].forEach(guard);
 const baseTab=window.tab;
 if(typeof baseTab==='function')window.tab=function(id){const result=baseTab.apply(this,arguments);if(isTeacher()&&id==='memos')window.renderMemos&&window.renderMemos();return result;};
})();
</script>
'''
if 'id="teacher-memo-file-preview-3-8-25"' not in html:
    close = html.rfind("</body></html>")
    if close < 0:
        raise SystemExit("Missing HTML closing marker for teacher memo preview")
    html = html[:close] + teacher_memo_script + "\n" + html[close:]

# Permit teacher exam authoring actions only inside the teacher's own workspace.
# The original manager-only guard blocks these actions for every signed-in account.
import re as _re
_guard = _re.search(r"const managerOnly=\[(.*?)\];\s*for\(const name of managerOnly\)", html, _re.S)
if not _guard:
    raise SystemExit("Could not find manager-only action guard for teacher exam scoping")
_guard_names = _guard.group(1)
_allowed_teacher_actions = {"editExam", "deleteExam", "saveImportedExamAsElectronic", "saveImportedExamBoth", "saveBankQuestion"}
_guard_list = [x.strip().strip("'\\\"") for x in _guard_names.split(",") if x.strip()]
_guard_remaining = [x for x in _guard_list if x not in _allowed_teacher_actions]
_new_guard = (
    "const managerOnly=[" + ",".join("'" + x + "'" for x in _guard_remaining) + "];"
    "for(const name of managerOnly){const fn=window[name];if(typeof fn==='function')window[name]=function(...args){if(currentCenterAccount)return deny('هذه العملية متاحة للمدير فقط.');return fn.apply(this,args);};}"
    "const teacherExamActions=['editExam','deleteExam','saveImportedExamAsElectronic','saveImportedExamBoth','saveBankQuestion'];"
    "for(const name of teacherExamActions){const fn=window[name];if(typeof fn==='function')window[name]=function(...args){"
    "if(!currentCenterAccount)return fn.apply(this,args);"
    "if(currentCenterAccount.role!=='teacher')return deny('هذه العملية متاحة للمدير أو المدرس صاحب المحتوى فقط.');"
    "if(name==='editExam'||name==='deleteExam'){const item=(db.exams||[]).find(x=>String(x.id)===String(args[0]));"
    "if(!item||item.teacherPrivate!==true||String(item.ownerAccountId||'')!==String(currentCenterAccount.id))return deny('لا يمكنك تعديل أو حذف امتحان لا يخص حسابك.');}"
    "return fn.apply(this,args);};}"
)
html = html[:_guard.start()] + _new_guard + html[_guard.end():]

project_html.write_text(html, encoding="utf-8")

# Keep the delivered project guide aligned with the built application.
readme = root / "README-AR.txt"
if readme.exists():
    guide = readme.read_text(encoding="utf-8")
    guide = guide.replace("النسخة المستقلة 3.8.15", "النسخة المستقلة 3.8.25")
    guide = re.sub(r"الإصدار:\s*3\.8\.15\s*—\s*versionCode\s*396", "الإصدار: 3.8.25 — versionCode 407", guide, count=1)
    guide += "\n\nإضافات 3.8.25:\n- إتاحة قسم المذكرات للمدرس مع فصل مذكراته عن الإدارة وبقية المدرسين.\n- معاينة ملف المذكرة قبل الموافقة والحفظ، مع إمكانية تحويل الملف نفسه إلى امتحان إلكتروني ومراجعة الأسئلة قبل الاعتماد.\n- منع بدء استيراد ملف الامتحان قبل اكتمال معاينته والموافقة عليه.\n- تخصيص المذكرات المنشأة بواسطة المدرس لطلابه المرتبطين بحسابه فقط.\n"
    readme.write_text(guide, encoding="utf-8")

# Extend the build-time regression suite for the teacher memo workflow.
test_file = root / "tests/teacher-followup-3.8.25.test.cjs"
if test_file.exists():
    tests = test_file.read_text(encoding="utf-8")
    tests += r'''


test('teacher exam targets include their own private groups without exposing other teachers groups',()=>{
 assert.ok(html.includes("g.grade===grade&&(currentCenterAccount?.role==='teacher'?accountGroupIds().includes(String(g.id)):!g.teacherPrivate)"));
});
test('teacher exam authoring actions are enabled only with strict owner scoping',()=>{
 const guard=html.match(/const managerOnly=\[([^\]]+)\]/);
 assert.ok(guard);
 for(const name of ['editExam','deleteExam','saveImportedExamAsElectronic','saveImportedExamBoth','saveBankQuestion'])assert.ok(!guard[1].includes(name));
 assert.ok(html.includes("const teacherExamActions=['editExam','deleteExam','saveImportedExamAsElectronic','saveImportedExamBoth','saveBankQuestion']"));
 assert.ok(html.includes("currentCenterAccount.role!=='teacher'"));
 assert.ok(html.includes("item.teacherPrivate!==true||String(item.ownerAccountId||'')!==String(currentCenterAccount.id)"));
});

test('teacher memo workspace previews and approves files before saving',()=>{
 assert.ok(html.includes("'memos','exams','questionBank','reminders'"));
 assert.ok(html.includes('id="teacherMemoFilePreview"'));
 assert.ok(html.includes('موافقة على الملف المعاين'));
 assert.ok(html.includes('window.__teacherMemoFileApproved'));
 assert.ok(html.includes('readDocxOffline(f)'));
 assert.ok(html.includes('readPdfTextOffline(f)'));
 assert.ok(html.includes('عاين الملف أولًا واضغط'));
 assert.ok(html.includes("m.teacherPrivate===true&&String(m.ownerAccountId||'')===owner()"));
});
test('teacher can convert an approved memo file into an electronic exam',()=>{
 assert.ok(html.includes('تحويل الملف إلى امتحان إلكتروني'));
 assert.ok(html.includes('window.importExamDocument(input.files[0])'));
 assert.ok(html.includes("window.tab('exams')"));
});
test('exam file import cannot bypass the completed preview',()=>{
 assert.ok(html.includes('window.__examFilePreviewReady'));
 assert.ok(html.includes('انتظر اكتمال معاينة الملف أولًا'));
 assert.ok(!html.includes('onclick="importExamDocument()">قراءة الملف وتجهيز المعاينة</button>'));
});
test('teacher memo records are isolated from manager and other students',()=>{
 assert.ok(html.includes("m.teacherPrivate||String(m.ownerAccountId||'')===String(st.ownerAccountId||currentCenterAccount?.ownerAccountId||'')"));
});
'''
    test_file.write_text(tests, encoding="utf-8")


# Keep regression assertions aligned with the new preview-confirmation flow and release metadata.
followup_test = root / "tests/teacher-followup-3.8.25.test.cjs"
if followup_test.exists():
    tests = followup_test.read_text(encoding="utf-8")
    tests = tests.replace('content="3.8.25"', 'content="3.8.27"')
    tests = tests.replace("versionCode 405", "versionCode 407")
    tests = tests.replace("versionName '3.8.25'", "versionName '3.8.27'")
    followup_test.write_text(tests, encoding="utf-8")

legacy_import_test = root / "tests/file-import.test.cjs"
if legacy_import_test.exists():
    tests = legacy_import_test.read_text(encoding="utf-8")
    tests = tests.replace("/importExamDocument\\\\(\\\\)/", "/confirmExamFileImport\\\\(\\\\)/")
    legacy_import_test.write_text(tests, encoding="utf-8")

print("Completed teacher memo preview, conversion, ownership, and import confirmation gates.")