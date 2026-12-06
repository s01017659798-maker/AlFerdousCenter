#!/usr/bin/env python3
"""Apply verified 3.8.29 UI, teacher-exam, reminder and test updates."""
from pathlib import Path
import os

root = Path(os.environ["PROJECT_ROOT"])
tests = root / "tests"
if not tests.is_dir():
    raise SystemExit("Regression tests directory is missing")

changed = []
for path in sorted(tests.glob("*.test.cjs")):
    source = path.read_text(encoding="utf-8")
    updated = source
    # Plain literal expectations.
    updated = updated.replace("versionName '3.8.27'", "versionName '3.8.28'")
    updated = updated.replace("versionCode 407", "versionCode 408")
    # JavaScript regular expressions store escaped dots in the source text.
    updated = updated.replace(r"versionName '3\.8\.27'", r"versionName '3\.8\.28'")
    updated = updated.replace(r"versionCode 407", r"versionCode 408")
    updated = updated.replace("3.8.28", "3.8.29").replace("versionCode 408", "versionCode 409")
    updated = updated.replace(r"3\.8\.28", r"3\.8\.29").replace(r"versionCode 408", r"versionCode 409")
    if updated != source:
        path.write_text(updated, encoding="utf-8")
        changed.append(path.name)

if not changed:
    print("No stale 3.8.27/407 assertions needed alignment; continuing with the 3.8.29 compatibility patch.")

print("Updated stale release assertions in: " + ", ".join(changed))

# Apply the focused 3.8.29 source fixes after the 3.8.28 compatibility patches.
assets = root / "app/src/main/assets/index.html"
build_file = root / "app/build.gradle"
html = assets.read_text(encoding="utf-8")
gradle = build_file.read_text(encoding="utf-8")

icons = {
"🗂️": '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M5 14h15l4 4h19v21H5z"/><path d="M5 14V9h15l4 5"/><path d="M17 25h14M17 31h10"/></svg>',
"🎓": '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="m4 18 20-10 20 10-20 10z"/><path d="M12 22v11c7 6 17 6 24 0V22M44 18v13"/><circle cx="44" cy="34" r="2"/></svg>',
"🗓️": '<svg viewBox="0 0 48 48" aria-hidden="true"><rect x="6" y="10" width="36" height="32" rx="4"/><path d="M15 6v9M33 6v9M6 19h36M14 26h5M25 26h5M14 34h5M25 34h5"/></svg>',
"👛": '<svg viewBox="0 0 48 48" aria-hidden="true"><rect x="5" y="12" width="38" height="29" rx="5"/><path d="M5 17V11a4 4 0 0 1 4-4h27M31 25h12v9H31a4 4 0 0 1 0-9z"/><circle cx="34" cy="29.5" r="1"/></svg>',
"👥": '<svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="18" cy="15" r="7"/><circle cx="34" cy="18" r="5"/><path d="M4 40c0-8 6-13 14-13s14 5 14 13M30 29c7-1 13 3 14 9"/></svg>',
"📋": '<svg viewBox="0 0 48 48" aria-hidden="true"><rect x="9" y="8" width="30" height="35" rx="3"/><path d="M17 8V5h14v6H17zM16 20h16M16 27h16M16 34h10"/></svg>',
"⭐": '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="m24 5 5.8 12 13.2 1.9-9.5 9.2 2.2 13-11.7-6.2-11.7 6.2 2.2-13L5 18.9 18.2 17z"/></svg>',
"📊": '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M7 42V6M7 42h36"/><rect x="13" y="25" width="7" height="17" rx="1"/><rect x="25" y="16" width="7" height="26" rx="1"/><rect x="37" y="9" width="6" height="33" rx="1"/></svg>',
"💾": '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M8 6h27l7 7v29H6V8z"/><path d="M14 6v13h20V6M14 42V27h20v15"/><path d="M18 31h12"/></svg>',
"⚙️": '<svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="7"/><path d="M20 5h8l1 5 4 2 5-2 4 7-4 3v8l4 3-4 7-5-2-4 2-1 5h-8l-1-5-4-2-5 2-4-7 4-3v-8l-4-3 4-7 5 2 4-2z"/></svg>',
"📚": '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M6 10c7-3 13-2 18 2v29c-5-4-11-5-18-2zM42 10c-7-3-13-2-18 2v29c5-4 11-5 18-2z"/><path d="M11 17c4-1 7 0 10 2M11 24c4-1 7 0 10 2M37 17c-4-1-7 0-10 2M37 24c-4-1-7 0-10 2"/></svg>',
"📝": '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M9 6h22l8 8v28H9zM31 6v9h8M15 24h18M15 31h18M15 17h8"/><path d="m27 37 10-10 4 4-10 10-6 2z"/></svg>'
}
for emoji, svg in icons.items():
    html = html.replace('<span class="tile-icon">' + emoji + '</span>', '<span class="tile-icon">' + svg + '</span>')
