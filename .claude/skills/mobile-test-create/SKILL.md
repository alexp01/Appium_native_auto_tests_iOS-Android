---
name: mobile-test-create
description: Write new Appium + pytest tests, page classes or locators for the Dailymotion mobile apps (tests/ and pages/). Use it whenever someone asks to automate a scenario, cover a new screen or add a page object, even if Appium is not mentioned. To fix or change tests that exist, use mobile-test-update.
---

# Create a mobile test

Each test automates one scenario from `specs/`. No scenario yet? Write it first with `mobile-spec-create`.

First read `.claude/references/test-rules.md`: structure, rules, mistakes to avoid and how this app behaves.

## Steps

1. Read the scenario. Skip it if it is `Blocked`.
2. Open the screen on the device and collect locators with `.venv/bin/python tools/list_elements.py`.
   Never guess one: a wrong locator looks exactly like an app bug.
3. Add or extend the page class in `pages/`, then the test in `tests/test_<feature>.py`.
4. Run it, then prove it can fail (see "Trust" in the rules).
5. Run the whole file, because the new test shares fixtures with the others.
6. Set the scenario to `Automated`.
