#!/usr/bin/env python3
from pathlib import Path
import os, re

root = Path(os.environ["PROJECT_ROOT"])
html_path = root / "app/src/main/assets/index.html"
gradle_path = root / "app/build.gradle"
html = html_path.read_text(encoding="utf-8")
gradle = gradle_path.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if old in html:
        html = html.replace(old, new, 1)
    elif new not in html:
        raise SystemExit("Missing patch anchor: " + label)

# Give each teacher a contact number and let the manager maintain the center number.
once(
    '<input id="teacherName" required placeholder="اسم المدرس">',
    '<input id="teacherName" required placeholder="اسم المدرس"><label>رقم هاتف المدرس</label><input id="teacherPhone" inputmode="tel" placeholder="01xxxxxxxxx">',
    "teacher phone field"
)
once(
    '<p>رقم واتساب الأعمال: <strong dir="ltr">01063637705</strong></p><button class="btn light" type="button" onclick="openBusinessWhatsApp()">فتح واتساب أعمال السنتر</button>',
    '<p>رقم واتساب الأعمال: <strong dir="ltr">01063637705</strong></p><button class="btn light" type="button" onclick="openBusinessWhatsApp()">فتح واتساب أعمال السنتر</button><div class="panel" style="margin:12px 0"><label>رقم هاتف الإدارة الذي يظهر للمدرسين</label><input id="managementPhone" inputmode="tel" placeholder="رقم الإدارة"><button type="button" class="btn gold" onclick="saveManagementPhone()">حفظ رقم الإدارة</button></div>',
    "management phone field"
)

# Older group-edit code is reused, but the teacher must only be offered their own groups.
once("wrap.innerHTML=(db.groups||[]).filter(g=>g.active!==false).map(g=>","wrap.innerHTML=(db.groups||[]).filter(g=>g.active!==false&&!g.teacherPrivate).map(g=>","manager account group picker privacy")
old_group_options = "let groupOptions=db.groups.filter(g=>g.grade===st.grade&&g.active!==false);"
old_duplicate = "const duplicate=db.groups.find(g=>String(g.id)!==String(editingGroupId)&&g.active!==false&&String(g.grade)===String(grade)&&String(g.subjectId||'social-studies')===String(subjectId)&&String(g.name||'').trim().toLocaleLowerCase('ar')===name.toLocaleLowerCase('ar'));"
new_duplicate = "const duplicate=db.groups.find(g=>String(g.id)!==String(editingGroupId)&&g.active!==false&&String(g.grade)===String(grade)&&String(g.subjectId||'social-studies')===String(subjectId)&&String(g.name||'').trim().toLocaleLowerCase('ar')===name.toLocaleLowerCase('ar')&&(!currentCenterAccount||currentCenterAccount.role!=='teacher'||String(g.teacherId)===String(currentCenterAccount.personId)));"
once(old_duplicate,new_duplicate,'teacher group duplicate scope')
interaction_anchor = "const allowedGroups=()=>{const rows=(db.groups||[]).filter(g=>g.active!==false);return currentCenterAccount?.role==='teacher'?rows.filter(g=>accountGroupIds().includes(String(g.id))):rows;};"
interaction_replacement = "const allowedGroups=()=>{const rows=(db.groups||[]).filter(g=>g.active!==false);return currentCenterAccount?.role==='teacher'?rows.filter(g=>accountGroupIds().includes(String(g.id))):rows.filter(g=>!g.teacherPrivate);};"
once(interaction_anchor,interaction_replacement,'manager interaction group privacy')
new_group_options = old_group_options + "if(window.__teacherAllowedGroupIds)groupOptions=groupOptions.filter(g=>window.__teacherAllowedGroupIds.indexOf(String(g.id))>=0);"

# Keep management-only selectors away from teacher-private groups.
once("const assignedIds=currentCenterAccount?.role==='teacher'?new Set((currentCenterAccount.groupIds||[]).map(String)):null;","const assignedIds=currentCenterAccount?.role==='teacher'?new Set(accountGroupIds().map(String)):null;","teacher dynamic group filter")
once("const groups=(db.groups||[]).filter(g=>(!assignedIds||assignedIds.has(String(g.id)))&&(!grade.value||String(g.grade)===grade.value));","const groups=(db.groups||[]).filter(g=>(assignedIds?assignedIds.has(String(g.id)):!g.teacherPrivate)&&(!grade.value||String(g.grade)===grade.value));","management private group filter")
once("const gs=db.groups.filter(g=>g.grade===grade);","const gs=db.groups.filter(g=>g.grade===grade&&!g.teacherPrivate);","manager exam group privacy")
once("(db.groups||[]).filter(g=>g.active!==false).map(g=>`<option value=\"${esc(g.id)}\">","(db.groups||[]).filter(g=>g.active!==false&&!g.teacherPrivate).map(g=>`<option value=\"${esc(g.id)}\">","manager homework group privacy")
question_group_old = "db.groups.filter(g=>g.grade===grade&&g.active!==false)"
question_group_new = "db.groups.filter(g=>g.grade===grade&&g.active!==false&&!g.teacherPrivate)"
if question_group_old in html: html=html.replace(question_group_old,question_group_new,1)
reminder_anchor = "function fillReminderGroups(){"
if reminder_anchor in html:
    pos=html.index(reminder_anchor)
    at=html.find(".filter(g=>g.active!==false)",pos)
    if at>=0: html=html[:at]+html[at:].replace(".filter(g=>g.active!==false)",".filter(g=>g.active!==false&&!g.teacherPrivate)",1)
once(old_group_options, new_group_options, "teacher-scoped student group edit list")

# Remove the old requirement that a teacher account must be assigned an existing group.
old_requirement = "if(role==='teacher'&&!groupIds.length){alert('اختر مجموعة واحدة على الأقل للمدرس.');return;}"
html = html.replace(old_requirement, "", 1)

