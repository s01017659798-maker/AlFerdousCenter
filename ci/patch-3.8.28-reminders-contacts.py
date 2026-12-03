#!/usr/bin/env python3
from pathlib import Path
import os,re
root=Path(os.environ["PROJECT_ROOT"])
hp=root/"app/src/main/assets/index.html"
h=hp.read_text(encoding="utf-8")
def replace_once(a,b,label):
 global h
 if a not in h:
  if b in h:return
  raise SystemExit("Missing anchor: "+label)
 h=h.replace(a,b,1)

# The personal memo accepts free text; scheduling is optional.
replace_once('<input id="crDate" type="date" required>','<input id="crDate" type="date">','optional reminder date')
replace_once('<input id="crTime" type="time" required>','<input id="crTime" type="time">','optional reminder time')
replace_once('<input id="crBefore" type="number" min="0" max="525600" step="1" value="15" required>','<input id="crBefore" type="number" min="0" max="525600" step="1" value="15">','optional reminder offset')
replace_once('حدد التاريخ والوقت ومدة التنبيه قبل الموعد.','يمكنك حفظ الملاحظة فورًا، أو تحديد تاريخ ووقت اختياريين للتنبيه.','reminder help')
old="const date=el('crDate').value,time=el('crTime').value;if(!date||!time||!/^\d{4}-\d{2}-\d{2}$/.test(date)){alert('اختر تاريخًا ووقتًا صحيحين.');return;}"
new="const date=el('crDate').value,time=el('crTime').value;if((date&&!time)||(time&&!date)||(date&&!/^\\d{4}-\\d{2}-\\d{2}$/.test(date))){alert('اختر التاريخ والوقت معًا، أو اتركهما فارغين لحفظ الملاحظة فقط.');return;}if(date&&time){const scheduled=new Date(date+'T'+time+':00');if(!Number.isFinite(scheduled.getTime())){alert('موعد التنبيه غير صحيح.');return;}}"
replace_once(old,new,'optional reminder validation')
# Render a note-only reminder without implying a scheduled alert.
h=h.replace("esc(r.date)+'<br>'+esc(r.time)","(r.date&&r.time?esc(r.date)+'<br>'+esc(r.time):'بدون موعد محدد')",1)
h=h.replace("Number(r.before??15)+' دقيقة'","(r.date&&r.time?Number(r.before??15)+' دقيقة':'—')",1)
# Snooze is only offered for scheduled reminders.
h=h.replace('<button class=\\"btn light\\" type=\\"button\\" onclick=\\"postponeCenterReminder(&quot;\\'+String(r.id)+\\'&quot;)\\">تأجيل 10 دقائق</button>',"(r.date&&r.time?'<button class=\\"btn light\\" type=\\"button\\" onclick=\\"postponeCenterReminder(&quot;'+String(r.id)+'&quot;)\\">تأجيل 10 دقائق</button>':'')",1)
# Do not allow the snooze action to manufacture a date for a note-only reminder.
s=s.replace("window.postponeCenterReminder=function(id){const r=db.centerReminders.find(x=>String(x.id)===String(id));if(!r)return;", "window.postponeCenterReminder=function(id){const r=db.centerReminders.find(x=>String(x.id)===String(id));if(!r)return;if(!r.date||!r.time){alert('هذا التذكير محفوظ كملاحظة دون موعد.');return;}",1)
# Never schedule a notification for a free-form note.
h=h.replace("db.centerReminders.forEach(r=>{if(r.notified)return;","db.centerReminders.forEach(r=>{if(!r.date||!r.time||r.notified)return;",1)
# Keep reminders with no schedule out of date-based sort issues.
h=h.replace("sort((a,b)=>(a.date+a.time).localeCompare(b.date+b.time))","sort((a,b)=>((a.date||'9999-99-99')+(a.time||'99:99')).localeCompare((b.date||'9999-99-99')+(b.time||'99:99')))",1)

# Display unscheduled notes clearly instead of showing an empty date or a false alert interval.
h=h.replace("Number(r.before??15)+' دقيقة</td>","(r.date&&r.time?Number(r.before??15)+' دقيقة':'—')+'</td>",1)

# A note-only reminder is the default; do not prefill today's date.
h=h.replace("el('crDate').value=todayKey();el('crBefore').value='15';","el('crDate').value='';el('crTime').value='';el('crBefore').value='15';",1)
h=h.replace("if(el('crDate'))el('crDate').value=todayKey();render();","if(el('crDate'))el('crDate').value='';if(el('crTime'))el('crTime').value='';render();",1)
# Teacher-created student validation must use the same non-empty-name rule.
h=h.replace("if(!validFourPartName(name)){alert('اكتب الاسم رباعيًّا.');return;}","if(!validFourPartName(name)){alert('اكتب اسم الطالب.');return;}",1)

# Native Android contact picker: ACTION_PICK does not require broad READ_CONTACTS permission.
java=root/"app/src/main/java/eg/alfardous/center/MainActivity.java"
s=java.read_text(encoding="utf-8")
def jreplace(a,b,label):
 global s
 if a not in s:
  if b in s:return
  raise SystemExit("Missing Java anchor: "+label)
 s=s.replace(a,b,1)
