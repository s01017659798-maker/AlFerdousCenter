#!/usr/bin/env python3
from pathlib import Path
import os
root=Path(os.environ["PROJECT_ROOT"])
res=root/"app/src/main/res/drawable"
res.mkdir(parents=True,exist_ok=True)
(res/"ic_launcher.xml").write_text("""<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#071B49" android:pathData="M0,0h108v108h-108z"/>
    <path android:fillColor="#123B83" android:pathData="M0,0h108v108h-108z"/>
    <path android:fillColor="#D9A92E" android:pathData="M14,17Q54,1 94,17L54,39Z"/>
    <path android:fillColor="#F6C84B" android:pathData="M14,17Q54,1 94,17L54,31Z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M54,39L54,78Q37,67 17,72L17,43Q37,39 54,52Z"/>
    <path android:fillColor="#E8F2FF" android:pathData="M54,39L54,78Q71,67 91,72L91,43Q71,39 54,52Z"/>
    <path android:fillColor="#D9A92E" android:pathData="M54,52L54,82Q35,70 14,77L14,82Q36,76 54,90Q72,76 94,82L94,77Q73,70 54,82Z"/>
    <path android:fillColor="#071B49" android:pathData="M17,47Q35,43 49,54L49,59Q34,49 17,53Z"/>
    <path android:fillColor="#071B49" android:pathData="M91,47Q73,43 59,54L59,59Q74,49 91,53Z"/>
    <path android:fillColor="#F6C84B" android:pathData="M54,8L57,15L65,16L59,21L61,29L54,25L47,29L49,21L43,16L51,15Z"/>
    <path android:fillColor="#F6C84B" android:pathData="M94,30h4v18h-4z"/>
    <path android:fillColor="#F6C84B" android:pathData="M92,46h8l-4,7z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M25,89h58v5h-58z"/>
    <path android:fillColor="#D9A92E" android:pathData="M31,97h46v4h-46z"/>
</vector>
""",encoding="utf-8")
gp=root/"app/build.gradle"
g=gp.read_text(encoding="utf-8").replace("versionCode 420","versionCode 421").replace("versionName '3.8.40'","versionName '3.8.41'")
if "versionCode 421" not in g or "versionName '3.8.41'" not in g: raise SystemExit("Release metadata update failed")
gp.write_text(g,encoding="utf-8")
hp=root/"app/src/main/assets/index.html"
h=hp.read_text(encoding="utf-8").replace('content="3.8.40"','content="3.8.41"')
if 'content="3.8.41"' not in h: h=h.replace("<head>",'<head>\n<meta name="app-version" content="3.8.41">',1)
hp.write_text(h,encoding="utf-8")
for p in (root/"tests").glob("*.test.cjs"):
 t=p.read_text(encoding="utf-8").replace("versionCode 420","versionCode 421").replace("versionName '3.8.40'","versionName '3.8.41'").replace("3.8.40","3.8.41")
 p.write_text(t,encoding="utf-8")
(root/"tests/educational-launcher-icon-3.8.41.test.cjs").write_text("""const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');const root=path.resolve(__dirname,'..');const icon=fs.readFileSync(path.join(root,'app/src/main/res/drawable/ic_launcher.xml'),'utf8');const manifest=fs.readFileSync(path.join(root,'app/src/main/AndroidManifest.xml'),'utf8');const gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');test('educational launcher icon uses navy, gold and open-book motif',()=>{assert.match(icon,/#071B49/);assert.match(icon,/#D9A92E/);assert.match(icon,/#FFFFFF/);assert.match(icon,/android:pathData/);});test('manifest points to refreshed launcher icon',()=>{assert.match(manifest,/@drawable\\/ic_launcher/);});test('release metadata is 3.8.41 / 421',()=>{assert.match(gradle,/versionCode 421/);assert.match(gradle,/versionName '3.8.41'/);});""",encoding="utf-8")
print("Educational launcher icon and 3.8.41 metadata applied.")