html = html.replace('.home-tile .tile-copy{flex:1}', '.home-tile .tile-icon svg{width:48px;height:48px;display:block;stroke:currentColor;fill:none;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}.home-tile .tile-copy{flex:1}', 1)
old_guard = "if(currentCenterAccount?.role==='teacher'&&!['home','groups','students','payments','attendance','assessments','interactions'].includes(id))return deny('هذا القسم غير متاح لحساب المدرس.');"
new_guard = "if(currentCenterAccount?.role==='teacher'&&!['home','groups','students','payments','attendance','assessments','interactions','exams','questionBank','reminders'].includes(id))return deny('هذا القسم غير متاح لحساب المدرس.');"
if old_guard not in html and new_guard not in html:
    raise SystemExit("Teacher navigation guard was not found")
html = html.replace(old_guard, new_guard)
old_launch = "if(currentCenterAccount)return deny('تشغيل وإدارة الامتحانات متاحان للمدير فقط في النسخة المحلية.');\n  const ex=db.exams.find(x=>String(x.id)===String(id));if(ex)ex.maxAttempts=1;"
new_launch = "if(currentCenterAccount?.role==='teacher'){const owned=db.exams.find(x=>String(x.id)===String(id)&&x.teacherPrivate===true&&String(x.ownerAccountId||'')===String(currentCenterAccount.id));if(!owned)return deny('هذا الامتحان لا يخص حسابك.');}\n  const ex=db.exams.find(x=>String(x.id)===String(id));if(ex)ex.maxAttempts=1;"
if old_launch not in html and new_launch not in html:
    raise SystemExit("Teacher exam launch guard was not found")
html = html.replace(old_launch, new_launch)
old_actions = "const teacherExamActions=['editExam','deleteExam','saveImportedExamAsElectronic','saveImportedExamBoth','saveBankQuestion'];"
new_actions = "const teacherExamActions=['editExam','deleteExam','editExamQuestions','toggleExamPublish','exportExamPackage','saveImportedExamAsElectronic','saveImportedExamBoth','saveBankQuestion'];"
html = html.replace(old_actions, new_actions)
old_owner = "if(name==='editExam'||name==='deleteExam'){const item=(db.exams||[]).find(x=>String(x.id)===String(args[0]));if(!item||item.teacherPrivate!==true||String(item.ownerAccountId||'')!==String(currentCenterAccount.id))return deny('لا يمكنك تعديل أو حذف امتحان لا يخص حسابك.');}"
new_owner = "if(['editExam','deleteExam','editExamQuestions','toggleExamPublish','exportExamPackage'].includes(name)){const item=(db.exams||[]).find(x=>String(x.id)===String(args[0]));if(!item||item.teacherPrivate!==true||String(item.ownerAccountId||'')!==String(currentCenterAccount.id))return deny('لا يمكنك إدارة امتحان لا يخص حسابك.');}"
html = html.replace(old_owner, new_owner)
html = html.replace("if(currentCenterAccount?.role==='teacher'&&String(r.ownerAccountId||'manager')!==String(currentCenterAccount.id))return;if(currentCenterAccount?.role!=='teacher'&&r.ownerAccountId&&r.ownerAccountId!=='manager')return;const at=atFor(r.date,r.time,r.before);", "const at=atFor(r.date,r.time,r.before);")
if 'class="tile-icon">🗂️</span>' in html:
    raise SystemExit("Some home emoji icons were not replaced")
