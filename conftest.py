import os
from collections import namedtuple

import allure
import pytest
from appium import webdriver
from appium.webdriver.appium_service import AppiumService

import config
from pages.app import App
from pages.home import HomePage
from pages.login import WelcomePage, log_in

Account = namedtuple("Account", "email password")


def pytest_addoption(parser):
    parser.addoption("--platform", choices=["android", "ios"], default="android")


@pytest.fixture(scope="session")
def platform(request):
    return request.config.getoption("--platform")


@pytest.fixture(scope="session")
def options(platform):
    try:
        return config.android_options() if platform == "android" else config.ios_options()
    except config.SetupError as error:
        pytest.exit(f"Setup problem: {error}", returncode=2)


@pytest.fixture(scope="session")
def server(options):
    """Uses APPIUM_URL when set, otherwise starts a server for this run."""
    if os.getenv("APPIUM_URL"):
        yield os.environ["APPIUM_URL"]
        return
    port = os.getenv("APPIUM_PORT", "4725")
    service = AppiumService()
    with open("appium.log", "w") as log:
        service.start(args=["--address", "127.0.0.1", "--port", port,
                            "--log-filters", "log-filters.json"], stdout=log, stderr=log,
                      env={**os.environ, "ANDROID_HOME": config.ANDROID_HOME}, timeout_ms=30000)
        yield f"http://127.0.0.1:{port}"
        service.stop()


@pytest.fixture(scope="session")
def appium_session(server, options):
    """One session for the whole run, because starting one takes about 5 s."""
    session = webdriver.Remote(server, options=options)
    yield session
    session.quit()


@pytest.fixture
def driver(appium_session):
    """The app freshly started, with its data kept."""
    App(appium_session).restart()
    return appium_session


@pytest.fixture
def logged_out(appium_session, platform):
    """The app closed and logged out. Clears the app's data on the device."""
    if platform == "ios":
        pytest.skip("No iOS build yet")
    App(appium_session).reset()
    return appium_session


@pytest.fixture(scope="session")
def account():
    email, password = os.getenv("DM_TEST_EMAIL"), os.getenv("DM_TEST_PASSWORD")
    if not (email and password):
        pytest.skip("Needs DM_TEST_EMAIL and DM_TEST_PASSWORD")
    return Account(email, password)


@pytest.fixture
def home(driver, account):
    """The home feed, logged in. Logs in only if the app is logged out."""
    page, welcome = HomePage(driver), WelcomePage(driver)
    page.wait.until(lambda _: page.shows_now(page.SEARCH) or welcome.shows_now(welcome.GET_STARTED))
    if welcome.shows_now(welcome.GET_STARTED):
        return log_in(driver, *account)
    return page


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    report = yield
    session = getattr(item, "funcargs", {}).get("appium_session")
    if report.failed and session:  # setup too: that is where login happens
        try:
            allure.attach(session.get_screenshot_as_png(), "screen", allure.attachment_type.PNG)
            allure.attach(session.page_source, "page source", allure.attachment_type.XML)
        except Exception as error:  # never hide the real failure
            report.sections.append(("Screen capture failed", str(error)))
    return report
