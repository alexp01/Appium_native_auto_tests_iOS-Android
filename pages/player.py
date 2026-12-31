import re
import time

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException

from pages.base_page import BasePage, by_accessibility_id, by_id, by_predicate


class Playback(BasePage):
    """What the video page and full screen share: the playback position, and ads that interrupt the video."""

    # No ad was seen on iOS yet, so these have no iOS locators.
    AD_SCREEN = {"android": by_id("topAdBlockAnim")}  # also there while an ad loads, on a black screen
    AD_LABEL = {"android": by_accessibility_id("Ad label")}
    SKIP_AD = {"android": (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textMatches("(?i)skip( ads?)?")')}

    SEEK_BAR = {"android": by_id("seekbar"), "ios": by_accessibility_id("seekbar")}
    # Android: milliseconds. iOS: whole percents on the video page, "41:57" in full screen.
    POSITION = {"android": by_id("seekbar"),
                "ios": by_predicate('type == "XCUIElementTypeOther" AND name == nil AND value ENDSWITH "%"')}

    def __init__(self, driver, timeout=15, length=None):
        super().__init__(driver, timeout)
        self.length = length  # of the video, in seconds

    def position(self):
        """Playback position in seconds. Waits for ads to end, because they hide it."""
        return self._wait_outside_ads(self._read, timeout=15)[0]

    def precision(self):
        """The smallest change in position that can be seen, in seconds."""
        return self.length / 100 if self.platform == "ios" else 0

    def _read(self):
        try:
            found = self.driver.find_elements(*self.on(self.POSITION))
            if not found or not found[0].is_displayed():
                return None
            text = found[0].text
            if text.endswith("%"):
                return (float(text[:-1]) * self.length / 100,)
            if ":" in text:
                seconds = 0
                for part in text.split(":"):
                    seconds = seconds * 60 + int(part)
                return (seconds,)
            return (float(text) / 1000,)
        except (StaleElementReferenceException, ValueError):
            return None

    def advances(self, timeout=30):
        """True once playback has moved forward by a second. The time that ads take does not count."""
        start = self.position()

        def moved():
            now = self._read()
            return now and now[0] >= start + 1

        try:
            return self._wait_outside_ads(moved, timeout)
        except TimeoutException:
            return False

    def shows_ad(self):
        return self.platform == "android" and (self.shows_now(self.AD_SCREEN) or self.shows_now(self.AD_LABEL))

    def finish_ads(self, timeout=120):
        """Skips ads when they allow it, otherwise waits for them to end. Returns how long that took, in seconds."""
        start = time.monotonic()
        while self.shows_ad():
            if time.monotonic() - start > timeout:
                raise AssertionError(f"An ad was still on screen after {timeout} s")
            self._skip_ad()
            time.sleep(0.5)
        return time.monotonic() - start

    def _skip_ad(self):
        try:
            for button in self.driver.find_elements(*self.on(self.SKIP_AD))[:1]:
                button.click()
        except StaleElementReferenceException:  # the ad ended while it was being skipped
            pass

    def _wait_outside_ads(self, condition, timeout):
        """Waits for the condition, and gets through any ad on the way. The time that ads take does not count."""
        deadline = time.monotonic() + timeout
        while True:
            deadline += self.finish_ads()
            result = condition()
            if result:
                return result
            if time.monotonic() > deadline:
                raise TimeoutException(f"Not met within {timeout} s, ads excluded")
            time.sleep(0.5)


class PlayerPage(Playback):
    VIDEO = {"android": by_id("playerView"), "ios": by_accessibility_id("video_related_list")}
    PAUSED_ICON = {"android": by_id("play_icon"), "ios": by_accessibility_id("play")}
    INFO = {"android": (AppiumBy.ANDROID_UIAUTOMATOR,
                        'new UiSelector().resourceIdMatches(".*:id/info_stack")'
                        '.childSelector(new UiSelector().textContains(" · "))'),
            "ios": by_predicate('type == "XCUIElementTypeTextView" AND value CONTAINS "•"')}
    FULL_SCREEN = {"android": by_id("fullScreenButton"), "ios": by_accessibility_id("Full screen")}
    BACK = {"android": by_id("back_arrow"), "ios": by_accessibility_id("back_button")}

    def title_and_description(self):
        """The line under the video is "<age> · <title> · <description>". iOS cuts it off with "..."."""
        self.finish_ads()
        return re.split(r"\s*\ufffc?[·•]\ufffc?\s*", self.find(self.INFO).text, maxsplit=1)[1]

    def pause(self):
        self.finish_ads()
        self.tap(self.VIDEO)
        self.find(self.PAUSED_ICON)

    def play(self):
        self.finish_ads()
        self.tap(self.VIDEO)

    def seek_to(self, fraction):
        self.finish_ads()
        bar = self.find(self.SEEK_BAR).rect
        y = bar["y"] + bar["height"] // 2
        start, end = bar["x"] + bar["width"] // 10, bar["x"] + int(bar["width"] * fraction)
        if self.platform == "ios":
            self.driver.execute_script("mobile: dragFromToForDuration", {
                "duration": 0.5, "fromX": start, "fromY": y, "toX": end, "toY": y})
            return
        self.driver.execute_script("mobile: dragGesture", {
            "startX": start, "startY": y, "endX": end, "endY": y, "speed": 1500})

    def enter_full_screen(self):
        self.finish_ads()
        self.tap(self.FULL_SCREEN)
        page = FullScreenPage(self.driver, length=self.length)
        if self.platform == "android":
            page.dismiss_android_hint()
        return page

    def go_back(self):
        self.tap(self.BACK)


class FullScreenPage(Playback):
    ANDROID_HINT = {"android": (AppiumBy.ID, "android:id/ok")}
    POSITION = {"android": by_id("seekbar"),
                "ios": by_predicate('type == "XCUIElementTypeStaticText" AND label MATCHES "([0-9]+:)?[0-9]{1,2}:[0-9]{2}"')}
    PLAY_PAUSE = {"android": by_id("playPause"), "ios": by_accessibility_id("player play")}
    EXIT = {"android": by_accessibility_id("Exit full screen"), "ios": by_accessibility_id("player maximize")}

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
        self.finish_ads()  # a tap on an ad would open the advertiser's page
        size = self.driver.get_window_size()
        gesture = "mobile: tap" if self.platform == "ios" else "mobile: clickGesture"
        self.driver.execute_script(gesture, {"x": size["width"] // 2, "y": size["height"] // 2})
        self.find(self.PLAY_PAUSE)

    def controls_hide(self):
        return self.disappears(self.PLAY_PAUSE)

    def leave(self):
        self.show_controls()
        self.tap(self.EXIT)
        self.wait.until(lambda d: d.orientation == "PORTRAIT")
        return PlayerPage(self.driver, length=self.length)
