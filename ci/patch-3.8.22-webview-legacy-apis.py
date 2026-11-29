#!/usr/bin/env python3
from pathlib import Path
import os,re

root=Path(os.environ["PROJECT_ROOT"])
hp=root/"app/src/main/assets/index.html"
gp=root/"app/build.gradle"
html=hp.read_text(encoding="utf-8")
gradle=gp.read_text(encoding="utf-8")

def replace_function(source, signature, replacement):
    start=source.find(signature)
    if start<0: raise SystemExit("Missing function: "+signature)
    brace=source.find("{",start)
    depth=0; quote=None; esc=False; i=brace
    while i<len(source):
        ch=source[i]
        if quote:
            if esc: esc=False
            elif ch=="\\": esc=True
            elif ch==quote: quote=None
        else:
            if ch in ("'",'"',"\x60"): quote=ch
            elif ch=="{": depth+=1
            elif ch=="}":
                depth-=1
                if depth==0: return source[:start]+replacement+source[i+1:]
        i+=1
    raise SystemExit("Unclosed function: "+signature)

hash_fn="""async function hashLocalPassword(password,saltBytes){
 let salt=saltBytes||crypto.getRandomValues(new Uint8Array(16));
 if(crypto&&crypto.subtle&&typeof TextEncoder!=='undefined'){
  try{
   let key=await crypto.subtle.importKey('raw',new TextEncoder().encode(password),'PBKDF2',false,['deriveBits']);
   let bits=await crypto.subtle.deriveBits({name:'PBKDF2',salt:salt,iterations:150000,hash:'SHA-256'},key,256);
   return 'pbkdf2$150000$'+bytesToB64(salt)+'$'+bytesToB64(new Uint8Array(bits));
  }catch(webCryptoError){}
 }
 if(typeof CryptoJS==='undefined'||!CryptoJS.PBKDF2)throw new Error('تعذر تشغيل التشفير الآمن على هذا الجهاز. حدّث مكوّن Android System WebView.');
 let saltHex='';
 for(let i=0;i<salt.length;i++)saltHex+=('0'+salt[i].toString(16)).slice(-2);
 let derived=CryptoJS.PBKDF2(password,CryptoJS.enc.Hex.parse(saltHex),{keySize:8,iterations:150000,hasher:CryptoJS.algo.SHA256});
 let bytes=new Uint8Array(32);
 for(let j=0;j<32;j++)bytes[j]=(derived.words[j>>>2]>>>(24-(j%4)*8))&255;
 return 'pbkdf2$150000$'+bytesToB64(salt)+'$'+bytesToB64(bytes);
}"""
html=replace_function(html,"async function hashLocalPassword(password,saltBytes){",hash_fn)

old="if(typeof DecompressionStream==='undefined')throw new Error('المتصفح لا يدعم فك ضغط DOCX محليًا؛ حدّث Chrome.');"
new="if(typeof DecompressionStream==='undefined'){if(window.fflate&&window.fflate.inflateRawSync)return window.fflate.inflateRawSync(packed);throw new Error('تعذر فك ضغط ملف Word على هذا الإصدار.');}"
if old in html: html=html.replace(old,new,1)
elif new not in html: raise SystemExit("DOCX decompression fallback anchor missing")

# The build step inserts browser libraries before the inline application scripts.

compat_marker = "alfardous-legacy-webview-ready-3822"
compat_script = """<script id="alfardous-legacy-webview-ready-3822">
(function(){
 try{
  if(!window.CryptoJS||!window.CryptoJS.PBKDF2)throw new Error('CryptoJS legacy crypto library did not load');
  if(!window.fflate||!window.fflate.inflateRawSync)throw new Error('fflate DOCX library did not load');
  if(typeof Blob==='undefined'||!Blob.prototype.arrayBuffer)throw new Error('Blob arrayBuffer fallback is missing');
  if(typeof hashLocalPassword!=='function')throw new Error('Password hashing function is missing');
  window.__alfardousReady=true;
 }catch(e){
  window.__alfardousScriptError=true;
  window.__alfardousReady=false;
  try{window.__alfardousFailureReason=String(e&&e.stack||e&&e.message||e);console.error('AlFerdous legacy compatibility check failed: '+window.__alfardousFailureReason);}catch(ignore){}
 }
})();
</script>
"""
if compat_marker not in html:
    body_close=html.rfind("</body>")
    if body_close<0: raise SystemExit("HTML body close tag missing for final compatibility check")
    html=html[:body_close]+compat_script+"\n"+html[body_close:]

