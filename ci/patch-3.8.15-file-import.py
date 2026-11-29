#!/usr/bin/env python3
from pathlib import Path
import os, re
root=Path(os.environ['PROJECT_ROOT'])
html_path=root/'app/src/main/assets/index.html'
html=html_path.read_text(encoding='utf-8')
def once(old,new,label,s):
    if old not in s: raise SystemExit('Missing patch anchor: '+label)
    return s.replace(old,new,1)
start=html.find('  <div class="panel" style="border:2px solid var(--gold);margin-bottom:16px">\n   <h2>استيراد امتحان من ملف</h2>')
if start<0: raise SystemExit('Exam file import panel not found')
end_marker='\n  <div class="panel" style="margin:12px 0">\n   <h3>إضافة سؤال إلى البنك</h3>'
end=html.find(end_marker,start)
if end<0: raise SystemExit('Question bank panel end marker not found')
import_panel=html[start:end]
html=html[:start]+html[end:]
exam_anchor='  <p class="hint">أنشئ الامتحان هنا ليحله الطالب من هاتفه عبر رابط مستقل في المتصفح. بعد تجهيز خادم الامتحانات ونشر الامتحان، ترسل للطلاب رابط البوابة وكود الامتحان وكود كل طالب. حاليًا يتم حفظ إعداد الامتحان على هذا الجهاز، ولم يتم إنشاء رابط عام أو ربط الخادم بعد.</p>'
html=once(exam_anchor,exam_anchor+'\n'+import_panel,'place file import panel inside exams',html)
(root/'tests/file-import.test.cjs').write_text(r'''const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const html=fs.readFileSync(path.join(__dirname,'../app/src/main/assets/index.html'),'utf8');
const exams=html.slice(html.indexOf('<section id="exams"'),html.indexOf('<section id="questionBank"'));
test('exam document import is directly available in the exams section',()=>{
 assert.match(exams,/id="examImportFile"[^>]*accept="\.docx,\.pdf,\.png,\.jpg,\.jpeg,\.webp"/);
 assert.match(exams,/onclick="importExamDocument\(\)"/);
 assert.match(exams,/onclick="prepareImportedExamDraft\(\)"/);
 assert.match(exams,/id="examImportPreview"/);
});
test('exam file import is not hidden away only in the question bank',()=>{
 assert.doesNotMatch(html.slice(html.indexOf('<section id="questionBank"')),/id="examImportFile"/);
});
''',encoding='utf-8')
html=html.replace('3.8.14','3.8.15')
html_path.write_text(html,encoding='utf-8')
gp=root/'app/build.gradle';g=gp.read_text(encoding='utf-8')
g=re.sub(r'versionCode\s+\d+','versionCode 396',g)
g=re.sub(r"versionName\s+['\"][^'\"]+['\"]", "versionName '3.8.15'", g)
gp.write_text(g,encoding='utf-8')
for p in (root/'tests').glob('*.test.cjs'):
    t=p.read_text(encoding='utf-8').replace('3.8.14','3.8.15').replace(r'3\.8\.14',r'3\.8\.15').replace('versionCode 395','versionCode 396')
    p.write_text(t,encoding='utf-8')
(root/'tests/file-import.test.cjs').write_text(r'''const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const html=fs.readFileSync(path.join(__dirname,'../app/src/main/assets/index.html'),'utf8');
const exams=html.slice(html.indexOf('<section id="exams"'),html.indexOf('<section id="questionBank"'));
const memos=html.slice(html.indexOf('<section id="memos"'),html.indexOf('<section id="exams"'));
test('memos allow DOCX PDF and image uploads and reuse the document reader',()=>{
 assert.match(memos,/id="memoImportFile"[^>]*accept="\.docx,\.pdf,\.png,\.jpg,\.jpeg,\.webp"/);
 assert.match(html,/async function processMemoFile\(\)/);
 assert.match(html,/await importExamDocument\(\)/);
 assert.match(html,/images:memoUploadImages\.length/);
});
test('exam document import is directly available in the exams section',()=>{
 assert.match(exams,/id="examImportFile"[^>]*accept="\.docx,\.pdf,\.png,\.jpg,\.jpeg,\.webp"/);
 assert.match(exams,/onclick="importExamDocument\(\)"/);
 assert.match(exams,/onclick="prepareImportedExamDraft\(\)"/);
 assert.match(exams,/id="examImportPreview"/);
});
test('exam file import is not hidden away only in the question bank',()=>{
 assert.doesNotMatch(html.slice(html.indexOf('<section id="questionBank"')),/id="examImportFile"/);
});
''',encoding='utf-8')
print('Applied 3.8.15 memo and exam file upload workflow')
