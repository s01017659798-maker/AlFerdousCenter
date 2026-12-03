#!/usr/bin/env python3
from pathlib import Path
import os

root = Path(os.environ["PROJECT_ROOT"])

# applicationId has ".fresh", but MainActivity belongs to eg.alfardous.center.
# Use the fully qualified class name so Android 15 resolves the launcher.
# This patch is applied to the uploaded project before renderer recovery and release build.
manifest_path = root / "app/src/main/AndroidManifest.xml"
manifest = manifest_path.read_text(encoding="utf-8")
old_name = 'android:name=".MainActivity"'
new_name = 'android:name="eg.alfardous.center.MainActivity"'
if old_name in manifest:
    manifest = manifest.replace(old_name, new_name, 1)
elif new_name not in manifest:
    raise SystemExit("MainActivity declaration was not found in AndroidManifest.xml")
manifest_path.write_text(manifest, encoding="utf-8")

java_path = root / "app/src/main/java/eg/alfardous/center/MainActivity.java"
java = java_path.read_text(encoding="utf-8")
for old, new in [
    ("import android.app.PendingIntent;", "import android.app.PendingIntent;\nimport android.print.PrintAttributes;\nimport android.print.PrintDocumentAdapter;\nimport android.print.PrintManager;\nimport android.print.PageRange;"),
    ("import android.os.Bundle;", "import android.os.Bundle;\nimport android.os.CancellationSignal;\nimport android.os.ParcelFileDescriptor;"),
]:
    if new not in java:
        if old not in java:
            raise SystemExit("Missing Java import anchor: " + old)
        java = java.replace(old, new, 1)

registration = '        web.addJavascriptInterface(new AndroidBiometricBridge(), "AndroidBiometricBridge");'
if 'new AndroidPrintBridge()' not in java:
    if registration not in java:
        raise SystemExit("Missing Android biometric bridge registration")
    java = java.replace(registration, registration + '\n        web.addJavascriptInterface(new AndroidPrintBridge(), "AndroidPrintBridge");', 1)

marker = "    public class AndroidNotificationBridge {"
if "public class AndroidPrintBridge" not in java:
    bridge = r'''    /** Native Android printing for memo/review HTML; avoids popup windows in WebView. */
    public class AndroidPrintBridge {
        @JavascriptInterface public void printHtml(String title, String html) {
            if (html == null || html.trim().isEmpty()) {
                runOnUiThread(() -> Toast.makeText(MainActivity.this, "لا يوجد محتوى للطباعة", Toast.LENGTH_SHORT).show());
                return;
            }
            runOnUiThread(() -> openPrintDocument(title, html));
        }
    }

    private void openPrintDocument(String title, String html) {
        try {
            final WebView printView = new WebView(this);
            printView.setBackgroundColor(0xFFFFFFFF);
            printView.getSettings().setJavaScriptEnabled(false);
            printView.setWebViewClient(new WebViewClient() {
                @Override public void onPageFinished(WebView view, String url) {
                    super.onPageFinished(view, url);
                    try {
                        PrintManager manager = (PrintManager) getSystemService(PRINT_SERVICE);
                        if (manager == null) throw new IllegalStateException("خدمة الطباعة غير متاحة");
                        String safeTitle = (title == null || title.trim().isEmpty()) ? "سنتر الفردوس" : title.trim();
                        PrintDocumentAdapter delegate = printView.createPrintDocumentAdapter(safeTitle);
                        PrintDocumentAdapter adapter = new PrintDocumentAdapter() {
                            @Override public void onStart() { delegate.onStart(); }
                            @Override public void onLayout(PrintAttributes oldAttributes, PrintAttributes newAttributes, CancellationSignal cancellationSignal, LayoutResultCallback callback, Bundle extras) {
                                delegate.onLayout(oldAttributes, newAttributes, cancellationSignal, callback, extras);
                            }
                            @Override public void onWrite(PageRange[] pages, ParcelFileDescriptor destination, CancellationSignal cancellationSignal, WriteResultCallback callback) {
                                delegate.onWrite(pages, destination, cancellationSignal, callback);
                            }
                            @Override public void onFinish() {
                                try { delegate.onFinish(); }
                                finally { printView.postDelayed(() -> printView.destroy(), 1000); }
                            }
                        };
                        PrintAttributes attributes = new PrintAttributes.Builder()
                                .setMediaSize(PrintAttributes.MediaSize.ISO_A4)
                                .setResolution(new PrintAttributes.Resolution("alfardous", "AlFerdous", 300, 300))
                                .setMinMargins(PrintAttributes.Margins.NO_MARGINS).build();
                        manager.print(safeTitle, adapter, attributes);
                    } catch (Exception e) {
                        Log.e("AlFerdousPrint", "Unable to start print job", e);
                        Toast.makeText(MainActivity.this, "تعذر فتح نافذة الطباعة. تأكد من تفعيل خدمة الطباعة على الهاتف.", Toast.LENGTH_LONG).show();
                        printView.destroy();
                    }
                }
            });
            printView.loadDataWithBaseURL("file:///android_asset/", html, "text/html", "UTF-8", null);
        } catch (Exception e) {
            Log.e("AlFerdousPrint", "Print preparation failed", e);
            Toast.makeText(this, "تعذر تجهيز المستند للطباعة", Toast.LENGTH_LONG).show();
        }
    }

'''
    if marker not in java:
        raise SystemExit("Missing AndroidNotificationBridge insertion point")
    java = java.replace(marker, bridge + marker, 1)

