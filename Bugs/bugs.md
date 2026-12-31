# Bugs

App bugs found by the tests. The linked tests stay failing until the app is fixed: do not skip or loosen them.

## BUG-01 (iOS): An unregistered email is asked for an existing account's password

- **Device type:** iOS (iPhone 11, iOS 27.0.1)
- **App version:** alpha 8.49.0
- **Found on:** 2026-12-31
- **Status:** Open

The login inside the app does not switch to sign-up when the email has no account. The user stays in the sign-in
flow, so they cannot create an account with their email.

**Steps**
1. Log out, then open the login choices from the welcome screen.
2. Continue with email.
3. Enter an email that has no account, such as `qa-no-account@example.com`, and continue.

**Expected:** the sign-up screen, "Choose a password", with the password rules.

**Actual:** the sign-in screen, "What's your password?", with "Forgot your password?".

**Failing tests** (in `tests/test_login.py`)

| Scenario | Test | Why it fails |
|---|---|---|
| [LOGIN-07](../specs/login.md#login-07-continue-with-an-unregistered-email) | `test_login_07_unregistered_email_leads_to_sign_up` | The sign-up screen never opens |
| [LOGIN-08](../specs/login.md#login-08-new-password-that-is-too-weak) | `test_login_08_weak_new_password_disables_continue` | It runs on the sign-in screen, where a weak password does not disable Continue |

**How often:** LOGIN-07 failed in both runs on 2026-12-31 (15:46 and 15:58), LOGIN-08 in the one run that included it.
Both passed earlier that day on the same build, so the cause may be on the server.

**To check:** whether it also happens on another Wi-Fi. Android's login inside the app has a daily limit per IP address,
and the same limit could cause this. If so, it is still a bug: the app should show an error, not the wrong screen.