# Keep attendance and classroom interaction records private when they belong to teacher-owned students/groups.
once("const students=db.students.filter(st=>!st.archived&&String(st.groupId)===String(groupId)&&String(st.grade||'').trim()===String(grade).trim());",
     "const students=db.students.filter(st=>!st.archived&&String(st.groupId)===String(groupId)&&String(st.grade||'').trim()===String(grade).trim()&&(currentCenterAccount?.role==='teacher'||!st.teacherPrivate));",
     "management attendance student privacy")
once("const rows=(db.interactionRecords||[]).filter(r=>ids.has(String(r.groupId))).slice().sort",
     "const rows=(db.interactionRecords||[]).filter(r=>ids.has(String(r.groupId))&&(currentCenterAccount?.role==='teacher'?(!r.teacherPrivate||String(r.ownerAccountId)===String(currentCenterAccount.id)):!r.teacherPrivate)).slice().sort",
     "interaction privacy filter")
once("studentName:student.name,lesson,level,notes:$i('interactionNotes').value.trim(),",
     "studentName:student.name,teacherPrivate:!!(student.teacherPrivate||group.teacherPrivate),ownerAccountId:(student.teacherPrivate||group.teacherPrivate)?(currentCenterAccount?.id||''):null,lesson,level,notes:$i('interactionNotes').value.trim(),",
     "interaction record ownership")
once("if(currentCenterAccount?.role==='teacher'&&!accountGroupIds().includes(String(r.groupId))){alert('هذا السجل خارج المجموعات المسندة إليك.');return;}if(currentCenterAccount?.role==='student'){alert('لا تملك صلاحية تعديل سجلات التفاعل.');return;}editingId=r.id;",
     "if(currentCenterAccount?.role==='teacher'&&(!accountGroupIds().includes(String(r.groupId))||(r.teacherPrivate&&String(r.ownerAccountId)!==String(currentCenterAccount.id)))){alert('هذا السجل خارج المجموعات المسندة إليك.');return;}if(currentCenterAccount?.role==='student'){alert('لا تملك صلاحية تعديل سجلات التفاعل.');return;}editingId=r.id;",
     "interaction edit ownership")
once("if(currentCenterAccount?.role==='teacher'&&!accountGroupIds().includes(String(r.groupId))){alert('هذا السجل خارج المجموعات المسندة إليك.');return;}if(currentCenterAccount?.role==='student'||!confirm",
     "if(currentCenterAccount?.role==='teacher'&&(!accountGroupIds().includes(String(r.groupId))||(r.teacherPrivate&&String(r.ownerAccountId)!==String(currentCenterAccount.id)))){alert('هذا السجل خارج المجموعات المسندة إليك.');return;}if(currentCenterAccount?.role==='student'||!confirm",
     "interaction delete ownership")

