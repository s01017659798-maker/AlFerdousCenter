# 3.8.52: durable purchase invoice commit confirmation and rollback.
from pathlib import Path
import os

root = Path(os.environ["PROJECT_ROOT"])
html_path = root / "app/src/main/assets/index.html"
html = html_path.read_text(encoding="utf-8")

start = """$('purchaseInvoiceCommit').addEventListener('click',()=>{"""
end = """});
db.purchaseInvoices||=[];render();
})();
</script>"""
i = html.find(start)
j = html.find(end, i)
if i < 0 or j < 0:
    raise SystemExit("Purchase invoice commit handler anchor not found")
j += len("});")
old = html[i:j]
new = r"""$('purchaseInvoiceCommit').addEventListener('click',async()=>{
 if(!invoiceGuard()||!lines.length)return;
 if(lines.some(x=>!x.name.trim()||!Number.isInteger(Number(x.qty))||Number(x.qty)<1||!Number.isFinite(Number(x.cost))||Number(x.cost)<0)){alert('راجع بيانات كل صنف.');return;}
 if(!confirm('سيتم إضافة كميات الفاتورة إلى المخزون وتحديث تكلفة الشراء. هل راجعت الأصناف والأسعار؟'))return;
 const commitButton=$('purchaseInvoiceCommit');
 const before=JSON.stringify({products:db.products||[],purchaseInvoices:db.purchaseInvoices||[],auditLog:db.auditLog||[]});
 commitButton.disabled=true;
 try{
  const items=lines.map(x=>{let p=db.products.find(p=>p.active!==false&&String(p.name||'').trim().toLowerCase()===x.name.trim().toLowerCase()&&String(p.category||'')===x.category);
   if(p){p.stock=Number(p.stock||0)+Number(x.qty);p.cost=Number(x.cost);return {productId:p.id,name:p.name,category:x.category,qty:Number(x.qty),cost:Number(x.cost),created:false};}
   const pNew={id:'PRD-'+Date.now()+'-'+Math.random().toString(36).slice(2,7),name:x.name.trim(),sku:'',category:x.category,cost:Number(x.cost),price:Math.max(.01,Number(x.cost)),stock:Number(x.qty),min:2,active:true};db.products.unshift(pNew);return {productId:pNew.id,name:pNew.name,category:x.category,qty:Number(x.qty),cost:Number(x.cost),created:true};
  });
  db.purchaseInvoices||=[];db.purchaseInvoices.unshift({id:'PIN-'+Date.now(),invoiceNo:$('purchaseInvoiceNo').value.trim(),supplier:$('purchaseSupplier').value.trim(),date:$('purchaseInvoiceDate').value||new Date().toISOString().slice(0,10),fileName:sourceFile?.name||'',items,total:items.reduce((a,x)=>a+x.qty*x.cost,0),createdAt:new Date().toISOString()});
  logCenterAction?.('استيراد فاتورة مشتريات',($('purchaseInvoiceNo').value||'بدون رقم')+' — '+items.length+' صنف');
  if(!save())throw new Error('تعذر بدء حفظ الفاتورة في قاعدة البيانات.');
  if(typeof lastSavePromise==='undefined')throw new Error('تعذر التحقق من اكتمال الحفظ.');
  await lastSavePromise;
  lines=[];sourceFile=null;$('purchaseInvoiceFile').value='';$('purchaseInvoiceRaw').value='';$('purchaseInvoiceStatus').textContent='تم اعتماد الفاتورة وحفظها وتحديث المخزون.';render();renderSales();renderFinance?.();alert('تم حفظ الفاتورة واعتماد الأصناف وتحديث المخزون بنجاح.');
 }catch(err){
  const old=JSON.parse(before);db.products=old.products;db.purchaseInvoices=old.purchaseInvoices;db.auditLog=old.auditLog;
  try{if(!save())throw new Error('تعذر بدء حفظ التراجع.');if(typeof lastSavePromise!=='undefined')await lastSavePromise;}catch(rollbackError){console.error('Purchase invoice rollback persistence failed',rollbackError);}
  alert('لم يتم اعتماد الفاتورة: '+(err.message||'تعذر تأكيد الحفظ.'));
 }finally{commitButton.disabled=false;render();}
});"""
html = html[:i] + new + html[j:]
if 'content="3.8.51"' not in html:
    raise SystemExit("3.8.51 HTML version marker not found")
html = html.replace('content="3.8.51"', 'content="3.8.52"', 1)
html_path.write_text(html, encoding="utf-8")

