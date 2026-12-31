"""Settings, all read from environment variables. See README.md."""
import os
import shutil
import subprocess
from pathlib import Path

from appium.options.android import UiAutomator2Options
from appium.options.ios import XCUITestOptions

ANDROID_HOME = os.getenv("ANDROID_HOME", str(Path.home() / "Library/Android/sdk"))
ANDROID_PACKAGE = os.getenv("ANDROID_PACKAGE", "com.dailymotion.internal_alpha")
IOS_BUNDLE_ID = os.getenv("IOS_BUNDLE_ID", "com.dailymotion.dailymotion-alpha")
# iOS lets launch arguments override an app's settings: English texts, and the login inside the app.
IOS_LAUNCH_ARGUMENTS = ["-AppleLanguages", "(en)", "-AppleLocale", "en_US", "-ab_2504_web_login", "0"]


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


def set_app_flag(package, name, value):
    """Sets a local A/B test override in the app's own settings. The app must be closed.

    Needs root, which emulators without the Play Store allow. False on other devices.
    """
    if adb("shell", "id", "-u") != "0":
        return False
    folder = f"/data/data/{package}/shared_prefs"
    file = f"{folder}/{package}_preferences.xml"
    entry = f'<boolean name="KEY_{name}_IS_ENABLE" value="{str(value).lower()}" />'
    owner = adb("shell", "stat", "-c", "%U:%G", f"/data/data/{package}")
    adb("shell", f"""mkdir -p {folder}
        [ -f {file} ] || echo '<map></map>' > {file}
        sed -i -e '/KEY_{name}_IS_ENABLE/d' -e 's#</map>#\\n{entry}\\n</map>#' {file}
        chown {owner} {folder} {file}; chmod 771 {folder}; chmod 660 {file}; restorecon -R {folder}""")
    return True


def use_root_if_possible():
    """Must run before the Appium session starts, because it restarts the connection to the device."""
    if adb("shell", "id", "-u") != "0" and adb("shell", "getprop", "ro.debuggable") == "1":
        adb("root")
        adb("wait-for-device")


def _build_path(variable):
    value = os.getenv(variable)
    if not value:
        return None
    path = Path(value).expanduser().resolve()
    if not path.exists():
        raise SetupError(f"{variable} points to a missing file: {path}")
    return str(path)


def android_options():
    use_root_if_possible()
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
    if os.getenv("IOS_UDID"):
        options.udid = os.environ["IOS_UDID"]
    else:
        options.device_name = os.getenv("IOS_DEVICE", "iPhone 17")
    team = os.getenv("IOS_TEAM_ID")
    if team:
        # A real iPhone only runs Appium's helper app if it is signed by an Apple developer team.
        # tools/install_ios_helper.sh puts it on the phone. Using that copy also stops Appium from
        # removing it, which would make the iPhone forget that the team is trusted.
        options.set_capability("appium:usePreinstalledWDA", True)
        options.set_capability("appium:updatedWDABundleId", f"wda.{team.lower()}.runner")
    app = _build_path("IOS_APP")
    if app:
        options.app = app
    else:
        options.bundle_id = IOS_BUNDLE_ID
        options.no_reset = True
    options.process_arguments = {"args": IOS_LAUNCH_ARGUMENTS}
    return options
