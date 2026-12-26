from pathlib import Path
import base64, lzma, os
here = Path(__file__).parent
payload = ''.join((here / f'sales-accounting-3.8.37.part{i}.b64').read_text(encoding='ascii').strip() for i in (1, 2, 3))
source = lzma.decompress(base64.b64decode(payload)).decode('utf-8')
exec(compile(source, str(here / 'sales-accounting-3.8.37-payload.py'), 'exec'), globals())
root = Path(os.environ['PROJECT_ROOT'])
html_path = root / 'app/src/main/assets/index.html'
html = html_path.read_text(encoding='utf-8')
old = "function renderSales(){if(!$('sales'))return;let m="
new = "function renderSales(){if(!$('sales'))return;if(!manager()){['productRows','cartRows','saleRows','returnRows'].forEach(k=>{if($(k))$(k).innerHTML='';});['salesGross','salesCollected','salesDue','salesLow'].forEach(k=>{if($(k))$(k).textContent='—';});return;}let m="
if old in html:
    html = html.replace(old, new, 1)
elif new not in html:
    raise SystemExit('Sales privacy guard insertion point missing')
html_path.write_text(html, encoding='utf-8')
test_path = root / 'tests/sales-accounting-3.8.37.test.cjs'
test = test_path.read_text(encoding='utf-8')
check = "test('teacher and student sessions do not render sales records into hidden DOM',()=>{assert.ok(html.includes(\"if(!manager()){['productRows','cartRows','saleRows','returnRows']\"));});"
if check not in test:
    test_path.write_text(test + '\\n' + check + '\\n', encoding='utf-8')
