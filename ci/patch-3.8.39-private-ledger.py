#!/usr/bin/env python3
from pathlib import Path
import os, re

root=Path(os.environ["PROJECT_ROOT"])
hp=root/"app/src/main/assets/index.html"
h=hp.read_text(encoding="utf-8")
marker="alfardous-private-ledger-3839"
if marker not in h:
    nav=re.search(r'<nav\b[^>]*>[\s\S]*?</nav>',h,re.I)
    if not nav: raise SystemExit("Primary navigation not found")
    nav_html=nav.group(0)
    if 'data-tab="personal-ledger"' not in nav_html:
        nav_html=nav_html.replace("</nav>", "<button type=\"button\" data-tab=\"personal-ledger\" onclick=\"tab('personal-ledger')\" id=\"personalLedgerNav\">🔐 الحسابات الشخصية</button></nav>")
        h=h[:nav.start()]+nav_html+h[nav.end():]
    section=r'''
<section id="personal-ledger" class="panel hidden" dir="rtl">
 <div class="panel-head"><h2>🔐 الحسابات الشخصية</h2><p>سجل مستقل تمامًا عن حسابات السنتر والمبيعات.</p></div>
 <div id="personalLedgerLock" class="panel" style="max-width:440px;margin:18px auto;text-align:center">
  <h3 id="personalLedgerLockTitle">حماية الحسابات الشخصية</h3><p id="personalLedgerLockHint">أنشئ رقمًا سريًا خاصًا بهذا القسم.</p>
  <input id="personalLedgerPin" type="password" inputmode="numeric" maxlength="12" autocomplete="off" placeholder="الرقم السري">
  <input id="personalLedgerPinConfirm" type="password" inputmode="numeric" maxlength="12" autocomplete="off" placeholder="تأكيد الرقم السري" class="hidden">
  <button id="personalLedgerUnlock" type="button" class="btn gold">فتح الحسابات</button><p id="personalLedgerLockError" role="alert"></p>
 </div>
 <div id="personalLedgerApp" class="hidden">
  <div class="stats-grid">
   <div class="stat-card"><b>ديون لي</b><strong id="plReceivable">0 ج.م</strong></div><div class="stat-card"><b>ديون عليّ</b><strong id="plPayable">0 ج.م</strong></div>
   <div class="stat-card"><b>المصروفات</b><strong id="plExpenses">0 ج.م</strong></div><div class="stat-card"><b>الإيرادات</b><strong id="plIncome">0 ج.م</strong></div><div class="stat-card"><b>رصيد الخزينة</b><strong id="plCash">0 ج.م</strong></div>
  </div>
  <form id="personalLedgerForm" class="panel">
   <h3>تسجيل حركة</h3>
   <div class="row"><div><label>نوع الحركة</label><select id="plType" required><option value="receivable">دين لي</option><option value="payable">دين عليّ</option><option value="expense">مصروف</option><option value="income">إيراد</option><option value="cash-in">إيداع بالخزينة</option><option value="cash-out">سحب من الخزينة</option></select></div><div><label>المبلغ بالجنيه</label><input id="plAmount" type="number" min="0.01" step="0.01" required></div></div>
   <div class="row"><div><label>الاسم / البيان</label><input id="plPerson" maxlength="100" required></div><div><label>التاريخ</label><input id="plDate" type="date" required></div></div>
   <div class="row"><div><label>موعد السداد</label><input id="plDue" type="date"></div><div><label>ملاحظات</label><input id="plNote" maxlength="250"></div></div>
   <button class="btn gold" type="submit">حفظ الحركة</button>
  </form>
  <div class="panel"><h3>سجل الحركات</h3><select id="plFilter"><option value="all">كل الحركات</option><option value="receivable">ديون لي</option><option value="payable">ديون عليّ</option><option value="expense">المصروفات</option><option value="income">الإيرادات</option><option value="cash">الخزينة</option></select>
   <div class="table-wrap"><table><thead><tr><th>التاريخ</th><th>النوع</th><th>البيان</th><th>المبلغ</th><th>المتبقي</th><th>إجراء</th></tr></thead><tbody id="plRows"></tbody></table></div>
  </div>
  <div class="panel"><h3>التقرير الشهري</h3><input id="plMonth" type="month"><div id="plMonthlyReport"></div><button type="button" class="btn light" id="plLockNow">قفل القسم</button></div>
 </div>
</section>
'''
    sales=re.search(r'<section\b[^>]*id=["\']sales["\']',h,re.I)
    if not sales: raise SystemExit("Sales section anchor not found")
    h=h[:sales.start()]+section+h[sales.start():]
    style=r'''<style id="personal-ledger-style-3839">
#personal-ledger .stats-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));gap:10px}
#personal-ledger .stat-card{border:1px solid #e6d8b6;border-radius:14px;padding:13px;background:linear-gradient(145deg,#fff,#f8f2e4)}
#personal-ledger .stat-card strong{display:block;color:#9a701e;font-size:1.2rem;margin-top:7px}
#personal-ledger input,#personal-ledger select{max-width:100%}
</style>'''
    h=h.replace("</head>",style+"</head>",1)
    js=r'''
<script id="alfardous-private-ledger-3839">
(function(){
 'use strict';
 const $=id=>document.getElementById(id), labels={receivable:'دين لي',payable:'دين عليّ',expense:'مصروف',income:'إيراد','cash-in':'إيداع خزينة','cash-out':'سحب خزينة'};
 let unlocked=false,creating=false;
 const isManager=()=>typeof manager==='function'&&manager();
 const data=()=>{if(!db.personalLedger||typeof db.personalLedger!=='object')db.personalLedger={pinHash:'',entries:[]};if(!Array.isArray(db.personalLedger.entries))db.personalLedger.entries=[];return db.personalLedger;};
 const escText=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const money=n=>(Number(n)||0).toLocaleString('ar-EG',{maximumFractionDigits:2})+' ج.م';
 async function digest(pin){if(!window.crypto||!crypto.subtle)throw Error('التشفير الآمن غير متاح على هذا الجهاز؛ لم يتم حفظ الرقم السري.');const b=new TextEncoder().encode('alfardous-private-ledger-v1:'+pin);const d=await crypto.subtle.digest('SHA-256',b);return Array.from(new Uint8Array(d)).map(x=>x.toString(16).padStart(2,'0')).join('');}
 function lock(){unlocked=false;$('personalLedgerApp').classList.add('hidden');$('personalLedgerLock').classList.remove('hidden');$('personalLedgerPin').value='';$('personalLedgerPinConfirm').value='';$('personalLedgerPinConfirm').classList.toggle('hidden',!creating);$('personalLedgerLockTitle').textContent=creating?'إنشاء الرقم السري':'القسم محمي';$('personalLedgerLockHint').textContent=creating?'اختر رقمًا سريًا من 4 إلى 12 رقمًا.':'أدخل الرقم السري لفتح حساباتك الشخصية.';$('personalLedgerLockError').textContent='';}
 async function unlock(){try{if(!isManager())throw Error('القسم متاح للمدير فقط.');const pin=$('personalLedgerPin').value;if(!/^\d{4,12}$/.test(pin))throw Error('الرقم السري يجب أن يكون من 4 إلى 12 رقمًا.');const d=data(),hash=await digest(pin);if(!d.pinHash){if($('personalLedgerPinConfirm').value!==pin)throw Error('تأكيد الرقم السري غير مطابق.');d.pinHash=hash;if(!save()){d.pinHash='';throw Error('تعذر حفظ الرقم السري.');}}else if(hash!==d.pinHash)throw Error('الرقم السري غير صحيح.');unlocked=true;$('personalLedgerLock').classList.add('hidden');$('personalLedgerApp').classList.remove('hidden');$('plDate').value=new Date().toISOString().slice(0,10);$('plMonth').value=new Date().toISOString().slice(0,7);render();}catch(e){$('personalLedgerLockError').textContent=e.message||'تعذر فتح القسم.';}}
 function totals(rows){const sum=t=>rows.filter(x=>x.type===t).reduce((a,x)=>a+Number(x.amount||0),0);return {receivable:sum('receivable')-sum('receivable-paid'),payable:sum('payable')-sum('payable-paid'),expense:sum('expense'),income:sum('income'),cash:sum('cash-in')-sum('cash-out')+sum('income')-sum('expense')+sum('receivable-paid')-sum('payable-paid')};}
 function render(){if(!unlocked||!isManager())return;const rows=data().entries.slice().sort((a,b)=>String(b.date).localeCompare(String(a.date))),s=totals(rows);$('plReceivable').textContent=money(s.receivable);$('plPayable').textContent=money(s.payable);$('plExpenses').textContent=money(s.expense);$('plIncome').textContent=money(s.income);$('plCash').textContent=money(s.cash);const f=$('plFilter').value,shown=rows.filter(x=>f==='all'||(f==='cash'?x.type.indexOf('cash-')===0:x.type===f));$('plRows').innerHTML=shown.map(x=>{const paid=data().entries.filter(p=>p.parentId===x.id).reduce((a,p)=>a+Number(p.amount||0),0),remaining=Math.max(0,Number(x.amount||0)-paid),canPay=x.type==='receivable'||x.type==='payable';return '<tr><td>'+escText(x.date)+'</td><td>'+escText(labels[x.type]||x.type)+'</td><td>'+escText(x.person)+'<small>'+escText(x.note||'')+(x.due?' — استحقاق '+escText(x.due):'')+'</small></td><td>'+money(x.amount)+'</td><td>'+((canPay)?money(remaining):'—')+'</td><td>'+(canPay&&remaining>0?'<button type="button" class="btn gold" data-pl-pay="'+escText(x.id)+'">سداد</button> ':'')+'<button type="button" class="btn light" data-pl-delete="'+escText(x.id)+'">حذف</button></td></tr>';}).join('')||'<tr><td colspan="6">لا توجد حركات مسجلة.</td></tr>';const m=$('plMonth').value,ms=totals(rows.filter(x=>String(x.date||'').slice(0,7)===m));$('plMonthlyReport').textContent='الإيرادات '+money(ms.income)+' — المصروفات '+money(ms.expense)+' — الصافي '+money(ms.income-ms.expense);}
 function init(){data();$('personalLedgerUnlock').addEventListener('click',unlock);$('personalLedgerPin').addEventListener('keydown',e=>{if(e.key==='Enter')unlock();});$('personalLedgerForm').addEventListener('submit',e=>{e.preventDefault();if(!unlocked||!isManager())return;const amount=Number($('plAmount').value),person=$('plPerson').value.trim(),date=$('plDate').value;if(!Number.isFinite(amount)||amount<=0||!person||!date){alert('راجع المبلغ والبيان والتاريخ.');return;}const entry={id:'PL-'+Date.now()+'-'+Math.random().toString(36).slice(2,7),type:$('plType').value,amount,person,date,due:$('plDue').value,note:$('plNote').value.trim(),createdAt:new Date().toISOString()};data().entries.unshift(entry);if(!save()){data().entries.shift();alert('تعذر حفظ الحركة.');return;}e.target.reset();$('plDate').value=new Date().toISOString().slice(0,10);render();});$('plFilter').addEventListener('change',render);$('plMonth').addEventListener('change',render);$('plLockNow').addEventListener('click',lock);$('plRows').addEventListener('click',e=>{if(!unlocked||!isManager())return;const pay=e.target.closest('[data-pl-pay]');if(pay){const debt=data().entries.find(x=>String(x.id)===pay.dataset.plPay);if(!debt)return;const paid=data().entries.filter(p=>p.parentId===debt.id).reduce((a,p)=>a+Number(p.amount||0),0),remaining=Math.max(0,Number(debt.amount||0)-paid),raw=prompt('أدخل مبلغ السداد. المتبقي '+remaining+' جنيه');if(raw===null)return;const amount=Number(raw);if(!Number.isFinite(amount)||amount<=0||amount>remaining){alert('مبلغ السداد غير صحيح.');return;}const payment={id:'PL-'+Date.now()+'-'+Math.random().toString(36).slice(2,7),type:debt.type+'-paid',parentId:debt.id,amount,person:debt.person,date:new Date().toISOString().slice(0,10),note:'سداد جزء من الدين',createdAt:new Date().toISOString()};data().entries.unshift(payment);if(!save()){data().entries.shift();alert('تعذر حفظ السداد.');return;}render();return;}const b=e.target.closest('[data-pl-delete]');if(!b)return;if(!confirm('حذف الحركة؟'))return;const a=data().entries,i=a.findIndex(x=>String(x.id)===b.dataset.plDelete);if(i<0)return;const old=a.splice(i,1)[0];if(!save()){a.splice(i,0,old);alert('تعذر الحذف.');return;}render();});const nav=$('personalLedgerNav');nav?.addEventListener('click',()=>{if(!isManager()){alert('هذا القسم متاح للمدير فقط.');return;}creating=!data().pinHash;lock();});}
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
</script>
'''
    pos=h.rfind("</body>")
    if pos<0: raise SystemExit("HTML body end not found")
    h=h[:pos]+js+h[pos:]
    hp.write_text(h,encoding="utf-8")
