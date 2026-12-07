from pathlib import Path
import os
root=Path(os.environ["PROJECT_ROOT"])
hp=root/"app/src/main/assets/index.html"
h=hp.read_text(encoding="utf-8")
if 'id="quickPersonSearch"' not in h:
    marker=" </nav>"
    ui=''' </nav>
 <div id="quickSearchBar" class="panel" style="margin-top:12px;padding:12px">
 <label for="quickPersonSearch"><strong>بحث سريع عن طالب وتنفيذ إجراء</strong></label>
 <div class="row" style="align-items:center"><button type="button" id="quickSearchFocus" class="btn gold" aria-label="بحث">🔍 بحث</button><input id="quickPersonSearch" type="search" autocomplete="off" placeholder="اكتب اسم الطالب مثل محمد السيد..."></div>
 <div id="quickPersonResults" aria-live="polite" style="margin-top:8px"></div>
 </div>'''
    if marker not in h: raise SystemExit("navigation anchor missing")
    h=h.replace(marker,ui,1)
if 'id="assessGroup"' not in h:
    old='   <label>اسم الطالب</label><select id="assessStudent" required></select>'
    new='   <label>المجموعة</label><select id="assessGroup" required><option value="">اختر المجموعة</option></select>\n   <label>اسم الطالب</label><select id="assessStudent" required><option value="">اختر المجموعة أولًا</option></select>'
    if old not in h: raise SystemExit("assessment selector anchor missing")
    h=h.replace(old,new,1)
