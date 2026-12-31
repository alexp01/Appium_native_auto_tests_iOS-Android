# Rules for tests

Shared by the `mobile-test-create` and `mobile-test-update` skills.

## Structure

```python
# pages/email.py
class EmailPage(BasePage):
    FIELD = {"android": by_id("emailAddressTextInputLayout"),
             "ios": (AppiumBy.CLASS_NAME, "XCUIElementTypeTextField")}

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
  restarted, `logged_out`: at the welcome screen, `home`: logged in) and passes alone and in any order. The Appium session is shared to save time.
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
- It has two logins, chosen by the A/B test `android_weblogin`: inside the app, or in Chrome. The one inside the
  app has a daily limit per IP address, so `log_in` uses the web login. `open_login_choices` still opens the one inside
  the app, for the tests of its screens. Both set the flag with `config.set_app_flag`. That needs root, so an
  emulator without the Play Store. Elsewhere, they clear the app's data until they get the right one.
- Elements of a web page have an ID without a package: find them with `by_web_id`.
- `FF_neon_app_login_form` in the web login's address is not a switch: it is always sent.
- When a test cannot find an element, check which app is in front before blaming the locator or timing.
- It ignores some taps made just after a screen or dialog opens, or while a list scrolls. Use `tap_until`
  for those. Only use it for taps that open or close something: repeating a like or a toggle undoes it.
- Give a field focus before clearing it or sending the keyboard's search action.
- System elements have IDs that start with `android:id/`. `tools/list_elements.py` shows the full ID.
- `seekbar` text is the playback position in ms. Seek by dragging: a tap does nothing.
- The flag `android_ad_sdk_native` turns off ads in videos opened from search, playlists and links. `App.restart`
  and `App.reset` set it, which needs root like `android_weblogin`. The home feed is not covered.
- Without the flag, ads can interrupt a video and hide the seek bar. `Playback.finish_ads` skips them or waits. Call it
  before any new player action: a tap on an ad opens the advertiser's page.
- Keep `waitForIdleTimeout` at 0. Otherwise each step waits 10 s or more while a video plays.
- After a start, the home screen takes 2 to 15 s on the emulator, because it can freeze while the first video
  loads. `HomePage` waits up to 40 s for that reason.
- One device runs one test at a time. Parallel runs need one device per worker.

On iOS:
- Look at the screen with Appium's page source: `tools/list_elements.py` is for Android only.
- The accessibility ID is an element's `name`, which often differs from its text. Use `by_predicate` for text.
- A field and its title can share a name ("Name"). Add the element type to the predicate.
- An empty field reports its hint as its value. Read fields with `BasePage.value`.
- Tapping the search field opens a second screen, so find the field again before typing.
- The video page gives the position in whole percents. Use a short video (`video_to_play`).
- A real iPhone cannot clear an app's data. The tests sign out instead.
- `config.IOS_LAUNCH_ARGUMENTS` sets English and asks for the login inside the app. Open the app with `App.open`,
  because `activate_app` leaves them out.
- Keep `usePreinstalledWDA`. Otherwise Appium can remove its helper app, and the iPhone forgets that it is trusted.

## Run

```bash
.venv/bin/pytest                            # everything, on Android
.venv/bin/pytest --platform ios             # on an iPhone, see README.md
.venv/bin/pytest tests/test_login.py -k 07  # one scenario
```

Report passed, failed and skipped, with the reason for each skip.

Based on: [Appium best practices](https://www.browserstack.com/guide/appium-best-practices),
[Flakiness root causes](https://kobiton.com/mobile-testing-guide/mobile-test-automation/appium-test-flakiness-root-causes-and-stable-mobile-automation/),
[Appium mistakes to avoid](https://www.headspin.io/blog/10-major-mistakes-in-appium-automation-testing-and-how-to-avoid-them),
[LambdaTest's Appium skill](https://skills.sh/lambdatest/agent-skills/appium-skill).
