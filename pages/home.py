from pages.base_page import BasePage, by_accessibility_id, by_id


class HomePage(BasePage):
    SEARCH = {"android": by_accessibility_id("Search Dailymotion"),
              "ios": by_accessibility_id("home_toolbar_search_button")}
    PROFILE_TAB = {"android": by_id("tabProfile"), "ios": by_accessibility_id("profile_tabbar_button")}

    def __init__(self, driver, timeout=40):
        """Waits longer than other pages: the emulator can freeze for 10 s while the first video loads."""
        super().__init__(driver, timeout)

    def is_open(self):
        return self.is_shown(self.SEARCH)

    def open_search(self):
        from pages.search import SearchPage
        page = SearchPage(self.driver, timeout=5)
        self.tap_until(self.SEARCH, page.is_open)
        return SearchPage(self.driver)

    def open_profile(self):
        from pages.profile import ProfilePage
        page = ProfilePage(self.driver, timeout=5)
        self.tap_until(self.PROFILE_TAB, page.is_open)
        return ProfilePage(self.driver)
