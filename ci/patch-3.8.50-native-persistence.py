#!/usr/bin/env python3
from pathlib import Path
import os, re
root=Path(os.environ["PROJECT_ROOT"])
hp=root/"app/src/main/assets/index.html"
jp=root/"app/src/main/java/eg/alfardous/center/MainActivity.java"
gp=root/"app/build.gradle"
h=hp.read_text(encoding="utf-8")
j=jp.read_text(encoding="utf-8")
g=gp.read_text(encoding="utf-8")

if "class AndroidStorageBridge" not in j:
    j=j.replace("import android.util.Base64;","import android.util.Base64;\nimport android.util.AtomicFile;",1)
    j=j.replace('web.addJavascriptInterface(new AndroidFileBridge(), "AndroidFileBridge");','web.addJavascriptInterface(new AndroidFileBridge(), "AndroidFileBridge");\n        web.addJavascriptInterface(new AndroidStorageBridge(), "AndroidStorageBridge");',1)
    anchor="    public class AndroidBiometricBridge {"
    bridge=r'''
    /** Durable app-private storage for the WebView database, including file:// origin. */
    public class AndroidStorageBridge {
        private AtomicFile databaseFile() {
            return new AtomicFile(new java.io.File(getFilesDir(), "alfardous-center-db.json"));
        }
        @JavascriptInterface public synchronized String readSnapshot() {
            java.io.FileInputStream in=null;
            try {
                in=databaseFile().openRead();
                ByteArrayOutputStream bytes=new ByteArrayOutputStream();
                byte[] buffer=new byte[8192]; int count;
                while((count=in.read(buffer))!=-1) bytes.write(buffer,0,count);
                return bytes.toString("UTF-8");
            } catch(java.io.FileNotFoundException e) { return ""; }
              catch(Exception e) { Log.e("AlFerdousStorage","Unable to read app-private database",e); return ""; }
            finally { if(in!=null) try { in.close(); } catch(Exception ignored) {} }
        }
        @JavascriptInterface public synchronized boolean writeSnapshot(String json,String updatedAt) {
            if(json==null||json.isEmpty()) return false;
            java.io.FileOutputStream out=null; AtomicFile file=databaseFile();
            try {
                long stamp=Long.parseLong(updatedAt==null?"0":updatedAt);
                JSONObject envelope=new JSONObject(); envelope.put("json",json); envelope.put("updatedAt",stamp);
                out=file.startWrite(); out.write(envelope.toString().getBytes("UTF-8"));
                out.flush(); out.getFD().sync(); file.finishWrite(out); return true;
            } catch(Exception e) {
                if(out!=null) file.failWrite(out);
                Log.e("AlFerdousStorage","Unable to commit app-private database",e); return false;
            }
        }
    }

'''
    if anchor not in j: raise SystemExit("Missing Java insertion anchor")
    j=j.replace(anchor,bridge+anchor,1)
    j=j.replace('web.removeJavascriptInterface("AndroidFileBridge");','web.removeJavascriptInterface("AndroidFileBridge");\n            web.removeJavascriptInterface("AndroidStorageBridge");',1)

