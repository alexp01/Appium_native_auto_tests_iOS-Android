from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage, by_id, by_text


class ProfilePage(BasePage):
    EDIT = {"android": by_id("profile_edit_button")}  # only on your own profile
    NAME = {"android": by_id("profileName")}
    MENU = {"android": by_id("profile_overflow_action")}
    SETTINGS = {"android": by_text("Settings")}

    def is_open(self):
        return self.is_shown(self.EDIT)

    def name(self):
        return self.find(self.NAME).text

    def edit(self):
        self.tap(self.EDIT)
        return EditProfilePage(self.driver)

    def open_settings(self):
        self.tap(self.MENU)
        self.tap(self.SETTINGS)
        return SettingsPage(self.driver)


class EditProfilePage(BasePage):
    """Has no save method on purpose: tests must not change the account."""

    NAME = {"android": (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().className("android.widget.EditText").instance(0)')}
    CANCEL = {"android": by_text("Cancel")}
    DISCARD = {"android": by_text("Discard")}

    def change_name(self, name):
        self.tap(self.NAME)
        self.wait.until(lambda _: self._cleared())
        self.find(self.NAME).send_keys(name)

    def _cleared(self):
        """The field ignores clear() while the keyboard is opening."""
        self.find(self.NAME).clear()
        return not self.name()

    def name(self):
        return self.find(self.NAME).text

    def discard(self):
        self.tap(self.CANCEL)
        profile = ProfilePage(self.driver)
        self.tap_until(self.DISCARD, ProfilePage(self.driver, timeout=4).is_open)
        return profile


class SettingsPage(BasePage):
    ACCOUNT_EMAIL = {"android": (AppiumBy.ID, "android:id/summary")}
    LIST = {"android": by_id("recycler_view")}
    LOG_OUT = {"android": by_id("prefSignOutView")}
    CONFIRM_QUESTION = {"android": by_text("Are you sure you want to log out?")}
    CONFIRM = {"android": by_text("Log out")}
    BACK = {"android": by_id("back_arrow")}

    def account_email(self):
        return self.find(self.ACCOUNT_EMAIL).text

    def log_out(self):
        for _ in range(4):
            if self.shows_now(self.LOG_OUT):
                break
            self.driver.execute_script("mobile: scrollGesture", {
                "elementId": self.find(self.LIST).id, "direction": "down", "percent": 1.0})
        # A tap while the list is still scrolling only stops the scroll.
        dialog = BasePage(self.driver, timeout=3)
        self.tap_until(self.LOG_OUT, lambda: dialog.is_shown(self.CONFIRM_QUESTION))
        self.tap_until(self.CONFIRM, lambda: dialog.disappears(self.CONFIRM_QUESTION))

    def go_back(self):
        self.tap(self.BACK)
        return ProfilePage(self.driver)
