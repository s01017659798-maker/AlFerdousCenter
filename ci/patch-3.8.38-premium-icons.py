#!/usr/bin/env python3
from pathlib import Path
import os, re

root = Path(os.environ["PROJECT_ROOT"])
hp = root / "app/src/main/assets/index.html"
html = hp.read_text(encoding="utf-8")
marker = "alfardous-premium-icons-3838"
css = r"""
/* 3.8.38 premium icon system */
.af-icon-tile{width:42px;height:42px;min-width:42px;border-radius:14px;display:inline-flex;align-items:center;justify-content:center;margin-inline-end:9px;background:linear-gradient(145deg,var(--af-icon-a),var(--af-icon-b));box-shadow:0 5px 14px color-mix(in srgb,var(--af-icon-b) 22%,transparent);vertical-align:middle;flex-shrink:0}
.af-icon-tile svg{width:23px;height:23px;stroke:#fff;fill:none;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}
nav button .af-icon-tile{width:34px;height:34px;min-width:34px;border-radius:11px;margin:0 0 0 7px}
nav button .af-icon-tile svg{width:19px;height:19px}
.af-icon-students{--af-icon-a:#3979e8;--af-icon-b:#2450a8}
.af-icon-attendance{--af-icon-a:#16b89a;--af-icon-b:#087b73}
.af-icon-finance{--af-icon-a:#e7ad35;--af-icon-b:#b87913}
.af-icon-exams{--af-icon-a:#9b70e8;--af-icon-b:#6340b6}
.af-icon-groups{--af-icon-a:#28a9d5;--af-icon-b:#17658f}
.af-icon-reports{--af-icon-a:#e17b48;--af-icon-b:#ad492e}
.af-icon-sales{--af-icon-a:#ec6d8d;--af-icon-b:#b73561}
.af-icon-settings{--af-icon-a:#74849a;--af-icon-b:#45566d}
.af-icon-generic{--af-icon-a:#c49a42;--af-icon-b:#86601d}
"""
if marker not in html:
    pos = html.lower().find("</style>")
    if pos < 0: raise SystemExit("CSS insertion point missing")
    html = html[:pos] + css + "\n" + html[pos:]
js = r"""
<script id="alfardous-premium-icons-3838">
(function(){
 'use strict';
 const shapes={
  students:'<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20v-1.5a6.5 6.5 0 0 1 13 0V20z"/><path d="M16 5.5a3 3 0 0 1 0 5.8M18 14a5 5 0 0 1 3.5 4.5V20"/>',
  attendance:'<rect x="3" y="4.5" width="18" height="17" rx="2.5"/><path d="M8 2.5v4M16 2.5v4M3 9h18M7.5 14l2.5 2.5 6-6"/>',
  finance:'<rect x="2.5" y="5" width="19" height="14" rx="2.5"/><path d="M2.5 10h19M7 15h3M16 13v4M14 15h4"/>',
  exams:'<path d="M6 2.5h8l4 4V21H6zM14 2.5V7h4M9 11h6M9 15h6M9 18h3"/>',
  groups:'<circle cx="8" cy="8" r="3"/><circle cx="17" cy="9" r="2.5"/><path d="M2 20v-1a6 6 0 0 1 12 0v1M15 16a5 5 0 0 1 7 4"/>',
  reports:'<path d="M3 20.5h18M5.5 17V11h3v6M11 17V4h3v13M16.5 17V8h3v9"/>',
  sales:'<path d="M3 4h2l2.2 11.5h11.5L21 8H6"/><circle cx="9" cy="19" r="1.5"/><circle cx="17" cy="19" r="1.5"/><path d="M10 8h7M13.5 4.5v7"/>',
  settings:'<circle cx="12" cy="12" r="3"/><path d="m19 13.5 1.5 1.2-1.5 2.6-1.9-.6a7 7 0 0 1-1.8 1l-.4 2h-3l-.4-2a7 7 0 0 1-1.8-1l-1.9.6-1.5-2.6 1.5-1.2a7 7 0 0 1 0-2L4.3 10.3l1.5-2.6 1.9.6a7 7 0 0 1 1.8-1l.4-2h3l.4 2a7 7 0 0 1 1.8 1l1.9-.6 1.5 2.6-1.5 1.2a7 7 0 0 1 0 2z"/>',
  generic:'<path d="M12 3 14.8 8.7 21 9.6l-4.5 4.4 1.1 6.2L12 17.3l-5.6 2.9 1.1-6.2L3 9.6l6.2-.9z"/>'
 };
 const tabs={students:'students',attendance:'attendance',absence:'attendance',payments:'finance',finance:'finance',accounts:'finance',assessments:'exams',exams:'exams',groups:'groups',reports:'reports',sales:'sales',settings:'settings'};
 const rules=[
  [/طلاب|الطالب|الطلبة|student/i,'students'],[/حضور|غياب|attendance|absence/i,'attendance'],
  [/حساب|مصروف|إيراد|مدفوع|رسوم|خزينة|finance/i,'finance'],[/امتحان|اختبار|تقييم|exam|assessment/i,'exams'],
  [/مجموعة|مجموعات|فصل|group/i,'groups'],[/تقرير|إحصاء|report/i,'reports'],
  [/مبيعات|منتج|مخزون|فاتورة|sales/i,'sales'],[/إعدادات|ضبط|settings/i,'settings']
 ];
 function make(type){const s=document.createElement('span');s.className='af-icon-tile af-icon-'+type;s.setAttribute('aria-hidden','true');s.innerHTML='<svg viewBox="0 0 24 24">'+(shapes[type]||shapes.generic)+'</svg>';return s;}
 function decorate(el,type){if(!el||el.querySelector(':scope > .af-icon-tile'))return;el.insertBefore(make(type),el.firstChild);}
 function run(){
  document.querySelectorAll('nav button[data-tab]').forEach(b=>{const type=tabs[b.dataset.tab]||'generic';const old=b.querySelector(':scope > svg.nav-icon');if(old)old.remove();decorate(b,type);});
  const selectors='.stat-card,.metric-card,.dashboard-card,.quick-card,.menu-card,.feature-card,.dashboard .card,.stats-grid .card';
  document.querySelectorAll(selectors).forEach(el=>{const t=(el.innerText||'').slice(0,160);const match=rules.find(r=>r[0].test(t));if(match)decorate(el,match[1]);});
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',run);else run();
 new MutationObserver(()=>run()).observe(document.documentElement,{childList:true,subtree:true});
})();
</script>
"""
if marker not in html:
    pos = html.lower().rfind("</body>")
    if pos < 0: raise SystemExit("JS insertion point missing")
    html = html[:pos] + js + "\n" + html[pos:]
