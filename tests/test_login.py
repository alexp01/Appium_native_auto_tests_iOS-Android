"""Scenarios: specs/login.md"""
import pytest

from pages.app import App
from pages.login import WelcomePage, log_in, open_login_choices

UNREGISTERED_EMAIL = "qa-no-account@example.com"


@pytest.fixture
def native_login(platform):
    """Skips a test that needs the login inside the app to reach the server. Remove once Android is fixed."""
    if platform == "android":
        pytest.skip("Blocked: Android's login inside the app fails with \"Something went wrong\" (specs/login.md)")


@pytest.fixture
def choices(logged_out):
    return open_login_choices(logged_out)


@pytest.fixture
def email_page(choices):
    return choices.continue_with_email()


def test_login_01_valid_account_logs_in(logged_out, account):
    home = log_in(logged_out, *account)
    assert home.open_profile().open_settings().account_email() == account.email


def test_login_02_wrong_password_shows_an_error(native_login, email_page, account):
    password_page = email_page.submit_registered(account.email)
    password_page.submit("wrong-Pass-1")
    assert password_page.error()
    assert password_page.is_open()


def test_login_03_log_out(home):
    home.open_profile().open_settings().log_out()
    assert WelcomePage(home.driver).is_open()
    App(home.driver).restart()
    assert WelcomePage(home.driver).is_open()


def test_login_04_get_started_shows_the_login_choices(choices, platform):
    if platform == "ios":
        assert choices.offers_apple()
    assert choices.offers_google()
    assert choices.offers_email()


def test_login_05_invalid_email_disables_continue(email_page):
    email_page.enter(UNREGISTERED_EMAIL)
    assert email_page.can_continue()
    email_page.enter("not-an-email")
    assert email_page.cannot_continue()


def test_login_06_back_returns_to_the_login_choices(email_page):
    assert email_page.go_back().offers_email()


def test_login_07_unregistered_email_leads_to_sign_up(native_login, email_page):
    assert email_page.submit_unregistered(UNREGISTERED_EMAIL).is_open()


def test_login_08_weak_new_password_disables_continue(native_login, email_page):
    new_password = email_page.submit_unregistered(UNREGISTERED_EMAIL)
    new_password.enter("Sample-pass-1")
    assert new_password.can_continue()
    new_password.enter("abc")
    assert new_password.cannot_continue()


@pytest.mark.parametrize("link", [
    "dailymotion://search",
    "dailymotion://me",
    "https://www.dailymotion.com/video/x5e9eog",
], ids=["search", "profile", "video"])
def test_login_09_link_opens_welcome_when_logged_out(logged_out, link):
    App(logged_out).close()
    App(logged_out).open_link(link)
    assert WelcomePage(logged_out).is_open()


def test_login_10_stays_logged_in_after_restart(home):
    App(home.driver).restart()
    assert home.is_open()
