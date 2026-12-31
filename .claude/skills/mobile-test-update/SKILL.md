---
name: mobile-test-update
description: Fix, change or run the existing Appium + pytest tests and page classes for the Dailymotion mobile apps (tests/ and pages/). Use it whenever a mobile test fails or is flaky, a locator breaks, the app or a spec changes, there is a new APK, code in tests/ or pages/ needs refactoring, or someone asks to run the suite. For new tests, use mobile-test-create.
---

# Update or fix a mobile test

First read `.claude/references/test-rules.md`: structure, rules, mistakes to avoid and how this app behaves.

## Steps

1. Read the failure first: the screenshot and page source in `allure-results/`, then `appium.log`.
2. Decide which it is:
   - **App bug:** report it and leave the test failing. Do not loosen the assertion.
   - **Intended change:** update the spec with `mobile-spec-update`, then the page class, then the test.
   - **Locator changed:** edit only `pages/`.
   - **Timing:** wait for the right condition. Do not add a sleep or a retry.
3. Check a suspected cause before fixing it: change one thing and see whether the result changes. On this app,
   failures that looked like timing turned out to be a web login covering the app.
4. Run the whole file again, twice if the test was flaky.
5. If you learned something about the app, add it to "This app" in the rules.
