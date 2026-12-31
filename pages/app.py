from selenium.webdriver.support.ui import WebDriverWait

import config

RUNNING_IN_FOREGROUND = 4
BROWSER = "com.android.chrome"  # Android: where the web login opens


class App:
    """The app as a whole: its state, not a particular screen."""

    def __init__(self, driver):
        self.driver = driver
        caps = driver.capabilities
        self.is_ios = caps["platformName"].lower() == "ios"
        self.id = caps.get("appPackage") or caps.get("bundleId") or caps.get("CFBundleIdentifier")

    def state(self):
        return self.driver.query_app_state(self.id)

    def wait_until_open(self, timeout=20):
        WebDriverWait(self.driver, timeout).until(lambda _: self.state() == RUNNING_IN_FOREGROUND)

    def restart(self):
        self.close()
        self._turn_off_ads()
        self.open()

    def _turn_off_ads(self):
        """Android only, where the device allows it. The app must be closed. Elsewhere, Playback.finish_ads copes with ads."""
        if not self.is_ios:
            config.set_app_flag(self.id, "android_ad_sdk_native", False)

    def close(self):
        self.driver.terminate_app(self.id)

    def open(self):
        if self.is_ios:
            self.driver.execute_script("mobile: launchApp",
                                       {"bundleId": self.id, "arguments": config.IOS_LAUNCH_ARGUMENTS})
        else:
            self.driver.activate_app(self.id)

    def open_link(self, url):
        self.driver.execute_script("mobile: deepLink", {"url": url, "bundleId" if self.is_ios else "package": self.id})

    def close_browser(self):
        """Android only: closes a web login that a failed test left open, because it covers the app."""
        if not self.is_ios and self.driver.current_package == BROWSER:
            self.driver.terminate_app(BROWSER)

    def ask_for_web_login(self):
        """Android only: restarts the app with its web login, where the device allows it. Keeps the app's data."""
        self.close()
        config.set_app_flag(self.id, "android_weblogin", True)
        self.open()

    def reset(self, web_login=False):
        """Android only: a real iPhone cannot clear an app's data. Back to a fresh install: closed, logged out, with permissions granted.

        Also asks for the login inside the app, or for the web login: otherwise the app picks one itself.
        """
        self.driver.execute_script("mobile: clearApp", {"appId": self.id})
        self.driver.execute_script("mobile: changePermissions",
                                   {"action": "grant", "appPackage": self.id, "permissions": "all"})
        config.set_app_flag(self.id, "android_weblogin", web_login)
        self._turn_off_ads()
