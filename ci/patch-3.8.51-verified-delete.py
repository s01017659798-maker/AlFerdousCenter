#!/usr/bin/env python3
from pathlib import Path
import os,re
root=Path(os.environ["PROJECT_ROOT"])
hp=root/"app/src/main/assets/index.html"
jp=root/"app/src/main/java/eg/alfardous/center/MainActivity.java"
gp=root/"app/build.gradle"
h=hp.read_text(encoding="utf-8")
j=jp.read_text(encoding="utf-8")
g=gp.read_text(encoding="utf-8")

# Verify that a native write can be read back byte-for-byte before accepting it.
anchor='''        @JavascriptInterface public synchronized boolean writeSnapshot(String json,String updatedAt) {'''
if "verifySnapshot(String json,String updatedAt)" not in j:
    method=r'''
        @JavascriptInterface public synchronized boolean verifySnapshot(String expectedJson,String expectedUpdatedAt) {
            try {
                String raw=readSnapshot();
                if(raw==null||raw.isEmpty()) return false;
                JSONObject envelope=new JSONObject(raw);
                return expectedJson!=null
                    && expectedJson.equals(envelope.optString("json",null))
                    && Long.parseLong(expectedUpdatedAt==null?"0":expectedUpdatedAt)==envelope.optLong("updatedAt",-1);
            } catch(Exception e) {
                Log.e("AlFerdousStorage","Snapshot read-back verification failed",e);
                return false;
            }
        }
'''
    if anchor not in j: raise SystemExit("Missing native write method anchor")
    j=j.replace(anchor,method+"\n"+anchor,1)

# The attendance schema historically uses id as the student id as well as studentId.
old="""const idOf=x=>String(x?.studentId??x?.student_id??x?.personId??'');
const groupOf=x=>String(x?.groupId??x?.targetGroupId??x?.group_id??'');
const removeByStudent=(sid)=> {
 const keys=['attendance','assessments','lessonAssessments','interactionRecords','examAttempts','homework','homeworkSubmissions','centerReminders','notifications','payments','fees','studentPayments','receipts','installments','debts'];
 let removed=0;
 for(const k of keys){if(Array.isArray(db[k])){const before=db[k].length;db[k]=db[k].filter(x=>idOf(x)!==sid);removed+=before-db[k].length;}}
"""
new="""const idOf=(x,collection='')=>String(collection==='attendance'?(x?.studentId??x?.student_id??x?.id??x?.personId??''):(x?.studentId??x?.student_id??x?.personId??''));
const groupOf=x=>String(x?.groupId??x?.targetGroupId??x?.group_id??'');
const removeByStudent=(sid)=> {
 const keys=['attendance','assessments','lessonAssessments','interactionRecords','examAttempts','homework','homeworkSubmissions','centerReminders','notifications','payments','fees','studentPayments','receipts','installments','debts'];
 let removed=0;
 for(const k of keys){if(Array.isArray(db[k])){const before=db[k].length;db[k]=db[k].filter(x=>idOf(x,k)!==sid);removed+=before-db[k].length;}}
"""
if old not in h: raise SystemExit("Missing student cascade matching anchor")
h=h.replace(old,new,1)
h=h.replace("const counts=related.map(k=>[k,(db[k]||[]).filter(x=>idOf(x)===sid).length]).filter(x=>x[1]);",
            "const counts=related.map(k=>[k,(db[k]||[]).filter(x=>idOf(x,k)===sid).length]).filter(x=>x[1]);",1)