if "تشغيل وإدارة الامتحانات متاحان للمدير فقط في النسخة المحلية" in html:
    raise SystemExit("Teacher exam launch remains blocked")
html = html.replace('content="3.8.28"', 'content="3.8.29"')
gradle = gradle.replace("versionCode 408", "versionCode 409").replace("versionName '3.8.28'", "versionName '3.8.29'")
if "versionCode 409" not in gradle or "versionName '3.8.29'" not in gradle:
    raise SystemExit("Could not advance Android version metadata")
assets.write_text(html, encoding="utf-8")
build_file.write_text(gradle, encoding="utf-8")

# Keep regression expectations aligned with the newly supported local asset and strict teacher ownership.
followup = tests / "teacher-followup-3.8.25.test.cjs"
if followup.exists():
    t = followup.read_text(encoding="utf-8")
    t = t.replace("const teacherExamActions=['editExam','deleteExam','saveImportedExamAsElectronic','saveImportedExamBoth','saveBankQuestion']", "const teacherExamActions=['editExam','deleteExam','editExamQuestions','toggleExamPublish','exportExamPackage','saveImportedExamAsElectronic','saveImportedExamBoth','saveBankQuestion']")
    followup.write_text(t, encoding="utf-8")
legacy = tests / "legacy-webview-crypto.test.cjs"
if legacy.exists():
    t = legacy.read_text(encoding="utf-8")
    t = t.replace('assert.doesNotMatch(html,/<script src="fflate\\.js"><\\/script>/);', 'assert.match(html,/<script src="fflate\\.js"><\\/script>/);\\n assert.ok(fs.existsSync(path.join(root,"app/src/main/assets/fflate.js")));')
    legacy.write_text(t, encoding="utf-8")

new_test = tests / "3.8.29-fixes.test.cjs"
new_test.write_text(r'''
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const root=path.resolve(__dirname,'..');
const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');
const gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');
test('home tiles use local SVG icons rather than emoji glyphs',()=>{
 const home=html.slice(html.indexOf('<div class="home-grid">'),html.indexOf('<div class="home-footer">'));
 assert.ok((home.match(/class="tile-icon"><svg/g)||[]).length>=10);
 assert.doesNotMatch(home,/class="tile-icon">[\u{1F300}-\u{1FAFF}]/u);
});
test('teacher can open exam sections but students remain restricted',()=>{
 assert.ok(html.includes("'interactions','exams','questionBank','reminders'].includes(id)"));
 assert.ok(html.includes("currentCenterAccount?.role==='student'&&id!=='studentPortal'"));
});
test('teacher exam start and management require ownership',()=>{
 assert.ok(html.includes("const owned=db.exams.find(x=>String(x.id)===String(id)&&x.teacherPrivate===true&&String(x.ownerAccountId||'')===String(currentCenterAccount.id))"));
 assert.ok(html.includes("['editExam','deleteExam','editExamQuestions','toggleExamPublish','exportExamPackage'].includes(name)"));
});
test('native reminder sync does not discard reminders based on active account',()=>{
 const block=html.slice(html.indexOf('function makeRows()'),html.indexOf("let last='';",html.indexOf('function makeRows()')));
 assert.match(block,/\(db\.centerReminders\|\|\[\]\)\.forEach/);
 assert.doesNotMatch(block,/currentCenterAccount/);
});
test('release metadata advances to 3.8.29 without changing package identity',()=>{
 assert.match(gradle,/applicationId 'eg\.alfardous\.center\.fresh'/);
 assert.match(gradle,/versionCode 409/);
 assert.match(gradle,/versionName '3\.8\.29'/);
});
'''.lstrip(), encoding="utf-8")
print("Applied 3.8.29 source changes and updated regression tests.")
