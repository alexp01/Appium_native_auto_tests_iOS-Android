"""Scenarios: specs/search.md"""
import pytest

NO_MATCH = "qzxwvkjh93847qpz"


@pytest.fixture
def search(home):
    return home.open_search()


def starts_with(shown, title):
    """Whether the video page shows this title. It may add the description, or cut the line off with "..."."""
    shown, title = " ".join(shown.split()), " ".join(title.split())
    if shown.endswith("..."):
        shown = shown[:-3].strip()
        return len(shown) > 10 and (title.startswith(shown) or shown.startswith(title))
    return shown.startswith(title)


def test_search_01_common_term_shows_videos(search):
    """Searching for "music" shows at least one video with a title."""
    search.search("music")
    assert search.first_video().title


def test_search_02_result_opens_the_same_video(search):
    """Opening the first result shows a video page with the same title."""
    # iOS: the video page cuts long titles off with "...", which starts_with allows for.
    search.search("music")
    expected = search.first_video().title
    assert starts_with(search.open_first_video().title_and_description(), expected)


def test_search_03_no_match_shows_a_message(search):
    """Searching for a random string shows a "nothing found" message and no video."""
    search.search(NO_MATCH)
    assert search.says_nothing_found()
    assert not search.shows_a_video_now()


def test_search_04_clear_empties_the_field(search):
    """Clearing the search empties the field."""
    search.enter("music")
    assert search.term() == "music"
    search.clear()
    assert search.term() == ""


def test_search_05_back_returns_to_the_results(search):
    """Going back from a video shows the same search term and first result."""
    search.search("music")
    expected = search.first_video()
    search.open_first_video().go_back()
    assert search.term() == "music"
    assert search.first_video() == expected


def test_search_06_accents_and_symbols(search):
    """A search with accents and symbols gets results or the no-match message, and keeps the term."""
    search.search("été & café")
    assert search.has_answered()
    assert search.term() == "été & café"
