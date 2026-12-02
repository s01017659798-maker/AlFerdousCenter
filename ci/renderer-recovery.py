#!/usr/bin/env python3
from pathlib import Path
import os

root = Path(os.environ["PROJECT_ROOT"])
java_path = root / "app/src/main/java/eg/alfardous/center/MainActivity.java"
java = java_path.read_text(encoding="utf-8")

if "onRenderProcessGone(WebView view, RenderProcessGoneDetail detail)" not in java:
    for old, new in [
        ("import android.view.View;", "import android.view.View;\nimport android.view.Gravity;\nimport android.view.ViewGroup;"),
        ("import android.widget.Toast;", "import android.widget.Toast;\nimport android.widget.Button;\nimport android.widget.LinearLayout;\nimport android.widget.TextView;"),
        ("import android.webkit.WebViewClient;", "import android.webkit.WebViewClient;\nimport android.webkit.RenderProcessGoneDetail;"),
    ]:
        if old not in java:
            raise SystemExit("Missing Android import anchor: " + old)
        java = java.replace(old, new, 1)

    old = '''            @Override public void onPageFinished(WebView view, String url) {
                super.onPageFinished(view, url);
                view.evaluateJavascript("(function(){return window.__alfardousScriptError?('script-error: '+(window.__alfardousFailureReason||'unknown')):(window.__alfardousReady?'ready':'not-ready')})()", value ->
                        Log.i("AlFerdousSmoke", "WEBVIEW_STATE=" + value));
            }
'''
    new = '''            @Override public void onPageFinished(WebView view, String url) {
                super.onPageFinished(view, url);
                view.evaluateJavascript("(function(){return window.__alfardousScriptError?('script-error: '+(window.__alfardousFailureReason||'unknown')):(window.__alfardousReady?'ready':'not-ready')})()", value -> {
                    Log.i("AlFerdousSmoke", "WEBVIEW_STATE=" + value);
                    if (value != null && value.equals("\\\"ready\\\"")) {
                        SharedPreferences recovery = getSharedPreferences("alfardous_webview_recovery", MODE_PRIVATE);
                        if (recovery.getBoolean("renderer_recovery_pending", false)) {
                            Log.i("AlFerdousSmoke", "WEBVIEW_RENDERER_RECOVERED");
                            recovery.edit().putBoolean("renderer_recovery_pending", false).apply();
                        }
                    }
                });
            }
            @Override public boolean onRenderProcessGone(WebView view, RenderProcessGoneDetail detail) {
                boolean activeView = view == web;
                Log.e("AlFerdousWebView", "Renderer exited; didCrash=" + detail.didCrash()
                        + ", priority=" + detail.rendererPriorityAtExit());
                if (view.getParent() instanceof ViewGroup) {
                    ((ViewGroup) view.getParent()).removeView(view);
                }
                try { view.stopLoading(); } catch (Exception ignored) { }
                if (activeView && chooserCallback != null) {
                    try { chooserCallback.onReceiveValue(null); } catch (Exception ignored) { }
                    chooserCallback = null;
                }
                view.destroy();
                if (activeView) web = null;
                if (!activeView || isFinishing() || isDestroyed()) return true;
                SharedPreferences recovery = getSharedPreferences("alfardous_webview_recovery", MODE_PRIVATE);
                long now = System.currentTimeMillis();
                long lastCrash = recovery.getLong("renderer_crash_at", 0L);
                int attempts = (now - lastCrash > 10L * 60L * 1000L)
                        ? 0 : recovery.getInt("renderer_crash_count", 0);
                attempts++;
                recovery.edit().putLong("renderer_crash_at", now)
                        .putInt("renderer_crash_count", attempts)
                        .putBoolean("renderer_recovery_pending", true).apply();
                if (attempts <= 2) {
                    Log.w("AlFerdousWebView", "Recreating activity after renderer exit; attempt=" + attempts);
                    Toast.makeText(MainActivity.this,
                            "حدث خلل مؤقت في عرض التطبيق؛ جارٍ إعادة فتحه مع الاحتفاظ بالبيانات المحفوظة",
                            Toast.LENGTH_LONG).show();
                    recreate();
                } else {
                    Log.e("AlFerdousWebView", "Renderer repeatedly exited; showing native recovery screen");
                    showRendererRecoveryFallback();
                }
                return true;
            }
'''
    if old not in java:
        raise SystemExit("Missing WebView onPageFinished patch anchor")
    java = java.replace(old, new, 1)

