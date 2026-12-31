"""Refresh published edition links without changing source versions."""
import json
import re
from pathlib import Path
from urllib.request import Request, urlopen

PROJECT = "8gcPgAgn"
BASE = "https://modrinth.com/shader/jasper-shaders/version/"
VERSION = r"[0-9]+\.[0-9]+\.[0-9]+"


def number(value):
    return tuple(map(int, value.split(".")))


def update(text, versions):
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
        if edition not in latest or number(version) > number(latest[edition][0]):
            latest[edition] = (version, BASE + item["id"])

    heading = "## Download Jasper Shaders "
    current = re.search(heading + f"({VERSION})", text)[1]
    changes = []
    for edition, (version, url) in latest.items():
        link = re.search(rf"\[{edition} v({VERSION}) ↗\]\([^)]+\)", text)
        if not link:
            raise ValueError(f"Missing download link for {edition}")
        if number(version) > number(link[1]):
            text = text.replace(link[0], f"[{edition} v{version} ↗]({url})")
            changes.append((number(version), edition, version, url))
    if not changes:
        return text, ""
    _, edition, version, url = max(changes)
    if number(version) > number(current):
        text = text.replace(heading + current, heading + version)
        text, count = re.subn(r"\[Read the release notes\]\([^)]+\)",
                              f"[Read the release notes]({url})", text)
        if count != 1:
            raise ValueError("Check the release notes link")
        return text, version
    return text, current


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
