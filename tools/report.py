"""Builds an Allure report from allure-results/ in its own dated folder. Runs after every test run.

Also works by hand: .venv/bin/python tools/report.py
"""
import subprocess
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "allure-results"
REPORTS = ROOT / "allure-report"
ALLURE = "allure@3.34.1"  # downloaded by npx on first use


def build_report():
    """Returns the report's page, or None with the reason printed."""
    if not any(RESULTS.glob("*-result.json")):
        return None
    now = datetime.now()
    folder = REPORTS / now.strftime("%Y-%m-%d_%H-%M-%S")
    command = ["npx", "-y", ALLURE, "awesome", "--single-file",
               "--name", f"Dailymotion Android {now:%Y-%m-%d %H:%M}",
               "--output", str(folder), str(RESULTS)]
    try:
        done = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as error:
        print(f"No Allure report: {error}")
        return None
    page = folder / "index.html"
    if done.returncode != 0 or not page.exists():
        print(f"No Allure report: {(done.stderr or done.stdout).strip()[-500:]}")
        return None
    latest = REPORTS / "latest"
    latest.unlink(missing_ok=True)
    latest.symlink_to(folder.name)
    return page


if __name__ == "__main__":
    print(build_report() or "No report was made.")