workspace = r"""
<script id="alfardous-teacher-workspace-v3821">
(function(){
 'use strict';
 if(typeof db==='undefined'||!db)return;
 db.accounts=Array.isArray(db.accounts)?db.accounts:[];
 db.teachers=Array.isArray(db.teachers)?db.teachers:[];
 db.groups=Array.isArray(db.groups)?db.groups:[];
 db.students=Array.isArray(db.students)?db.students:[];
 db.payments=Array.isArray(db.payments)?db.payments:[];
 db.settings=db.settings&&typeof db.settings==='object'?db.settings:{};

 const isTeacher=()=>!!(currentCenterAccount&&currentCenterAccount.role==='teacher');
 const mutationTeacher=()=>isTeacher()?currentCenterAccount:(window.__teacherMutationAccount&&window.__teacherMutationAccount.role==='teacher'?window.__teacherMutationAccount:null);
 const groupsForAccount=a=>{const ids=new Set();if(a&&a.role==='teacher')(db.groups||[]).forEach(g=>{if(String(g.ownerAccountId||'')===String(a.id)&&String(g.ownerTeacherId||'')===String(a.personId))ids.add(String(g.id));});return ids;};
 const teacherRecord=()=>isTeacher()?db.teachers.find(t=>String(t.id)===String(currentCenterAccount.personId)):null;
 const escText=v=>typeof esc==='function'?esc(String(v??'')):String(v??'');
 const teacherOwnsGroup=g=>!!(g&&isTeacher()&&(
   String(g.ownerAccountId||'')===String(currentCenterAccount.id) ||
   (String(g.ownerTeacherId||'')===String(currentCenterAccount.personId)&&String(g.ownerAccountId||'')===String(currentCenterAccount.id))
 ));
 const allowedGroupSet=()=>{
   const account=mutationTeacher();
   return account?groupsForAccount(account):new Set();
 };
 window.accountGroupIds=function(){return Array.from(allowedGroupSet());};
 window.accountAllowed=function(tabId){
   if(!currentCenterAccount)return true;
   if(currentCenterAccount.role==='teacher')return new Set(['home','groups','students','studentFile','attendance','assessments','interactions','payments']).has(tabId);
   if(currentCenterAccount.role==='student')return tabId==='studentPortal';
   return false;
 };
 const teacherStudent=st=>!!(st&&isTeacher()&&allowedGroupSet().has(String(st.groupId)));
 const visiblePayments=()=>db.payments.filter(p=>{
   const st=db.students.find(x=>String(x.id)===String(p.studentId));
   return st&&teacherStudent(st);
 });
 // Receipt access must follow the same ownership rule as the payment list.
 const basePrintReceipt=window.printReceipt;
 window.printReceipt=function(serial){
   if(isTeacher()){
     const p=db.payments.find(x=>String(x.serial||x.receiptNo||'')===String(serial||''));
     const st=p&&db.students.find(x=>String(x.id)===String(p.studentId));
     if(!p||!teacherStudent(st)){alert('الإيصال غير تابع لمجموعات حسابك.');return;}
   }
   return basePrintReceipt?basePrintReceipt.apply(this,arguments):undefined;
 };

 // Allow a teacher account to start without manager-assigned groups and acquire only groups it creates.
 function syncTeacherGroupSelect(){
   if(!isTeacher())return;
   const sel=$('groupTeacher'),t=teacherRecord();
   if(!sel||!t)return;
   sel.value=String(t.id);
   sel.disabled=true;
   sel.required=false;
 }
 function restoreGroupTeacherSelect(){
   const sel=$('groupTeacher');
   if(!sel)return;
   sel.disabled=false;
   sel.required=true;
 }
 function refreshTeacherHeader(){
   const banner=$('accountSessionBanner');
   if(!banner||!isTeacher())return;
   const t=teacherRecord()||{};
   const management=db.settings.managementPhone||'01063637705';
   banner.textContent='المدرس: '+(t.name||currentCenterAccount.personName||'')+
     ' — هاتف المدرس: '+(t.phone||'غير مسجل')+
     ' — هاتف الإدارة: '+management+
     ' — كود الدخول: '+(currentCenterAccount.code||'');
 }
 window.saveManagementPhone=function(){
   if(currentCenterAccount){alert('تعديل رقم الإدارة متاح للمدير فقط.');return;}
   const value=String($('managementPhone')?.value||'').trim();
   if(value&&!/^\+?[0-9٠-٩\s()-]{7,20}$/.test(value)){alert('رقم هاتف الإدارة غير صحيح.');return;}
   db.settings.managementPhone=value;
   if(!save())return;
   alert('تم حفظ رقم هاتف الإدارة.');
 };
 const settingsPhone=$('managementPhone');
 if(settingsPhone)settingsPhone.value=db.settings.managementPhone||'01063637705';

 // Keep teacher contact data with the teacher record, without changing the manager identity.
 const teacherForm=$('teacherForm');
 if(teacherForm){
   teacherForm.onsubmit=function(e){
     e.preventDefault();
     if(currentCenterAccount){alert('إضافة المدرسين متاحة للمدير فقط.');return;}
     const name=String($('teacherName')?.value||'').trim();
     const phone=String($('teacherPhone')?.value||'').trim();
     const salary=Number($('teacherSalary')?.value);
     if(!name||!Number.isFinite(salary)||salary<0){alert('راجع اسم المدرس والأجر الشهري.');return;}
     if(phone&&!/^\+?[0-9٠-٩\s()-]{7,20}$/.test(phone)){alert('رقم هاتف المدرس غير صحيح.');return;}
     const t={id:Date.now()+Math.floor(Math.random()*10000),name,phone,salary,active:true,hiredAt:today};
     db.teachers.push(t);
     if(!save()){db.teachers.pop();return;}
     e.target.reset();
     if(typeof renderSubjects==='function')renderSubjects();
     if(typeof renderFinance==='function')renderFinance();
     if(typeof refreshAccountPeople==='function')refreshAccountPeople();
   };
 }
 window.editTeacher=function(id){
   if(currentCenterAccount){alert('تعديل بيانات المدرسين متاح للمدير فقط.');return;}
   const t=db.teachers.find(x=>String(x.id)===String(id));if(!t)return;
   const name=prompt('اسم المدرس:',t.name||'');if(name===null)return;
   const phone=prompt('رقم هاتف المدرس:',t.phone||'');if(phone===null)return;
   const salaryText=prompt('الأجر الشهري الثابت بالجنيه:',String(t.salary??0));if(salaryText===null)return;
   const salary=Number(salaryText);
   if(!name.trim()||!Number.isFinite(salary)||salary<0){alert('راجع الاسم والأجر.');return;}
   if(phone.trim()&&!/^\+?[0-9٠-٩\s()-]{7,20}$/.test(phone.trim())){alert('رقم الهاتف غير صحيح.');return;}
   const oldName=t.name;
   t.name=name.trim();t.phone=phone.trim();t.salary=salary;t.updatedAt=new Date().toISOString();
   db.groups.forEach(g=>{if(String(g.teacherId)===String(t.id)){g.teacher=t.name;}});
   db.students.forEach(st=>{if(String(st.teacher||'').trim()===String(oldName||'').trim()){st.teacher=t.name;}});
   if(!save())return;
   if(typeof renderFinance==='function')renderFinance();
   if(typeof renderSubjects==='function')renderSubjects();
 };

 // A teacher sees only assigned groups and groups created in their own account.
 const baseActiveStudents=window.activeStudents;
 window.activeStudents=function(){
   const rows=typeof baseActiveStudents==='function'?baseActiveStudents():db.students.filter(st=>!st.archived);
   if(currentCenterAccount?.role==='student')return rows.filter(st=>String(st.id)===String(currentCenterAccount.personId));
   const mutation=mutationTeacher();if(mutation){const ids=groupsForAccount(mutation);return rows.filter(st=>ids.has(String(st.groupId)));}
   return rows.filter(st=>!st.teacherPrivate);
 };
 const baseGroupOptions=window.renderGroupOptions;
 if(typeof baseGroupOptions==='function')window.renderGroupOptions=function(){
   baseGroupOptions();
   if(!isTeacher()){const sel=$('studentGroup');if(sel)[...sel.options].forEach(o=>{if(o.value&&db.groups.find(g=>String(g.id)===String(o.value))?.teacherPrivate)o.remove();});return;}
   const sel=$('studentGroup');if(!sel)return;
   const ids=allowedGroupSet(),keep=sel.value;
   [...sel.options].forEach(o=>{if(o.value&&!ids.has(String(o.value)))o.remove();});
   if(!ids.has(String(keep)))sel.value='';
   const g=db.groups.find(x=>String(x.id)===String(sel.value));
   if($('fee'))$('fee').value=g?Number(g.fee||0):0;
 };
 const baseAttendanceOptions=window.renderAttendanceGroupOptions;
 if(typeof baseAttendanceOptions==='function')window.renderAttendanceGroupOptions=function(){
   baseAttendanceOptions();
   if(!isTeacher()){const sel=$('attGroup');if(sel)[...sel.options].forEach(o=>{if(o.value&&db.groups.find(g=>String(g.id)===String(o.value))?.teacherPrivate)o.remove();});const grade=$('attGrade');if(grade){const allowed=new Set(db.groups.filter(g=>g.active!==false&&!g.teacherPrivate).map(g=>String(g.grade||'')));[...grade.options].forEach(o=>{if(o.value&&!allowed.has(String(o.value)))o.remove();});}return;}
   const ids=allowedGroupSet(),sel=$('attGroup');
   if(sel){[...sel.options].forEach(o=>{if(o.value&&!ids.has(String(o.value)))o.remove();});if(!ids.has(String(sel.value)))sel.value='';}
   const grade=$('attGrade');
   if(grade){const allowedGrades=new Set(db.groups.filter(g=>ids.has(String(g.id))&&g.active!==false).map(g=>String(g.grade||'')));[...grade.options].forEach(o=>{if(o.value&&!allowedGrades.has(String(o.value)))o.remove();});if(!allowedGrades.has(String(grade.value)))grade.value='';}
 };
 window.renderGroupRows=function(){
   const body=$('groupRows');if(!body)return;
   const rows=isTeacher()?db.groups.filter(g=>allowedGroupSet().has(String(g.id))):(db.groups||[]);
   body.innerHTML=rows.length?rows.map(g=>{
     const count=db.students.filter(st=>!st.archived&&String(st.groupId)===String(g.id)&&(isTeacher()||!st.teacherPrivate)).length;
     const subject=db.subjects.find(x=>String(x.id)===String(g.subjectId||'social-studies'))?.name||'الدراسات الاجتماعية';
     const actions=isTeacher()
       ?'<button type="button" class="btn light" onclick="editGroup('+JSON.stringify(g.id)+')">تعديل</button><button type="button" class="btn light" onclick="toggleGroupActive('+JSON.stringify(g.id)+')">'+(g.active===false?'إعادة تفعيل':'إيقاف مؤقت')+'</button>'
       :'<button type="button" class="btn light" onclick="editGroup('+JSON.stringify(g.id)+')">تعديل</button><button type="button" class="btn light" onclick="toggleGroupActive('+JSON.stringify(g.id)+')">'+(g.active===false?'إعادة تفعيل':'إيقاف مؤقت')+'</button>';
     return '<tr><td>'+escText(g.name)+'<br><small>'+escText(subject)+' — '+escText(g.teacher||'بدون مدرس')+'<br>'+count+' طالب نشط</small></td><td>'+escText(g.grade)+'</td><td>'+escText((g.days||[]).join('، '))+'</td><td>'+Number(g.fee||0)+' ج</td><td>'+(g.whatsapp?'<a href="'+escText(g.whatsapp)+'" target="_blank" rel="noopener">فتح رابط الدعوة</a>':'غير مضاف')+'</td><td><div class="actions">'+actions+'</div></td></tr>';
   }).join(''):'<tr><td colspan="6" class="empty">'+(isTeacher()?'لا توجد مجموعات مسندة أو منشأة لهذا الحساب بعد.':'لا توجد مجموعات')+'</td></tr>';
 };
 const groupForm=$('groupForm');
 if(groupForm){
   const oldGroupSubmit=groupForm.onsubmit;
   groupForm.onsubmit=function(e){
     if(!isTeacher())return oldGroupSubmit?oldGroupSubmit.call(this,e):undefined;
     e.preventDefault();
     const session=currentCenterAccount,t=teacherRecord();
     if(!t||t.active===false){alert('سجل المدرس غير نشط أو غير موجود.');return;}
     const editingId=typeof editingGroupId!=='undefined'?editingGroupId:null;
     const editing=editingId!==null?db.groups.find(g=>String(g.id)===String(editingId)):null;
     if(editing&&!allowedGroupSet().has(String(editing.id))){alert('لا يمكنك تعديل مجموعة خارج نطاق حسابك.');return;}
     $('groupTeacher').value=String(t.id);
     const before=new Set(db.groups.map(g=>String(g.id))),auditBefore=(db.auditLog||[]).length;
     const result=oldGroupSubmit?oldGroupSubmit.call(this,e):undefined;
     const created=db.groups.find(g=>!before.has(String(g.id)));
     if(created){
       created.ownerAccountId=session.id;
       created.teacherPrivate=true;
       created.ownerTeacherId=String(t.id);
       created.createdByAccountId=session.id;
       (db.auditLog||[]).slice(0,Math.max(0,(db.auditLog||[]).length-auditBefore)).forEach(log=>{log.teacherPrivate=true;log.ownerAccountId=session.id;});
       session.groupIds=Array.isArray(session.groupIds)?session.groupIds:[];
       if(!session.groupIds.map(String).includes(String(created.id)))session.groupIds.push(String(created.id));
       if(!save())return;
     }else if(editing){
       editing.teacherId=String(t.id);editing.teacher=t.name;
       if(!save())return;
     }
     if(typeof renderGroupRows==='function')renderGroupRows();
     if(typeof renderGroupOptions==='function')renderGroupOptions();
     if(typeof renderStudentFilters==='function')renderStudentFilters();
     syncTeacherGroupSelect();
     return result;
   };
 }
 const baseEditGroup=window.editGroup;
 window.editGroup=function(id){
   if(!isTeacher())return baseEditGroup?baseEditGroup(id):undefined;
   const g=db.groups.find(x=>String(x.id)===String(id));
   if(!g||!allowedGroupSet().has(String(g.id))){alert('هذه المجموعة ليست ضمن مجموعات حسابك.');return;}
   const session=currentCenterAccount;
   currentCenterAccount=null;
   try{if(baseEditGroup)baseEditGroup(id);}finally{currentCenterAccount=session;}
   syncTeacherGroupSelect();
 };
 const baseToggleGroup=window.toggleGroupActive;
 window.toggleGroupActive=function(id){
   if(!isTeacher())return baseToggleGroup?baseToggleGroup(id):undefined;
   const g=db.groups.find(x=>String(x.id)===String(id));
   if(!g||!allowedGroupSet().has(String(g.id))){alert('هذه المجموعة ليست ضمن مجموعات حسابك.');return;}
   const session=currentCenterAccount;
   currentCenterAccount=null;
   try{if(baseToggleGroup)baseToggleGroup(id);}finally{currentCenterAccount=session;}
   if(typeof renderGroupRows==='function')renderGroupRows();
 };

 // Teacher student creation/editing is limited to the teacher's own groups.
 const studentForm=$('studentForm');
 if(studentForm){
   const oldStudentSubmit=studentForm.onsubmit;
   studentForm.onsubmit=function(e){
     if(!isTeacher())return oldStudentSubmit?oldStudentSubmit.call(this,e):undefined;
     e.preventDefault();
     const session=currentCenterAccount,ids=allowedGroupSet(),groupId=String($('studentGroup')?.value||'');
     if(!ids.has(groupId)){alert('اختر مجموعة تابعة لحسابك فقط.');return;}
     const before=new Set(db.students.map(st=>String(st.id))),auditBefore=(db.auditLog||[]).length;
     window.__teacherMutationAccount=session;
     currentCenterAccount=null;
     try{if(oldStudentSubmit)oldStudentSubmit.call(this,e);}finally{currentCenterAccount=session;delete window.__teacherMutationAccount;}
     const created=db.students.find(st=>!before.has(String(st.id)));
     if(created){
       created.ownerAccountId=session.id;
       created.teacherPrivate=true;
       created.ownerTeacherId=String(session.personId);
       created.createdByAccountId=session.id;
       (db.auditLog||[]).slice(0,Math.max(0,(db.auditLog||[]).length-auditBefore)).forEach(log=>{log.teacherPrivate=true;log.ownerAccountId=session.id;});
       let studentAccount=db.accounts.find(a=>a.role==='student'&&String(a.personId)===String(created.id));
       if(!studentAccount){const code=typeof nextAccountCode==='function'?nextAccountCode('student'):'STD'+String(db.accounts.length+1).padStart(5,'0');studentAccount={id:'ACC-'+Date.now()+'-'+Math.random().toString(36).slice(2,7),code,role:'student',personId:created.id,personName:created.name,passwordHash:'',groupIds:[],active:true,createdAt:new Date().toISOString(),mustSetPassword:true,ownerAccountId:session.id,teacherPrivate:true};db.accounts.push(studentAccount);created.studentLoginCode=code;}
       if(!save())return;
       alert('تم إضافة الطالب. كود دخول الطالب: '+(studentAccount?.code||created.studentLoginCode)+' — يختار الطالب كلمة مروره بنفسه عند أول دخول.');
     }
     if(typeof renderStudents==='function')renderStudents();
     if(typeof renderGroupRows==='function')renderGroupRows();
     if(typeof renderGroupOptions==='function')renderGroupOptions();
   };
 }
 const baseEditStudent=window.editStudent;
 window.editStudent=function(id){
   if(!isTeacher())return baseEditStudent?baseEditStudent(id):undefined;
   const st=db.students.find(x=>String(x.id)===String(id));
   if(!teacherStudent(st)){alert('لا يمكنك تعديل طالب خارج مجموعاتك.');return;}
   const session=currentCenterAccount;
   window.__teacherAllowedGroupIds=Array.from(allowedGroupSet());
   currentCenterAccount=null;
   try{if(baseEditStudent)baseEditStudent(id);}finally{currentCenterAccount=session;delete window.__teacherAllowedGroupIds;}
   if(typeof renderStudents==='function')renderStudents();
 };
 const baseArchiveStudent=window.archiveStudent;
 window.archiveStudent=function(id){
   if(!isTeacher())return baseArchiveStudent?baseArchiveStudent(id):undefined;
   const st=db.students.find(x=>String(x.id)===String(id));
   if(!teacherStudent(st)){alert('لا يمكنك أرشفة طالب خارج مجموعاتك.');return;}
   const session=currentCenterAccount;currentCenterAccount=null;
   try{if(baseArchiveStudent)baseArchiveStudent(id);}finally{currentCenterAccount=session;}
   if(typeof renderStudents==='function')renderStudents();
 };
 const baseOpenStudentFile=window.openStudentFile;
 window.openStudentFile=function(id){
   if(!isTeacher())return baseOpenStudentFile?baseOpenStudentFile(id):undefined;
   const st=db.students.find(x=>String(x.id)===String(id));
   if(!teacherStudent(st)){alert('ملف الطالب خارج مجموعاتك.');return;}
   const session=currentCenterAccount;currentCenterAccount=null;
   try{if(baseOpenStudentFile)baseOpenStudentFile(id);}finally{currentCenterAccount=session;}
 };

 // Attendance, assessment editing, and classroom interactions are confined to the current teacher's groups.
 const baseAttendanceRows=window.renderAttendanceRows;
 window.renderAttendanceRows=function(){
   if(isTeacher())return baseAttendanceRows?baseAttendanceRows.apply(this,arguments):undefined;
   const students=db.students,attendance=db.attendance,groups=db.groups;
   db.students=students.filter(st=>!st.teacherPrivate);db.attendance=attendance.filter(a=>!a.teacherPrivate);db.groups=groups.filter(g=>!g.teacherPrivate);
   try{return baseAttendanceRows?baseAttendanceRows.apply(this,arguments):undefined;}finally{db.students=students;db.attendance=attendance;db.groups=groups;}
 };
 const baseSaveAttendance=window.saveAttendance;
 window.saveAttendance=function(){
   if(isTeacher()&&!allowedGroupSet().has(String($('attGroup')?.value||''))){alert('اختر مجموعة تابعة لحسابك قبل حفظ الحضور.');return;}
   const result=baseSaveAttendance?baseSaveAttendance.apply(this,arguments):undefined;
   if(isTeacher()){
     const group=db.groups.find(g=>String(g.id)===String($('attGroup')?.value||''));
     (db.attendance||[]).forEach(a=>{const st=db.students.find(x=>String(x.id)===String(a.studentId??a.id));if(st?.teacherPrivate||group?.teacherPrivate){a.teacherPrivate=true;a.ownerAccountId=currentCenterAccount.id;}});
     save();
   }
   return result;
 };
 const baseEditAssessment=window.editAssessment;
 window.editAssessment=function(id){
   if(isTeacher()){
     const a=(db.assessments||[]).find(x=>String(x.id)===String(id));
     const st=a&&db.students.find(x=>String(x.id)===String(a.studentId));
     if(!teacherStudent(st)){alert('لا يمكنك تعديل تقييم طالب خارج مجموعاتك.');return;}
   }
   return baseEditAssessment?baseEditAssessment.apply(this,arguments):undefined;
 };

 // Payment entry is available to teachers, but only for their own active students.
 const paymentForm=$('paymentForm');
 if(paymentForm){
   const oldPaymentSubmit=paymentForm.onsubmit;
   paymentForm.onsubmit=function(e){
     if(!isTeacher())return oldPaymentSubmit?oldPaymentSubmit.call(this,e):undefined;
     const st=db.students.find(x=>String(x.id)===String($('payStudent')?.value));
     if(!teacherStudent(st)){e.preventDefault();alert('لا يمكنك تحصيل رسوم طالب خارج مجموعاتك.');return;}
     const session=currentCenterAccount;
     const before=new Set(db.payments.map(p=>String(p.serial||p.receiptNo||'')));
     const result=oldPaymentSubmit?oldPaymentSubmit.call(this,e):undefined;
     db.payments.forEach(p=>{
       const key=String(p.serial||p.receiptNo||'');
       if(!before.has(key)&&String(p.studentId)===String(st.id)){
         p.collectorAccountId=session.id;
         p.collectorTeacherId=String(session.personId);
         p.collectorRole='teacher';
         const paymentGroup=db.groups.find(g=>String(g.id)===String(st.groupId));
         p.teacherPrivate=!!(st.teacherPrivate||paymentGroup?.teacherPrivate);
         if(p.teacherPrivate)p.ownerAccountId=session.id;
       }
     });
     save();
     if(typeof render==='function')render();
     return result;
   };
 }
 const baseRender=window.render;
 window.render=function(){
   let originalStudents=null,originalGroups=null,originalPayments=null;
   if(!currentCenterAccount){originalStudents=db.students;originalGroups=db.groups;originalPayments=db.payments;db.students=originalStudents.filter(st=>!st.teacherPrivate);db.groups=originalGroups;db.payments=originalPayments;}
   try{if(typeof baseRender==='function')baseRender.apply(this,arguments);}finally{if(originalStudents){db.students=originalStudents;db.groups=originalGroups;db.payments=originalPayments;}}
   {
     const rows=$('paymentRows');
     if(rows){
       const payments=isTeacher()?visiblePayments():db.payments;
       rows.innerHTML=payments.length?payments.map(p=>'<tr><td>'+escText(p.receiptNo||p.serial||'—')+'</td><td>'+escText(p.name||'—')+'</td><td>'+Number(p.amount||0).toLocaleString('ar-EG')+' ج</td><td>'+escText(p.method||'—')+'</td><td>'+escText(p.month||'—')+'</td><td>'+escText(p.date||'—')+'</td><td><button type="button" class="btn light" onclick="printReceipt('+JSON.stringify(String(p.serial||p.receiptNo||''))+')">عرض / طباعة</button></td></tr>').join(''):'<tr><td colspan="7" class="empty">لا توجد تحصيلات لمجموعاتك.</td></tr>';
     }
     const banner=$('accountSessionBanner');
     if(banner&&isTeacher())refreshTeacherHeader();
     const paySelect=$('payStudent');if(paySelect){const keep=paySelect.value;const list=typeof activeStudents==='function'?activeStudents():[];paySelect.innerHTML=list.map(st=>'<option value="'+escText(st.id)+'">'+escText(st.name)+' — '+escText(st.grade)+' — '+escText(st.studentCode||'')+'</option>').join('');if(list.some(st=>String(st.id)===String(keep)))paySelect.value=keep;}
     const stats=document.querySelector('.wrap > .stats');if(stats)stats.classList.add('hidden');
     const paid=$('sPaid')?.closest('.stat');if(paid)paid.classList.add('hidden');
   }
 };
 const baseTab=window.tab;
 window.tab=function(id){
   const result=baseTab?baseTab(id):undefined;
   if(isTeacher()){
     if(id==='groups'){
       $('groupForm')?.classList.remove('hidden');
       syncTeacherGroupSelect();
       if(typeof renderGroupRows==='function')renderGroupRows();
     }
     if(id==='students'){
       $('studentForm')?.classList.remove('hidden');
       if(typeof renderGroupOptions==='function')renderGroupOptions();
       if(typeof renderStudents==='function')renderStudents();
     }
     if(id==='payments'&&typeof render==='function')render();
     refreshTeacherHeader();
   }else restoreGroupTeacherSelect();
   return result;
 };

 // Undo the legacy display-only hiding that prevented teachers from adding/editing their own records.
 const baseRenderStudents=window._renderStudentsForRole||window.renderStudents;
 window.renderStudents=function(){
   if(typeof baseRenderStudents==='function')baseRenderStudents();
   if(isTeacher()){
     $('studentForm')?.classList.remove('hidden');
     document.querySelectorAll('#studentRows button').forEach(b=>b.classList.remove('hidden'));
   }
 };
 const baseAccountRows=window.renderAccountRows;
 if(typeof baseAccountRows==='function')window.renderAccountRows=function(){if(!isTeacher()){const original=db.accounts,groups=db.groups;db.accounts=original.filter(a=>{if(a.role!=='student')return true;const st=db.students.find(x=>String(x.id)===String(a.personId));return !st||!st.teacherPrivate;});db.groups=groups.filter(g=>!g.teacherPrivate);try{baseAccountRows();}finally{db.accounts=original;db.groups=groups;}}else baseAccountRows();};
 const baseRefreshAccountPeople=window.refreshAccountPeople;
 if(typeof baseRefreshAccountPeople==='function')window.refreshAccountPeople=function(){baseRefreshAccountPeople();if(!isTeacher()){const sel=$('accountPerson');if(sel&&$('accountRole')?.value==='student')[...sel.options].forEach(o=>{const st=db.students.find(x=>String(x.id)===String(o.value));if(st?.teacherPrivate)o.remove();});}};
 const baseRenderFinance=window.renderFinance;
 if(typeof baseRenderFinance==='function')window.renderFinance=function(){if(currentCenterAccount)return;return baseRenderFinance.apply(this,arguments);};
 const baseRenderReports=window.renderReports;
 if(typeof baseRenderReports==='function')window.renderReports=function(){if(currentCenterAccount)return;const students=db.students,payments=db.payments,groups=db.groups,attendance=db.attendance,interactions=db.interactionRecords,assessments=db.assessments,lessonAssessments=db.lessonAssessments,homeworkSubmissions=db.homeworkSubmissions,privateIds=new Set(students.filter(st=>st.teacherPrivate).map(st=>String(st.id)));db.students=students.filter(st=>!st.teacherPrivate);db.payments=payments;db.groups=groups;db.attendance=attendance.filter(a=>!a.teacherPrivate);db.interactionRecords=interactions.filter(r=>!r.teacherPrivate);db.assessments=assessments.filter(a=>!privateIds.has(String(a.studentId)));db.lessonAssessments=lessonAssessments.filter(a=>!privateIds.has(String(a.studentId)));db.homeworkSubmissions=homeworkSubmissions.filter(a=>!privateIds.has(String(a.studentId)));try{return baseRenderReports.apply(this,arguments);}finally{db.students=students;db.payments=payments;db.groups=groups;db.attendance=attendance;db.interactionRecords=interactions;db.assessments=assessments;db.lessonAssessments=lessonAssessments;db.homeworkSubmissions=homeworkSubmissions;}};
 const baseRenderArchive=window.renderArchive;
 if(typeof baseRenderArchive==='function')window.renderArchive=function(){if(currentCenterAccount)return;const students=db.students;db.students=students.filter(st=>!st.teacherPrivate);try{return baseRenderArchive.apply(this,arguments);}finally{db.students=students;}};
 const baseRenderAssessmentList=window.renderAssessmentList;
 if(typeof baseRenderAssessmentList==='function')window.renderAssessmentList=function(){if(currentCenterAccount)return baseRenderAssessmentList.apply(this,arguments);const assessments=db.assessments||[],hiddenIds=new Set(db.students.filter(st=>st.teacherPrivate).map(st=>String(st.id)));db.assessments=assessments.filter(a=>!hiddenIds.has(String(a.studentId)));try{return baseRenderAssessmentList.apply(this,arguments);}finally{db.assessments=assessments;}};
 const baseLogCenterAction=window.logCenterAction;
 if(typeof baseLogCenterAction==='function')window.logCenterAction=function(){const result=baseLogCenterAction.apply(this,arguments);if(isTeacher()&&db.auditLog?.[0]){db.auditLog[0].teacherPrivate=true;db.auditLog[0].ownerAccountId=currentCenterAccount.id;save();}return result;};
 const baseRenderAuditLog=window.renderAuditLog;
 if(typeof baseRenderAuditLog==='function')window.renderAuditLog=function(){if(currentCenterAccount)return;const logs=db.auditLog||[];db.auditLog=logs.filter(x=>!x.teacherPrivate);try{return baseRenderAuditLog.apply(this,arguments);}finally{db.auditLog=logs;}};
 const baseExportAuditLog=window.exportAuditLog;
 if(typeof baseExportAuditLog==='function')window.exportAuditLog=function(){if(currentCenterAccount)return;const logs=db.auditLog||[];db.auditLog=logs.filter(x=>!x.teacherPrivate);try{return baseExportAuditLog.apply(this,arguments);}finally{db.auditLog=logs;}};
 const oldApply=window.applyCenterAccountUI;
 window.applyCenterAccountUI=function(){
   if(typeof oldApply==='function')oldApply();
   if(isTeacher()){
     $('studentForm')?.classList.remove('hidden');
     $('groupForm')?.classList.remove('hidden');
     syncTeacherGroupSelect();
     refreshTeacherHeader();
   }else restoreGroupTeacherSelect();
 };

 // Add teacher's group ownership to the account at the time of creation; refresh all scoped selectors.
 if(typeof renderGroupRows==='function')renderGroupRows();
 if(typeof renderGroupOptions==='function')renderGroupOptions();
 if(typeof renderAttendanceGroupOptions==='function')renderAttendanceGroupOptions();
 if(typeof refreshTeacherHeader==='function'&&isTeacher())refreshTeacherHeader();
})();
</script>
"""
if "alfardous-teacher-workspace-v3821" not in html:
    marker = "</body>"
    pos = html.rfind(marker)
    if pos >= 0:
        html = html[:pos] + workspace + "\n" + html[pos:]
    else:
        html += workspace