js=r'''<script id="quick-search-3-8-33">
(function(){
'use strict';
const $=id=>document.getElementById(id);
const safe=v=>typeof esc==='function'?esc(String(v??'')):String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const norm=v=>String(v||'').toLocaleLowerCase('ar').replace(/[\u064B-\u065F\u0670]/g,'').replace(/\s+/g,' ').trim();
function visible(){let a=typeof activeStudents==='function'?activeStudents():(db.students||[]).filter(x=>!x.archived);if(currentCenterAccount?.role==='teacher'&&typeof accountGroupIds==='function'){let ids=new Set(accountGroupIds().map(String));a=a.filter(x=>ids.has(String(x.groupId))||(x.teacherPrivate&&String(x.ownerAccountId)===String(currentCenterAccount.id)));}return a.filter(x=>!x.archived);}
function fillGroups(){let el=$('assessGroup');if(!el)return;let keep=el.value,gs=(db.groups||[]).filter(g=>g.active!==false);if(currentCenterAccount?.role==='teacher'&&typeof accountGroupIds==='function'){let ids=new Set(accountGroupIds().map(String));gs=gs.filter(g=>ids.has(String(g.id)));}el.innerHTML='<option value="">اختر المجموعة</option>'+gs.map(g=>'<option value="'+safe(g.id)+'">'+safe(g.name||'')+'</option>').join('');if([...el.options].some(o=>o.value===String(keep)))el.value=String(keep);fillStudents();}
function fillStudents(){let el=$('assessStudent'),gid=$('assessGroup')?.value;if(!el)return;let a=gid?visible().filter(st=>String(st.groupId)===String(gid)):[];el.innerHTML='<option value="">'+(gid?'اختر الطالب':'اختر المجموعة أولًا')+'</option>'+a.map(st=>'<option value="'+safe(st.id)+'">'+safe(st.name)+'</option>').join('');}
function setSelect(id,v){let el=$(id);if(!el||![...el.options].some(o=>String(o.value)===String(v)))return false;el.value=String(v);el.dispatchEvent(new Event('change',{bubbles:true}));return true;}
function act(kind,id){let st=(db.students||[]).find(x=>String(x.id)===String(id)&&!x.archived);if(!st)return;let g=(db.groups||[]).find(x=>String(x.id)===String(st.groupId));
if(kind==='assessment'){tab('assessments');fillGroups();if(!setSelect('assessGroup',st.groupId)){alert('مجموعة الطالب غير متاحة في التقييمات.');return;}fillStudents();if(!setSelect('assessStudent',st.id))alert('تعذر تحديد الطالب في التقييمات.');$('assessmentForm')?.scrollIntoView({behavior:'smooth',block:'start'});return;}
if(kind==='payment'){tab('payments');if(!setSelect('payStudent',st.id))alert('الطالب غير متاح للتحصيل في هذا الحساب.');$('amount')?.focus();return;}
if(kind==='attendance'||kind==='absence'){if(!g){alert('لا توجد مجموعة مرتبطة بهذا الطالب.');return;}tab('attendance');renderAttendanceGroupOptions?.();if(!setSelect('attGrade',g.grade)){renderAttendanceGroupOptions?.();setSelect('attGrade',g.grade);}renderAttendanceGroupOptions?.();if(!setSelect('attGroup',g.id)){alert('المجموعة غير متاحة لهذا الحساب.');return;}renderAttendanceRows();let row=[...document.querySelectorAll('.attstatus')].find(x=>String(x.dataset.id)===String(st.id));if(!row){alert('الطالب غير موجود ضمن المجموعة المختارة.');return;}row.value=kind==='attendance'?'حاضر':'غائب';$('attDate')?.focus();alert('تم تحديد الحالة للطالب. اضغط «حفظ سجل الحضور» لاعتمادها.');return;}
if(kind==='exam'){let exams=(db.exams||[]).filter(ex=>String(ex.grade)===String(st.grade)&&(!ex.targetGroupId||String(ex.targetGroupId)===String(st.groupId))&&Array.isArray(ex.questions)&&ex.questions.length&&!(db.examAttempts||[]).some(a=>String(a.examId)===String(ex.id)&&String(a.studentId)===String(st.id))&&(currentCenterAccount?.role!=='teacher'||!ex.teacherPrivate||String(ex.ownerAccountId)===String(currentCenterAccount.id)));if(!exams.length){tab('exams');alert('لا يوجد امتحان متاح لهذا الطالب وله محاولة متبقية.');return;}let ex=exams[0];if(exams.length>1){let n=prompt('اختر الامتحان للطالب '+st.name+':\n'+exams.map((x,i)=>(i+1)+'. '+x.title).join('\n'),'1');if(n===null)return;let i=Number(n)-1;if(!Number.isInteger(i)||i<0||i>=exams.length){alert('اختيار غير صحيح.');return;}ex=exams[i];}let old=activeStudents;try{activeStudents=()=>[st];tab('exams');startExam(ex.id);if(activeExam){runnerStudentId=st.id;$('examStudent').innerHTML='<option value="'+safe(st.id)+'">'+safe(st.name)+'</option>';$('examStudent').value=String(st.id);$('examStudent').disabled=true;}}finally{activeStudents=old;}return;}
if(kind==='reminder'){tab('reminders');let f=$('crTitle');if(f){f.value='متابعة الطالب: '+st.name+' — ';f.focus();}return;}
}
window.quickFillAssessmentGroups=fillGroups;window.quickFillAssessmentStudents=fillStudents;
$('assessGroup')?.addEventListener('change',fillStudents);
const oldRender=window.render;if(typeof oldRender==='function')window.render=function(){let r=oldRender.apply(this,arguments);fillGroups();return r;};
const input=$('quickPersonSearch'),out=$('quickPersonResults');
$('quickSearchFocus')?.addEventListener('click',()=>input?.focus());
if(input){input.addEventListener('input',()=>{let q=norm(input.value);if(q.length<2){out.innerHTML='<p class="hint">اكتب حرفين على الأقل لعرض الأسماء المطابقة.</p>';return;}let hits=visible().filter(st=>norm(st.name).includes(q)||norm(st.studentCode).includes(q)||norm(st.phone).includes(q));out.innerHTML=hits.length?hits.slice(0,30).map(st=>{let g=(db.groups||[]).find(x=>String(x.id)===String(st.groupId));return '<div class="panel" style="margin:8px 0;padding:10px"><strong>'+safe(st.name)+'</strong><div class="hint">'+safe(st.grade||'')+' — '+safe(g?.name||st.group||'بدون مجموعة')+' — كود: '+safe(st.studentCode||'—')+'</div><div class="actions" style="margin-top:8px">'+[['exam','اختبار'],['assessment','تقييم'],['payment','دفع'],['attendance','حضور'],['absence','غياب'],['reminder','تذكير']].map(([k,t])=>'<button type="button" class="btn" data-qaction="'+k+'" data-sid="'+safe(st.id)+'">'+t+'</button>').join('')+'</div></div>';}).join(''):'<p class="hint">لا توجد أسماء مطابقة.</p>';});out?.addEventListener('click',e=>{let b=e.target.closest('[data-qaction]');if(b)act(b.dataset.qaction,b.dataset.sid);});}
})();
</script>
'''
if 'id="quick-search-3-8-33"' not in h:
    i=h.rfind("</body>")
    if i<0: raise SystemExit("body close missing")
    h=h[:i]+js+"\n"+h[i:]
