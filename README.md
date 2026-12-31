# Dailymotion mobile tests

Appium + Python (pytest) tests for the Dailymotion phone apps on Android and iOS.
The scenarios and their status are in `specs/`, starting with `specs/scenarios.md`.
Claude skills for them are in `.claude/skills/`: `mobile-spec-create`, `mobile-spec-update`,
`mobile-test-create` and `mobile-test-update`.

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
| `IOS_APP` / `IOS_BUNDLE_ID` | Build to install, or installed app (default `com.dailymotion.dailymotion-alpha`) |
| `IOS_UDID` / `IOS_TEAM_ID` | Which iPhone, and the Apple team that signs Appium's helper app |
| `IOS_DEVICE` | Which simulator, without `IOS_UDID` (default `iPhone 17`) |
| `APPIUM_URL` | Use a running Appium server instead of starting one |

## Results

Every run builds its own Allure report in `allure-report/<date and time>/`. Open the last one with:

```bash
open allure-report/latest/index.html
```

It shows each test with its result and duration. A failed test also has a screenshot and the page source.
Add `--no-report` to skip the report. Reports are not in Git: delete old ones when you no longer need them.
To build one again from the last results, run `.venv/bin/python tools/report.py`.

## Jenkins

The `Jenkinsfile` starts an emulator, installs the APK, runs the tests and keeps the Allure report. The work is
done by `ci/run_android.sh`, which you can also run by hand.

**Set up once**

1. **Test account:** in Manage Jenkins > Credentials, add a "Username with password" with the ID
   `dailymotion-test`. Do not put the account in the `Jenkinsfile` or in GitHub.
2. **Machine:** give a Mac or Linux machine the label `android`. It needs Python 3, Node.js, Appium 2 with the
   `uiautomator2` driver, and the Android SDK, all on the `PATH` of the Jenkins user. Set `ANDROID_HOME` if the SDK
   is not in its default place. On Linux, the emulator also needs KVM.
3. **Emulator:** create one called `dailymotion-tests` on that machine, in English and without the Play Store:

   ```bash
   sdkmanager "system-images;android-34;google_apis;x86_64"      # arm64-v8a on an Apple silicon Mac
   avdmanager create avd -n dailymotion-tests -d pixel_3a -k "system-images;android-34;google_apis;x86_64"
   ```

4. **Job:** create a Pipeline job with "Pipeline script from SCM", this GitHub repository, branch `main` and script
   path `Jenkinsfile`. A private repository needs its own GitHub credential.

**Run:** Build with Parameters, then set `APK` to a path on the machine or an `https` address that needs no login.
The parameters show up after the first build. `TESTS` limits the run, for example to `login`.

The results are under Test Result, and the Allure report is under Build Artifacts. Download the report to open it,
because Jenkins blocks scripts in pages it shows itself.

## iOS

The tests run on a connected iPhone, against the alpha app `com.dailymotion.dailymotion-alpha`. They need a Mac with
Xcode and its iOS component (`xcodebuild -downloadPlatform iOS`, 8.5 GB).

**Set up once**

1. Install the driver: `appium driver install xcuitest@9.10.5` (newer ones need a newer Appium).
2. On the iPhone, turn on Settings > Privacy & Security > Developer Mode. Set Auto-Lock to Never.
3. In Xcode > Settings > Accounts, add your Apple account and create an Apple Development certificate.
4. Set the iPhone and team, then install the app and Appium's helper app:

   ```bash
   export IOS_UDID=<iPhone>        # xcrun xctrace list devices
   export IOS_TEAM_ID=<team>       # the 10 characters of your team in Apple's developer account
   xcrun devicectl device install app --device "$IOS_UDID" Apps/dailymotion.ipa
   tools/install_ios_helper.sh
   ```

5. On the iPhone, trust your account in Settings > General > VPN & Device Management.

With a free Apple account the helper app stops working after 7 days. Run `tools/install_ios_helper.sh` again, and
trust the account again if the iPhone asks.

**Run**, with `IOS_UDID`, `IOS_TEAM_ID` and the test account set:

```bash
.venv/bin/pytest --platform ios
```

Do not touch the iPhone during a run.

## Add a screen

1. Open the screen on the device and run `.venv/bin/python tools/list_elements.py`.
2. Add a class to `pages/` that extends `BasePage`, with its Android and iOS locators.
3. Add the test to `tests/`, named after its scenario ID.