# Keep release and backup metadata synchronized.
html = html.replace("appVersion:'3.8.20'", "appVersion:'3.8.21'")
html = html.replace('content="3.8.20"', 'content="3.8.21"')
gradle = re.sub(r"versionCode\s+\d+", "versionCode 401", gradle)
gradle = re.sub(r"""versionName\s+['"][^'"]+['"]""", "versionName '3.8.21'", gradle)
if "versionName '3.8.21'" not in gradle or not re.search(r"versionCode\s+401", gradle):
    raise SystemExit("Release metadata update failed")

readme = root / "README-AR.txt"
if readme.exists():
    text = readme.read_text(encoding="utf-8").replace("3.8.20", "3.8.21")
    text += "\n\nإصدار 3.8.21: إضافة مساحة عمل مستقلة للمدرس؛ إنشاء مجموعاته وطلابه، وتعديل سجلاتهم، وتسجيل تحصيلهم داخل مجموعاته فقط، مع إظهار هاتف المدرس وهاتف الإدارة.\n"
    readme.write_text(text, encoding="utf-8")

for p in (root / "tests").glob("*.test.cjs"):
    t = p.read_text(encoding="utf-8")
    t = t.replace("3.8.20", "3.8.21").replace(r"3\.8\.20", r"3\.8\.21")
    t = t.replace("3.8.9", "3.8.21").replace(r"3\.8\.9", r"3\.8\.21")
    t = t.replace("versionCode 400", "versionCode 401").replace("versionCode 389", "versionCode 401")
    p.write_text(t, encoding="utf-8")