gradle_path = root / "app/build.gradle"
gradle = gradle_path.read_text(encoding="utf-8")
gradle = gradle.replace("versionCode 431", "versionCode 432", 1)
gradle = gradle.replace("versionName '3.8.51'", "versionName '3.8.52'", 1)
if "versionCode 432" not in gradle or "versionName '3.8.52'" not in gradle:
    raise SystemExit("Could not update Android release metadata")
gradle_path.write_text(gradle, encoding="utf-8")

test = r"""const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const root=path.resolve(__dirname,'..');
const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');
const gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');
const start=html.indexOf("$('purchaseInvoiceCommit').addEventListener('click',async()=>{");
const end=html.indexOf("db.purchaseInvoices||=[];render();",start);
const block=html.slice(start,end);
test('purchase invoice waits for durable save before showing success',()=>{
 assert.ok(start>=0&&end>start);
 assert.ok(block.includes('await lastSavePromise'));
 assert.ok(block.includes('تم اعتماد الفاتورة وحفظها وتحديث المخزون'));
 assert.ok(block.includes('commitButton.disabled=true'));
});
test('purchase invoice restores stock, invoices and audit log if persistence fails',()=>{
 assert.ok(block.includes('auditLog:db.auditLog||[]'));
 assert.ok(block.includes('db.products=old.products;db.purchaseInvoices=old.purchaseInvoices;db.auditLog=old.auditLog'));
 assert.ok(block.includes('Purchase invoice rollback persistence failed'));
});
test('purchase invoice is saved once before completion, without a premature second save',()=>{
 assert.equal((block.match(/if\\(!save\\(\\)\\)/g)||[]).length,2);
 assert.ok(block.indexOf('await lastSavePromise')>block.indexOf('if(!save())'));
 assert.ok(!block.includes("save();lines=[];"));
});
test('release metadata is 3.8.52 / 432',()=>{
 assert.match(gradle,/versionCode 432/);
 assert.match(gradle,/versionName '3.8.52'/);
 assert.ok(html.includes('content="3.8.52"'));
});
"""
(root / "tests").mkdir(exist_ok=True)
(root / "tests/purchase-invoice-durable-save-3.8.52.test.cjs").write_text(test, encoding="utf-8")

# Align historical regression assertions with the current release under test.
import re
for legacy_test in sorted((root / "tests").glob("*.test.cjs")):
    source = legacy_test.read_text(encoding="utf-8")
    source = re.sub(r"versionCode\\s+\\d+", "versionCode 432", source)
    source = re.sub(r"versionName\\s+['\\\"]3\\.8\\.\\d+['\\\"]", "versionName '3.8.52'", source)
    source = re.sub(r"content=['\\\"]3\\.8\\.\\d+['\\\"]", 'content="3.8.52"', source)
    source = re.sub(r"app-version['\\\"]?\\s+content=['\\\"]3\\.8\\.\\d+['\\\"]", 'app-version" content="3.8.52"', source)
    legacy_test.write_text(source, encoding="utf-8")

# The manager-guard assertion tracks the async durable-commit handler introduced above.
guard_test = root / "tests/purchase-invoice-manager-guard-3.8.46.test.cjs"
if guard_test.exists():
    guard_source = guard_test.read_text(encoding="utf-8")
    guard_source = guard_source.replace("purchaseInvoiceCommit').addEventListener('click',()=>{", "purchaseInvoiceCommit').addEventListener('click',async()=>{")
    guard_test.write_text(guard_source, encoding="utf-8")

# Avoid an over-escaped regex in the durable-save regression test.
durable_test = root / "tests/purchase-invoice-durable-save-3.8.52.test.cjs"
durable_source = durable_test.read_text(encoding="utf-8")
durable_source = re.sub(
    r"assert\\.equal\\(\\(block\\.match\\([\\s\\S]*?\\)\\|\\|\\[\\]\\)\\.length,2\\);",
    "assert.equal(block.split('if(!save())').length-1,2);",
    durable_source,
)
if "block.split('if(!save())')" not in durable_source:
    durable_source = durable_source.replace(
        "assert.equal((block.match(/if\\\\(!save\\\\(\\\\)\\\\)/g)||[]).length,2);",
        "assert.equal(block.split('if(!save())').length-1,2);",
    )
durable_test.write_text(durable_source, encoding="utf-8")

print("Applied 3.8.52 durable purchase invoice commit patch")
