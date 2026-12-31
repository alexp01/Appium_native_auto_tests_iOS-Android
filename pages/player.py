from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
from selenium.webdriver.support.ui import WebDriverWait

from pages.base_page import BasePage, by_accessibility_id, by_id


class Playback(BasePage):
    """What the video page and full screen share: a seek bar whose text is the position in ms."""

    SEEK_BAR = {"android": by_id("seekbar")}

    def position(self):
        """Playback position in seconds."""
        return self.wait.until(lambda _: self._read())[0]

    def _read(self):
        try:
            return (float(self.find(self.SEEK_BAR).text) / 1000,)
        except (StaleElementReferenceException, ValueError):
            return None

    def advances(self, timeout=30):
        """True once playback has moved forward by a second. Allows time for an ad or buffering."""
        start = self.position()
        try:
            return WebDriverWait(self.driver, timeout).until(lambda _: self.position() >= start + 1)
        except TimeoutException:
            return False


class PlayerPage(Playback):
    VIDEO = {"android": by_id("playerView")}
    PAUSED_ICON = {"android": by_id("play_icon")}
    INFO = {"android": (AppiumBy.ANDROID_UIAUTOMATOR,
                        'new UiSelector().resourceIdMatches(".*:id/info_stack")'
                        '.childSelector(new UiSelector().textContains(" · "))')}
    FULL_SCREEN = {"android": by_id("fullScreenButton")}
    BACK = {"android": by_id("back_arrow")}

    def title_and_description(self):
        """The line under the video is "<age> · <title> · <description>"."""
        return self.find(self.INFO).text.split(" · ", 1)[1]

    def pause(self):
        self.tap(self.VIDEO)
        self.find(self.PAUSED_ICON)

    def play(self):
        self.tap(self.VIDEO)

    def seek_to(self, fraction):
        bar = self.find(self.SEEK_BAR).rect
        y = bar["y"] + bar["height"] // 2
        self.driver.execute_script("mobile: dragGesture", {
            "startX": bar["x"] + bar["width"] // 10, "startY": y,
            "endX": bar["x"] + int(bar["width"] * fraction), "endY": y, "speed": 1500})

    def enter_full_screen(self):
        self.tap(self.FULL_SCREEN)
        page = FullScreenPage(self.driver)
        page.dismiss_android_hint()
        return page

    def go_back(self):
        self.tap(self.BACK)


class FullScreenPage(Playback):
    ANDROID_HINT = {"android": (AppiumBy.ID, "android:id/ok")}
    PLAY_PAUSE = {"android": by_id("playPause")}
    EXIT = {"android": by_accessibility_id("Exit full screen")}

    def dismiss_android_hint(self):
        """Android explains full screen the first time an app uses it."""
        hint = BasePage(self.driver, timeout=3)
        if hint.is_shown(self.ANDROID_HINT):
            hint.tap(self.ANDROID_HINT)

    def is_landscape(self):
        try:
            return self.wait.until(lambda d: d.orientation == "LANDSCAPE")
        except TimeoutException:
            return False

    def show_controls(self):
        size = self.driver.get_window_size()
        self.driver.execute_script("mobile: clickGesture", {"x": size["width"] // 2, "y": size["height"] // 2})
        self.find(self.PLAY_PAUSE)

    def controls_hide(self):
        return self.disappears(self.PLAY_PAUSE)

    def leave(self):
        self.show_controls()
        self.tap(self.EXIT)
        self.wait.until(lambda d: d.orientation == "PORTRAIT")
        return PlayerPage(self.driver)
