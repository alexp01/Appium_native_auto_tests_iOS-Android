# Dailymotion mobile tests

Appium 2 + Python (pytest) tests for the Dailymotion phone apps, Android first, then iOS.
Setup and run commands: `README.md`. Scenarios and their status: `specs/scenarios.md`.

## State on 2026-12-31

- **Android:** 30 of 33 tests pass and 3 are skipped, on the Pixel 3a API 34 emulator with the alpha 3.50.07
  (`com.dailymotion.internal_alpha`, APK in `Apps/`, ignored by Git).
- **Android's login inside the app** shows "Something went wrong" after the email. The cause is a daily limit per IP
  address, and another Wi-Fi should avoid it (from the user, not tried yet). LOGIN-02, 07 and 08 are skipped.
- **iOS:** 31 of 33 tests pass on a connected iPhone 11 (iOS 27.0.1) with the alpha 8.49.0
  (`com.dailymotion.dailymotion-alpha`, `Apps/dailymotion.ipa`, for real iPhones only). LOGIN-07 and 08 fail because of
  BUG-01 in `Bugs/bugs.md`: an unregistered email leads to sign-in, not sign-up.
- Not automated: PROFILE-05, HOME-01 and HOME-02.
- Jenkins: `Jenkinsfile` calls `ci/run_android.sh`. The script was tested on a Mac, but never in Jenkins yet.

## Decisions

- App bugs go in `Bugs/bugs.md`, with the device type and links to the failing tests. Those tests stay failing: do not
  skip or loosen them.
- Android logs in through the web page in Chrome (flag `android_weblogin` on). iOS uses the login inside the app.
- Android turns video ads off (flag `android_ad_sdk_native` off). `Playback.finish_ads` stays as a backup, because
  phones cannot set flags. iOS has no ad handling: no ad was seen there.
- Both flags are set with `config.set_app_flag`, which needs an emulator without the Play Store.
- Zscaler causes certificate errors on the emulator (Braze, Amplitude), but not the login or player failures.
  Do not work around it.

## Good to know

- The app cannot be used without an account. The test account's password is in the macOS Keychain under
  `dailymotion-test`. See `README.md` for how to pass it to the tests.
- The login tests clear the Android app's data, which logs out the device.
- Android permissions are granted automatically, because the notification prompt covers the app.
- Leave alone: the TV build on the emulator and the production app on the iPhone (both `com.dailymotion.dailymotion`).
- Appium's `xcuitest` driver is 9.10.5: newer ones need a newer Appium. With a free Apple account, its helper app
  on the iPhone expires after 7 days. Run `tools/install_ios_helper.sh` again.
- Android and iOS runs at the same time need separate copies of the project and different `APPIUM_PORT`s, and
  Android then takes about 40% longer.

## Next steps

1. On another Wi-Fi, run LOGIN-07 and 08 on iOS (the IP limit may also cause BUG-01), and LOGIN-02, 07 and 08 on
   Android. If the Android ones pass, remove the `native_login` fixture.
2. Report BUG-01 to the mobile team, and ask them to exempt the test network from the login limit.
3. Ask for an ad-free subscription for the test account: it should stop ads on phones too.
4. Automate HOME-01 and HOME-02, and settle "To confirm" in the specs.
5. Get a stable test video from the team for the player tests.
6. Add iOS to Jenkins. It needs a Mac with a connected iPhone, or a simulator build from the iOS team.

## Rules

- Always use a skill before changing anything in `tests/` or `pages/`: `mobile-test-create` for new tests,
  `mobile-test-update` for changes and fixes.
- For specs, use `mobile-spec-create` or `mobile-spec-update`.
- Rules shared by the skills are in `.claude/references/`. Change them there, not in each skill.
- Never guess locators. Take them from the real app.
- One page class per screen in `pages/`, with Android and iOS locators side by side.
- Name each test after its scenario ID and update its status in `specs/scenarios.md`.
- The login test account comes from environment variables. Never write it to a file or a chat.
- Keep `forceAppLaunch` on: without it Appium leaves an already running app in the background.
