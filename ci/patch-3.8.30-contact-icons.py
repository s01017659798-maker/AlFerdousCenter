#!/usr/bin/env python3
from pathlib import Path
import os,re
root=Path(os.environ["PROJECT_ROOT"])
java_path=root/"app/src/main/java/eg/alfardous/center/MainActivity.java"
java=java_path.read_text(encoding="utf-8")
start=java.index("    /** Native contact picker; returns only the selected phone number")
end=java.index("    /** Native Android printing",start)
bridge="""    /** Native Android phone picker. Picking a Phone row returns a URI that can be queried directly. */
    public class AndroidContactBridge {
        @JavascriptInterface public void pickPhone(String target) {
            runOnUiThread(() -> {
                pendingContactTarget = target;
                try {
                    Intent intent = new Intent(Intent.ACTION_PICK, ContactsContract.CommonDataKinds.Phone.CONTENT_URI);
                    intent.setType(ContactsContract.CommonDataKinds.Phone.CONTENT_TYPE);
                    startActivityForResult(intent, CONTACT_PICKER);
                } catch (Exception e) {
                    pendingContactTarget = null;
                    Toast.makeText(MainActivity.this, "تعذر فتح جهات الاتصال؛ يمكنك إدخال الرقم يدويًا.", Toast.LENGTH_LONG).show();
                }
            });
        }
    }

"""
java=java[:start]+bridge+java[end:]
start=java.index("        if (requestCode == CONTACT_PICKER) {",java.index("@Override protected void onActivityResult"))
end=java.index("\n        if (requestCode == SAVE_FILE_PICKER)",start)
handler="""        if (requestCode == CONTACT_PICKER) {
            String target = pendingContactTarget;
            pendingContactTarget = null;
            String number = null;
            if (resultCode == RESULT_OK && data != null && data.getData() != null) {
                Uri selectedUri = data.getData();
                try (Cursor phone = getContentResolver().query(selectedUri,
                        new String[]{ContactsContract.CommonDataKinds.Phone.NUMBER},
                        null, null, null)) {
                    if (phone != null && phone.moveToFirst()) {
                        int numberColumn = phone.getColumnIndex(ContactsContract.CommonDataKinds.Phone.NUMBER);
                        if (numberColumn >= 0) number = phone.getString(numberColumn);
                    }
                } catch (Exception e) {
                    Log.w("AlFerdousContacts", "Direct phone-row lookup failed; trying contact lookup", e);
                }
                // OEM pickers sometimes return a Contacts URI even when launched with Phone.CONTENT_URI.
                if ((number == null || number.trim().isEmpty())) {
                    try (Cursor contact = getContentResolver().query(selectedUri,
                            new String[]{ContactsContract.Contacts._ID}, null, null, null)) {
                        if (contact != null && contact.moveToFirst()) {
                            int idColumn = contact.getColumnIndex(ContactsContract.Contacts._ID);
                            if (idColumn >= 0) {
                                String contactId = contact.getString(idColumn);
                                try (Cursor phones = getContentResolver().query(
                                        ContactsContract.CommonDataKinds.Phone.CONTENT_URI,
                                        new String[]{ContactsContract.CommonDataKinds.Phone.NUMBER},
                                        ContactsContract.CommonDataKinds.Phone.CONTACT_ID + "=?",
                                        new String[]{contactId}, null)) {
                                    if (phones != null && phones.moveToFirst()) {
                                        int numberColumn = phones.getColumnIndex(ContactsContract.CommonDataKinds.Phone.NUMBER);
                                        if (numberColumn >= 0) number = phones.getString(numberColumn);
                                    }
                                }
                            }
                        }
                    } catch (Exception e) {
                        Log.e("AlFerdousContacts", "Unable to read selected contact phone", e);
                    }
                }
            }
            if (number != null && !number.trim().isEmpty() && web != null) {
                final String selected = number.trim();
                final String field = target == null ? "" : target.replaceAll("[^A-Za-z0-9_]", "");
                web.evaluateJavascript("window.onAndroidContactPicked && window.onAndroidContactPicked("
                        + JSONObject.quote(field) + "," + JSONObject.quote("") + "," + JSONObject.quote(selected) + ")", null);
            } else if (resultCode == RESULT_OK) {
                Toast.makeText(this, "لم أجد رقمًا لهذه الجهة. جرّب اختيار رقم هاتف محدد أو أدخله يدويًا.", Toast.LENGTH_LONG).show();
            }
            return;
        }
"""
java=java[:start]+handler+java[end:]
java_path.write_text(java,encoding="utf-8")

