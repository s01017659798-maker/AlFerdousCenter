#!/usr/bin/env python3
"""3.8.32: simplify personal reminders and guarantee audible native Android alerts."""
from pathlib import Path
import os, re

root = Path(os.environ["PROJECT_ROOT"])
html_path = root / "app/src/main/assets/index.html"
html = html_path.read_text(encoding="utf-8")

old_form = ''' <form id="centerReminderForm">
  <div><label>اكتب التذكير كما تريد أن يظهر في المنبه</label><textarea id="crTitle" required maxlength="500" rows="3" placeholder="مثال: افتكر أكلم ولي أمر أحمد بخصوص الغياب"></textarea></div>
  <div class="row"><div><label>التاريخ</label><input id="crDate" type="date"></div><div><label>الوقت</label><input id="crTime" type="time"></div><div><label>التنبيه قبل الموعد (بالدقائق)</label><input id="crBefore" type="number" min="0" max="525600" step="1" value="15"></div></div>
  <label>تفاصيل إضافية (اختياري)</label><textarea id="crNote" rows="2" maxlength="500" placeholder="تفاصيل إضافية"></textarea>
  <div class="row"><button class="btn gold" id="crSaveBtn" type="submit">حفظ التذكير</button><button class="btn light hidden" id="crCancelBtn" type="button" onclick="cancelCenterReminderEdit()">إلغاء التعديل</button></div>
 </form>'''
new_form = ''' <form id="centerReminderForm">
  <div><label>اكتب التذكير الذي تريده</label><textarea id="crTitle" required maxlength="500" rows="4" placeholder="اكتب أي شيء تريد أن تتذكره..."></textarea></div>
  <div class="row"><div><label>يوم التنبيه</label><input id="crDate" type="date" required></div><div><label>ساعة التنبيه</label><input id="crTime" type="time" required></div></div>
  <p class="hint">سيصلك إشعار من الهاتف بصوت تنبيه في الموعد المحدد، حتى لو أغلقت التطبيق، بعد السماح بإشعارات سنتر الفردوس.</p>
  <div class="row"><button class="btn gold" id="crSaveBtn" type="submit">حفظ التذكير والتنبيه</button><button class="btn light hidden" id="crCancelBtn" type="button" onclick="cancelCenterReminderEdit()">إلغاء التعديل</button></div>
 </form>'''
if old_form in html:
    html = html.replace(old_form, new_form, 1)
elif new_form not in html:
    raise SystemExit("Personal reminder form anchor missing")

# Make the text itself the complete reminder; no category, note field or lead-time boxes.
html = html.replace("el('crNote').value=r.note||'';", "", 1)
submit_start = "el('centerReminderForm')?.addEventListener('submit',e=>"
start = html.find(submit_start)
if start < 0:
    raise SystemExit("Personal reminder submit handler missing")
end_marker = "\n function check(){"
end = html.find(end_marker, start)
if end < 0:
    raise SystemExit("Personal reminder checker boundary missing")
handler = r"""el('centerReminderForm')?.addEventListener('submit',e=>{
  e.preventDefault();
  const date=el('crDate').value,time=el('crTime').value,title=el('crTitle').value.trim();
  if(!title){alert('اكتب نص التذكير.');return;}
  if(!date||!time){alert('حدد يوم ووقت التنبيه.');return;}
  const at=new Date(date+'T'+time+':00');
  if(!Number.isFinite(at.getTime())||at.getTime()<=Date.now()){alert('اختر موعدًا قادمًا صحيحًا.');return;}
  const i=db.centerReminders.findIndex(x=>String(x.id)===String(editingId)),old=i>=0?{...db.centerReminders[i]}:null;
  if(old&&currentCenterAccount?.role==='teacher'&&String(old.ownerAccountId||'manager')!==String(currentCenterAccount.id)){alert('هذا التذكير لا يخص حسابك.');return;}
  const r={id:editingId||'CR-'+Date.now()+'-'+Math.random().toString(36).slice(2,6),type:'تذكير',title,date,time,before:0,note:'',ownerAccountId:old?.ownerAccountId||currentCenterAccount?.id||'manager',notified:false,createdAt:old?.createdAt||new Date().toISOString(),updatedAt:new Date().toISOString()};
  if(i>=0)db.centerReminders[i]=r;else db.centerReminders.push(r);
  if(!save()){if(i>=0)db.centerReminders[i]=old;else db.centerReminders.pop();return;}
  logCenterAction?.(i>=0?'تعديل تذكير':'إضافة تذكير',r.title);
  cancelCenterReminderEdit();render();
  if(window.syncAlfardousNativeReminders)window.syncAlfardousNativeReminders(true);
  alert('تم حفظ التذكير. سيصدر إشعار الهاتف بصوت في الموعد المحدد.');
 });"""
