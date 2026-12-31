# Dailymotion mobile tests

Appium + Python (pytest) tests for the Dailymotion phone apps on Android and iOS.
The scenarios and their status are in `specs/`, starting with `specs/scenarios.md`.
Claude skills for writing them are in `.claude/skills/`: `mobile-spec` and `mobile-test`.

The login tests clear the app's data, so they log out whoever is logged in on the device.

## Set up

Needs Python 3, Node.js, Appium 2 and the Android SDK.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
appium driver install uiautomator2
```

## Run

Start an emulator or connect a phone, then:

```bash
adb install -r Apps/dailymotion-alpha-internal-release.apk   # once per build
.venv/bin/pytest
```

To include the tests that need a login, keep the test account's password in the macOS Keychain:

```bash
security add-generic-password -U -s dailymotion-test -a <email> -w      # once, asks for the password
export DM_TEST_EMAIL=<email>
export DM_TEST_PASSWORD="$(security find-generic-password -s dailymotion-test -w)"
.venv/bin/pytest
```

Videos need a fast emulator. Start it with `emulator -avd <name> -cores 4 -memory 3072`.

The tests use the app installed on the device. APKs are not in Git: put yours in `Apps/`.

| Variable | Use |
|---|---|
| `DM_TEST_EMAIL` / `DM_TEST_PASSWORD` | Test account. Without it, tests that need a login are skipped |
| `ANDROID_APP` | Mobile APK to install |
| `ANDROID_PACKAGE` | Installed app to test (default `com.dailymotion.internal_alpha`) |
| `ANDROID_UDID` | Which device, when several are connected |
| `IOS_APP` / `IOS_BUNDLE_ID` | Simulator build, or installed app |
| `IOS_DEVICE` / `IOS_UDID` | Which iPhone (default `iPhone 17`) |
| `APPIUM_URL` | Use a running Appium server instead of starting one |

A failed test adds a screenshot and the page source to `allure-results/`.

## iOS

Not run yet. It needs an iPhone simulator, a simulator build of the app and
`appium driver install xcuitest`. Then run `.venv/bin/pytest --platform ios`.

## Add a screen

1. Open the screen on the device and run `.venv/bin/python tools/list_elements.py`.
2. Add a class to `pages/` that extends `BasePage`, with its Android and iOS locators.
3. Add the test to `tests/`, named after its scenario ID.