cleanup = '            web.removeJavascriptInterface("AndroidBiometricBridge");'
print_cleanup = '            web.removeJavascriptInterface("AndroidPrintBridge");'
if print_cleanup not in java:
    if cleanup not in java:
        raise SystemExit("Missing WebView cleanup anchor")
    java = java.replace(cleanup, cleanup + "\n" + print_cleanup, 1)
java_path.write_text(java, encoding="utf-8")

html_path = root / "app/src/main/assets/index.html"
html = html_path.read_text(encoding="utf-8")
start = html.find("function printMemoPreviewNow(){")
end = html.find("\nfunction deleteMemo", start)
if start < 0 or end < 0:
    raise SystemExit("printMemoPreviewNow function not found")
new_function = r'''function printMemoPreviewNow(){
 const preview=document.getElementById('memoPrintPreview');
 if(!preview){alert('افتح معاينة المذكرة أولًا.');return;}
 const paper=preview.querySelector('.memo-print-paper');
 if(!paper){alert('تعذر تجهيز محتوى المذكرة للطباعة.');return;}
 const title=paper.querySelector('h2')?.textContent||'مذكرة سنتر الفردوس';
 if(window.AndroidPrintBridge&&typeof window.AndroidPrintBridge.printHtml==='function'){
  const documentHtml='<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+String(title).replace(/[<>]/g,'')+'</title><style>@page{size:A4;margin:16mm}html,body{direction:rtl;background:#fff;color:#172238;font-family:Tahoma,Arial,sans-serif;margin:0;padding:0;line-height:1.9}.memo-print-paper{max-width:none;min-height:0;margin:0;padding:0;box-shadow:none;font-family:Tahoma,Arial,sans-serif}.memo-print-paper h1{color:#101d35;border-bottom:3px solid #d5ad55;padding-bottom:10px}.memo-print-meta{color:#526176;border-bottom:1px solid #ddd;padding-bottom:12px}.memo-print-content{white-space:pre-wrap;overflow-wrap:anywhere}.memo-print-paper img{display:block;max-width:100%;height:auto;margin:12px auto;break-inside:avoid}.memo-print-paper figure{break-inside:avoid}.memo-print-pdf{width:100%;height:700px;border:0}</style></head><body>'+paper.outerHTML+'</body></html>';
  window.AndroidPrintBridge.printHtml(String(title),documentHtml);
  return;
 }
 window.print();
}'''
html = html[:start] + new_function + html[end:]
html = html.replace("appVersion:'3.8.25'", "appVersion:'3.8.27'")
# Load the bundled fflate asset before the legacy readiness check.
# The source ZIP contains app/src/main/assets/fflate.js, but index.html did not
# reference it, so Android WebView correctly reported window.fflate as missing.
fflate_asset = root / "app/src/main/assets/fflate.js"
if not fflate_asset.is_file():
    raise SystemExit("Bundled fflate.js asset is missing")
