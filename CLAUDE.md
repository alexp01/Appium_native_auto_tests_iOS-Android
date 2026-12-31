# Dailymotion mobile tests

Appium 2 + Python (pytest) tests for the Dailymotion phone apps, Android first, then iOS.
Setup and run commands: `README.md`. Scenarios and their status: `specs/scenarios.md`.

## State on 2026-12-31

- LAUNCH-01 to 03 pass on the Pixel 3a API 34 emulator against the mobile alpha build 3.50.07
  (`com.dailymotion.internal_alpha`, APK in `Apps/`, ignored by Git).
- The TV build on that emulator is `com.dailymotion.dailymotion`. The alpha installs next to it, so
  leave the TV build alone.
- Android permissions are granted automatically, because the notification prompt covers the app.
- Login, search, player controls and profile are automated, except PROFILE-05 (see `specs/`).
- The app cannot be used without an account. The test account's password is in the macOS Keychain under
  `dailymotion-test`. See `README.md` for how to pass it to the tests.
- The login tests clear the app's data, which logs out the device.
- iOS has never run. Missing: an iPhone simulator, Appium's `xcuitest` driver, a simulator build.

## Next steps

1. Automate HOME-01 and HOME-02, and settle "To confirm" in the specs.
2. Get a stable test video from the team for the player tests.
3. Then iOS, when there is a build.

## Rules

- Use the `mobile-spec` skill for specs and `mobile-test` for tests.
- Never guess locators. Take them from the real app.
- One page class per screen in `pages/`, with Android and iOS locators side by side.
- Name each test after its scenario ID and update its status in `specs/scenarios.md`.
- The login test account comes from environment variables. Never write it to a file or a chat.
- Keep `forceAppLaunch` on: without it Appium leaves an already running app in the background.
