---
name: mobile-test
description: Create, update, fix or run the Appium + pytest tests for the Dailymotion mobile apps (tests/ and pages/). Use it whenever someone asks to automate a scenario, add a page object or locator, fix a failing or flaky mobile test, adapt tests to a new APK, or run the suite on an emulator, even if Appium is not mentioned.
---

# Mobile tests

Each test automates one scenario from `specs/`. No scenario yet? Write it first with `mobile-spec`.

## Create

1. Read the scenario. Skip it if it is `Blocked`.
2. Open the screen on the device and collect locators with `.venv/bin/python tools/list_elements.py`.
   Never guess one: a wrong locator looks exactly like an app bug.
3. Add or extend the page class in `pages/`, then the test in `tests/test_<feature>.py`.
4. Run it, then prove it can fail (see "Trust").
5. Set the scenario to `Automated`.

## Update or fix

1. Read the failure first: the screenshot and page source in `allure-results/`, then `appium.log`.
2. Decide which it is:
   - **App bug:** report it and leave the test failing. Do not loosen the assertion.
   - **Intended change:** update the spec, then the page class, then the test.
   - **Locator changed:** edit only `pages/`.
   - **Timing:** wait for the right condition. Do not add a sleep or a retry.
3. Run the whole file again, twice if the test was flaky.

## Structure

```python
# pages/email.py
class EmailPage(BasePage):
    FIELD = {"android": by_id("emailAddressTextInputLayout")}   # add "ios" when there is a build

    def enter(self, email):
        self.type(self.FIELD, email)

# tests/test_login.py
def test_login_07_unregistered_email_leads_to_sign_up(logged_out):
    ...
```

- `pages/` holds locators and actions. `tests/` holds the story and the assertions.
- Name tests `test_<area>_<number>_<behaviour>`, so a report line leads back to the spec.
- Page methods are named after what the user does (`continue_with_email`), not the widget.

## Rules

- **Locators, best first:** accessibility ID, resource ID, visible text, XPath as a last resort. XPath is
  slow and breaks when the layout moves. Never use screen coordinates.
- **Wait for the condition the next step needs**, using the `BasePage` helpers. Keep the implicit wait at 0:
  mixing it with explicit waits makes timeouts unpredictable. A sleep is only right when elapsed time is
  itself what is tested, such as "still running after 5 s".
- **Independent tests.** Each sets its own start state through a fixture (`driver`: app
  restarted, `logged_out`: app data cleared, `home`: logged in) and passes alone and in any order. The Appium session is shared to save time.
- **Credentials** come from `DM_TEST_EMAIL` and `DM_TEST_PASSWORD`. Skip with a clear reason if they are
  missing. Never print them. `log-filters.json` masks typed
  text in `appium.log`, and short tracebacks keep it out of reports: keep both.
- **Production safety.** The alpha talks to live services. Do not create accounts, post, follow or upload.

## Trust

A test that cannot fail is worse than no test. Before calling it done:
- Assert a change, not a state that was already true. The Continue button starts disabled, so checking
  "disabled after a bad email" proves nothing. Enable it with a good email first, then break the email.
- Break the expectation once and check that the test goes red.

## Avoid

| Mistake | Instead |
|---|---|
| `time.sleep(3)` before a tap | `self.tap(...)`, which waits |
| `try/except` around a step so it passes | Let it fail |
| Asserting a live title or result count | Compare with what the test read earlier |
| Waiting for presence, then tapping | Wait for visible and enabled |
| Assertions inside page classes | Return the value, assert in the test |
| Automatic reruns to hide flakiness | Find the cause |

## This app

- `continueButton` is reported as not clickable but shows its real state in `enabled`.
- `titleTextView` is on nearly every screen, so it does not identify one.
- Clearing app data also removes permissions. Grant them again, or the notification prompt covers the app.
- The app needs a login for everything. Deep links lead to the welcome screen when logged out.
- It ignores some taps made just after a screen or dialog opens, or while a list scrolls. Use `tap_until`
  for those. Only use it for taps that open or close something: repeating a like or a toggle undoes it.
- Give a field focus before clearing it or sending the keyboard's search action.
- System elements have IDs that start with `android:id/`. `tools/list_elements.py` shows the full ID.
- `seekbar` text is the playback position in ms. Seek by dragging: a tap does nothing.
- Keep `waitForIdleTimeout` at 0. Otherwise each step waits 10 s or more while a video plays.
- One emulator runs one test at a time. Parallel runs need one device per worker.

## Run

```bash
.venv/bin/pytest                            # everything
.venv/bin/pytest tests/test_login.py -k 07  # one scenario
```

Report passed, failed and skipped, with the reason for each skip.

Based on: [Appium best practices](https://www.browserstack.com/guide/appium-best-practices),
[Flakiness root causes](https://kobiton.com/mobile-testing-guide/mobile-test-automation/appium-test-flakiness-root-causes-and-stable-mobile-automation/),
[Appium mistakes to avoid](https://www.headspin.io/blog/10-major-mistakes-in-appium-automation-testing-and-how-to-avoid-them),
[LambdaTest's Appium skill](https://skills.sh/lambdatest/agent-skills/appium-skill).
