#!/usr/bin/env bash
set -euo pipefail
APK_PATH="\${1:?APK path is required}"
SCREEN_NAME="\${2:-alfardous-3.8.20-screen.png}"
PACKAGE="eg.alfardous.center.fresh"
ACTIVITY="eg.alfardous.center.MainActivity"

test -s "$APK_PATH"
adb wait-for-device
for attempt in $(seq 1 45); do
  BOOTED="$(adb shell getprop sys.boot_completed 2>/dev/null | tr -d '\r' || true)"
  if [ "$BOOTED" = "1" ] && adb shell cmd package list packages >/dev/null 2>&1; then
    break
  fi
  if [ "$attempt" -eq 45 ]; then
    echo "Android did not finish booting or Package Manager is unavailable"
    adb logcat -d -t 1200 || true
    exit 1
  fi
  sleep 4
done

adb logcat -c
adb install -r "$APK_PATH"
adb shell am force-stop "$PACKAGE" || true
adb shell am start -n "$PACKAGE/$ACTIVITY"
READY=0
for attempt in $(seq 1 30); do
  if ! adb shell pidof "$PACKAGE" >/dev/null 2>&1; then
    echo "Application process exited during startup"
    adb logcat -d -t 1800 || true
    exit 1
  fi
  STATE="$(adb logcat -d -s AlFerdousSmoke:I | grep 'WEBVIEW_STATE=' | tail -n 1 || true)"
  if printf '%s' "$STATE" | grep -q 'WEBVIEW_STATE="ready"'; then
    READY=1
    break
  fi
  if printf '%s' "$STATE" | grep -q 'WEBVIEW_STATE="script-error"'; then
    echo "WebView reported a JavaScript parse/runtime error"
    adb logcat -d -t 1800 || true
    exit 1
  fi
  sleep 2
done
if [ "$READY" -ne 1 ]; then
  echo "WebView did not report that all application scripts are ready"
  adb logcat -d -t 1800 || true
  exit 1
fi
adb shell screencap -p "/sdcard/$SCREEN_NAME"
adb pull "/sdcard/$SCREEN_NAME" "./$SCREEN_NAME"
echo "INSTALL_AND_WEBVIEW_READY_OK"
