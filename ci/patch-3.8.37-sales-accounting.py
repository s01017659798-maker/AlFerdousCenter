from pathlib import Path
import os
root=Path(os.environ['PROJECT_ROOT']); hp=root/'app/src/main/assets/index.html'; h=hp.read_text(encoding='utf-8')
def once(a,b,label):
global h
if a in h:h=h.replace(a,b,1)
elif b not in h:raise SystemExit('Missing anchor: '+label)
once('المدرسون والمصروفات','الحسابات المالية','finance nav')
once('التحصيلالحسابات المالية','التحصيل الدراسيالحسابات الماليةالمبيعات والمخزون','sales nav')
once('
إدارة المدرسين والمصروفات وصافي الربح
','
الحسابات المالية المستقلة
','finance heading')
needle='👛التحصيل والمصروفاتسداد - متابعة - تقارير مالية‹'
once(needle,needle+'📒الحسابات الماليةالإيرادات والمصروفات وصافي الربح‹🛒المبيعات والمخزونالمنتجات والفواتير والتحصيل والمرتجعات‹','home tiles')
section='''
المبيعات والمخزون
قسم مستقل للمدير. الفاتورة تخصم المخزون، والتحصيل والمرتجعات ينعكسان تلقائيًا في الحسابات.
مبيعات الشهر0 ج
المحصل0 ج
المتبقي0 ج
مخزون منخفض0
إضافة منتج أو تعديله
اسم المنتج
الكود
التصنيف
سعر الشراء
سعر البيع
الكمية
حد التنبيه
حفظ المنتجإلغاء
المنتجات والمخزون
المنتج
الكود
التصنيف
شراء
بيع
المخزون
الحالة
إجراء
إنشاء فاتورة بيع
المنتج
الكمية
سعر الوحدة
إضافة للفاتورة
المنتج
الكمية
السعر
الإجمالي
اسم العميل
الهاتف
الخصم
المدفوع الآن
طريقة الدفعنقديمحفظة إلكترونيةتحويل بنكيبطاقة
إجمالي الفاتورة: 0 ج
حفظ الفاتورة وخصم المخزون
فواتير البيع
الفاتورة
التاريخ
العميل
الصافي
المحصل
المتبقي
تفاصيل
تحصيل باقي فاتورة
الفاتورة
المبلغ
طريقة الدفعنقديمحفظة إلكترونيةتحويل بنكيبطاقة
تسجيل التحصيل
مرتجع بيع
الفاتورة
الصنف
الكمية المرتجعة
سبب المرتجع
تُخصم قيمة المرتجع من رصيد الفاتورة أولًا، ويُرد نقدًا فقط إذا كان العميل قد دفع أكثر من صافي الفاتورة.
اعتماد المرتجع وإعادة الكمية للمخزون
التاريخ
الفاتورة
الصنف
الكمية
القيمة
المردود
'''
marker='
'
if 'id="sales" class="panel hidden"' not in h:
if marker not in h:raise SystemExit('Missing sales section anchor')
h=h.replace(marker,section+'\n'+marker,1)
finance_anchor='
\n
تسجيل مدرس / أجر شهري ثابت
'
finance_extra='''
ملخص الحسابات التجارية للشهر
فواتير البيع0 ج
المرتجعات0 ج
تحصيل المبيعات0 ج
مستحقات العملاء0 ج
تكلفة البضاعة0 ج
صافي الربح التقديري يشمل التحصيل الدراسي وصافي المبيعات بعد تكلفة البضاعة، ثم يخصم الأجور والمصروفات. الفواتير والتحصيلات لا تُحسب مرتين.
تسجيل مدرس / أجر شهري ثابت
'''
once(finance_anchor,finance_extra,'accounting details')
once(" db.accounts ||= [];db.settings ||= {};db.teacherPayments ||= [];"," db.accounts ||= [];db.settings ||= {};db.teacherPayments ||= [];db.products ||= [];db.sales ||= [];db.saleReceipts ||= [];db.saleReturns ||= [];",'database init')
once("'accounts','teacherPayments'];","'accounts','teacherPayments','products','sales','saleReceipts','saleReturns'];",'backup validation')
js=r''''''
if 'id="sales-accounting-3-8-37"' not in h:
pos=h.rfind('')
if pos<0:raise SystemExit('Missing body')
h=h[:pos]+js+'\n'+h[pos:]
h=h.replace('','',1)
if 'content="3.8.37"' not in h:raise SystemExit('HTML version metadata failed')
hp.write_text(h,encoding='utf-8')
gp=root/'app/build.gradle';g=gp.read_text().replace('versionCode 416','versionCode 417',1).replace("versionName '3.8.36'","versionName '3.8.37'",1)
if 'versionCode 417' not in g or "versionName '3.8.37'" not in g:raise SystemExit('Gradle version metadata failed')
gp.write_text(g)
# Keep legacy release-metadata assertions aligned with this release.
for p in (root/'tests').glob('*.test.cjs'):
if p.name == 'sales-accounting-3.8.37.test.cjs': continue
t=p.read_text(encoding='utf-8')
t=t.replace('3.8.36','3.8.37').replace(r'3\.8\.36',r'3\.8\.37')
t=t.replace('versionCode 416','versionCode 417').replace(r'versionCode 416',r'versionCode 417')
p.write_text(t,encoding='utf-8')
test=root/'tests/sales-accounting-3.8.37.test.cjs';test.write_text(r'''const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),root=path.resolve(__dirname,'..'),html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8'),gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');
test('separate sales and accounting sections exist',()=>{for(const x of ['id="sales"','data-tab="sales"','data-tab="finance">الحسابات المالية','salesFinanceStats'])assert.ok(html.includes(x));});
test('sales data is normalized and included in backup validation',()=>{for(const x of ['db.products ||= [];db.sales ||= [];db.saleReceipts ||= [];db.saleReturns ||= [];',"'products','sales','saleReceipts','saleReturns'"])assert.ok(html.includes(x));});
test('invoice creation validates stock, discount and payment and decrements inventory',()=>{for(const x of ['المخزون تغير','discount>sub','amount>total','product(i.productId).stock-=i.qty'])assert.ok(html.includes(x));});
test('returns are capped by sold quantity, restock and cap cash refund',()=>{for(const x of ['q>line.qty-qtyBack','product(line.productId).stock+=q','Math.min(total,Math.max(0,paid(s)-newNet))'])assert.ok(html.includes(x));});
test('sales metrics are reflected in financial accounts',()=>{for(const x of ['fSalesGross','fSalesReturns','fSalesCash','fSalesDue','fSalesCost','tuition+gross-ret-cost-teachers-expenses'])assert.ok(html.includes(x));});
test('release metadata is 3.8.37 / 417',()=>{assert.ok(gradle.includes('versionCode 417'));assert.ok(gradle.includes("versionName '3.8.37'"));assert.ok(html.includes('content="3.8.37"'));});
''')
print('Applied 3.8.37 sales/accounting patch.')