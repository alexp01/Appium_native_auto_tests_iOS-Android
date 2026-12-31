"""Screens shown before the home feed. iOS locators are added when there is an iOS build."""
from selenium.webdriver.support.ui import WebDriverWait

from pages.base_page import BasePage, by_id, by_text
from pages.home import HomePage


class WelcomePage(BasePage):
    GET_STARTED = {"android": by_id("getStartedButton")}

    def is_open(self):
        return self.is_shown(self.GET_STARTED)

    def get_started(self):
        self.tap_until(self.GET_STARTED, LoginChoicesPage(self.driver, timeout=4).offers_email)
        return LoginChoicesPage(self.driver)


class LoginChoicesPage(BasePage):
    GOOGLE = {"android": by_id("googleLoginButton")}
    EMAIL = {"android": by_id("continueWithEmailButton")}

    def offers_google(self):
        return self.is_shown(self.GOOGLE)

    def offers_email(self):
        return self.is_shown(self.EMAIL)

    def continue_with_email(self):
        self.tap(self.EMAIL)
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


def log_in(driver, email, password):
    """From the welcome screen to the home feed, declining optional trackers."""
    email_page = WelcomePage(driver).get_started().continue_with_email()
    email_page.submit_registered(email).submit(password)
    home, consent = HomePage(driver), ConsentPage(driver)
    WebDriverWait(driver, 45).until(lambda _: home.shows_now(home.SEARCH) or consent.shows_now(consent.DECLINE))
    if consent.shows_now(consent.DECLINE):
        consent.tap(consent.DECLINE)
    assert home.is_open(), "The home feed did not open after login"
    return home
