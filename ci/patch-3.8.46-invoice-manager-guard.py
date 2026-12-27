#!/usr/bin/env python3
from pathlib import Path
import os,re

root=Path(os.environ["PROJECT_ROOT"])
hp=root/"app/src/main/assets/index.html"
html=hp.read_text(encoding="utf-8")
marker='alfardous-purchase-invoice-import-3844'
m=re.search(r'(<script id="'+marker+r'">)([\\s\\S]*?)(</script>)',html)
if not m:
    raise SystemExit("Purchase invoice import script was not found")
body=m.group(2)
if "const invoiceGuard=" not in body:
    anchor="const $=id=>document.getElementById(id);"
    guard="const invoiceGuard=()=>{if(!currentCenterAccount)return true;alert('استيراد فواتير المشتريات وإدارة المخزون متاحان للمدير فقط.');return false;};"
    if anchor not in body:
        raise SystemExit("Invoice controller initialization anchor missing")
    body=body.replace(anchor,anchor+"\\n"+guard,1)
body=body.replace("if(!guard())return;","if(!invoiceGuard())return;")
body=body.replace("if(!guard()||!lines.length)return;","if(!invoiceGuard()||!lines.length)return;")
if "if(!guard()" in body:
    raise SystemExit("Unscoped guard() call remains in invoice controller")
if body.count("if(!invoiceGuard()")<4:
    raise SystemExit("Expected manager checks are missing from invoice actions")
html=html[:m.start(2)]+body+html[m.end(2):]
gp=root/"app/build.gradle"
g=gp.read_text(encoding="utf-8")
g=g.replace("versionCode 425","versionCode 426").replace("versionName '3.8.45'","versionName '3.8.46'")
if "versionCode 426" not in g or "versionName '3.8.46'" not in g:
    raise SystemExit("Could not advance release metadata to 3.8.46 / 426")
html=html.replace('content="3.8.45"','content="3.8.46"',1)
hp.write_text(html,encoding="utf-8")
gp.write_text(g,encoding="utf-8")
for p in (root/"tests").glob("*.test.cjs"):
    t=p.read_text(encoding="utf-8")
    t=t.replace("versionCode 425","versionCode 426").replace("versionName '3.8.45'","versionName '3.8.46'").replace('content="3.8.45"','content="3.8.46"')
    p.write_text(t,encoding="utf-8")
test=root/"tests/purchase-invoice-manager-guard-3.8.46.test.cjs"
test.write_text(r"""const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');const root=path.resolve(__dirname,'..');const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');const gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');const start=html.indexOf('<script id="alfardous-purchase-invoice-import-3844">');const end=html.indexOf('</script>',start);const block=html.slice(start,end);
test('invoice controller has its own manager permission guard',()=>{assert.ok(start>=0&&end>start);assert.ok(block.includes('const invoiceGuard=()=>{if(!currentCenterAccount)return true;'));assert.ok(!block.includes('if(!guard()'));});
test('all invoice import, manual add, reparse and commit actions are manager-gated',()=>{assert.equal((block.match(/if\(!invoiceGuard\(\)/g)||[]).length,4);assert.ok(block.includes("purchaseInvoiceRead').addEventListener('click',async()=>{"));assert.ok(block.includes("purchaseInvoiceAddLine').addEventListener('click',()=>{if(!invoiceGuard())return;"));assert.ok(block.includes("purchaseInvoiceReparse').addEventListener('click',()=>{if(!invoiceGuard())return;"));assert.ok(block.includes("purchaseInvoiceCommit').addEventListener('click',()=>{"));});
test('release metadata is 3.8.46 / 426',()=>{assert.match(gradle,/versionCode 426/);assert.match(gradle,/versionName '3.8.46'/);});
""",encoding="utf-8")
print("3.8.46 purchase invoice manager guard patch applied.")