start=h.find("async function initializeIndexedDBStorage()")
end=h.find("\nlet lastSavePromise=",start)
if start<0 or end<0: raise SystemExit("Missing storage initialization boundary")
init=r'''async function initializeIndexedDBStorage(){
 let localJson=null,localTime=0,nativeRecord=null,indexedRecord=null;
 try{$('lockMessage').textContent='جار تجهيز قاعدة البيانات المحلية ونقل البيانات القديمة بأمان...'}catch(e){}
 try{localJson=localStorage.getItem('fardousDB');localTime=Number(localStorage.getItem('fardousDBUpdatedAt')||0)}catch(e){}
 try{if(window.AndroidStorageBridge&&typeof AndroidStorageBridge.readSnapshot==='function'){const raw=AndroidStorageBridge.readSnapshot();if(raw){const x=JSON.parse(raw);if(x&&typeof x.json==='string')nativeRecord={json:x.json,updatedAt:Number(x.updatedAt||0)};}}}catch(err){console.warn('Native app-private storage read failed',err)}
 try{indexedRecord=await readIndexedDBSnapshot()}catch(err){console.warn('IndexedDB read unavailable; checking other storage layers',err)}
 const candidates=[];
 if(localJson)candidates.push({json:localJson,updatedAt:localTime,source:'localStorage'});
 if(indexedRecord&&indexedRecord.json)candidates.push({json:indexedRecord.json,updatedAt:Number(indexedRecord.updatedAt||0),source:'IndexedDB'});
 if(nativeRecord&&nativeRecord.json)candidates.push({json:nativeRecord.json,updatedAt:nativeRecord.updatedAt,source:'native'});
 candidates.sort((a,b)=>b.updatedAt-a.updatedAt);
 let selected=null;
 for(const item of candidates){try{const parsed=JSON.parse(item.json);if(parsed&&typeof parsed==='object'&&!Array.isArray(parsed)){db=parsed;selected=item;break;}}catch(err){console.warn('Ignoring invalid '+item.source+' snapshot',err)}}
 if(selected){
   if(window.AndroidStorageBridge&&typeof AndroidStorageBridge.writeSnapshot==='function'&&(!nativeRecord||nativeRecord.updatedAt<selected.updatedAt)){try{AndroidStorageBridge.writeSnapshot(selected.json,String(selected.updatedAt||Date.now()))}catch(err){console.warn('Native snapshot migration failed',err)}}
   try{await writeIndexedDBSnapshot(selected.json,selected.updatedAt||Date.now())}catch(err){console.warn('IndexedDB migration unavailable; native/local snapshot remains authoritative',err)}
   try{localStorage.setItem('fardousDB',selected.json);localStorage.setItem('fardousDBUpdatedAt',String(selected.updatedAt||Date.now()))}catch(err){console.warn('localStorage mirror unavailable; using app-private storage',err)}
 }
 normalizeLoadedDatabase();storageReady=true;
 try{render();updateServerStatus();initLock();if(window.refreshBiometricStatus)window.refreshBiometricStatus();if(window.autoBiometricUnlock)window.autoBiometricUnlock()}catch(e){console.error('Storage initialization UI refresh failed',e)}
}'''
h=h[:start]+init+h[end:]

old=r'''function save(){
 let json;try{json=JSON.stringify(db)}catch(err){alert('تعذر تجهيز البيانات للحفظ.');console.error(err);return false}
 const stamp=Date.now();let localSaved=false;
 try{localStorage.setItem('fardousDB',json);localStorage.setItem('fardousDBUpdatedAt',String(stamp));localSaved=true}catch(err){console.warn('تعذر الحفظ في localStorage؛ سيتم الاعتماد على IndexedDB',err)}
 lastSavePromise=writeIndexedDBSnapshot(json,stamp).then(()=>true).catch(err=>{
  console.error('IndexedDB save failed',err);
  if(!localSaved)throw new Error('فشل الحفظ في التخزينين المحليين. صدّر نسخة احتياطية فورًا ولا تغلق التطبيق قبل معالجة المشكلة.');
  return true;
 });
 lastSavePromise.catch(err=>alert(err.message||'تعذر تأكيد حفظ البيانات.'));
 render();return true;
}'''
new=r'''function save(){
 let json;try{json=JSON.stringify(db)}catch(err){alert('تعذر تجهيز البيانات للحفظ.');console.error(err);return false}
 const stamp=Date.now();let localSaved=false,nativeSaved=false;
 try{if(window.AndroidStorageBridge&&typeof AndroidStorageBridge.writeSnapshot==='function')nativeSaved=AndroidStorageBridge.writeSnapshot(json,String(stamp))===true}catch(err){console.warn('Native app-private save failed; trying browser storage',err)}
 try{localStorage.setItem('fardousDB',json);localStorage.setItem('fardousDBUpdatedAt',String(stamp));localSaved=true}catch(err){console.warn('تعذر الحفظ في localStorage؛ سيتم الاعتماد على التخزين الداخلي أو IndexedDB',err)}
 lastSavePromise=writeIndexedDBSnapshot(json,stamp).then(()=>true).catch(err=>{
  console.error('IndexedDB save failed',err);
  if(nativeSaved||localSaved)return true;
  throw new Error('فشل الحفظ في التخزين الداخلي وIndexedDB وذاكرة المتصفح. لم يتم اعتماد التغيير.');
 });
 lastSavePromise.catch(err=>alert(err.message||'تعذر تأكيد حفظ البيانات.'));
 render();return true;
}'''
if old not in h: raise SystemExit("Could not locate original save()")
h=h.replace(old,new,1)
h=h.replace("   await lastSavePromise;\n   if(typeof render==='function')render();\n   if(typeof renderGroups==='function')renderGroups();\n   alert('تم حذف الطالب وجميع بياناته المرتبطة نهائيًا.');",
"   await lastSavePromise;\n   if(typeof render==='function')render();\n   if(typeof renderGroups==='function')renderGroups();\n   alert('تم حذف الطالب وجميع بياناته المرتبطة نهائيًا بعد تأكيد الحفظ.');",1)
g=g.replace("versionCode 429","versionCode 430",1).replace("versionName '3.8.49'","versionName '3.8.50'",1)
if "versionCode 430" not in g or "versionName '3.8.50'" not in g: raise SystemExit("Could not advance release metadata")
h=h.replace('content="3.8.49"','content="3.8.50"')
if 'content="3.8.50"' not in h: raise SystemExit("Could not update HTML version marker")
hp.write_text(h,encoding="utf-8"); jp.write_text(j,encoding="utf-8"); gp.write_text(g,encoding="utf-8")

