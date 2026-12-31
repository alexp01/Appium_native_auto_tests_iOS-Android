"""Settings, all read from environment variables. See README.md."""
import os
import shutil
import subprocess
from pathlib import Path

from appium.options.android import UiAutomator2Options
from appium.options.ios import XCUITestOptions

ANDROID_HOME = os.getenv("ANDROID_HOME", str(Path.home() / "Library/Android/sdk"))
ANDROID_PACKAGE = os.getenv("ANDROID_PACKAGE", "com.dailymotion.internal_alpha")


class SetupError(Exception):
    """Something outside the tests is missing: a build, a device or a setting."""


def adb(*args):
    exe = shutil.which("adb") or f"{ANDROID_HOME}/platform-tools/adb"
    serial = os.getenv("ANDROID_UDID")
    target = ["-s", serial] if serial else []
    result = subprocess.run([exe, *target, *args], capture_output=True, text=True, timeout=30)
    if result.returncode != 0:
        raise SetupError(f"adb {' '.join(args)} failed: {(result.stderr or result.stdout).strip()}")
    return result.stdout.strip()


def _build_path(variable):
    value = os.getenv(variable)
    if not value:
        return None
    path = Path(value).expanduser().resolve()
    if not path.exists():
        raise SetupError(f"{variable} points to a missing file: {path}")
    return str(path)


def android_options():
    options = UiAutomator2Options()
    options.new_command_timeout = 120
    # Otherwise the notification prompt covers the app on first launch.
    options.auto_grant_permissions = True
    # Appium otherwise waits up to 10 s per step for the screen to be still, which never
    # happens while a video plays. The page classes wait for the elements they need.
    options.set_capability("appium:settings[waitForIdleTimeout]", 0)
    if os.getenv("ANDROID_UDID"):
        options.udid = os.environ["ANDROID_UDID"]
    app = _build_path("ANDROID_APP")
    if app:
        options.app = app
        return options
    # The TV build shares the package name but has no phone launcher icon.
    activity = adb("shell", "cmd", "package", "resolve-activity", "--brief",
                   "-c", "android.intent.category.LAUNCHER", ANDROID_PACKAGE).splitlines()[-1]
    if "/" not in activity:
        raise SetupError(
            f"No phone version of {ANDROID_PACKAGE} on the device (missing, or the TV build). "
            "Set ANDROID_APP to a mobile APK."
        )
    options.app_package = ANDROID_PACKAGE
    options.app_activity = activity.split("/", 1)[1]
    options.no_reset = True
    # Without this, Appium leaves an app that is already running in the background.
    options.set_capability("appium:forceAppLaunch", True)
    return options


def ios_options():
    options = XCUITestOptions()
    options.new_command_timeout = 120
    options.set_capability("appium:forceAppLaunch", True)
    options.device_name = os.getenv("IOS_DEVICE", "iPhone 17")
    if os.getenv("IOS_UDID"):
        options.udid = os.environ["IOS_UDID"]
    app = _build_path("IOS_APP")
    bundle_id = os.getenv("IOS_BUNDLE_ID")
    if app:
        options.app = app
    elif bundle_id:
        options.bundle_id = bundle_id
    else:
        raise SetupError("Set IOS_APP to a simulator build, or IOS_BUNDLE_ID to an installed app.")
    return options
