import re
from dataclasses import dataclass

from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage, by_accessibility_id, by_id
from pages.player import PlayerPage

DURATION = re.compile(r"^(\d+:)?\d{1,2}:\d{2}$")


@dataclass
class Video:
    title: str
    seconds: int


class SearchPage(BasePage):
    FIELD = {"android": by_id("searchInput")}
    CLEAR = {"android": by_accessibility_id("Clear")}
    NO_MATCH = {"android": by_id("searchEmptyState")}
    # Results have no IDs: a video is a tappable row holding a duration, a title, a channel and a date.
    FIRST_VIDEO = {"android": (AppiumBy.XPATH,
                               '(//android.view.View[@clickable="true"][count(android.widget.TextView) >= 3])[1]')}

    def is_open(self):
        return self.is_shown(self.FIELD)

    def enter(self, term):
        self.type(self.FIELD, term)

    def search(self, term):
        self.enter(term)
        self.driver.execute_script("mobile: performEditorAction", {"action": "search"})

    def term(self):
        return self.find(self.FIELD).text

    def clear(self):
        self.tap(self.CLEAR)

    def first_video(self):
        row = self.find(self.FIRST_VIDEO)
        texts = [e.text for e in row.find_elements(AppiumBy.CLASS_NAME, "android.widget.TextView")]
        duration = next(t for t in texts if DURATION.match(t))
        title = next(t for t in texts if not DURATION.match(t))
        seconds = 0
        for part in duration.split(":"):
            seconds = seconds * 60 + int(part)
        return Video(title, seconds)

    def has_videos(self):
        return self.is_shown(self.FIRST_VIDEO)

    def shows_a_video_now(self):
        return self.shows_now(self.FIRST_VIDEO)

    def says_nothing_found(self):
        return self.is_shown(self.NO_MATCH)

    def has_answered(self):
        """True once there are results or the no-match message."""
        try:
            return self.wait.until(lambda _: self.shows_now(self.FIRST_VIDEO) or self.shows_now(self.NO_MATCH))
        except Exception:
            return False

    def open_first_video(self):
        self.tap(self.FIRST_VIDEO)
        return PlayerPage(self.driver)
