#!/usr/bin/env bash
set -euo pipefail
APK_PATH="${1:?APK path is required}"
SCREEN_NAME="${2:-alfardous-screen.png}"
PACKAGE="eg.alfardous.center.fresh"
LOG_FILE="${RUNNER_TEMP:-/tmp}/alfardous-smoke-logcat.log"
LOGCAT_PID=""

cleanup() {
  if [ -n "$LOGCAT_PID" ]; then kill "$LOGCAT_PID" 2>/dev/null || true; fi
}
trap cleanup EXIT

adb_safe() {
  timeout --foreground 20s adb "$@"
}
dump_diagnostics() {
  echo "===== WEBVIEW SMOKE LOG ====="
  if [ -f "$LOG_FILE" ]; then tail -n 300 "$LOG_FILE" || true; fi
  echo "===== ANDROID CRASH LOG ====="
  timeout --foreground 15s adb logcat -b crash -d -v threadtime 2>&1 | tail -n 250 || true
  echo "===== APP LOG ====="
  timeout --foreground 15s adb logcat -d -v threadtime 2>&1 | grep -Ei 'AndroidRuntime|eg\\.alfardous|AlFerdousSmoke|chromium|WebView|FATAL|Exception' | tail -n 400 || true
  echo "===== ACTIVITY STATE ====="
  timeout --foreground 15s adb shell dumpsys activity activities 2>&1 | grep -Ei "$PACKAGE|mResumedActivity|topResumedActivity" | tail -n 80 || true
  echo "===== PROCESS STATE ====="
  timeout --foreground 10s adb shell pidof "$PACKAGE" 2>&1 || true
}

test -s "$APK_PATH"
adb_safe wait-for-device
# sys.boot_completed can remain "1" while system_server is restarting.
# Do not trust that property alone: require a stable system_server PID and
# a positively registered PackageManager with a real package-list response.
FRAMEWORK_READY=0
STABLE_CHECKS=0
LAST_SYSTEM_PID=""
for attempt in $(seq 1 90); do
  VALUE="$(timeout --foreground 10s adb shell getprop sys.boot_completed 2>/dev/null | tr -d '\r' || true)"
  SYSTEM_PID="$(timeout --foreground 10s adb shell pidof system_server 2>/dev/null | tr -d '\r' || true)"
  PACKAGE_SERVICE="$(timeout --foreground 10s adb shell service check package 2>/dev/null | tr -d '\r' || true)"
  PACKAGE_LIST="$(timeout --foreground 10s adb shell cmd package list packages 2>/dev/null || true)"
  if [ "$VALUE" = "1" ] && [ -n "$SYSTEM_PID" ] && [ "$SYSTEM_PID" = "$LAST_SYSTEM_PID" ] \
      && grep -qx 'Service package: found' <<< "$PACKAGE_SERVICE" \
      && grep -q '^package:' <<< "$PACKAGE_LIST"; then
    STABLE_CHECKS=$((STABLE_CHECKS + 1))
    if [ "$STABLE_CHECKS" -ge 5 ]; then
      FRAMEWORK_READY=1
      echo "Android framework and PackageManager stable; system_server PID=$SYSTEM_PID"
      break
    fi
  else
    STABLE_CHECKS=0
  fi
  LAST_SYSTEM_PID="$SYSTEM_PID"
  sleep 2
done
if [ "$FRAMEWORK_READY" -ne 1 ]; then
  echo "Android framework/PackageManager did not become stable within 3 minutes"
  echo "sys.boot_completed=$(timeout --foreground 10s adb shell getprop sys.boot_completed 2>&1 || true)"
  echo "system_server=$(timeout --foreground 10s adb shell pidof system_server 2>&1 || true)"
  echo "package service=$(timeout --foreground 10s adb shell service check package 2>&1 || true)"
  timeout --foreground 15s adb logcat -b events -d -v event 2>&1 | grep -Ei 'boot_progress|system_server|am_crash' | tail -n 100 || true
  dump_diagnostics
  exit 1
fi

adb_safe logcat -c
# Wait for a healthy PackageManager generation before install; retry only
# when Android reports a real service restart or transport interruption.
INSTALL_OK=0
for attempt in 1 2 3; do
  echo "APK install attempt $attempt/3"
  timeout --foreground 30s adb wait-for-device || true
  READY_PM=0
  for check in $(seq 1 15); do
    if timeout --foreground 10s adb shell cmd package list packages >/dev/null 2>&1; then
      READY_PM=1
      break
    fi
    sleep 2
  done
  if [ "$READY_PM" -eq 1 ] && timeout --foreground 180s adb install -r "$APK_PATH"; then
    INSTALL_OK=1
    break
  fi
  echo "PackageManager not ready or install failed; reconnecting ADB before retry"
  adb reconnect || true
  sleep 5
