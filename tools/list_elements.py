"""Prints the IDs and labels on the Android screen that is open now, to use as locators."""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config import adb  # noqa: E402

output = adb("exec-out", "uiautomator", "dump", "/dev/tty")
match = re.search(r"<\?xml.*</hierarchy>", output, re.S)
if not match:
    sys.exit(f"Could not read the screen: {output}")
for node in ET.fromstring(match.group()).iter("node"):
    a = node.attrib
    if a["resource-id"] or a["text"] or a["content-desc"]:
        print(f'{a["class"].split(".")[-1]:<18} id={a["resource-id"]!r} text={a["text"]!r} label={a["content-desc"]!r}')
