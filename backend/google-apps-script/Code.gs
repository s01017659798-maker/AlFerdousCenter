/**
 * سنتر الفردوس — Google Apps Script mail gateway
 * Deploy as a Web App (Execute as: Me; access: Anyone).
 * Set Script Properties:
 *   ADMIN_EMAIL = S01022427274@gmail.com
 *   API_TOKEN   = a long random value (never commit it)
 */
const ADMIN_EMAIL = 'S01022427274@gmail.com';
const MAX_BODY_CHARS = 12000;
const RATE_LIMIT_PER_HOUR = 30;

function doPost(e) {
  try {
    const props = PropertiesService.getScriptProperties();
    const expected = props.getProperty('API_TOKEN');
    if (!expected || !e || !e.postData || !e.postData.contents) {
      return json_({ ok:false, error:'NOT_CONFIGURED' });
    }
    const body = JSON.parse(e.postData.contents);
    if (!body || body.token !== expected) return json_({ ok:false, error:'UNAUTHORIZED' });
    const now = Date.now();
    const cache = CacheService.getScriptCache();
    const bucket = 'mail_count_' + Math.floor(now / 3600000);
    const count = Number(cache.get(bucket) || 0);
    if (count >= RATE_LIMIT_PER_HOUR) return json_({ ok:false, error:'RATE_LIMIT' });
    const result = body.result || {};
    const student = clean_(result.studentName, 100);
    const exam = clean_(result.examTitle, 140);
    const score = clean_(result.score, 40);
    const date = clean_(result.date, 50);
    const attemptId = clean_(result.attemptId, 100);
    if (!student || !exam || !score || !attemptId) {
      return json_({ ok:false, error:'MISSING_FIELDS' });
    }
    const details = Array.isArray(result.answers) ? result.answers.slice(0, 100) : [];
    const lines = [
      'تم تسجيل نتيجة امتحان إلكتروني — سنتر الفردوس',
      '',
      'الطالب: ' + student,
      'الامتحان: ' + exam,
      'النتيجة: ' + score,
      'التاريخ: ' + (date || 'غير محدد'),
      'رقم المحاولة: ' + attemptId,
      '',
      'تفاصيل الإجابات:',
      ...details.map((a, i) => (i + 1) + '. ' +
        clean_(a.question, 220) + '\n   إجابة الطالب: ' + clean_(a.answer, 160) +
        '\n   الإجابة الصحيحة: ' + clean_(a.correctAnswer, 160) +
        '\n   الحالة: ' + (a.isCorrect ? 'صحيحة' : 'غير صحيحة'))
    ];
    MailApp.sendEmail({
      to: ADMIN_EMAIL,
      subject: 'نتيجة امتحان — ' + exam + ' — ' + student,
      body: lines.join('\n')
    });
    cache.put(bucket, String(count + 1), 3700);
    return json_({ ok:true, sent:true, attemptId:attemptId });
  } catch (err) {
    return json_({ ok:false, error:'SERVER_ERROR' });
  }
}

function clean_(value, max) {
  return String(value == null ? '' : value)
    .replace(/[<>]/g, '')
    .replace(/[\u0000-\u001F\u007F]/g, ' ')
    .trim().slice(0, max);
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}

/** Run once from the Apps Script editor after adding API_TOKEN in Script Properties. */
function testMailGateway() {
  const token = PropertiesService.getScriptProperties().getProperty('API_TOKEN');
  if (!token) throw new Error('Set API_TOKEN in Project Settings > Script Properties first.');
  MailApp.sendEmail(ADMIN_EMAIL, 'اختبار ربط سنتر الفردوس', 'تم إعداد بوابة البريد بنجاح.');
}