hp.write_text(h,encoding="utf-8")
gp=root/"app/build.gradle"
g=gp.read_text(encoding="utf-8").replace("versionCode 412","versionCode 413").replace("versionName '3.8.32'","versionName '3.8.33'")
if "versionCode 413" not in g or "versionName '3.8.33'" not in g: raise SystemExit("Expected 3.8.32 metadata before search release bump")
gp.write_text(g,encoding="utf-8")
h=hp.read_text(encoding="utf-8").replace('content="3.8.32"','content="3.8.33"')
hp.write_text(h,encoding="utf-8")
for f in (root/"tests").glob("*.test.cjs"):
    t=f.read_text(encoding="utf-8")
    for old in ("3.8.31","3.8.32"):
        t=t.replace(old,"3.8.33").replace(old.replace(".","\\."),"3\\.8\\.33")
    for old in ("411","412"):
        t=t.replace("versionCode "+old,"versionCode 413").replace(r"versionCode "+old,r"versionCode 413")
    if f.name=="teacher-followup-3.8.25.test.cjs":
        a=t.find("test('personal reminders accept arbitrary minutes")
        b=t.find("test('release metadata increments",a)
        if a>=0 and b>a:
            t=t[:a]+"""test('personal reminders are free text with required date and time',()=>{
 assert.ok(html.includes('id="crTitle" required'));
 assert.ok(html.includes('id="crDate" type="date" required'));
 assert.ok(html.includes('id="crTime" type="time" required'));
 assert.ok(!html.includes('id="crBefore"'));
 assert.ok(!html.includes('id="crNote"'));
 assert.ok(html.includes('window.postponeCenterReminder=function'));
});
"""+t[b:]
        a=t.find("test('personal reminders can be saved without a date or time")
        if a>=0:
            b=t.find("\\n});",a)
            if b<0:
                raise SystemExit("Could not safely locate end of legacy reminder test")
            t=t[:a]+"""test('personal reminders require both a date and time',()=>{
 assert.ok(html.includes('id="crDate" type="date" required'));
 assert.ok(html.includes('id="crTime" type="time" required'));
 assert.ok(html.includes("if(!date||!time)"));
 assert.ok(html.includes("if(!r.date||!r.time||r.notified)return;"));
});"""+t[b+4:]
    f.write_text(t,encoding="utf-8")
(root/"tests"/"quick-search-3.8.33.test.cjs").write_text(r'''const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');const root=path.resolve(__dirname,'..');const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8'),gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');
test('global search button and input expose all six requested actions',()=>{for(const x of ['quickSearchFocus','quickPersonSearch',"['exam','اختبار']","['assessment','تقييم']","['payment','دفع']","['attendance','حضور']","['absence','غياب']","['reminder','تذكير']"])assert.ok(html.includes(x));});
test('teacher search respects assigned group scope',()=>{assert.ok(html.includes('function visible()'));assert.ok(html.includes('accountGroupIds()'));});
test('assessment student list is filtered by selected group',()=>{assert.ok(html.includes('id="assessGroup"'));assert.ok(html.includes('String(st.groupId)===String(gid)'));});
test('release metadata is 3.8.33 / 413',()=>{assert.ok(gradle.includes('versionCode 413'));assert.ok(gradle.includes("versionName '3.8.33'"));assert.ok(html.includes('content="3.8.33"'));});
''',encoding="utf-8")
