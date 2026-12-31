"""Screens shown before the home feed."""
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait

from pages.app import App
from pages.base_page import BasePage, by_accessibility_id, by_id, by_text, by_web_id
from pages.home import HomePage

IOS_PASSWORD_FIELD = (AppiumBy.CLASS_NAME, "XCUIElementTypeSecureTextField")


class WelcomePage(BasePage):
    GET_STARTED = {"android": by_id("getStartedButton"), "ios": by_accessibility_id("Get started")}

    def is_open(self):
        return self.is_shown(self.GET_STARTED)

    def get_started(self):
        """Opens the login choices. False if this install got the web login, which opens in a browser.

        The app picks its login with the A/B test android_weblogin and keeps it until its data is cleared.
        App.reset() forces the one inside the app where the device allows it.
        """
        choices = LoginChoicesPage(self.driver)
        if self.platform == "ios":
            self.tap_until(self.GET_STARTED, lambda: self.happens(
                lambda _: choices.shows_now(choices.EMAIL), timeout=4))
            return choices
        app = self.driver.capabilities["appPackage"]
        self.tap_until(self.GET_STARTED, lambda: self.happens(
            lambda d: choices.shows_now(choices.EMAIL) or d.current_package != app, timeout=4))
        opened = self.driver.current_package
        if opened == app:
            return choices
        self.driver.terminate_app(opened)  # close the browser so that it cannot cover the next test
        return False

    def open_web_login(self):
        """Android only. False if this install got the login inside the app."""
        choices, page = LoginChoicesPage(self.driver), WebLoginPage(self.driver, timeout=30)
        app = self.driver.capabilities["appPackage"]
        self.tap_until(self.GET_STARTED, lambda: self.happens(
            lambda d: choices.shows_now(choices.EMAIL) or d.current_package != app, timeout=4))
        return False if self.driver.current_package == app else page


class WebLoginPage(BasePage):
    """Android only: the login page of dailymotion.com, which the app opens in Chrome."""

    EMAIL = {"android": by_web_id("username")}
    PASSWORD = {"android": by_web_id("passwordInput")}
    CONTINUE = {"android": (AppiumBy.ANDROID_UIAUTOMATOR,
                            'new UiSelector().className("android.widget.Button").text("Continue")')}

    def submit(self, email, password):
        self.type(self.EMAIL, email)
        self.tap(self.CONTINUE)
        self.type(self.PASSWORD, password)
        self.tap(self.CONTINUE)


class LoginChoicesPage(BasePage):
    GOOGLE = {"android": by_id("googleLoginButton"), "ios": by_accessibility_id("google_connect_button")}
    APPLE = {"ios": by_accessibility_id("apple_connect_button")}  # iOS only
    EMAIL = {"android": by_id("continueWithEmailButton"), "ios": by_accessibility_id("continue_button")}

    def offers_google(self):
        return self.is_shown(self.GOOGLE)

    def offers_apple(self):
        return self.is_shown(self.APPLE)

    def offers_email(self):
        return self.is_shown(self.EMAIL)

    def continue_with_email(self):
        page = EmailPage(self.driver, timeout=4)
        self.tap_until(self.EMAIL, lambda: page.is_shown(page.FIELD))
        return EmailPage(self.driver)


class EmailPage(BasePage):
    FIELD = {"android": by_id("emailAddressTextInputLayout"),
             "ios": (AppiumBy.CLASS_NAME, "XCUIElementTypeTextField")}
    CONTINUE = {"android": by_id("continueButton"), "ios": by_accessibility_id("Continue")}
    BACK = {"android": by_id("backButton"), "ios": by_accessibility_id("back_icon")}

    def enter(self, email):
        self.type(self.FIELD, email)

    def can_continue(self):
        return self.becomes_enabled(self.CONTINUE)

    def cannot_continue(self):
        return self.becomes_enabled(self.CONTINUE, enabled=False)

    def submit_unregistered(self, email):
        self.enter(email)
        self.tap(self.CONTINUE)
        return NewPasswordPage(self.driver)

    def submit_registered(self, email):
        self.enter(email)
        self.tap(self.CONTINUE)
        return PasswordPage(self.driver)

    def go_back(self):
        self.tap(self.BACK)
        return LoginChoicesPage(self.driver)