# Align inherited release assertions with this build before the test suite runs.
tests_dir=root/"tests"
for old_test in tests_dir.glob("*.test.cjs"):
    if old_test.name=="native-storage-delete-3.8.50.test.cjs":
        continue
    body=old_test.read_text(encoding="utf-8")
    body=re.sub(r"versionCode\\s+4\\d+","versionCode 430",body)
    body=re.sub(r"versionName '3\\.8\\.\\d+'","versionName '3.8.50'",body)
    body=re.sub(r'content="3\\.8\\.\\d+"','content="3.8.50"',body)
    old_test.write_text(body,encoding="utf-8")

t=root/"tests/native-storage-delete-3.8.50.test.cjs"
t.write_text(r'''const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..'),html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8'),java=fs.readFileSync(path.join(root,'app/src/main/java/eg/alfardous/center/MainActivity.java'),'utf8'),gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');
test('Android app exposes atomic app-private snapshot storage',()=>{for(const s of ['AndroidStorageBridge','@JavascriptInterface public synchronized String readSnapshot()','@JavascriptInterface public synchronized boolean writeSnapshot(String json,String updatedAt)','new AtomicFile','file.finishWrite(out)','file.failWrite(out)'])assert.ok(java.includes(s));});
test('WebView registers and removes native storage bridge',()=>{assert.ok(java.includes('web.addJavascriptInterface(new AndroidStorageBridge(), "AndroidStorageBridge")'));assert.ok(java.includes('web.removeJavascriptInterface("AndroidStorageBridge")'));});
test('startup restores newest snapshot across native, IndexedDB and localStorage',()=>{for(const s of ['AndroidStorageBridge.readSnapshot','nativeRecord','indexedRecord','candidates.sort((a,b)=>b.updatedAt-a.updatedAt',"source:'native'"])assert.ok(html.includes(s));});
test('save commits to native storage and accepts a confirmed fallback',()=>{for(const s of ['AndroidStorageBridge.writeSnapshot(json,String(stamp))','nativeSaved||localSaved','lastSavePromise=writeIndexedDBSnapshot(json,stamp)'])assert.ok(html.includes(s));});
test('student deletion waits for save before success and rolls back on failure',()=>{for(const s of ['window.removeStudent=async function(id)','await lastSavePromise','rollback(before)','بعد تأكيد الحفظ'])assert.ok(html.includes(s));});
test('release metadata is 3.8.50 / 430',()=>{assert.ok(gradle.includes('versionCode 430'));assert.ok(gradle.includes("versionName '3.8.50'"));assert.ok(html.includes('content="3.8.50"'));});
''',encoding="utf-8")
print("3.8.50 native persistence patch applied")