# Keep legacy HTML version checks aligned with this release.
h=hp.read_text(encoding="utf-8")
if 'app-version" content="3.8.39"' not in h:
    h=h.replace("</head>", '<meta name="app-version" content="3.8.39">\\n<meta name="version" content="3.8.39">\\n</head>', 1)
hp.write_text(h,encoding="utf-8")
gpath=root/"app/build.gradle"
g=gpath.read_text(encoding="utf-8")
g=g.replace("versionCode 418","versionCode 419",1).replace("versionName '3.8.38'","versionName '3.8.39'",1)
if "versionCode 419" not in g or "versionName '3.8.39'" not in g: raise SystemExit("Could not update Android version")
gpath.write_text(g,encoding="utf-8")
for p in (root/"tests").glob("*.test.cjs"):
    t=p.read_text(encoding="utf-8")
    for old in ["3.8.27","3.8.28","3.8.29","3.8.30","3.8.31","3.8.32","3.8.33","3.8.36","3.8.37","3.8.38"]:
        t=t.replace(old,"3.8.39")
        t=t.replace(old.replace(".","\\."),"3.8.39")
        t=t.replace(old.replace(".","\\\\."),"3.8.39")
    for old in range(407,419):
        t=t.replace("versionCode "+str(old),"versionCode 419")
    p.write_text(t,encoding="utf-8")