html = html[:start] + handler + html[end:]

# Native alarm is the source of truth when running inside Android; avoid duplicate WebView alerts.
html = html.replace(
    "function check(){const now=new Date(),nowMs=now.getTime();let changed=false;db.centerReminders.forEach(r=>{",
    "function check(){if(window.AndroidNotificationBridge)return;const now=new Date(),nowMs=now.getTime();let changed=false;db.centerReminders.forEach(r=>{",
    1
)
# Use direct reminder text and exact selected time in native notification.
html = html.replace(
    "const at=atFor(r.date,r.time,r.before);if(at>now)rows.push({id:'center-'+r.id,title:'سنتر الفردوس التعليمي — '+(r.type||'تذكير'),body:[r.title,r.note].filter(Boolean).join(' — '),at,weekly:false});",
    "const at=atFor(r.date,r.time,0);if(at>now)rows.push({id:'center-'+r.id,title:'تذكير من سنتر الفردوس',body:r.title,at,weekly:false});",
    1
)
# Editing and resetting preserve the free-form text and clear date/time after save.
html = html.replace(
    "el('crDate').value='';el('crTime').value='';el('crBefore').value='15';",
    "el('crBefore').value='15';",
    "el('crDate').value='';el('crTime').value='';",
    1
)
html = html.replace(
    "el('crBefore').value=String(r.before??15);",
    "",
    1
)
html = re.sub(r"content=\"3\.8\.31\"", 'content="3.8.32"', html, count=1)
if 'content="3.8.32"' not in html:
    raise SystemExit("Could not update app HTML version")
html_path.write_text(html, encoding="utf-8")

# Give the audible notification channel a new ID so Android applies sound settings
# even on phones that already created the previous silent/old channel.
java_path = root / "app/src/main/java/eg/alfardous/center/NotificationScheduler.java"
java = java_path.read_text(encoding="utf-8")
java = java.replace('import android.app.PendingIntent;', 'import android.app.PendingIntent;\nimport android.media.AudioAttributes;\nimport android.media.RingtoneManager;', 1)
java = java.replace('import android.os.Build;', 'import android.os.Build;\nimport android.net.Uri;', 1)
java = java.replace('static final String CHANNEL = "alfardous_reminders";', 'static final String CHANNEL = "alfardous_reminders_sound_v2";', 1)
old_channel = '''NotificationChannel ch = new NotificationChannel(CHANNEL, "تذكيرات سنتر الفردوس", NotificationManager.IMPORTANCE_HIGH);
            ch.setDescription("تنبيهات مواعيد الحصص والامتحانات والتحصيل والمهام");
            ((NotificationManager)c.getSystemService(Context.NOTIFICATION_SERVICE)).createNotificationChannel(ch);'''
new_channel = '''NotificationChannel ch = new NotificationChannel(CHANNEL, "تذكيرات سنتر الفردوس بصوت", NotificationManager.IMPORTANCE_HIGH);
            ch.setDescription("إشعارات صوتية لتنبيهات سنتر الفردوس");
            Uri sound = RingtoneManager.getDefaultUri(RingtoneManager.TYPE_NOTIFICATION);
            AudioAttributes audio = new AudioAttributes.Builder()
                    .setUsage(AudioAttributes.USAGE_NOTIFICATION)
                    .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build();
            ch.setSound(sound, audio);
            ch.enableVibration(true);
            ch.setVibrationPattern(new long[]{0, 450, 250, 450});
            ch.setLockscreenVisibility(android.app.Notification.VISIBILITY_PUBLIC);
            ((NotificationManager)c.getSystemService(Context.NOTIFICATION_SERVICE)).createNotificationChannel(ch);'''
