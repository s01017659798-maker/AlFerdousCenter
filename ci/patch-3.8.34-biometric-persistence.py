#!/usr/bin/env python3
from pathlib import Path
import os, re

root = Path(os.environ["PROJECT_ROOT"])
jp = root / "app/src/main/java/eg/alfardous/center/MainActivity.java"
hp = root / "app/src/main/assets/index.html"
gp = root / "app/build.gradle"
java = jp.read_text(encoding="utf-8")
html = hp.read_text(encoding="utf-8")
gradle = gp.read_text(encoding="utf-8")

old = 'getSharedPreferences(PREFS, MODE_PRIVATE).edit().putBoolean(ENABLED, true).apply();'
new = '''boolean saved = getSharedPreferences(PREFS, MODE_PRIVATE).edit()
                                            .putBoolean(ENABLED, true).commit();
                                    if (!saved) {
                                        notifyResult(false, true, "تعذر حفظ تفعيل البصمة على الهاتف. حاول مرة أخرى.");
                                        return;
                                    }'''
if old in java:
    java = java.replace(old, new, 1)
elif new not in java:
    raise SystemExit("Biometric enable persistence anchor missing")

old_disable = 'getSharedPreferences(PREFS, MODE_PRIVATE).edit().putBoolean(ENABLED, false).apply();'
new_disable = 'getSharedPreferences(PREFS, MODE_PRIVATE).edit().putBoolean(ENABLED, false).commit();'
if old_disable in java:
    java = java.replace(old_disable, new_disable, 1)
elif new_disable not in java:
    raise SystemExit("Biometric disable persistence anchor missing")

# A committed native preference is independent of WebView local storage and survives APK updates.
# Retry bridge readiness briefly so startup timing cannot silently skip an already-enabled prompt.
start = "window.autoBiometricUnlock=function(){"
a = html.find(start)
if a < 0:
    raise SystemExit("autoBiometricUnlock anchor missing")
b = html.find("\n};", a)
if b < 0:
    raise SystemExit("autoBiometricUnlock end missing")
old_func = html[a:b+3]
new_func = r'''window.__alfBiometricPromptPending=false;
window.__alfBiometricStartupAttempts=0;
window.autoBiometricUnlock=function(){
 if(window.__alfBiometricPromptPending)return;
 const bridge=window.AndroidBiometricBridge;
 if(!storageReady||!bridge||typeof bridge.isEnabled!=='function'){
  if(window.__alfBiometricStartupAttempts++<12)setTimeout(window.autoBiometricUnlock,250);
  return;
 }
 if(!bridge.isEnabled()||!bridge.isAvailable())return;
 if($('lockScreen')&&!$('lockScreen').classList.contains('hidden')){
  window.__alfBiometricPromptPending=true;
  try{bridge.authenticate();}
  catch(err){window.__alfBiometricPromptPending=false;console.error('Biometric startup request failed',err);}
 }
};'''
html = html.replace(old_func, new_func, 1)
needle = "window.onBiometricAuthResult=function(success,enabling,message){"
replacement = needle + "\n window.__alfBiometricPromptPending=false;"
if needle in html and "window.__alfBiometricPromptPending=false;\n const status" not in html:
    html = html.replace(needle, replacement, 1)

# Update release metadata without changing applicationId or native preference namespace.
gradle = re.sub(r"versionCode\s+413\b", "versionCode 414", gradle)
gradle = re.sub(r"versionName\s+['\"]3\.8\.33['\"]", "versionName '3.8.34'", gradle)
if "versionCode 414" not in gradle or "versionName '3.8.34'" not in gradle:
    raise SystemExit("Could not update Android version metadata")
html = html.replace('content="3.8.33"', 'content="3.8.34"')
if 'content="3.8.34"' not in html:
    raise SystemExit("Could not update HTML app version")

jp.write_text(java, encoding="utf-8")
hp.write_text(html, encoding="utf-8")
gp.write_text(gradle, encoding="utf-8")

tests = root / "tests"
(test_path := tests / "biometric-persistence-3.8.34.test.cjs").write_text(r'''const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const root=path.resolve(__dirname,'..');
const java=fs.readFileSync(path.join(root,'app/src/main/java/eg/alfardous/center/MainActivity.java'),'utf8');
const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');
const gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');

test('biometric activation is synchronously persisted in stable app-private preferences',()=>{
 assert.match(java,/private static final String PREFS = "alfardous_security"/);
 assert.match(java,/private static final String ENABLED = "biometric_enabled"/);
 assert.match(java,/putBoolean\(ENABLED, true\)\s*\.commit\(\)/);
 assert.match(java,/putBoolean\(ENABLED, false\)\s*\.commit\(\)/);
 assert.doesNotMatch(java,/putBoolean\(ENABLED, true\)\.apply\(\)/);
});

test('enabled biometric prompt retries WebView bridge readiness and avoids duplicate prompts',()=>{
 assert.match(html,/window\.__alfBiometricPromptPending=false/);
 assert.match(html,/window\.__alfBiometricStartupAttempts\+\+<12/);
 assert.match(html,/setTimeout\(window\.autoBiometricUnlock,250\)/);
 assert.match(html,/if\(window\.__alfBiometricPromptPending\)return/);
 assert.match(html,/bridge\.authenticate\(\)/);
 assert.match(html,/window\.onBiometricAuthResult=function\(success,enabling,message\)\{\s*window\.__alfBiometricPromptPending=false/);
});

test('biometric fix increments app version without changing package identity',()=>{
 assert.match(gradle,/applicationId 'eg\.alfardous\.center\.fresh'/);
 assert.match(gradle,/versionCode 414/);
 assert.match(gradle,/versionName '3\.8\.34'/);
});
''', encoding="utf-8")

print("Applied biometric durable-preference and startup-retry fix: 3.8.34 / 414")
# CI rerun marker: regression expectations are aligned by ci/align-release-test-metadata.py
# Rebuild trigger: run full Node regressions and Android 15 install smoke test.
# Include the updated bundled-fflate compatibility regression.
