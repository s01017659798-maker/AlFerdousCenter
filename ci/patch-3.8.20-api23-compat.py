#!/usr/bin/env python3
from pathlib import Path
import os, re

root = Path(os.environ["PROJECT_ROOT"])
java_path = root / "app/src/main/java/eg/alfardous/center/MainActivity.java"
html_path = root / "app/src/main/assets/index.html"
gradle_path = root / "app/build.gradle"
java = java_path.read_text(encoding="utf-8")
html = html_path.read_text(encoding="utf-8")
gradle = gradle_path.read_text(encoding="utf-8")

# Use the Storage Access Framework on every supported Android release.
# MediaStore.Downloads does not exist on Android 6-9.
if "MediaStore.Downloads" in java:
    java = java.replace("import android.content.ContentValues;\n", "")
    java = java.replace("import android.provider.MediaStore;\n", "")
    if "import java.io.OutputStream;" not in java:
        java = java.replace("import java.io.ByteArrayOutputStream;", "import java.io.ByteArrayOutputStream;\nimport java.io.OutputStream;")
    if "SAVE_FILE_PICKER" not in java:
        java = java.replace(
            "private static final int FILE_PICKER = 4207;",
            "private static final int FILE_PICKER = 4207;\n    private static final int SAVE_FILE_PICKER = 4210;",
            1
        )

    start = java.find("        @JavascriptInterface public void finish() {")
    if start < 0:
        raise SystemExit("AndroidFileBridge.finish() anchor not found")
    brace = java.find("{", start)
    depth = 0
    end = -1
    for i in range(brace, len(java)):
        if java[i] == "{":
            depth += 1
        elif java[i] == "}":
            depth -= 1
            if depth == 0:
                end = i + 1
                break
    if end < 0:
        raise SystemExit("Could not locate the end of AndroidFileBridge.finish()")

    replacement = """        @JavascriptInterface public void finish() {
            runOnUiThread(() -> {
                try {
                    Intent intent = new Intent(Intent.ACTION_CREATE_DOCUMENT);
                    intent.addCategory(Intent.CATEGORY_OPENABLE);
                    intent.setType(pendingMime);
                    intent.putExtra(Intent.EXTRA_TITLE, pendingName);
                    startActivityForResult(intent, SAVE_FILE_PICKER);
                } catch (Exception e) {
                    Toast.makeText(MainActivity.this, "تعذر فتح نافذة اختيار مكان الحفظ", Toast.LENGTH_LONG).show();
                    notifyFileSaveResult(false);
                }
            });
        }"""
    java = java[:start] + replacement + java[end:]

    activity_result = "    @Override protected void onActivityResult(int requestCode, int resultCode, Intent data) {"
    if activity_result not in java:
        raise SystemExit("onActivityResult anchor not found")
    save_handler = """        if (requestCode == SAVE_FILE_PICKER) {
            boolean saved = false;
            if (resultCode == RESULT_OK && data != null && data.getData() != null) {
                try (OutputStream out = getContentResolver().openOutputStream(data.getData())) {
                    if (out == null) throw new IllegalStateException("تعذر فتح الملف للحفظ");
                    pendingBytes.writeTo(out);
                    out.flush();
                    saved = true;
                } catch (Exception e) {
                    Toast.makeText(this, "تعذر حفظ الملف: " + e.getMessage(), Toast.LENGTH_LONG).show();
                }
            }
            pendingBytes = new ByteArrayOutputStream();
            if (saved) Toast.makeText(this, "تم حفظ الملف في المكان الذي اخترته", Toast.LENGTH_LONG).show();
            else if (resultCode != RESULT_CANCELED) Toast.makeText(this, "لم يكتمل حفظ الملف", Toast.LENGTH_LONG).show();
            notifyPendingFileSaveResult(saved);
            return;
        }
"""
    if "if (requestCode == SAVE_FILE_PICKER)" not in java:
        java = java.replace(activity_result, activity_result + "\n" + save_handler, 1)

    helper = """    private void notifyPendingFileSaveResult(boolean success) {
        if (web != null) web.evaluateJavascript(
                "(function(){var r=window.__centerFileSaveResolve;if(r){window.__centerFileSaveResolve=null;r(" + success + ");}})()", null);
    }

"""
    if "private void notifyPendingFileSaveResult(boolean success)" not in java:
        java = java.replace(activity_result, helper + activity_result, 1)

# Avoid DataTransfer(), which is absent in older Android WebView versions.
html = html.replace(
    "async function importExamDocument(){",
    "async function importExamDocument(fileOverride){",
    1
)
html = html.replace(
    "let f=$('examImportFile').files[0];if(!f)",
    "let f=fileOverride||$('examImportFile').files[0];if(!f)",
    1
)
html = html.replace(
    "const transfer=new DataTransfer();transfer.items.add(file);$('examImportFile').files=transfer.files;",
    "",
    1
)
html = html.replace("await importExamDocument();", "await importExamDocument(file);", 1)

# Add a browser-side error marker so emulator smoke tests detect JavaScript parse/runtime failures.
if "__alfardousScriptError" not in html:
    first_script = re.search(r"<script\b", html, re.I)
    if not first_script:
        raise SystemExit("No script element found for WebView smoke marker")
    marker = """<script>\nwindow.__alfardousScriptError=false;\nwindow.__alfardousReady=false;\nwindow.onerror=function(message,source,line,column,error){window.__alfardousScriptError=true;window.__alfardousFailureReason=String(message)+' @ '+String(source)+':'+String(line)+':'+String(column)+(error&&error.stack?' '+String(error.stack):'');};\n</script>\n"""
    html = html[:first_script.start()] + marker + html[first_script.start():]
