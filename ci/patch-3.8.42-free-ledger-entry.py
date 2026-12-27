#!/usr/bin/env python3
from pathlib import Path
import os,re
root=Path(os.environ["PROJECT_ROOT"])
hp=root/"app/src/main/assets/index.html"
h=hp.read_text(encoding="utf-8")
marker="alfardous-free-ledger-entry-3842"
if marker not in h:
    old=re.search(r'<select id="plType"[^>]*>[\s\S]*?</select>',h)
    if not old: raise SystemExit("Private ledger type selector not found")
    h=h[:old.start()]+'<input id="plType" type="text" maxlength="40" required placeholder="اكتب نوع الحركة بحرية: دين لي، دين عليّ، مصروف، إيراد...">'+h[old.end():]
    anchor=" function render(){if(!unlocked||!isManager())return;"
    helper=""" function classifyType(raw){const v=String(raw||'').trim().toLocaleLowerCase('ar');if(/دين.*(لي|عند)|مستحق.*لي|لنا/.test(v))return 'receivable';if(/دين.*(علي|على)|مديون.*علينا|مطلوب.*مني/.test(v))return 'payable';if(/مصروف|صرف|دفعت|شراء/.test(v))return 'expense';if(/إيراد|ايراد|دخل|تحصيل/.test(v))return 'income';if(/إيداع|ايداع|توريد.*خزينة/.test(v))return 'cash-in';if(/سحب.*خزينة|مسحوب/.test(v))return 'cash-out';return 'other';}
"""
    if anchor not in h: raise SystemExit("Ledger render anchor not found")
    h=h.replace(anchor,helper+anchor,1)
    h=h.replace("type:$('plType').value,amount,person,date,due:", "type:classifyType($('plType').value),typeLabel:$('plType').value.trim(),amount,person,date,due:",1)
    h=h.replace("labels[x.type]||x.type", "x.typeLabel||labels[x.type]||x.type",1)
    h=h.replace("</script>", "// "+marker+"\n</script>",1)
    hp.write_text(h,encoding="utf-8")
gp=root/"app/build.gradle"
g=gp.read_text(encoding="utf-8").replace("versionCode 421","versionCode 422").replace("versionName '3.8.41'","versionName '3.8.42'")
if "versionCode 422" not in g or "versionName '3.8.42'" not in g: raise SystemExit("Release metadata update failed")
gp.write_text(g,encoding="utf-8")
h=hp.read_text(encoding="utf-8").replace('content="3.8.41"','content="3.8.42"')
hp.write_text(h,encoding="utf-8")
for p in (root/"tests").glob("*.test.cjs"):
 t=p.read_text(encoding="utf-8").replace("versionCode 421","versionCode 422").replace("versionName '3.8.41'","versionName '3.8.42'").replace("3.8.41","3.8.42")
 p.write_text(t,encoding="utf-8")
test=root/"tests/free-ledger-entry-3.8.42.test.cjs"
test.write_text("""const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');const root=path.resolve(__dirname,'..');const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');const gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');test('private ledger accepts free text movement types without a preset select',()=>{assert.match(html,/<input id=\\"plType\\" type=\\"text\\"/);assert.doesNotMatch(html,/<select id=\\"plType\\"/);assert.match(html,/function classifyType\(raw\)/);assert.match(html,/typeLabel:\$\('plType'\)\.value\.trim\(\)/);});test('free text movement is classified into supported ledger totals',()=>{for(const x of ['دين.*(لي|عند)','دين.*(علي|على)','مصروف|صرف|دفعت|شراء','إيراد|ايراد|دخل|تحصيل'])assert.ok(html.includes(x));});test('release metadata is 3.8.42 / 422',()=>{assert.match(gradle,/versionCode 422/);assert.match(gradle,/versionName '3.8.42'/);});""",encoding="utf-8")
print("Free-text private-ledger patch 3.8.42 applied.")
