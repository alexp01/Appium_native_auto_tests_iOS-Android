#!/usr/bin/env bash
# Starts an emulator, installs the APK, runs the tests and stops the emulator again.
# Used by the Jenkinsfile. Also works by hand: APK=Apps/app.apk AVD=<name> ci/run_android.sh -k login
#
# APK   path or https address of the Android build (required)
# AVD   emulator to start (required). In English and without the Play Store
# DM_TEST_EMAIL / DM_TEST_PASSWORD   test account (required, so that no test is skipped unnoticed)
# Any arguments go to pytest.
set -euo pipefail
cd "$(dirname "$0")/.."

fail() { echo "ERROR: $*" >&2; exit 2; }
for name in APK AVD DM_TEST_EMAIL DM_TEST_PASSWORD; do
  [ -n "${!name:-}" ] || fail "$name is not set"
done
if [ -z "${ANDROID_HOME:-}" ]; then
  case "$(uname)" in Darwin) ANDROID_HOME="$HOME/Library/Android/sdk" ;; *) ANDROID_HOME="$HOME/Android/Sdk" ;; esac
fi
export ANDROID_HOME PATH="$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$PATH"
for tool in adb emulator appium npx python3; do
  command -v "$tool" >/dev/null || fail "$tool was not found. See 'Jenkins' in README.md"
done
emulator -list-avds | grep -qxF "$AVD" || fail "there is no emulator called $AVD on this machine"

rm -rf results.xml build-apk
# In Jenkins, reports of earlier builds must not end up in this one. By hand, they are kept.
[ -z "${JENKINS_URL:-}" ] || rm -rf allure-results allure-report
work=build-apk; mkdir -p "$work"
case "$APK" in
  https://*) curl -fsSL --retry 3 -o "$work/app.apk" "$APK" || fail "could not download the APK"; apk="$work/app.apk" ;;
  *) apk="$APK"; [ -f "$apk" ] || fail "there is no APK at $apk" ;;
esac

python3 -m venv .venv
.venv/bin/pip install -q --disable-pip-version-check -r requirements.txt

# Its own port, so that other emulators and phones on the machine are left alone.
port="${EMULATOR_PORT:-5580}"
export ANDROID_UDID="emulator-$port"
adb start-server
emulator -avd "$AVD" -port "$port" -no-window -no-audio -no-boot-anim -no-snapshot \
  -cores 4 -memory 3072 -gpu "${EMULATOR_GPU:-auto}" >emulator.log 2>&1 &
emulator_pid=$!
stop_emulator() {
  adb -s "$ANDROID_UDID" emu kill >/dev/null 2>&1 || true
  for _ in $(seq 20); do kill -0 "$emulator_pid" 2>/dev/null || return 0; sleep 1; done
  kill "$emulator_pid" 2>/dev/null || true
}
trap stop_emulator EXIT

booted=
for _ in $(seq 180); do
  kill -0 "$emulator_pid" 2>/dev/null || { tail -20 emulator.log >&2; fail "the emulator stopped while starting"; }
  if [ "$(adb -s "$ANDROID_UDID" shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" = 1 ]; then booted=1; break; fi
  sleep 1
done
[ -n "$booted" ] || fail "the emulator did not start within 3 minutes"

adb -s "$ANDROID_UDID" install -r "$apk"
.venv/bin/pytest --junitxml=results.xml "$@"
