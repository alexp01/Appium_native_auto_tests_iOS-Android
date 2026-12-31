"""Screens shown before the home feed. iOS locators are added when there is an iOS build."""
from selenium.webdriver.support.ui import WebDriverWait

from pages.app import App
from pages.base_page import BasePage, by_id, by_text
from pages.home import HomePage


class WelcomePage(BasePage):
    GET_STARTED = {"android": by_id("getStartedButton")}

    def is_open(self):
        return self.is_shown(self.GET_STARTED)

    def get_started(self):
        """Opens the login choices. False if this install got the web login, which opens in a browser.

        The app picks its login with the A/B test android_weblogin and keeps it until its data is cleared.
        App.reset() forces the one inside the app where the device allows it.
        """
        choices = LoginChoicesPage(self.driver)
        app = self.driver.capabilities["appPackage"]
        self.tap_until(self.GET_STARTED, lambda: self.happens(
            lambda d: choices.shows_now(choices.EMAIL) or d.current_package != app, timeout=4))
        opened = self.driver.current_package
        if opened == app:
            return choices
        self.driver.terminate_app(opened)  # close the browser so that it cannot cover the next test
        return False


class LoginChoicesPage(BasePage):
    GOOGLE = {"android": by_id("googleLoginButton")}
    EMAIL = {"android": by_id("continueWithEmailButton")}

    def offers_google(self):
        return self.is_shown(self.GOOGLE)

    def offers_email(self):
        return self.is_shown(self.EMAIL)

    def continue_with_email(self):
        page = EmailPage(self.driver, timeout=4)
        self.tap_until(self.EMAIL, lambda: page.is_shown(page.FIELD))
        return EmailPage(self.driver)


class EmailPage(BasePage):
    FIELD = {"android": by_id("emailAddressTextInputLayout")}
    CONTINUE = {"android": by_id("continueButton")}
    BACK = {"android": by_id("backButton")}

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

    FIELD = {"android": by_id("passwordInputLayout")}
    FORGOT = {"android": by_id("forgotPasswordButton")}  # only for existing accounts
    CONTINUE = {"android": by_id("continueButton")}
    ERROR = {"android": by_id("errorView")}

    def submit(self, password):
        self.find(self.FORGOT)
        self.type(self.FIELD, password)
        self.tap(self.CONTINUE)

    def error(self):
        return self.find(self.ERROR).text

    def is_open(self):
        return self.is_shown(self.FORGOT)


class ConsentPage(BasePage):
    """Data privacy screen, shown once after the first login."""

    DECLINE = {"android": by_text("Continue without accepting")}


class NewPasswordPage(BasePage):
    """Sign-up. Has no submit method on purpose: tests must not create accounts."""

    FIELD = {"android": by_id("passwordInputLayout")}
    LENGTH_RULE = {"android": by_id("eight_characters_textview")}  # only on sign-up
    CONTINUE = {"android": by_id("continueButton")}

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


def log_in(choices, email, password):
    """From the login choices to the home feed, declining optional trackers."""
    driver = choices.driver
    choices.continue_with_email().submit_registered(email).submit(password)
    home, consent = HomePage(driver), ConsentPage(driver)
    WebDriverWait(driver, 45).until(lambda _: home.shows_now(home.SEARCH) or consent.shows_now(consent.DECLINE))
    if consent.shows_now(consent.DECLINE):
        consent.tap(consent.DECLINE)
    assert home.is_open(), "The home feed did not open after login"
    return home
