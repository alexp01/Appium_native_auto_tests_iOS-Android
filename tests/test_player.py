"""Scenarios: specs/player-controls.md"""
import time
from collections import namedtuple

import pytest

Opened = namedtuple("Opened", "player seconds")


@pytest.fixture
def video(home):
    """A video found for "music", already playing."""
    search = home.open_search()
    search.search("music")
    # Android: the first result. iOS: the first of 2 to 5 minutes, because its position is only in whole percents.
    found = search.video_to_play()
    player = search.open_video(found)
    assert player.advances(), "The video did not start"
    return Opened(player, found.seconds)


def test_play_01_video_plays(video):
    """An opened video plays: its playback time increases."""
    assert video.player.advances()


def test_play_02_pause_stops_playback(video):
    """Pausing a video stops its playback time."""
    # iOS: the position is only in whole percents, so precision() makes the wait longer. It is 0 on Android.
    video.player.pause()
    before = video.player.position()
    time.sleep(3 + video.player.precision())  # long enough for the position to move if it were still playing
    assert video.player.position() == before


def test_play_03_seek_to_the_middle(video):
    """After seeking to the middle, the video keeps playing from about that point."""
    video.player.seek_to(0.5)
    assert video.player.advances()
    assert video.player.position() == pytest.approx(video.seconds / 2, abs=video.seconds * 0.1 + 10)


def test_play_04_resume_continues_from_the_same_point(video):
    """A paused video resumes from the point where it stopped."""
    video.player.seek_to(0.5)
    assert video.player.advances()
    video.player.pause()
    paused_at = video.player.position()
    video.player.play()
    assert video.player.advances()
    assert paused_at < video.player.position() < paused_at + 15


def test_play_05_full_screen_keeps_playing(video):
    """Full screen turns to landscape, and the video keeps playing."""
    full_screen = video.player.enter_full_screen()
    assert full_screen.is_landscape()
    full_screen.show_controls()
    first = full_screen.position()
    assert full_screen.controls_hide()
    full_screen.show_controls()
    assert full_screen.position() > first


def test_play_06_leaving_full_screen_keeps_playing(video):
    """Leaving full screen returns to the video page, and the video keeps playing."""
    player = video.player.enter_full_screen().leave()
    assert player.advances()


def test_play_07_full_screen_controls_hide(video):
    """The full-screen controls disappear after a few seconds without a touch."""
    full_screen = video.player.enter_full_screen()
    full_screen.show_controls()
    assert full_screen.controls_hide()


def test_play_08_returning_from_the_background(video):
    """After 3 seconds in the background, the same video shows at about the same position."""
    video.player.seek_to(0.5)
    assert video.player.advances()
    title, before = video.player.title_and_description(), video.player.position()
    video.player.driver.background_app(3)
    assert video.player.title_and_description() == title
    assert video.player.position() == pytest.approx(before, abs=15)
