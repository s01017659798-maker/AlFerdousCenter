#!/usr/bin/env bash
set -euo pipefail
APK_PATH="${1:?APK path is required}"
SCREEN_NAME="${2:-alfardous-screen.png}"
PACKAGE="eg.alfardous.center.fresh"
ACTIVITY="eg.alfardous.center.MainActivity"

test -s "$APK_PATH"
timeout 90s adb wait-for-device
BOOTED=0
for attempt in $(seq 1 30); do
  VALUE="$(adb shell getprop sys.boot_completed 2>/dev/null | tr -d '\r' || true)"
  if [ "$VALUE" = "1" ] && adb shell pm list packages >/dev/null 2>&1; then
    BOOTED=1
    break
  fi
  sleep 2
done
if [ "$BOOTED" -ne 1 ]; then
  echo "Android emulator did not finish booting within 2 minutes"
  adb logcat -d -t 1200 || true
  exit 1
fi

adb logcat -c
timeout 120s adb install -r "$APK_PATH"
adb shell am force-stop "$PACKAGE" || true
timeout 45s adb shell am start -W -n "$PACKAGE/$ACTIVITY"

# A cold emulator can take several seconds to create the app process after
# am start returns. Do not mistake this scheduling delay for an app crash.
APP_PID=""
for attempt in $(seq 1 60); do
  APP_PID="$(adb shell pidof "$PACKAGE" 2>/dev/null | tr -d '\\r' || true)"
  if [ -n "$APP_PID" ]; then
    echo "Application process started: $APP_PID"
    break
  fi
  sleep 2
done
if [ -z "$APP_PID" ]; then
  echo "Application process did not appear within 60 seconds after launch"
  adb logcat -d -v threadtime | tail -n 1200 || true
  adb shell dumpsys activity activities | grep -Ei "$PACKAGE|mResumedActivity|topResumedActivity" | tail -n 100 || true
  exit 1
fi

READY=0
for attempt in $(seq 1 90); do
  APP_PID="$(adb shell pidof "$PACKAGE" 2>/dev/null | tr -d '\\r' || true)"
  if [ -z "$APP_PID" ]; then
    echo "Application process exited after launch"
    adb logcat -d -v threadtime | tail -n 1600 || true
    exit 1
  fi
  STATE="$(adb logcat -d -s AlFerdousSmoke:I AlFerdousSmoke:E | grep 'WEBVIEW_STATE=' | tail -n 1 || true)"
  if printf '%s' "$STATE" | grep -q 'WEBVIEW_STATE="ready"'; then
    READY=1
    break
  fi
  if printf '%s' "$STATE" | grep -q 'WEBVIEW_STATE="script-error'; then
    echo "WebView reported a JavaScript parse/runtime error"
    adb logcat -d -v threadtime | tail -n 1600 || true
    exit 1
  fi
  sleep 2
done
if [ "$READY" -ne 1 ]; then
  echo "WebView did not report that application scripts are ready within 180 seconds"
  adb logcat -d -v threadtime | tail -n 1600 || true
  exit 1
fi

# Keep the app alive for a full three minutes after readiness. This catches
# delayed Chromium renderer exits that previously happened after initial launch.
echo "Checking Android 15 WebView stability for 180 seconds..."
for attempt in $(seq 1 90); do
  APP_PID="$(adb shell pidof "$PACKAGE" 2>/dev/null | tr -d '\r' || true)"
  if [ -z "$APP_PID" ]; then
    echo "Application process exited during the post-ready stability window"
    adb logcat -d -v threadtime | tail -n 1600 || true
    exit 1
  fi
  sleep 2
done

DIAGNOSTICS="$(adb logcat -d -v threadtime | grep -E 'AlFerdousWebView|WEBVIEW_RENDERER_RECOVERED|WEBVIEW_STATE=' || true)"
if grep -q "Renderer repeatedly exited" <<< "$DIAGNOSTICS"; then
  echo "WebView renderer repeatedly exited; native fallback was shown"
  printf '%s\n' "$DIAGNOSTICS"
  exit 1
fi
if grep -q "Renderer exited" <<< "$DIAGNOSTICS" && ! grep -q "WEBVIEW_RENDERER_RECOVERED" <<< "$DIAGNOSTICS"; then
  echo "WebView renderer exited but the replacement WebView did not report recovery"
  printf '%s\n' "$DIAGNOSTICS"
  exit 1
fi
LAST_STATE="$(grep 'WEBVIEW_STATE=' <<< "$DIAGNOSTICS" | tail -n 1 || true)"
if ! grep -q 'WEBVIEW_STATE="ready"' <<< "$LAST_STATE"; then
  echo "WebView was not ready at the end of the stability window"
  printf '%s\n' "$DIAGNOSTICS"
  exit 1
fi

adb shell screencap -p "/sdcard/$SCREEN_NAME"
adb pull "/sdcard/$SCREEN_NAME" "./$SCREEN_NAME"
echo "INSTALL_AND_WEBVIEW_READY_OK"
