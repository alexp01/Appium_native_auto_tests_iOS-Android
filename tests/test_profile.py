"""Scenarios: specs/profile.md"""
import pytest


@pytest.fixture
def profile(home):
    return home.open_profile()


def test_profile_01_shows_my_profile(profile, account):
    """The user's own profile shows a name, and settings shows the account's email."""
    assert profile.name()
    assert profile.open_settings().account_email() == account.email


def test_profile_02_open_settings(profile, account):
    """Settings opens from the profile and shows an account email."""
    assert profile.open_settings().account_email()


def test_profile_03_back_from_settings(profile):
    """Going back from settings returns to the same profile."""
    name = profile.name()
    assert profile.open_settings().go_back().name() == name


def test_profile_04_discarded_edit_changes_nothing(profile):
    """Discarding a changed name leaves the original name on the profile."""
    name = profile.name()
    edit = profile.edit()
    edit.change_name("Not saved")
    assert edit.name() == "Not saved"
    assert edit.discard().name() == name