class PasswordPage(BasePage):
    """Password of an existing account."""

    FIELD = {"android": by_id("passwordInputLayout"), "ios": IOS_PASSWORD_FIELD}
    # Only for existing accounts.
    FORGOT = {"android": by_id("forgotPasswordButton"), "ios": by_accessibility_id("forgot_password_button")}
    CONTINUE = {"android": by_id("continueButton"), "ios": by_accessibility_id("continue_button")}
    ERROR = {"android": by_id("errorView"), "ios": (AppiumBy.IOS_CLASS_CHAIN,
             '**/XCUIElementTypeOther[`name == "error_view"`]/**/XCUIElementTypeStaticText')}

    def submit(self, password):
        self.find(self.FORGOT)
        self.type(self.FIELD, password)
        self.tap(self.CONTINUE)

    def error(self):
        return self.find(self.ERROR).text

    def is_open(self):
        return self.is_shown(self.FORGOT)


class ConsentPage(BasePage):
    """Data privacy screen, shown once after the first login. Not seen on iOS yet, so it has no iOS locator."""

    DECLINE = {"android": by_text("Continue without accepting")}

    def shows_up_now(self):
        return self.platform == "android" and self.shows_now(self.DECLINE)


class NewPasswordPage(BasePage):
    """Sign-up. Has no submit method on purpose: tests must not create accounts."""

    FIELD = {"android": by_id("passwordInputLayout"), "ios": IOS_PASSWORD_FIELD}
    # Only on sign-up.
    LENGTH_RULE = {"android": by_id("eight_characters_textview"), "ios": by_accessibility_id("password_rules_view")}
    CONTINUE = {"android": by_id("continueButton"), "ios": by_accessibility_id("continue_button")}

    def is_open(self):
        return self.is_shown(self.LENGTH_RULE)

    def enter(self, password):
        self.type(self.FIELD, password)

    def can_continue(self):
        return self.becomes_enabled(self.CONTINUE)

    def cannot_continue(self):
        return self.becomes_enabled(self.CONTINUE, enabled=False)


def open_login_choices(driver, tries=8):
    """From the welcome screen to the in-app login. Clears the app's data while it offers the web login."""
    for _ in range(tries):
        choices = WelcomePage(driver).get_started()
        if choices:
            return choices
        App(driver).reset()
        App(driver).open()
    raise AssertionError(f"The app offered its web login {tries} times in a row. These tests need the in-app one.")


def open_web_login(driver, tries=8):
    """From the welcome screen to the web login. Clears the app's data while it offers the login inside the app."""
    app = App(driver)
    app.ask_for_web_login()
    for _ in range(tries):
        page = WelcomePage(driver).open_web_login()
        if page:
            return page
        app.reset(web_login=True)
        app.open()
    raise AssertionError(f"The app offered the login inside the app {tries} times in a row, not its web login.")


def log_in(driver, email, password):
    """From the welcome screen to the home feed, declining optional trackers.

    Android uses the web login, because the login inside the app is broken. See specs/login.md.
    """
    if App(driver).is_ios:
        open_login_choices(driver).continue_with_email().submit_registered(email).submit(password)
    else:
        open_web_login(driver).submit(email, password)
    home, consent = HomePage(driver), ConsentPage(driver)
    WebDriverWait(driver, 45).until(lambda _: home.shows_now(home.SEARCH) or consent.shows_up_now())
    if consent.shows_up_now():
        consent.tap(consent.DECLINE)
    assert home.is_open(), "The home feed did not open after login"
    return home
