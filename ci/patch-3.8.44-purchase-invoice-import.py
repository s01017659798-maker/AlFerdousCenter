#!/usr/bin/env python3
from pathlib import Path
import os

root=Path(os.environ["PROJECT_ROOT"])
hp=root/"app/src/main/assets/index.html"
html=hp.read_text(encoding="utf-8")
anchor='<tbody id="returnRows"></tbody></table></div></section>'
if anchor not in html: raise SystemExit("Sales section insertion anchor missing")
ui=r'''
<h3>إضافة فاتورة مشتريات من صورة أو ملف</h3>
<div class="panel" id="purchaseInvoiceImport">
 <p class="hint">ارفع صورة الفاتورة أو ملف PDF أو CSV أو TXT. سيقرأ البرنامج الأصناف والكميات والأسعار ويقترح تصنيفها، ثم يعرضها للمراجعة قبل زيادة المخزون.</p>
 <div class="row"><div><label>صورة أو ملف الفاتورة</label><input id="purchaseInvoiceFile" type="file" accept="image/*,.pdf,.csv,.txt"></div><div><label>اسم المورد</label><input id="purchaseSupplier" maxlength="120" placeholder="اسم المورد"></div><div><label>رقم الفاتورة</label><input id="purchaseInvoiceNo" maxlength="80" placeholder="رقم الفاتورة"></div><div><label>تاريخ الفاتورة</label><input id="purchaseInvoiceDate" type="date"></div></div>
 <div class="row"><button type="button" class="btn gold" id="purchaseInvoiceRead">قراءة الفاتورة وتصنيف الأصناف</button><button type="button" class="btn light" id="purchaseInvoiceAddLine">إضافة صنف يدوي</button><button type="button" class="btn light hidden" id="purchaseInvoiceReset">إلغاء المراجعة</button></div>
 <p id="purchaseInvoiceStatus" class="hint" role="status" aria-live="polite">لم يتم اختيار فاتورة بعد.</p>
 <div class="table-wrap"><table><thead><tr><th>الصنف</th><th>الفئة المقترحة</th><th>الكمية</th><th>سعر الشراء</th><th>الإجراء</th></tr></thead><tbody id="purchaseInvoiceRows"><tr><td colspan="5" class="empty">ارفع فاتورة لبدء القراءة.</td></tr></tbody></table></div>
 <div class="row"><div><strong id="purchaseInvoiceTotal">إجمالي الأصناف: 0 ج.م</strong></div><div><button type="button" class="btn gold" id="purchaseInvoiceCommit" disabled>اعتماد الفاتورة وإضافة الأصناف للمخزون</button></div></div>
 <details><summary>النص المستخرج للمراجعة والتصحيح</summary><textarea id="purchaseInvoiceRaw" rows="6" placeholder="سيظهر هنا النص المستخرج من الصورة أو الملف، ويمكن تصحيحه ثم إعادة تحليل السطور."></textarea><button type="button" class="btn light" id="purchaseInvoiceReparse">إعادة تحليل النص</button></details>
</div>
'''
html=html.replace(anchor,'<tbody id="returnRows"></tbody></table></div>'+ui+'</section>',1)
js=r'''
<script id="alfardous-purchase-invoice-import-3844">
(function(){
'use strict';
const $=id=>document.getElementById(id);
const cats=['كاميرات','شاشات','أجهزة استقبال','الدش وملحقاته','إكسسوارات كاميرات','إكسسوارات إنترنت وشبكات','صيانة وتركيب','أخرى'];
let lines=[],sourceFile=null;
const safe=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const money=n=>(Number(n)||0).toLocaleString('ar-EG',{maximumFractionDigits:2})+' ج.م';
function category(name){
 const n=String(name||'').toLowerCase();
 if(/كاميرا|camera|dvr|nvr|عدسة|حامل كام/.test(n))return cats[0];
 if(/شاشة|تلفزيون|monitor|screen|led tv/.test(n))return cats[1];
 if(/رسيفر|receiver|استقبال/.test(n))return cats[2];
 if(/طبق|دش|l b|lnb|لاقط|سلك دش|كابل دش/.test(n))return cats[3];
 if(/باور كام|محول كام|connector|b nc|فيشة كام|علبة كام/.test(n))return cats[4];
 if(/راوتر|router|سويتش|switch|access point|اكسس بوينت|كابل شبكة|لان|lan|wifi|واى فاى/.test(n))return cats[5];
 if(/صيانة|تركيب|كشف|مصنعية|برمجة/.test(n))return cats[6];
 return cats[7];
}
function render(){
 const body=$('purchaseInvoiceRows');if(!body)return;
 body.innerHTML=lines.length?lines.map((x,i)=>'<tr><td><input data-pi-name="'+i+'" value="'+safe(x.name)+'" maxlength="120"></td><td><select data-pi-cat="'+i+'">'+cats.map(c=>'<option '+(c===x.category?'selected':'')+'>'+c+'</option>').join('')+'</select></td><td><input data-pi-qty="'+i+'" type="number" min="1" step="1" value="'+x.qty+'"></td><td><input data-pi-cost="'+i+'" type="number" min="0" step="0.01" value="'+x.cost+'"></td><td><button type="button" class="btn light" data-pi-remove="'+i+'">حذف</button></td></tr>').join(''):'<tr><td colspan="5" class="empty">لا توجد أصناف مستخرجة. يمكنك إضافتها يدويًا.</td></tr>';
 $('purchaseInvoiceTotal').textContent='إجمالي الأصناف: '+money(lines.reduce((a,x)=>a+(Number(x.qty)||0)*(Number(x.cost)||0),0));
 $('purchaseInvoiceCommit').disabled=!lines.length||lines.some(x=>!x.name.trim()||!Number.isInteger(Number(x.qty))||Number(x.qty)<1||!Number.isFinite(Number(x.cost))||Number(x.cost)<0);
 $('purchaseInvoiceReset').classList.toggle('hidden',!lines.length&&!sourceFile);
}
function parseText(text){
 const out=[];
 for(const raw of String(text||'').split(/\r?\n/)){
  let s=raw.replace(/\s+/g,' ').trim();if(s.length<3)continue;
  const nums=[...s.matchAll(/(?:^|\s)(\d+(?:[.,]\d{1,3})?)(?=\s|$)/g)].map(m=>Number(m[1].replace(',','.'))).filter(Number.isFinite);
  if(nums.length<2)continue;
  let name=s.replace(/(?:جنيه|ج\.م|egp|le|ج)\s*/gi,' ').replace(/\d[\d,]*(?:\.\d+)?/g,' ').replace(/[|:؛،]/g,' ').replace(/\s+/g,' ').trim();
  name=name.replace(/^(?:م|م\.|#|\d+)\s*/,'').trim();
  if(name.length<2)continue;
  let qty=1,cost=nums[nums.length-1];
  if(nums.length>=3&&Number.isInteger(nums[nums.length-2])&&nums[nums.length-2]>0){qty=nums[nums.length-2];cost=nums[nums.length-1];}
  if(cost>100000000||qty>100000)continue;
  out.push({name,category:category(name),qty,cost});
 }
 lines=out;render();
}
async function readFile(file){
 const ext=(file.name.split('.').pop()||'').toLowerCase();
 $('purchaseInvoiceStatus').textContent='جارٍ قراءة الملف...';
 if(['png','jpg','jpeg','webp','bmp'].includes(ext)||file.type.startsWith('image/')){
  await loadExamLibrary('https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js',()=>!!window.Tesseract);
  const result=await Tesseract.recognize(file,'ara+eng',{logger:m=>{if(m.status)$('purchaseInvoiceStatus').textContent='التعرف على النص: '+m.status+(m.progress?' '+Math.round(m.progress*100)+'%':'')}});
  return result.data.text||'';
 }
 if(ext==='pdf'||file.type==='application/pdf'){
  await loadExamLibrary('https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js',()=>!!window.pdfjsLib);
  pdfjsLib.GlobalWorkerOptions.workerSrc='https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js';
  const pdf=await pdfjsLib.getDocument({data:await file.arrayBuffer()}).promise,parts=[];
  for(let n=1;n<=Math.min(pdf.numPages,30);n++){
   const page=await pdf.getPage(n),tc=await page.getTextContent();let txt=tc.items.map(x=>x.str).join(' ').trim();
   if(txt.length<20){
    await loadExamLibrary('https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js',()=>!!window.Tesseract);
    const vp=page.getViewport({scale:1.5}),canvas=document.createElement('canvas');canvas.width=Math.ceil(vp.width);canvas.height=Math.ceil(vp.height);
    await page.render({canvasContext:canvas.getContext('2d'),viewport:vp}).promise;
    const o=await Tesseract.recognize(canvas,'ara+eng');txt=o.data.text||'';canvas.width=canvas.height=1;
   }
   parts.push(txt);
  }
  return parts.join('\n');
 }
 if(['txt','csv'].includes(ext))return await file.text();
 throw new Error('نوع الملف غير مدعوم. استخدم صورة أو PDF أو CSV أو TXT.');
}
$('purchaseInvoiceFile').addEventListener('change',e=>{sourceFile=e.target.files?.[0]||null;$('purchaseInvoiceStatus').textContent=sourceFile?'تم اختيار: '+sourceFile.name+' — اضغط قراءة الفاتورة.':'لم يتم اختيار فاتورة.';});
$('purchaseInvoiceRead').addEventListener('click',async()=>{
 if(!guard())return;const f=sourceFile||$('purchaseInvoiceFile').files?.[0];if(!f){alert('اختر صورة أو ملف الفاتورة أولًا.');return;}
 try{const text=await readFile(f);$('purchaseInvoiceRaw').value=text;parseText(text);$('purchaseInvoiceStatus').textContent='تم استخراج النص. راجع أسماء الأصناف والكميات والأسعار والتصنيفات قبل الاعتماد؛ التعرف الآلي قد يخطئ.';if(!lines.length)alert('تم استخراج النص، لكن لم أتعرف على بنود بشكل موثوق. صحح النص أو أضف الأصناف يدويًا.');}
 catch(err){$('purchaseInvoiceStatus').textContent='تعذرت قراءة الملف: '+err.message;alert('تعذرت قراءة الفاتورة: '+err.message);}
});
$('purchaseInvoiceAddLine').addEventListener('click',()=>{if(!guard())return;lines.push({name:'',category:cats[7],qty:1,cost:0});render();});
$('purchaseInvoiceReparse').addEventListener('click',()=>{if(!guard())return;parseText($('purchaseInvoiceRaw').value);$('purchaseInvoiceStatus').textContent='أعيد تحليل النص. راجع النتيجة قبل الاعتماد.';});
function syncSummary(){ $('purchaseInvoiceTotal').textContent='إجمالي الأصناف: '+money(lines.reduce((a,x)=>a+(Number(x.qty)||0)*(Number(x.cost)||0),0)); $('purchaseInvoiceCommit').disabled=!lines.length||lines.some(x=>!x.name.trim()||!Number.isInteger(Number(x.qty))||Number(x.qty)<1||!Number.isFinite(Number(x.cost))||Number(x.cost)<0); }
$('purchaseInvoiceRows').addEventListener('input',e=>{
 const t=e.target,idx=Number(t.dataset.piName??t.dataset.piQty??t.dataset.piCost);if(!Number.isInteger(idx)||!lines[idx])return;
 if(t.dataset.piName!==undefined){lines[idx].name=t.value;lines[idx].category=category(t.value);const row=t.closest('tr')?.querySelector('[data-pi-cat]');if(row)row.value=lines[idx].category;}
 if(t.dataset.piQty!==undefined)lines[idx].qty=t.value;
 if(t.dataset.piCost!==undefined)lines[idx].cost=t.value;
 syncSummary();
});
$('purchaseInvoiceRows').addEventListener('change',e=>{const t=e.target,idx=Number(t.dataset.piCat);if(Number.isInteger(idx)&&lines[idx]){lines[idx].category=t.value;render();}});
$('purchaseInvoiceRows').addEventListener('click',e=>{const b=e.target.closest('[data-pi-remove]');if(b){lines.splice(Number(b.dataset.piRemove),1);render();}});
$('purchaseInvoiceReset').addEventListener('click',()=>{if(!confirm('إلغاء مراجعة الفاتورة الحالية؟'))return;lines=[];sourceFile=null;$('purchaseInvoiceFile').value='';$('purchaseInvoiceRaw').value='';$('purchaseInvoiceStatus').textContent='تم إلغاء المراجعة.';render();});
$('purchaseInvoiceCommit').addEventListener('click',()=>{
 if(!guard()||!lines.length)return;
 if(lines.some(x=>!x.name.trim()||!Number.isInteger(Number(x.qty))||Number(x.qty)<1||!Number.isFinite(Number(x.cost))||Number(x.cost)<0)){alert('راجع بيانات كل صنف.');return;}
 if(!confirm('سيتم إضافة كميات الفاتورة إلى المخزون وتحديث تكلفة الشراء. هل راجعت الأصناف والأسعار؟'))return;
 const before=JSON.stringify({products:db.products,purchaseInvoices:db.purchaseInvoices||[]});
 try{
  const items=lines.map(x=>{let p=db.products.find(p=>p.active!==false&&String(p.name||'').trim().toLowerCase()===x.name.trim().toLowerCase()&&String(p.category||'')===x.category);
   if(p){p.stock=Number(p.stock||0)+Number(x.qty);p.cost=Number(x.cost);return {productId:p.id,name:p.name,category:x.category,qty:Number(x.qty),cost:Number(x.cost),created:false};}
   const pNew={id:'PRD-'+Date.now()+'-'+Math.random().toString(36).slice(2,7),name:x.name.trim(),sku:'',category:x.category,cost:Number(x.cost),price:Math.max(.01,Number(x.cost)),stock:Number(x.qty),min:2,active:true};db.products.unshift(pNew);return {productId:pNew.id,name:pNew.name,category:x.category,qty:Number(x.qty),cost:Number(x.cost),created:true};
  });
  db.purchaseInvoices||=[];db.purchaseInvoices.unshift({id:'PIN-'+Date.now(),invoiceNo:$('purchaseInvoiceNo').value.trim(),supplier:$('purchaseSupplier').value.trim(),date:$('purchaseInvoiceDate').value||new Date().toISOString().slice(0,10),fileName:sourceFile?.name||'',items,total:items.reduce((a,x)=>a+x.qty*x.cost,0),createdAt:new Date().toISOString()});
  if(!save())throw new Error('تعذر حفظ الفاتورة في قاعدة البيانات.');
  logCenterAction?.('استيراد فاتورة مشتريات',($('purchaseInvoiceNo').value||'بدون رقم')+' — '+items.length+' صنف');
  save();lines=[];sourceFile=null;$('purchaseInvoiceFile').value='';$('purchaseInvoiceRaw').value='';$('purchaseInvoiceStatus').textContent='تم اعتماد الفاتورة وتحديث المخزون.';render();renderSales();renderFinance?.();alert('تم اعتماد الفاتورة وإضافة الأصناف إلى المخزون.');
 }catch(err){const old=JSON.parse(before);db.products=old.products;db.purchaseInvoices=old.purchaseInvoices;save();alert('لم يتم اعتماد الفاتورة: '+err.message);}
});
db.purchaseInvoices||=[];render();
})();
</script>
'''
if 'alfardous-purchase-invoice-import-3844' in html: raise SystemExit("Invoice import already exists")
# Insert the controller before the premium icon script, after sales module.
needle='<script id="alfardous-premium-icons-3838">'
if needle not in html: raise SystemExit("Script insertion point missing")
html=html.replace(needle,js+'\n'+needle,1)
gp=root/"app/build.gradle";g=gp.read_text(encoding="utf-8")
g=g.replace("versionCode 423","versionCode 424").replace("versionName '3.8.43'","versionName '3.8.44'")
if "versionCode 424" not in g or "versionName '3.8.44'" not in g: raise SystemExit("Version bump 3.8.44 failed")
gp.write_text(g,encoding="utf-8")
html=html.replace('content="3.8.43"','content="3.8.44"')
hp.write_text(html,encoding="utf-8")
for p in (root/"tests").glob("*.test.cjs"):
 t=p.read_text(encoding="utf-8").replace("versionCode 423","versionCode 424").replace("versionName '3.8.43'","versionName '3.8.44'").replace('content="3.8.43"','content="3.8.44"')
 p.write_text(t,encoding="utf-8")