test_path = root / "tests" / "teacher-workspace.test.cjs"
test_path.write_text(r'''const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const root=path.resolve(__dirname,'..');
const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');
const block=html.slice(html.indexOf('alfardous-teacher-workspace-v3821'));
test('teacher can create own groups and is not required to receive a preassigned group',()=>{
 assert.ok(block.length>0);
 const groupScope=block.match(/const groupsForAccount=a=>\{([\s\S]*?)\};/);
 assert.ok(groupScope);
 assert.match(groupScope[1],/ownerAccountId/);
 assert.match(groupScope[1],/ownerTeacherId/);
 assert.doesNotMatch(groupScope[1],/groupIds/);
 assert.doesNotMatch(html,/if\(role==='teacher'&&!groupIds\.length\)/);
 assert.match(block,/created\.ownerAccountId=session\.id/);
 assert.match(block,/created\.ownerTeacherId=String\(t\.id\)/);
 assert.match(block,/created\.teacherPrivate=true/);
 assert.match(block,/studentLoginCode=code/);
});
test('teacher can add and edit students only inside their allowed groups',()=>{
 assert.match(block,/studentForm\.onsubmit=function\(e\)/);
 assert.match(block,/اختر مجموعة تابعة لحسابك فقط/);
 assert.match(block,/window\.editStudent=function\(id\)/);
 assert.match(block,/__teacherAllowedGroupIds/);
});
test('teacher payments are scoped and tagged to the collecting teacher',()=>{
 assert.match(block,/paymentForm\.onsubmit=function\(e\)/);
 assert.match(block,/collectorAccountId=session\.id/);
 assert.match(block,/visiblePayments\(\)/);
 assert.match(block,/لا يمكنك تحصيل رسوم طالب خارج مجموعاتك/);
 assert.match(block,/window\.printReceipt=function\(serial\)/);
 assert.match(block,/الإيصال غير تابع لمجموعات حسابك/);
 assert.match(block,/p\.serial\|\|p\.receiptNo\|\|''/);
});
test('teacher role cannot open center-wide finance and settings tabs',()=>{
 assert.match(block,/new Set\(\['home','groups','students','studentFile','attendance','assessments','interactions','payments'\]\)/);
 assert.match(block,/saveManagementPhone/);
 assert.match(block,/managementPhone/);
 assert.match(block,/baseRenderReports/);
 assert.match(block,/baseAttendanceRows/);
 assert.match(block,/teacherPrivate/);
 assert.match(block,/const rows=isTeacher\(\)\?db\.groups\.filter\(g=>allowedGroupSet\(\)\.has\(String\(g\.id\)\)\):\(db\.groups\|\|\[\]\);/);
 assert.match(block,/const payments=isTeacher\(\)\?visiblePayments\(\):db\.payments;/);
 assert.match(block,/db\.payments=originalPayments;/);
 assert.match(block,/baseRenderFinance\.apply/);
 assert.match(html,/teacherPrivate:!!\(student\.teacherPrivate\|\|group\.teacherPrivate\)/);
});
test('teacher identity displays teacher and management phone numbers',()=>{
 assert.match(block,/هاتف المدرس/);
 assert.match(block,/هاتف الإدارة/);
 assert.match(html,/id="teacherPhone"/);
});
''',encoding="utf-8")

html_path.write_text(html, encoding="utf-8")
gradle_path.write_text(gradle, encoding="utf-8")
print("Applied teacher workspace, scoped payments, and teacher/management contact details (3.8.21).")