html=html.replace("appVersion:'3.8.21'","appVersion:'3.8.22'")
html=html.replace('content="3.8.21"','content="3.8.22"')
gradle=re.sub(r"versionCode\s+\d+","versionCode 402",gradle)
gradle=re.sub(r"""versionName\s+['"][^'"]+['"]""","versionName '3.8.22'",gradle)
if "compileSdk 35" not in gradle or "targetSdk 35" not in gradle or "versionName '3.8.22'" not in gradle or not re.search(r"versionCode\s+402",gradle):
    raise SystemExit("Could not update app metadata to 3.8.22 / 402")

readme=root/"README-AR.txt"
if readme.exists():
    text=readme.read_text(encoding="utf-8").replace("3.8.21","3.8.22")
    text+="\n\nإصدار 3.8.22: إضافة بديل تشفير PBKDF2 متوافق مع WebView القديم، ودعم فك ضغط DOCX وقراءة الملفات عند غياب واجهات Android الحديثة.\n"
    readme.write_text(text,encoding="utf-8")
for p in (root/"tests").glob("*.test.cjs"):
    t=p.read_text(encoding="utf-8").replace("3.8.21","3.8.22").replace(r"3\.8\.21",r"3\.8\.22").replace("versionCode 401","versionCode 402")
    p.write_text(t,encoding="utf-8")

test=root/"tests"/"legacy-webview-crypto.test.cjs"
test.write_text(r'''const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const nodeCrypto=require('node:crypto');
const CryptoJS=require('crypto-js');
const root=path.resolve(__dirname,'..');
const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');
test('legacy WebView crypto fallback keeps PBKDF2 SHA-256 and the existing stored format',()=>{
 assert.match(html,/CryptoJS\.PBKDF2\(password/);
 assert.match(html,/iterations:\s*150000/);
 assert.match(html,/hasher:\s*CryptoJS\.algo\.SHA256/);
 assert.match(html,/pbkdf2\$150000\$/);
});
test('DOCX import has an inflateRaw fallback without DecompressionStream',()=>{
 assert.match(html,/fflate\.inflateRawSync\(packed\)/);
});
test('legacy libraries are loaded before the application inline scripts',()=>{
 const a=html.indexOf('src="core-js-polyfills.js"'),b=html.indexOf('src="crypto-js.js"'),c=html.indexOf('src="fflate.js"'),d=html.indexOf('<script',html.indexOf('src="fflate.js"')+1);
 assert.ok(a>=0&&b>a&&c>b&&d>c);
});
test('CryptoJS fallback derives the same PBKDF2-SHA256 bytes as Android WebCrypto',()=>{
 const salt=Buffer.from('00112233445566778899aabbccddeeff','hex');
 const result=CryptoJS.PBKDF2('alfardous-test',CryptoJS.enc.Hex.parse(salt.toString('hex')),{keySize:8,iterations:150000,hasher:CryptoJS.algo.SHA256}).toString(CryptoJS.enc.Hex);
 const expected=nodeCrypto.pbkdf2Sync('alfardous-test',salt,150000,32,'sha256').toString('hex');
 assert.equal(result,expected);
});
''',encoding="utf-8")

hp.write_text(html,encoding="utf-8")
gp.write_text(gradle,encoding="utf-8")
print("Applied legacy Android WebView crypto, DOCX, and file API fallbacks (3.8.22).")