load_fflate = '<script src="fflate.js"></script>\\n<script>if(window.fflate&&window.fflate.inflateSync){window.fflate.inflateRawSync=window.fflate.inflateSync;}</script>\\n'
ready_check = '<script id="alfardous-legacy-webview-ready-3822">'
if load_fflate not in html:
    if ready_check not in html:
        raise SystemExit("Legacy WebView readiness check anchor not found")
    html = html.replace(ready_check, load_fflate + ready_check, 1)
# Remove the old alias that ran after the readiness check.
html = html.replace('<script>window.fflate.inflateRawSync=window.fflate.inflateSync;</script>', '', 1)
html_path.write_text(html, encoding="utf-8")

test_path = root / "tests/memo-print-launch-fix.test.cjs"
test_path.write_text(r'''const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const root=path.resolve(__dirname,'..');
const manifest=fs.readFileSync(path.join(root,'app/src/main/AndroidManifest.xml'),'utf8');
const java=fs.readFileSync(path.join(root,'app/src/main/java/eg/alfardous/center/MainActivity.java'),'utf8');
const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');
test('launcher manifest points to the fully qualified MainActivity class',()=>{
 assert.match(manifest,/android:name="eg\.alfardous\.center\.MainActivity"/);
 assert.doesNotMatch(manifest,/android:name="\.MainActivity"/);
});
test('Android WebView exposes native PrintManager bridge and cleans it up',()=>{
 assert.match(java,/addJavascriptInterface\(new AndroidPrintBridge\(\),\s*"AndroidPrintBridge"\)/);
 assert.match(java,/@JavascriptInterface\s+public void printHtml\(String title, String html\)/);
 assert.match(java,/PrintManager manager = \(PrintManager\) getSystemService\(PRINT_SERVICE\)/);
 assert.match(java,/createPrintDocumentAdapter\(safeTitle\)/);
 assert.match(java,/removeJavascriptInterface\("AndroidPrintBridge"\)/);
});
test('memo preview print action uses Android native print instead of a WebView popup',()=>{
 const start=html.indexOf('function printMemoPreviewNow(){');
 const end=html.indexOf('\nfunction deleteMemo',start);
 assert.ok(start>=0&&end>start);
 const source=html.slice(start,end);
 assert.match(source,/window\.AndroidPrintBridge\.printHtml/);
 assert.match(source,/window\.print\(\)/);
 assert.doesNotMatch(source,/window\.open/);
});
''', encoding="utf-8")

readme = root / "README-AR.txt"
if readme.exists():
    text = readme.read_text(encoding="utf-8")
    if "Android PrintManager" not in text:
        text += "\nإصلاح Android 15 والطباعة: تم تثبيت الاسم الكامل لنشاط MainActivity ليتطابق مع حزمة Java رغم اختلاف applicationId، وربط طباعة المذكرات بخدمة Android PrintManager الأصلية بدل window.print داخل WebView.\n"
    readme.write_text(text, encoding="utf-8")

test_path = root / "tests/fflate-webview-load.test.cjs"
test_path.write_text(r'''const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const root=path.resolve(__dirname,'..');
const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');
test('bundled fflate library is loaded before WebView readiness validation',()=>{
 const library=html.indexOf('<script src="fflate.js"></script>');
 const alias=html.indexOf('window.fflate.inflateRawSync=window.fflate.inflateSync',library);
 const readiness=html.indexOf('alfardous-legacy-webview-ready-3822');
 assert.ok(library>=0,'fflate.js must be loaded from app assets');
 assert.ok(alias>library,'inflateRawSync alias must be assigned after loading fflate');
 assert.ok(readiness>alias,'readiness validation must run after fflate initialization');
});
test('the referenced fflate asset exists in Android app assets',()=>{
 assert.ok(fs.existsSync(path.join(root,'app/src/main/assets/fflate.js')));
});
''', encoding="utf-8")

print("Patched launcher manifest, native memo printing, and added regression tests.")