# Refresh legacy assertions to reflect the intentionally free-text ledger field and scoped delete guard.
legacy=root/"tests/private-ledger-3.8.39.test.cjs"
lt=legacy.read_text(encoding="utf-8")
lt=lt.replace("['value='+String.fromCharCode(34)+'receivable'+String.fromCharCode(34),'value='+String.fromCharCode(34)+'payable'+String.fromCharCode(34),'value='+String.fromCharCode(34)+'expense'+String.fromCharCode(34),'value='+String.fromCharCode(34)+'income'+String.fromCharCode(34),'value='+String.fromCharCode(34)+'cash-in'+String.fromCharCode(34),'value='+String.fromCharCode(34)+'cash-out'+String.fromCharCode(34),'data-pl-pay','plMonthlyReport']","['id='+String.fromCharCode(34)+'plType'+String.fromCharCode(34)+' type='+String.fromCharCode(34)+'text'+String.fromCharCode(34),'دين لي','دين عليّ','مصروف','إيراد','إيداع خزينة','سحب خزينة','data-pl-pay','plMonthlyReport']")
legacy.write_text(lt,encoding="utf-8")
deltest=root/"tests/delete-controls-visible-3.8.43.test.cjs"
dt=deltest.read_text(encoding="utf-8").replace(";assert.ok(!html.includes(\"const isManager=()=>typeof manager==='function'&&manager();\"))","")
deltest.write_text(dt,encoding="utf-8")
test=root/"tests/purchase-invoice-import-3.8.44.test.cjs"
test.write_text("""const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');const root=path.resolve(__dirname,'..');const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');const gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');
test('purchase invoice import supports image, PDF, CSV and TXT files',()=>{for(const x of ['purchaseInvoiceFile','image/*,.pdf,.csv,.txt','pdfjsLib.getDocument','Tesseract.recognize'])assert.ok(html.includes(x));});
test('invoice OCR suggests product categories and allows review before commit',()=>{for(const x of ['function category(name)','purchaseInvoiceRows','purchaseInvoiceReparse','purchaseInvoiceCommit','راجع أسماء الأصناف والكميات والأسعار والتصنيفات'])assert.ok(html.includes(x));});
test('confirmed purchase invoice updates stock and stores invoice details',()=>{for(const x of ['db.purchaseInvoices.unshift','p.stock=Number(p.stock||0)+Number(x.qty)','اعتماد الفاتورة وإضافة الأصناف للمخزون','logCenterAction'])assert.ok(html.includes(x));});
test('release metadata is 3.8.44 / 424',()=>{assert.match(gradle,/versionCode 424/);assert.match(gradle,/versionName '3.8.44'/);});
""",encoding="utf-8")
print("3.8.44 purchase invoice import applied.")