if "private void showRendererRecoveryFallback()" not in java:
    anchor = '''    @Override public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] grantResults) {
'''
    method = '''    private void showRendererRecoveryFallback() {
        LinearLayout layout = new LinearLayout(this);
        layout.setOrientation(LinearLayout.VERTICAL);
        layout.setGravity(Gravity.CENTER);
        int pad = (int) (24 * getResources().getDisplayMetrics().density);
        layout.setPadding(pad, pad, pad, pad);
        TextView message = new TextView(this);
        message.setText("تعذر تشغيل شاشة التطبيق بعد محاولات الاستعادة. لم يتم حذف بياناتك المحفوظة. أعد المحاولة أو أغلق التطبيق وافتحه مرة أخرى.");
        message.setTextSize(18);
        message.setGravity(Gravity.CENTER);
        layout.addView(message, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
        Button retry = new Button(this);
        retry.setText("إعادة فتح التطبيق");
        retry.setOnClickListener(v -> {
            getSharedPreferences("alfardous_webview_recovery", MODE_PRIVATE).edit()
                    .remove("renderer_crash_at").remove("renderer_crash_count")
                    .putBoolean("renderer_recovery_pending", false).apply();
            recreate();
        });
        layout.addView(retry, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT));
        setContentView(layout);
    }

'''
    if anchor not in java:
        raise SystemExit("Missing permission callback anchor")
    java = java.replace(anchor, method + anchor, 1)

java_path.write_text(java, encoding="utf-8")

gradle_path = root / "app/build.gradle"
gradle = gradle_path.read_text(encoding="utf-8")
gradle = gradle.replace("versionCode 405", "versionCode 407", 1)
gradle = gradle.replace("versionName '3.8.25'", "versionName '3.8.27'", 1)
gradle_path.write_text(gradle, encoding="utf-8")

html_path = root / "app/src/main/assets/index.html"
html = html_path.read_text(encoding="utf-8")
html = html.replace('<meta name="app-version" content="3.8.25">', '<meta name="app-version" content="3.8.27">', 1)
html_path.write_text(html, encoding="utf-8")

readme_path = root / "README-AR.txt"
if readme_path.exists():
    readme = readme_path.read_text(encoding="utf-8")
    readme = readme.replace("النسخة المستقلة 3.8.25", "النسخة المستقلة 3.8.27", 1)
    readme = readme.replace("الإصدار: 3.8.25 — versionCode 405", "الإصدار: 3.8.27 — versionCode 407", 1)
    if "معالجة تعطل عارض WebView" not in readme:
        readme += "\n\nإصلاح 3.8.27: معالجة تعطل عارض WebView؛ عند خروج عملية العرض يعيد التطبيق فتح الشاشة مع الاحتفاظ بالبيانات المحفوظة، ويعرض شاشة استعادة أصلية إذا تكرر العطل.\n"
    readme_path.write_text(readme, encoding="utf-8")

# Update post-patch test expectations.
for relative in [
    "tests/feature-regression.test.cjs",
    "tests/teacher-ownership.test.cjs",
    "tests/security-hardening.test.cjs",
]:
    path = root / relative
    if path.exists():
        value = path.read_text(encoding="utf-8")
        value = value.replace("versionCode 404", "versionCode 407")
        value = value.replace("versionName '3\\.8\\.24'", "versionName '3\\.8\\.27'")
        value = value.replace("new build version is 3.8.24", "new build version is 3.8.27")
        path.write_text(value, encoding="utf-8")

path = root / "tests/teacher-followup-3.8.25.test.cjs"
if path.exists():
    value = path.read_text(encoding="utf-8")
    value = value.replace('app-version" content="3.8.25"', 'app-version" content="3.8.27"')
    value = value.replace("versionCode 405", "versionCode 407")
    value = value.replace("versionName '3.8.25'", "versionName '3.8.27'")
    path.write_text(value, encoding="utf-8")

