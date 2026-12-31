from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage, by_accessibility_id, by_id, by_predicate, by_text


class ProfilePage(BasePage):
    EDIT = {"android": by_id("profile_edit_button"), "ios": by_accessibility_id("Edit")}  # only on your own profile
    NAME = {"android": by_id("profileName"), "ios": by_accessibility_id("profile_display_name_label")}
    MENU = {"android": by_id("profile_overflow_action"), "ios": by_accessibility_id("profile_icon_burger")}
    SETTINGS = {"android": by_text("Settings"),
                "ios": by_predicate('type == "XCUIElementTypeButton" AND label BEGINSWITH "Settings, "')}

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

    NAME = {"android": (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().className("android.widget.EditText").instance(0)'),
            "ios": by_predicate('type == "XCUIElementTypeTextField" AND name == "Name"')}
    CANCEL = {"android": by_text("Cancel"), "ios": by_accessibility_id("Cancel")}
    DISCARD = {"android": by_text("Discard"), "ios": by_accessibility_id("Discard")}

    def change_name(self, name):
        self.tap(self.NAME)
        self.wait.until(lambda _: self._cleared())
        self.find(self.NAME).send_keys(name)

    def _cleared(self):
        """The field ignores clear() while the keyboard is opening."""
        self.find(self.NAME).clear()
        return not self.name()

    def name(self):
        return self.value(self.NAME)

    def discard(self):
        self.tap(self.CANCEL)
        profile = ProfilePage(self.driver)
        self.tap_until(self.DISCARD, ProfilePage(self.driver, timeout=4).is_open)
        return profile


class SettingsPage(BasePage):
    ACCOUNT_EMAIL = {"android": (AppiumBy.ID, "android:id/summary"),
                     "ios": by_predicate('name == "settings_account" AND label CONTAINS "@"')}
    LIST = {"android": by_id("recycler_view")}
    LOG_OUT = {"android": by_id("prefSignOutView"), "ios": by_accessibility_id("settings_logout")}
    CONFIRM_QUESTION = {"android": by_text("Are you sure you want to log out?"),
                        "ios": by_predicate('label == "Do you really want to sign out?"')}
    CONFIRM = {"android": by_text("Log out"), "ios": by_accessibility_id("primary_button")}
    BACK = {"android": by_id("back_arrow"), "ios": by_accessibility_id("back_icon")}

    def account_email(self):
        return self.find(self.ACCOUNT_EMAIL).text

    def log_out(self):
        self.find(self.ACCOUNT_EMAIL)
        for _ in range(4):
            if self.shows_now(self.LOG_OUT):
                break
            if self.platform == "ios":
                self.driver.execute_script("mobile: swipe", {"direction": "up"})
            else:
                self.driver.execute_script("mobile: scrollGesture", {
                    "elementId": self.find(self.LIST).id, "direction": "down", "percent": 1.0})
        # A tap while the list is still scrolling only stops the scroll.
        dialog = BasePage(self.driver, timeout=3)
        self.tap_until(self.LOG_OUT, lambda: dialog.is_shown(self.CONFIRM_QUESTION))
        self.tap_until(self.CONFIRM, lambda: dialog.disappears(self.CONFIRM_QUESTION))

    def go_back(self):
        self.tap(self.BACK)
        return ProfilePage(self.driver)