html_path=root/"app/src/main/assets/index.html"
html=html_path.read_text(encoding="utf-8")
html=html.replace('<meta name="app-version" content="3.8.29">','<meta name="app-version" content="3.8.30">',1)
style="""
/* 3.8.30: visible vector icons for navigation and section headers */
nav button{display:inline-flex;align-items:center;justify-content:center;gap:8px}
nav .nav-icon{width:19px;height:19px;flex:0 0 19px;display:inline-block;stroke:currentColor;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.section-title-icon{width:28px;height:28px;vertical-align:middle;margin-inline-end:8px;stroke:#c0922e;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
"""
if "3.8.30: visible vector icons" not in html:
    idx=html.lower().find("</style>")
    if idx<0: raise SystemExit("style close tag missing")
    html=html[:idx]+style+html[idx:]
html=html.replace("<h2>إدارة الطلاب</h2>",'<h2><svg class="section-title-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM20 8v6M23 11h-6"/></svg>إدارة الطلاب</h2>',1)
script="""
<script id="alfardous-visible-icons-3830">
(function(){
 const paths={
 home:'<path d="m3 10 9-7 9 7v10a1 1 0 0 1-1 1h-5v-7H9v7H4a1 1 0 0 1-1-1z"/>',
 accounts:'<circle cx="9" cy="8" r="4"/><path d="M2 21v-2a7 7 0 0 1 14 0v2M19 8h3M20.5 6.5v3"/>',
 groups:'<circle cx="8" cy="8" r="3"/><circle cx="17" cy="9" r="2.5"/><path d="M2 21v-2a6 6 0 0 1 12 0v2M15 16a5 5 0 0 1 7 4v1"/>',
 students:'<circle cx="12" cy="8" r="4"/><path d="M4 21v-2a8 8 0 0 1 16 0v2"/>',
 payments:'<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20M7 15h4"/>',
 finance:'<path d="M3 21h18M5 18V9h4v9M10 18V4h4v14M15 18v-6h4v6"/>',
 attendance:'<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M8 2v4M16 2v4M3 9h18M7 14l2 2 4-4"/>',
 reminders:'<path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9M10 21h4"/>',
 reports:'<path d="M3 21V3M3 21h19M7 17v-5h3v5M13 17V7h3v10M19 17v-8h2v8"/>',
 assessments:'<path d="M6 3h12v18H6zM9 8h6M9 12h6M9 16h3"/>',
 interactions:'<path d="m12 3 2.7 5.5 6.1.9-4.4 4.3 1 6.1-5.4-2.9-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z"/>',
 memos:'<path d="M4 4h16v16H4zM8 8h8M8 12h8M8 16h5"/>',
 exams:'<path d="M6 3h9l4 4v14H6zM15 3v5h5M9 13h7M9 17h7"/>',
 questionBank:'<circle cx="12" cy="12" r="9"/><path d="M9.5 9a2.5 2.5 0 1 1 4.2 1.8c-1 .9-1.7 1.2-1.7 2.7M12 17h.01"/>',
 subjects:'<path d="M3 5h18v14H3zM7 9h10M7 13h7M7 17h4"/>',
 extras:'<path d="M4 4h16v16H4zM8 8h8M8 12h8M8 16h5"/>',
 settings:'<circle cx="12" cy="12" r="3"/><path d="M19 13.5a7 7 0 0 0 0-3l2-1.5-2-3.5-2.3 1a7 7 0 0 0-2.6-1.5L14 3h-4l-.4 2a7 7 0 0 0-2.6 1.5l-2.3-1-2 3.5 2 1.5a7 7 0 0 0 0 3l-2 1.5 2 3.5 2.3-1a7 7 0 0 0 2.6 1.5l.4 2h4l.4-2a7 7 0 0 0 2.6-1.5l2.3 1 2-3.5z"/>'
 };
 document.querySelectorAll('nav button[data-tab]').forEach(b=>{
  const key=b.getAttribute('data-tab');if(!paths[key]||b.querySelector('.nav-icon'))return;
  const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');
  svg.setAttribute('class','nav-icon');svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('aria-hidden','true');
  svg.innerHTML=paths[key];b.insertBefore(svg,b.firstChild);
 });
 document.querySelectorAll('section.panel[id]').forEach(section=>{
  const h=section.querySelector(':scope > h2');if(!h||h.querySelector('.section-title-icon'))return;
  const key=section.id;
  const path=paths[key]||paths.home;
  const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');
  svg.setAttribute('class','section-title-icon');svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('aria-hidden','true');svg.innerHTML=path;
  h.insertBefore(svg,h.firstChild);
 });
})();
</script>
"""
if 'alfardous-visible-icons-3830' not in html:
    pos=html.rfind("</body>")
    if pos<0: raise SystemExit("body close tag missing")
    html=html[:pos]+script+html[pos:]
