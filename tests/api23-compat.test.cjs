const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
const java = fs.readFileSync(path.join(root, 'app/src/main/java/eg/alfardous/center/MainActivity.java'), 'utf8');
const html = fs.readFileSync(path.join(root, 'app/src/main/assets/index.html'), 'utf8');
const gradle = fs.readFileSync(path.join(root, 'app/build.gradle'), 'utf8');

test('file export uses Android Storage Access Framework on API 24 and later', () => {
  assert.match(java, /Intent\.ACTION_CREATE_DOCUMENT/);
  assert.match(java, /Intent\.CATEGORY_OPENABLE/);
  assert.match(java, /SAVE_FILE_PICKER/);
  assert.match(java, /openOutputStream\(data\.getData\(\)\)/);
  assert.match(java, /notifyPendingFileSaveResult\(saved\)/);
  assert.doesNotMatch(java, /MediaStore\.Downloads/);
});

test('memo import passes the selected file directly without unsupported DataTransfer construction', () => {
  assert.match(html, /async function importExamDocument\(fileOverride\)/);
  assert.match(html, /let f=fileOverride\|\|\$\('examImportFile'\)\.files\[0\]/);
  assert.match(html, /await importExamDocument\(file\)/);
  assert.doesNotMatch(html, /new DataTransfer\(/);
});

test('emulator can detect JavaScript page errors and final app readiness', () => {
  assert.match(html, /__alfardousScriptError=false/);
  assert.match(html, /__alfardousReady=true/);
  assert.match(java, /AlFerdousSmoke/);
  assert.match(java, /WEBVIEW_STATE=/);
});

test('minimum supported Android version is Android 7.0 (API 24) and release metadata is incremented consistently', () => {
  assert.match(gradle, /minSdkVersion 24/);\n  assert.match(gradle, /versionCode 400/);
  assert.match(gradle, /versionName '3\.8\.20'/);
  assert.match(html, /content="3\.8\.20"/);
});