if old_channel in java:
    java = java.replace(old_channel, new_channel, 1)
elif 'alfardous_reminders_sound_v2' in java and 'ch.setSound(sound, audio);' in java:
    pass
else:
    raise SystemExit("Notification channel setup anchor missing")
java_path.write_text(java, encoding="utf-8")

receiver_path = root / "app/src/main/java/eg/alfardous/center/ReminderReceiver.java"
receiver = receiver_path.read_text(encoding="utf-8")
if '.setPriority(NotificationCompat.PRIORITY_HIGH).setAutoCancel(true)' in receiver:
    receiver = receiver.replace(
        '.setPriority(NotificationCompat.PRIORITY_HIGH).setAutoCancel(true)',
        '.setPriority(NotificationCompat.PRIORITY_HIGH).setDefaults(Notification.DEFAULT_SOUND | Notification.DEFAULT_VIBRATE).setAutoCancel(true)',
        1
    )
elif 'Notification.DEFAULT_SOUND | Notification.DEFAULT_VIBRATE' not in receiver:
    raise SystemExit("Reminder notification builder anchor missing")
receiver_path.write_text(receiver, encoding="utf-8")

# Release metadata
gradle_path = root / "app/build.gradle"
gradle = gradle_path.read_text(encoding="utf-8")
gradle = gradle.replace("versionCode 411", "versionCode 412", 1).replace("versionName '3.8.31'", "versionName '3.8.32'", 1)
if "versionCode 412" not in gradle or "versionName '3.8.32'" not in gradle:
    raise SystemExit("Could not update Android version metadata")
gradle_path.write_text(gradle, encoding="utf-8")

# Add focused regression coverage.
test_path = root / "tests/reminder-audio-3.8.32.test.cjs"
test_path.write_text(r'''const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const root=path.resolve(__dirname,'..');
const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');
const scheduler=fs.readFileSync(path.join(root,'app/src/main/java/eg/alfardous/center/NotificationScheduler.java'),'utf8');
const receiver=fs.readFileSync(path.join(root,'app/src/main/java/eg/alfardous/center/ReminderReceiver.java'),'utf8');
const gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');
test('personal reminder is free text with only date and time controls',()=>{
 assert.ok(html.includes('id="crTitle" required'));
 assert.ok(html.includes('id="crDate" type="date" required'));
 assert.ok(html.includes('id="crTime" type="time" required'));
 assert.ok(!html.includes('id="crNote"'));
 assert.ok(!html.includes('id="crBefore"'));
 assert.ok(html.includes('window.syncAlfardousNativeReminders(true)'));
});
test('personal reminder schedules native notification at selected time',()=>{
 assert.ok(html.includes("const at=atFor(r.date,r.time,0)"));
 assert.ok(html.includes("body:r.title,at,weekly:false"));
 assert.ok(html.includes("if(window.AndroidNotificationBridge)return"));
});
test('Android reminder notification channel explicitly enables sound and vibration',()=>{
 assert.ok(scheduler.includes('alfardous_reminders_sound_v2'));
 assert.ok(scheduler.includes('RingtoneManager.getDefaultUri(RingtoneManager.TYPE_NOTIFICATION)'));
 assert.ok(scheduler.includes('ch.setSound(sound, audio)'));
 assert.ok(scheduler.includes('ch.enableVibration(true)'));
 assert.ok(receiver.includes('Notification.DEFAULT_SOUND | Notification.DEFAULT_VIBRATE'));
});
test('release metadata is 3.8.32 / 412',()=>{
 assert.ok(gradle.includes('versionCode 412'));
 assert.ok(gradle.includes("versionName '3.8.32'"));
 assert.ok(html.includes('content="3.8.32"'));
});
''', encoding="utf-8")

# Align inherited test metadata without rewriting unrelated test logic.
for p in (root / "tests").glob("*.test.cjs"):
    t = p.read_text(encoding="utf-8")
    t = t.replace("3.8.31", "3.8.32").replace(r"3\.8\.31", r"3\.8\.32")
    t = t.replace("versionCode 411", "versionCode 412")
    p.write_text(t, encoding="utf-8")
print("Applied 3.8.32 free-text reminder and audible Android notification patch.")
