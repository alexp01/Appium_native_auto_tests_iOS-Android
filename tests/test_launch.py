import time

from pages.app import RUNNING_IN_FOREGROUND, App


def test_launch_01_app_opens_and_stays_open(driver):
    """The app opens and is still in front 5 seconds later."""
    app = App(driver)
    app.wait_until_open()
    time.sleep(5)  # long enough to catch a crash just after start
    assert app.state() == RUNNING_IN_FOREGROUND


def test_launch_02_app_reopens_after_being_closed(driver):
    """The app opens again after being closed."""
    app = App(driver)
    app.wait_until_open()
    app.restart()
    app.wait_until_open()


def test_launch_03_app_returns_from_background(driver):
    """The app comes back to the front after 2 seconds in the background."""
    app = App(driver)
    app.wait_until_open()
    driver.background_app(2)
    app.wait_until_open()
