from selenium.webdriver.support.ui import WebDriverWait

import config

RUNNING_IN_FOREGROUND = 4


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
        self.open()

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

    def reset(self):
        """Android only: a real iPhone cannot clear an app's data. Back to a fresh install: closed, logged out, with permissions granted.

        Also asks for the login inside the app: otherwise the app may pick its web login.
        """
        self.driver.execute_script("mobile: clearApp", {"appId": self.id})
        self.driver.execute_script("mobile: changePermissions",
                                   {"action": "grant", "appPackage": self.id, "permissions": "all"})
        config.set_app_flag(self.id, "android_weblogin", False)