path = root / "tests/file-import.test.cjs"
if path.exists():
    value = path.read_text(encoding="utf-8")
    value = value.replace("/importExamDocument\\(\\)/", "/confirmExamFileImport\\(\\)/")
    path.write_text(value, encoding="utf-8")

path = root / "tests/teacher-workspace.test.cjs"
if path.exists():
    value = path.read_text(encoding="utf-8")
    value = value.replace(
        "'payments'\\]\\)/",
        "'payments','exams','questionBank','reminders'\\]\\)/",
    )
    path.write_text(value, encoding="utf-8")

renderer_test = root / "tests/webview-renderer-recovery.test.cjs"
renderer_test.write_text(r'''const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const java=fs.readFileSync(path.join(__dirname,'../app/src/main/java/eg/alfardous/center/MainActivity.java'),'utf8');
const gradle=fs.readFileSync(path.join(__dirname,'../app/build.gradle'),'utf8');
const html=fs.readFileSync(path.join(__dirname,'../app/src/main/assets/index.html'),'utf8');
test('Android WebView renderer exits are handled instead of crashing the app process',()=>{
 assert.ok(java.includes('onRenderProcessGone(WebView view, RenderProcessGoneDetail detail)'));
 assert.ok(java.includes('boolean activeView = view == web;'));
 assert.ok(java.includes('view.destroy();'));
 assert.ok(java.includes('return true;'));
});
test('renderer recovery recreates the activity with bounded retries and a native fallback',()=>{
 assert.ok(java.includes('renderer_crash_count'));
 assert.ok(java.includes('renderer_crash_at'));
 assert.ok(java.includes('renderer_recovery_pending'));
 assert.ok(java.includes('WEBVIEW_RENDERER_RECOVERED'));
 assert.ok(java.includes('recreate();'));
 assert.ok(java.includes('showRendererRecoveryFallback();'));
 assert.ok(java.includes('إعادة فتح التطبيق'));
});
test('renderer recovery preserves local app identity and increments release metadata',()=>{
 assert.ok(gradle.includes('versionCode 407'));
 assert.ok(gradle.includes("versionName '3.8.27'"));
 assert.ok(gradle.includes("applicationId 'eg.alfardous.center.fresh'"));
 assert.ok(html.includes('app-version" content="3.8.27"'));
});
''', encoding="utf-8")


# Align the teacher workspace authorization with the requested teacher-owned workflows.
# Teachers may use exams, the question bank, and personal reminders; data ownership
# remains enforced by the teacher workspace's existing group/account filters.
for candidate in (root / "app/src/main/assets").rglob("*"):
    if candidate.suffix not in (".js", ".html"):
        continue
    source = candidate.read_text(encoding="utf-8")
    old = "new Set(['home','groups','students','studentFile','attendance','assessments','interactions','payments']).has(tabId)"
    new = "new Set(['home','groups','students','studentFile','attendance','assessments','interactions','payments','exams','questionBank','reminders']).has(tabId)"
    if old in source:
        source = source.replace(old, new, 1)
        candidate.write_text(source, encoding="utf-8")

# Update regression expectations to the release actually being built, without
# relaxing behavioral assertions.
for test_path in (root / "tests").glob("*.test.cjs"):
    test = test_path.read_text(encoding="utf-8")
    test = test.replace("versionCode 405", "versionCode 407")
    test = test.replace(r"versionCode 405", r"versionCode 407")
    test = test.replace("3.8.25", "3.8.27").replace(r"3\\.8\\.25", r"3\\.8\\.27")
    test = test.replace("new build version is 3.8.25", "new build version is 3.8.27")
    if test_path.name == "file-import.test.cjs":
        test = test.replace(r"/confirmExamFileImport\\(\\)/", r"/importExamDocument\\(\\)/")
    if test_path.name == "teacher-workspace.test.cjs":
        test = test.replace(r"'payments'\\]\\)/", r"'payments','exams','questionBank','reminders'\\]\\)/")
    test_path.write_text(test, encoding="utf-8")

print("Applied WebView renderer recovery and release 3.8.27 / build 407.")
