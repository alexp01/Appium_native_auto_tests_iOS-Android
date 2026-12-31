# Login

Checked on: Android alpha 3.50.07, 2026-12-31. iOS alpha 8.49.0 (iPhone 11, iOS 27.0.1), 2026-12-31.

## Behaviour seen
- The app cannot be used without an account. There is no skip button.
- The app has two versions of its login, chosen by the A/B test `android_weblogin`: inside the app, or a web
  page in the browser. The choice is kept until the app's data is cleared.
- Android, since about 14:04 on 2026-12-31: the login inside the app is blocked by a daily limit per IP address.
  Another Wi-Fi should avoid it. Continue on the email screen shows
  "Something went wrong" for a registered email, and LOGIN-07 fails with an unregistered one. The web login works.
  So on Android, the tests log in on the web page, and only LOGIN-04 to 06 use the login inside the app.
- The web login asks for the email, then the password, on one page of dailymotion.com. It then returns to the app.
- In the app, the welcome screen leads to two choices: Google or email.
- Continue stays disabled until the email has a valid format.
- An unregistered email leads to "Choose a password", which is sign-up. Tests stop there and never submit.
  On iOS this is broken since 2026-12-31: it leads to "What's your password?" instead. See [BUG-01](../Bugs/bugs.md).
- A registered email leads to "What's your password?". A wrong password shows an error on that screen.
- A data privacy screen follows the first login. Tests choose "Continue without accepting".
- Settings, opened from the profile, shows the account's email and Log out.
- "Get started" ignored the first quick tap in 8 of 9 tries. "Continue with email" sometimes does too.
- Home, search, profile and video links open the welcome screen when logged out.
- iOS also offers "Continue with Apple", and says "Sign out" where Android says "Log out".
- iOS has the same kind of A/B test, `ab_2504_web_login`. The tests ask for the login inside the app there too.
- iOS did not show the data privacy screen after login on a phone that had an older alpha installed.

## Scenarios

### LOGIN-01: Log in with a valid account
Priority: P1 | Needs account: yes | Status: Automated
- Given the user is logged out
- When they log in with a valid test account
- Then the home feed opens and settings shows that account's email

### LOGIN-02: Log in with a wrong password
Priority: P1 | Needs account: yes | Status: Automated on iOS. Blocked on Android: daily login limit per IP address
- Given the user has entered the email of a test account
- When they submit a wrong password
- Then an error shows and they stay logged out

### LOGIN-03: Log out
Priority: P1 | Needs account: yes | Status: Automated
- Given the user is logged in
- When they log out
- Then the welcome screen shows, and still shows after an app restart

### LOGIN-04: See the login choices
Priority: P1 | Needs account: no | Status: Automated
- Given the user is logged out and on the welcome screen
- When they choose to get started
- Then they can continue with Google or with email, and on iOS also with Apple

### LOGIN-05: Email with an invalid format
Priority: P2 | Needs account: no | Status: Automated
- Given a valid email is entered and Continue is enabled
- When the user changes it to an email with an invalid format
- Then Continue becomes disabled

### LOGIN-06: Go back from the email screen
Priority: P3 | Needs account: no | Status: Automated
- Given the user is on the email screen
- When they go back
- Then the login choices show again

### LOGIN-07: Continue with an unregistered email
Priority: P1 | Needs account: no | Status: Automated on iOS, failing because of [BUG-01](../Bugs/bugs.md). Blocked on Android: daily login limit per IP address
- Given the user is on the email screen
- When they continue with an email that has no account
- Then they are asked to choose a password for a new account

### LOGIN-08: New password that is too weak
Priority: P2 | Needs account: no | Status: Automated on iOS, failing because of [BUG-01](../Bugs/bugs.md). Blocked on Android: daily login limit per IP address
- Given a password that meets all the rules is entered on the sign-up screen, and Continue is enabled
- When the user changes it to a weak one
- Then Continue becomes disabled

### LOGIN-09: Open a link while logged out
Priority: P1 | Needs account: no | Status: Automated
- Given the user is logged out
- When they open a search, profile or video link
- Then the welcome screen shows

### LOGIN-10: Stay logged in
Priority: P1 | Needs account: yes | Status: Automated
- Given the user is logged in
- When they close and reopen the app
- Then they are still logged in

## To confirm
- Whether the data privacy screen shows on an iPhone that never had the app. If so, the iOS login needs a step for it.
- Whether asking for the login inside the app works on iOS when the A/B test picks the web login. Only the login inside the app was seen.
- Whether Android's login inside the app works from another Wi-Fi. If so, remove the `native_login` fixture from
  `tests/test_login.py` and set LOGIN-02, 07 and 08 back to Automated.
- How many logins the daily limit per IP address allows, and whether the test network can be exempted.
- On Android, LOGIN-01 only checks the web login while the one inside the app is blocked.
- The web login has no scenarios for a wrong password or sign-up. Ask the team which version users will keep.
- Whether ignoring a tap just after a screen opens is a bug: a fast user could notice it.
- Whether a link opened while logged out continues to its content after login.
- Google login is left out: it depends on a Google account on the device.