old="try{if(window.AndroidStorageBridge&&typeof AndroidStorageBridge.writeSnapshot==='function')nativeSaved=AndroidStorageBridge.writeSnapshot(json,String(stamp))===true}catch(err){console.warn('Native app-private save failed; trying browser storage',err)}"
new="try{if(window.AndroidStorageBridge&&typeof AndroidStorageBridge.writeSnapshot==='function'&&typeof AndroidStorageBridge.verifySnapshot==='function'){const wrote=AndroidStorageBridge.writeSnapshot(json,String(stamp))===true;nativeSaved=wrote&&AndroidStorageBridge.verifySnapshot(json,String(stamp))===true;if(wrote&&!nativeSaved)console.error('Native snapshot write returned success but read-back did not match')}}catch(err){console.warn('Native app-private save/read-back failed; trying other durable stores',err)}"
if old not in h: raise SystemExit("Missing native save anchor")
h=h.replace(old,new,1)
old="try{localStorage.setItem('fardousDB',json);localStorage.setItem('fardousDBUpdatedAt',String(stamp));localSaved=true}catch(err){console.warn('تعذر الحفظ في localStorage؛ سيتم الاعتماد على التخزين الداخلي أو IndexedDB',err)}"
new="try{localStorage.setItem('fardousDB',json);localStorage.setItem('fardousDBUpdatedAt',String(stamp));localSaved=localStorage.getItem('fardousDB')===json&&Number(localStorage.getItem('fardousDBUpdatedAt'))===stamp}catch(err){console.warn('تعذر التحقق من حفظ localStorage؛ سيتم الاعتماد على التخزين الداخلي أو IndexedDB',err)}"
if old not in h: raise SystemExit("Missing localStorage save anchor")
h=h.replace(old,new,1)

# Align older regression assertions to the new release metadata.
tests=root/"tests"
for test in tests.glob("*.test.cjs"):
    body=test.read_text(encoding="utf-8")
    body=re.sub(r"versionCode\s+4\d+","versionCode 431",body)
    body=re.sub(r"versionName '3\.8\.\d+'","versionName '3.8.51'",body)
    body=re.sub(r'content="3\.8\.\d+"','content="3.8.51"',body)
    test.write_text(body,encoding="utf-8")

h=re.sub(r'content="3\.8\.50"','content="3.8.51"',h,count=1)
if 'content="3.8.51"' not in h: raise SystemExit("Could not update HTML version marker")
g=g.replace("versionCode 430","versionCode 431",1).replace("versionName '3.8.50'","versionName '3.8.51'",1)
if "versionCode 431" not in g or "versionName '3.8.51'" not in g: raise SystemExit("Could not update Android release metadata")

hp.write_text(h,encoding="utf-8")
jp.write_text(j,encoding="utf-8")
gp.write_text(g,encoding="utf-8")

test=tests/"verified-delete-persistence-3.8.51.test.cjs"
test.write_text(r'''const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.resolve(__dirname,'..'),html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8'),java=fs.readFileSync(path.join(root,'app/src/main/java/eg/alfardous/center/MainActivity.java'),'utf8'),gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');
test('native snapshot must pass exact read-back verification',()=>{for(const s of ['verifySnapshot(String expectedJson,String expectedUpdatedAt)','expectedJson.equals(envelope.optString("json",null))','AndroidStorageBridge.verifySnapshot(json,String(stamp))','nativeSaved=wrote&&AndroidStorageBridge.verifySnapshot(json,String(stamp))===true'])assert.ok((html+java).includes(s));});
test('attendance rows match students through studentId or legacy id field',()=>{assert.ok(html.includes("collection==='attendance'?(x?.studentId??x?.student_id??x?.id??x?.personId??'')"));});
test('student delete counts and cascade both use collection-aware matching',()=>{assert.ok(html.includes("filter(x=>idOf(x,k)===sid).length"));assert.ok(html.includes("filter(x=>idOf(x,k)!==sid)"));});
test('cascade helper removes attendance and payment rows while preserving other students',()=>{
 const start=html.indexOf("const idOf=(x,collection='')");
 const end=html.indexOf("window.removeStudent=async function(id)",start);
 assert.ok(start>=0&&end>start);
 const code=html.slice(start,end);
 const ctx={db:{attendance:[{id:'A',date:'2026-12-01'},{id:'B',studentId:'B'}],payments:[{studentId:'A',amount:10},{studentId:'B',amount:20}],students:[]}};
 vm.runInNewContext(code+";globalThis.testRemove=removeByStudent;",ctx);
 const removed=ctx.testRemove('A');
 assert.equal(removed,2);
 assert.deepEqual(JSON.parse(JSON.stringify(ctx.db.attendance)),[{id:'B',studentId:'B'}]);
 assert.deepEqual(JSON.parse(JSON.stringify(ctx.db.payments)),[{studentId:'B',amount:20}]);
});
test('release metadata is 3.8.51 / 431',()=>{assert.ok(gradle.includes('versionCode 431'));assert.ok(gradle.includes("versionName '3.8.51'"));assert.ok(html.includes('content="3.8.51"'));});
''',encoding="utf-8")
print("3.8.51 verified persistence and attendance cascade patch applied")