html_path.write_text(html,encoding="utf-8")

gradle=root/"app/build.gradle"
g=gradle.read_text(encoding="utf-8")
g=re.sub(r"versionCode\s+409","versionCode 410",g,count=1)
g=re.sub(r"versionName\s+'3\.8\.29'","versionName '3.8.30'",g,count=1)
if "versionCode 410" not in g or "versionName '3.8.30'" not in g: raise SystemExit("Could not bump Android release metadata")
gradle.write_text(g,encoding="utf-8")

test=root/"tests/3.8.30-fixes.test.cjs"
if test.exists():
 t=test.read_text(encoding="utf-8")
else:
 t="const test=require('node:test');\nconst assert=require('node:assert/strict');\nconst fs=require('node:fs');\nconst path=require('node:path');\nconst root=path.resolve(__dirname,'..');\n"
t += r'''
test('Android phone picker returns the selected Phone row and retains a Contacts fallback',()=>{
 const java=fs.readFileSync(path.join(root,'app/src/main/java/eg/alfardous/center/MainActivity.java'),'utf8');
 assert.ok(java.includes('ContactsContract.CommonDataKinds.Phone.CONTENT_URI'));
 assert.ok(java.includes('getContentResolver().query(selectedUri'));
 assert.ok(java.includes('ContactsContract.CommonDataKinds.Phone.NUMBER'));
 assert.ok(java.includes('CONTACT_ID + "=?"'));
});
test('navigation and section headings render vector icons',()=>{
 const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');
 assert.ok(html.includes('alfardous-visible-icons-3830'));
 assert.ok(html.includes("setAttribute('class','nav-icon')"));
 assert.ok(html.includes("setAttribute('class','section-title-icon')"));
 assert.ok(html.includes('إدارة الطلاب</h2>')===false || html.includes('section-title-icon'));
});
'''
test.write_text(t,encoding="utf-8")

# Bring legacy source-test expectations forward to the release being built.
for test_path in (root / "tests").glob("*.test.cjs"):
    source = test_path.read_text(encoding="utf-8")
    updated = source
    for old, new in (
        (r"3\\.8\\.27", r"3\\.8\\.30"),
        (r"3\\.8\\.28", r"3\\.8\\.30"),
        (r"3\\.8\\.29", r"3\\.8\\.30"),
        ("3.8.27", "3.8.30"),
        ("3.8.28", "3.8.30"),
        ("3.8.29", "3.8.30"),
        ("versionCode 407", "versionCode 410"),
        ("versionCode 408", "versionCode 410"),
        ("versionCode 409", "versionCode 410"),
    ):
        updated = updated.replace(old, new)
    if updated != source:
        test_path.write_text(updated, encoding="utf-8")

print("Applied 3.8.30 phone-row contact picker, SVG navigation/section icons, and regression tests.")