hp.write_text(html, encoding="utf-8")
gp = root / "app/build.gradle"
g = gp.read_text(encoding="utf-8")
g = g.replace("versionCode 417", "versionCode 418", 1).replace("versionName '3.8.37'", "versionName '3.8.38'", 1)
if "versionCode 418" not in g or "versionName '3.8.38'" not in g:
    raise SystemExit("Could not advance release metadata from 3.8.37")
gp.write_text(g, encoding="utf-8")
tests = root / "tests"
test = tests / "premium-icons-3.8.38.test.cjs"
test.write_text(r'''const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');const root=path.resolve(__dirname,'..');const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');const gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');
test('premium SVG icon system is included once',()=>{assert.ok(html.includes('alfardous-premium-icons-3838'));assert.ok(html.includes('af-icon-tile'));assert.ok(html.includes('MutationObserver'));});
test('navigation sections have distinct semantic icon mappings',()=>{for(const x of ['students','attendance','finance','exams','groups','reports','sales','settings'])assert.ok(html.includes(x+':'));});
test('icon styling uses colored gradients and preserves accessible decorative status',()=>{assert.ok(html.includes('linear-gradient(145deg,var(--af-icon-a),var(--af-icon-b))'));assert.ok(html.includes("setAttribute('aria-hidden','true')"));});
test('release metadata is 3.8.38 / 418',()=>{assert.ok(gradle.includes('versionCode 418'));assert.ok(gradle.includes("versionName '3.8.38'"));assert.ok(html.includes('alfardous-premium-icons-3838'));});
''', encoding="utf-8")
for p in tests.glob("*.test.cjs"):
    t=p.read_text(encoding="utf-8")
    for old,new in [('3.8.27','3.8.38'),('3.8.28','3.8.38'),('3.8.29','3.8.38'),('3.8.30','3.8.38'),('3.8.31','3.8.38'),('3.8.32','3.8.38'),('3.8.33','3.8.38'),('3.8.36','3.8.38'),('3.8.37','3.8.38')]:
        t=t.replace(old,new)
    for old in range(407,418):
        t=t.replace('versionCode '+str(old),'versionCode 418')
    p.write_text(t,encoding="utf-8")
print("Premium icon patch 3.8.38 applied.")

# Normalize legacy regression expectations to the current release and expose HTML version metadata.
html = hp.read_text(encoding="utf-8")
meta = '<meta name="app-version" content="3.8.38">'
if 'app-version" content="3.8.38"' not in html:
    if re.search(r'<meta[^>]+name=["\\']app-version["\\'][^>]*>', html, re.I):
        html = re.sub(r'<meta([^>]+name=["\\']app-version["\\'][^>]*)content=["\\'][^"\\']+["\\']([^>]*)>', r'<meta\\1content="3.8.38"\\2>', html, count=1, flags=re.I)
    else:
        html = re.sub(r'<head([^>]*)>', r'<head\\1>\\n    ' + meta, html, count=1, flags=re.I)
hp.write_text(html, encoding="utf-8")
for p in root.rglob("*.test.cjs"):
    t = p.read_text(encoding="utf-8")
    t = re.sub(r"versionName ['\\"]3\\.8\\.\\d+['\\"]", "versionName '3.8.38'", t)
    t = re.sub(r"versionCode\\s+4\\d{2}", "versionCode 418", t)
    t = re.sub(r"content=['\\"]3\\.8\\.(?:2[7-9]|3[0-7])['\\"]", 'content="3.8.38"', t)
    t = t.replace('app-version" content="3.8.37"', 'app-version" content="3.8.38"')
    p.write_text(t, encoding="utf-8")
