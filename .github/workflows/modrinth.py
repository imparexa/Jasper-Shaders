"""Refresh published edition links without changing source versions."""
import json
import re
from pathlib import Path
from urllib.request import Request, urlopen

PROJECT = "8gcPgAgn"
BASE = "https://modrinth.com/shader/jasper-shaders/version/"
# The original 1.6.0 uploads have GitHub mirrors. Reuploads get new IDs.
MIRROR = "https://github.com/imparexa/Jasper-Shaders/releases/download/v1.6.0/"
MIRRORS = {
    "aEBSCaNy": MIRROR + "Jasper-Shaders-v1.6.0-Iris.zip",
    "QyaDJybS": MIRROR + "Jasper-Shaders-v1.6.0-macOS.zip",
}
VERSION = r"[0-9]+\.[0-9]+\.[0-9]+"


def number(value):
    return tuple(map(int, value.split(".")))


def replace_block(text, key, content):
    start, end = f"<!-- {key}:start -->", f"<!-- {key}:end -->"
    if text.count(start) != 1 or text.count(end) != 1:
        raise ValueError(f"Check README markers for {key}")
    before, rest = text.split(start)
    _, after = rest.split(end)
    return before + start + "\n" + content + "\n" + end + after


def release_order(pair):
    version, item = pair
    return number(version), item["date_published"], item["id"]


def update(text, versions):
    original = text
    latest = {}
    for item in versions:
        if (item["project_id"] != PROJECT or item["status"] != "listed"
                or item["version_type"] != "release"):
            continue
        if not re.fullmatch(r"[a-zA-Z0-9]+", item["id"]):
            raise ValueError("Invalid version ID")
        title = item["name"] + " " + item["version_number"]
        match = re.search(VERSION, title)
        if not match:
            continue
        if "optifine" in item["loaders"]:
            edition = "OptiFine"
        elif "iris" in item["loaders"]:
            edition = "macOS" if re.search(r"mac", title, re.I) else "Iris"
        else:
            continue
        version = match.group()
        if edition not in latest or release_order((version, item)) > release_order(latest[edition]):
            latest[edition] = (version, item)

    if not latest:
        return original, ""
    # Rebuild each target from the listed releases, even after a rollback
    # or a replacement with the same version number.
    for edition in ("Iris", "macOS", "OptiFine"):
        unavailable = f"{edition} unavailable"
        target = unavailable
        if edition in latest:
            version, item = latest[edition]
            url = MIRRORS.get(item["id"], BASE + item["id"])
            target = f"[{edition} v{version} ↗]({url})"
        pattern = rf"(?<=\| )(?:\[{edition} v{VERSION} ↗\]\([^)]+\)|{unavailable})(?= \|)"
        text, count = re.subn(pattern, lambda _: target, text)
        if count != 1:
            raise ValueError(f"Check download link for {edition}")

    heading = "## Download Jasper Shaders "
    current, item = max(latest.values(), key=release_order)
    text, count = re.subn(heading + VERSION, heading + current, text)
    if count != 1:
        raise ValueError("Check download heading")
    badge = (f'  <a href="{BASE}{item["id"]}"><img alt="Latest Modrinth release" '
             f'src="https://img.shields.io/badge/Release-v{current}-bc53a3?logo=github"></a>')
    text = replace_block(text, "release-badge", badge)
    platforms = [label for edition, label in (("Iris", "Windows"), ("macOS", "MacOS"))
                 if edition in latest and latest[edition][0] == current]
    summary = f"Jasper Shaders {current}"
    if platforms:
        summary += " for Iris on " + " and ".join(platforms)
    text = replace_block(text, "release-notes", summary + ".")
    return text, current if text != original else ""


def refresh_labels(version):
    if not re.fullmatch(VERSION, version):
        raise ValueError("Invalid version")
    for filename in (".github/modrinth.md", "config/README.md", "docs/DEVELOPMENT.md",
                     "shaders/README.md", ".gitattributes", ".gitignore", "LICENSE"):
        path = Path(filename)
        label = "Latest Modrinth release: "
        original = path.read_bytes().decode("utf-8")
        updated, count = re.subn(label + VERSION, label + version, original)
        if count != 1:
            raise ValueError(f"Check the release label in {filename}")
        if updated != original:
            path.write_bytes(updated.encode("utf-8"))


if __name__ == "__main__":
    request = Request(f"https://api.modrinth.com/v2/project/{PROJECT}/version",
                      headers={"User-Agent": "imparexa/Jasper-Shaders/1.0 (GitHub Actions)"})
    with urlopen(request, timeout=30) as response:
        releases = json.load(response)
    path = Path("README.md")
    result, message = update(path.read_text(encoding="utf-8"), releases)
    if message:
        refresh_labels(message)
        path.write_bytes(result.encode("utf-8"))
        print(message)