jreplace("import android.content.Intent;","import android.content.Intent;\nimport android.database.Cursor;\nimport android.provider.ContactsContract;", "contact imports")
jreplace("private static final int NOTIFICATION_PERMISSION_REQUEST = 4208;","private static final int NOTIFICATION_PERMISSION_REQUEST = 4208;\n    private static final int CONTACT_PICKER = 4211;\n    private String pendingContactTarget = null;", "contact request fields")
jreplace('web.addJavascriptInterface(new AndroidPrintBridge(), "AndroidPrintBridge");','web.addJavascriptInterface(new AndroidPrintBridge(), "AndroidPrintBridge");\n        web.addJavascriptInterface(new AndroidContactBridge(), "AndroidContactBridge");',"contact bridge registration")
anchor="    /** Native Android printing for memo/review HTML; avoids popup windows in WebView. */"
bridge="""    /** Native contact picker; returns only the selected phone number to the requesting form field. */
    public class AndroidContactBridge {
        @JavascriptInterface public void pickPhone(String target) {
            runOnUiThread(() -> {
                pendingContactTarget = target;
                try {
                    Intent intent = new Intent(Intent.ACTION_PICK, ContactsContract.Contacts.CONTENT_URI);
                    intent.setType(ContactsContract.Contacts.CONTENT_TYPE);
                    startActivityForResult(intent, CONTACT_PICKER);
                } catch (Exception e) {
                    pendingContactTarget = null;
                    Toast.makeText(MainActivity.this, "تعذر فتح جهات الاتصال؛ يمكنك إدخال الرقم يدويًا.", Toast.LENGTH_LONG).show();
                }
            });
        }
    }

"""
jreplace(anchor,bridge+anchor,"contact bridge class")
activity_anchor="    @Override protected void onActivityResult(int requestCode, int resultCode, Intent data) {"
activity_code="""    @Override protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        if (requestCode == CONTACT_PICKER) {
            String target = pendingContactTarget;
            pendingContactTarget = null;
            String number = null;
            if (resultCode == RESULT_OK && data != null && data.getData() != null) {
                Cursor cursor = null;
                try {
                    cursor = getContentResolver().query(data.getData(),
                            new String[]{ContactsContract.Contacts._ID, ContactsContract.Contacts.HAS_PHONE_NUMBER},
                            null, null, null);
                    if (cursor != null && cursor.moveToFirst()
                            && cursor.getInt(cursor.getColumnIndexOrThrow(ContactsContract.Contacts.HAS_PHONE_NUMBER)) > 0) {
                        String contactId = cursor.getString(cursor.getColumnIndexOrThrow(ContactsContract.Contacts._ID));
                        try (Cursor phones = getContentResolver().query(ContactsContract.CommonDataKinds.Phone.CONTENT_URI,
                                new String[]{ContactsContract.CommonDataKinds.Phone.NUMBER},
                                ContactsContract.CommonDataKinds.Phone.CONTACT_ID + "=?", new String[]{contactId}, null)) {
                            if (phones != null && phones.moveToFirst())
                                number = phones.getString(phones.getColumnIndexOrThrow(ContactsContract.CommonDataKinds.Phone.NUMBER));
                        }
                    }
                } catch (Exception e) {
                    Log.e("AlFerdousContacts", "Unable to read selected contact phone", e);
                } finally {
                    if (cursor != null) cursor.close();
                }
            }
            if (number != null && web != null) {
                final String selected = number;
                final String field = target == null ? "" : target.replaceAll("[^A-Za-z0-9_]", "");
                web.evaluateJavascript("window.onAndroidContactPicked && window.onAndroidContactPicked("
                        + JSONObject.quote(field) + "," + JSONObject.quote("") + "," + JSONObject.quote(selected) + ")", null);
            } else if (resultCode == RESULT_OK) {
                Toast.makeText(this, "جهة الاتصال المحددة لا تحتوي على رقم هاتف.", Toast.LENGTH_LONG).show();
            }
            return;
        }
"""
jreplace(activity_anchor,activity_code,"contact picker activity result")
# Avoid duplicate opening brace: activity_code includes method declaration and its opening brace, remainder begins body after that declaration.
java.write_text(s,encoding="utf-8")
# Bump version metadata while preserving applicationId and signing configuration.
gradle=root/"app/build.gradle"
g=gradle.read_text(encoding="utf-8")
g=g.replace("versionCode 407","versionCode 408").replace("versionName '3.8.27'","versionName '3.8.28'")
gradle.write_text(g,encoding="utf-8")
h=re.sub(r'(app-version["\']\s+content=["\'])3\.8\.27(["\'])',r'\g<1>3.8.28\2',h,count=1)
hp.write_text(h,encoding="utf-8")
tests=root/"tests/teacher-followup-3.8.25.test.cjs"
if tests.exists():
 t=tests.read_text(encoding="utf-8").replace('content="3.8.27"','content="3.8.28"').replace("versionCode 407","versionCode 408").replace("versionName '3.8.27'","versionName '3.8.28'")
 tests.write_text(t,encoding="utf-8")
 t += r'''
test('personal reminders can be saved without a date or time',()=>{
 assert.ok(html.includes('<input id="crDate" type="date">'));
 assert.ok(html.includes('<input id="crTime" type="time">'));
 assert.ok(html.includes("if((date&&!time)||(time&&!date)||(date&&!/^\\d{4}-\\d{2}-\\d{2}$/.test(date))"));
 assert.ok(html.includes("if(!r.date||!r.time||r.notified)return;"));
});
test('Android contact picker bridge is registered and returns the selected phone',()=>{
 const java=fs.readFileSync(path.join(root,'app/src/main/java/eg/alfardous/center/MainActivity.java'),'utf8');
 assert.ok(java.includes('new AndroidContactBridge()'));
 assert.ok(java.includes('class AndroidContactBridge'));
 assert.ok(java.includes('ContactsContract.CommonDataKinds.Phone.CONTENT_URI'));
 assert.ok(java.includes('window.onAndroidContactPicked'));
});
'''
 tests.write_text(t,encoding="utf-8")
print("Applied optional free-form reminders, native Android contact picker, and 3.8.28 metadata.")