if "__alfardousReady=true" not in html:
    closes = list(re.finditer(r"</script>", html, re.I))
    if not closes:
        raise SystemExit("No closing script element found for WebView ready marker")
    pos = closes[-1].end()
    html = html[:pos] + "<script>\nwindow.__alfardousReady=true;\n</script>\n" + html[pos:]

# Keep backup metadata and restore validation aligned with the final app version.
html = html.replace("appVersion:'3.8.9'", "appVersion:'3.8.20'")
old_optional = "'notifications','lessonReminders'];"
new_optional = "'notifications','lessonReminders','questions','accounts','teacherPayments'];"
if old_optional not in html:
    raise SystemExit("Backup optional-array validation anchor not found")
html = html.replace(old_optional, new_optional, 1)
old_defaults = "notifications:[],lessonReminders:[],centerReminders:[],interactionRecords:[],classWhatsAppGroups:{},settings:{}"
new_defaults = "notifications:[],lessonReminders:[],centerReminders:[],interactionRecords:[],questions:[],accounts:[],teacherPayments:[],classWhatsAppGroups:{},settings:{}"
if old_defaults not in html:
    raise SystemExit("Backup restore defaults anchor not found")
html = html.replace(old_defaults, new_defaults, 1)
validation_anchor = "  for(const key of optionalArrays){\n   if(data[key]!==undefined&&!Array.isArray(data[key]))throw new Error('بيانات القسم غير صحيحة: '+key);\n  }"
validation_add = validation_anchor + "\n  if(data.settings!==undefined&&(!data.settings||typeof data.settings!=='object'||Array.isArray(data.settings)))throw new Error('إعدادات النسخة الاحتياطية غير صالحة.');\n  if(data.classWhatsAppGroups!==undefined&&(!data.classWhatsAppGroups||typeof data.classWhatsAppGroups!=='object'||Array.isArray(data.classWhatsAppGroups)))throw new Error('روابط مجموعات واتساب في النسخة غير صالحة.');"
if validation_anchor not in html:
    raise SystemExit("Backup settings validation insertion point not found")
html = html.replace(validation_anchor, validation_add, 1)

# Emit an explicit result from the WebView after all page scripts have executed.
if "AlFerdousSmoke" not in java:
    if "import android.util.Log;" not in java:
        java = java.replace("import android.util.Base64;", "import android.util.Base64;\nimport android.util.Log;", 1)
    close_anchor = """                return true; // block every other scheme/navigation inside the privileged WebView
            }
        });"""
    callback = """                return true; // block every other scheme/navigation inside the privileged WebView
            }
            @Override public void onPageFinished(WebView view, String url) {
                super.onPageFinished(view, url);
                view.evaluateJavascript("(function(){return window.__alfardousScriptError?('script-error: '+(window.__alfardousFailureReason||'unknown')):(window.__alfardousReady?'ready':'not-ready')})()", value ->
                        Log.i("AlFerdousSmoke", "WEBVIEW_STATE=" + value));
            }
        });"""
    if close_anchor not in java:
        raise SystemExit("WebViewClient close anchor not found")
    java = java.replace(close_anchor, callback, 1)

# Update release metadata consistently.
html = html.replace('content="3.8.18"', 'content="3.8.20"')
gradle = re.sub(r"versionCode\s+\d+", "versionCode 400", gradle)
gradle = re.sub(r"""versionName\s+['"][^'"]+['"]""", "versionName '3.8.20'", gradle)
if not re.search(r"versionCode\s+400", gradle) or "versionName '3.8.20'" not in gradle:
    raise SystemExit("Could not update release metadata to 3.8.20 / 400")

java_path.write_text(java, encoding="utf-8")
html_path.write_text(html, encoding="utf-8")
gradle_path.write_text(gradle, encoding="utf-8")

readme = root / "README-AR.txt"
if readme.exists():
    text = readme.read_text(encoding="utf-8").replace("3.8.18", "3.8.20")
    text += "\n\nإصلاح 3.8.20: حفظ الملفات عبر نافذة أندرويد المتوافقة مع Android 6 وما بعده، وإضافة فحص جاهزية JavaScript داخل المحاكي.\n"
    readme.write_text(text, encoding="utf-8")

for test_path in (root / "tests").glob("*.test.cjs"):
    test = test_path.read_text(encoding="utf-8")
    test = test.replace("3.8.18", "3.8.20").replace(r"3\.8\.18", r"3\.8\.20")
    test = test.replace("versionCode 399", "versionCode 400")
    test_path.write_text(test, encoding="utf-8")

# The memo importer now passes the selected File directly; keep its older regression assertion in sync.
file_test = root / "tests" / "file-import.test.cjs"
if file_test.exists():
    test = file_test.read_text(encoding="utf-8")
    test = test.replace(r"await importExamDocument\(\)", r"await importExamDocument\(file\)")
    file_test.write_text(test, encoding="utf-8")

print("Applied Android 6-compatible file saving and WebView smoke checks (3.8.20).")