done
if [ "$INSTALL_OK" -ne 1 ]; then
  echo "APK installation failed after 3 attempts"
  dump_diagnostics
  exit 1
fi
timeout --foreground 20s adb shell am force-stop "$PACKAGE" || true

# Start a single streaming logcat reader. Polling logcat -d repeatedly can
# stall ADB on a cold Android 15 emulator and starve the app-readiness check.
: > "$LOG_FILE"
# Use one tag filter: duplicate entries for the same tag can override the INFO
# priority with ERROR and hide WEBVIEW_STATE="ready" (logged at INFO).
timeout --foreground 600s adb logcat -v threadtime -s AlFerdousSmoke:V > "$LOG_FILE" 2>&1 &
LOGCAT_PID=$!
sleep 2
LAUNCHER_COMPONENT="$(timeout --foreground 20s adb shell cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -p "$PACKAGE" 2>/dev/null | tr -d '\r' | tail -n 1)"
if [ -z "$LAUNCHER_COMPONENT" ] || [[ "$LAUNCHER_COMPONENT" == *"No activity found"* ]]; then
  echo "No launcher activity resolved for $PACKAGE"
  dump_diagnostics
  exit 1
fi
echo "Resolved launcher activity: $LAUNCHER_COMPONENT"
START_STATUS=0
timeout --foreground 60s adb shell am start -W -n "$LAUNCHER_COMPONENT" || START_STATUS=$?
echo "Activity start command status: $START_STATUS (a timeout is tolerated only if the process and WebView become ready)"

APP_PID=""
for attempt in $(seq 1 45); do
  APP_PID="$(timeout --foreground 10s adb shell pidof "$PACKAGE" 2>/dev/null | tr -d '\r' || true)"
  if [ -n "$APP_PID" ]; then
    echo "Application process started: $APP_PID"
    break
  fi
  sleep 2
done
if [ -z "$APP_PID" ]; then
  echo "Application process did not appear within 90 seconds after launch"
  dump_diagnostics
  exit 1
fi

READY=0
for attempt in $(seq 1 80); do
  if ! kill -0 "$LOGCAT_PID" 2>/dev/null; then
    echo "WebView diagnostic log stream stopped unexpectedly"
    dump_diagnostics
    exit 1
  fi
  if grep -q 'WEBVIEW_STATE="ready"' "$LOG_FILE"; then
    READY=1
    break
  fi
  if grep -q 'WEBVIEW_STATE="script-error' "$LOG_FILE"; then
    echo "WebView reported a JavaScript parse/runtime error"
    dump_diagnostics
    exit 1
  fi
  APP_PID="$(timeout --foreground 10s adb shell pidof "$PACKAGE" 2>/dev/null | tr -d '\r' || true)"
  if [ -z "$APP_PID" ]; then
    echo "Application process exited before WebView readiness"
    dump_diagnostics
    exit 1
  fi
  sleep 3
done
if [ "$READY" -ne 1 ]; then
  echo "WebView did not report that application scripts are ready within 240 seconds"
  dump_diagnostics
  exit 1
fi

echo "WebView scripts reported ready. Checking Android 15 stability for 180 seconds..."
for attempt in $(seq 1 18); do
  APP_PID="$(timeout --foreground 10s adb shell pidof "$PACKAGE" 2>/dev/null | tr -d '\r' || true)"
  if [ -z "$APP_PID" ]; then
    echo "Application process exited during the post-ready stability window"
    dump_diagnostics
    exit 1
  fi
  sleep 10
done

DIAGNOSTICS="$(cat "$LOG_FILE" 2>/dev/null || true)"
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
if ! grep -q 'WEBVIEW_STATE="ready"' <<< "$DIAGNOSTICS"; then
  echo "WebView was not ready at the end of the stability window"
  printf '%s\n' "$DIAGNOSTICS"
  exit 1
fi

timeout --foreground 20s adb shell screencap -p "/sdcard/$SCREEN_NAME"
timeout --foreground 30s adb pull "/sdcard/$SCREEN_NAME" "./$SCREEN_NAME"
echo "INSTALL_AND_WEBVIEW_READY_OK"
