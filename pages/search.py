import re
from dataclasses import dataclass, field

from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage, by_accessibility_id, by_id, by_predicate
from pages.player import PlayerPage

DURATION = re.compile(r"^(\d+:)?\d{1,2}:\d{2}$")


@dataclass
class Video:
    title: str
    seconds: int
    row: object = field(default=None, compare=False, repr=False)


class SearchPage(BasePage):
    FIELD = {"android": by_id("searchInput"), "ios": by_accessibility_id("search_field")}
    CLEAR = {"android": by_accessibility_id("Clear"), "ios": by_accessibility_id("search_cross_button")}
    NO_MATCH = {"android": by_id("searchEmptyState"),
                "ios": by_predicate('label BEGINSWITH "We couldn\'t find anything for"')}
    # Tapping the iOS field opens a second search screen, with this button.
    CANCEL = {"ios": by_accessibility_id("search_cancel_button")}
    # Android results have no IDs: a video is a tappable row holding a duration, a title, a channel and a date.
    FIRST_VIDEO = {"android": (AppiumBy.XPATH,
                               '(//android.view.View[@clickable="true"][count(android.widget.TextView) >= 3])[1]'),
                   "ios": by_accessibility_id("thumbnail_card")}
    TEXT = {"android": "android.widget.TextView", "ios": "XCUIElementTypeStaticText"}

    def is_open(self):
        return self.is_shown(self.FIELD)

    def enter(self, term):
        if self.platform == "ios":
            self.tap(self.FIELD)
            self.find(self.CANCEL)
        self.type(self.FIELD, term)

    def search(self, term):
        self.enter(term)
        if self.platform == "ios":
            self.find(self.FIELD).send_keys("\n")
            return
        self.driver.execute_script("mobile: performEditorAction", {"action": "search"})

    def term(self):
        return self.value(self.FIELD)

    def clear(self):
        self.tap(self.CLEAR)

    def first_video(self):
        return self._read(self.find(self.FIRST_VIDEO))

    def _read(self, row):
        texts = [e.text for e in row.find_elements(AppiumBy.CLASS_NAME, self.TEXT[self.platform])]
        duration = next(t for t in texts if DURATION.match(t))
        title = next(t for t in texts if not DURATION.match(t))
        seconds = 0
        for part in duration.split(":"):
            seconds = seconds * 60 + int(part)
        return Video(title, seconds, row)

    def video_to_play(self):
        """The first video. On iOS the first short one: its player shows the position only in whole
        percents, which is too rough for a long video."""
        if self.platform == "android":
            return self.first_video()
        self.find(self.FIRST_VIDEO)
        for _ in range(5):
            for row in self.driver.find_elements(*self.FIRST_VIDEO["ios"]):
                if row.is_displayed():
                    video = self._read(row)
                    if 120 <= video.seconds <= 300:
                        return video
            self.driver.execute_script("mobile: swipe", {"direction": "up"})
        raise AssertionError("No video of 2 to 5 minutes in the first results")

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
        return self.open_video(self.first_video())

    def open_video(self, video):
        video.row.click()
        return PlayerPage(self.driver, length=video.seconds)