test_path=root/"tests/private-ledger-3.8.39.test.cjs"
test_path.write_text("""const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');const root=path.resolve(__dirname,'..');const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');const gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');
test('personal ledger is a separate section with an independent PIN lock',()=>{for(const x of ['id='+String.fromCharCode(34)+'personal-ledger'+String.fromCharCode(34),'id='+String.fromCharCode(34)+'personalLedgerLock'+String.fromCharCode(34),'id='+String.fromCharCode(34)+'personalLedgerPin'+String.fromCharCode(34),'alfardous-private-ledger-3839','personalLedgerPinConfirm'])assert.ok(html.includes(x));});
test('ledger includes debts, repayments, expenses, income, cash and monthly reports',()=>{for(const x of ['value='+String.fromCharCode(34)+'receivable'+String.fromCharCode(34),'value='+String.fromCharCode(34)+'payable'+String.fromCharCode(34),'value='+String.fromCharCode(34)+'expense'+String.fromCharCode(34),'value='+String.fromCharCode(34)+'income'+String.fromCharCode(34),'value='+String.fromCharCode(34)+'cash-in'+String.fromCharCode(34),'value='+String.fromCharCode(34)+'cash-out'+String.fromCharCode(34),'data-pl-pay','plMonthlyReport'])assert.ok(html.includes(x));});
test('ledger access is manager-only and records persist separately',()=>{assert.ok(html.includes("const isManager=()=>typeof manager==='function'&&manager()"));assert.ok(html.includes('db.personalLedger'));assert.ok(html.includes('if(!unlocked||!isManager())return'));});
test('release metadata is 3.8.39 / 419',()=>{assert.ok(gradle.includes('versionCode 419'));assert.ok(gradle.includes("versionName '3.8.39'"));});
""",encoding="utf-8")

print("Private personal ledger 3.8.39 patch applied.")
