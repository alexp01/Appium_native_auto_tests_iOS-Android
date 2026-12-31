from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class BasePage:
    """Locators are {"android": (by, value), "ios": (by, value)}, so both apps share one page class."""

    def __init__(self, driver, timeout=15):
        self.driver = driver
        self.platform = driver.capabilities["platformName"].lower()
        self.wait = WebDriverWait(driver, timeout)

    def find(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator[self.platform]))

    def tap(self, locator):
        self.wait.until(EC.element_to_be_clickable(locator[self.platform])).click()

    def tap_until(self, locator, opened, tries=3):
        """Taps until `opened()` is true. The app sometimes ignores a tap made just after a screen opens."""
        for _ in range(tries):
            self.tap(locator)
            if opened():
                return
        raise AssertionError(f"Tapped {locator[self.platform]} {tries} times but the next screen did not open")

    def type(self, locator, text):
        """Replaces whatever the field contains. Some fields can only be cleared once they have focus."""
        self.tap(locator)
        field = self.find(locator)
        field.clear()
        field.send_keys(text)

    def is_shown(self, locator):
        """Waits for the element. False if it never shows."""
        try:
            return bool(self.find(locator))
        except TimeoutException:
            return False

    def happens(self, condition, timeout):
        """Waits for the condition. False if it is not met in time."""
        try:
            return bool(WebDriverWait(self.driver, timeout).until(condition))
        except TimeoutException:
            return False

    def shows_now(self, locator):
        """Checks once, without waiting."""
        try:
            return any(e.is_displayed() for e in self.driver.find_elements(*locator[self.platform]))
        except StaleElementReferenceException:  # the screen changed while it was being read
            return False

    def disappears(self, locator):
        """Waits for the element to go away. False if it stays."""
        try:
            return self.wait.until(EC.invisibility_of_element_located(locator[self.platform])) is not False
        except TimeoutException:
            return False

    def becomes_enabled(self, locator, enabled=True):
        """Waits for the element to be enabled (or disabled). False if it never is."""
        try:
            return self.wait.until(lambda _: self.find(locator).is_enabled() == enabled)
        except TimeoutException:
            return False


def by_text(value):
    return AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().text("{value}")'


def by_id(value):
    return AppiumBy.ID, value


def by_accessibility_id(value):
    return AppiumBy.ACCESSIBILITY_ID, value
