"""Rebuild the sprite and manifest from a pinned set of Fluent UI System Icons."""

from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import quote
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parent
PROJECT = "https://github.com/microsoft/fluentui-system-icons"
REVISION = "6c2c9075cf8952ef48369b2475233b6e9761efed"
SIZE = 24
COLUMNS = 10
ICON_NAMES = (
    "Caret Up", "Caret Left", "Chevron Left", "Caret Right", "Checkmark",
    "Chevron Down", "Dismiss", "Code", "Chevron Up", "Clock",
    "Chevron Right", "Calendar", "Folder", "Cloud", "Chat",
    "Open", "Settings", "Document", "Navigation", "Location",
    "Heart", "Home", "Globe", "More Horizontal", "Pause",
    "Person", "Image", "Mail", "Pin", "Bookmark",
    "Call", "Search", "Play", "Arrow Clockwise", "Zoom Out",
    "Zoom In", "Video", "Star", "Phone", "Stop",
    "Speaker 2", "Weather Sunny", "Tablet", "Weather Moon", "Music Note 1",
    "Headphones", "Apps", "Arrow Down", "Arrow Left", "Arrow Up",
    "Arrow Right", "Prohibited", "Camera", "Caret Down",
)
NAMESPACE = "http://www.w3.org/2000/svg"
ET.register_namespace("", NAMESPACE)


def fetch(url):
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8")


def load_icon(source):
    svg = ET.fromstring(fetch(
        f"https://raw.githubusercontent.com/microsoft/fluentui-system-icons/{REVISION}/{source}"
    ))
    if svg.get("viewBox") != f"0 0 {SIZE} {SIZE}":
        raise ValueError(f"Unexpected icon dimensions: {source}")
    if not len(svg) or any(element.tag != f"{{{NAMESPACE}}}path" for element in svg):
        raise ValueError(f"Unexpected icon content: {source}")
    if set(svg.attrib) - {"width", "height", "viewBox", "fill"}:
        raise ValueError(f"Unexpected SVG attributes: {source}")
    if svg.get("fill") not in (None, "none", "#212121"):
        raise ValueError(f"Unexpected SVG fill: {source}")
    for path in svg:
        if not path.get("d") or set(path.attrib) - {"d", "fill", "fill-rule", "clip-rule"}:
            raise ValueError(f"Unexpected path attributes: {source}")
        if path.get("fill", svg.get("fill")) != "#212121":
            raise ValueError(f"Expected a monochrome primary fill: {source}")
        path.attrib.pop("fill", None)
    return list(svg)


def translate_path(data, x, y):
    offsets = {
        "M": (x, y), "L": (x, y), "H": (x,), "V": (y,),
        "C": (x, y) * 3, "S": (x, y) * 2,
        "Q": (x, y) * 2, "T": (x, y),
        "A": (0, 0, 0, 0, 0, x, y), "Z": (),
    }
    result = []
    for index, (command, arguments) in enumerate(re.findall(
        r"([MmLlHhVvCcSsQqTtAaZz])([^MmLlHhVvCcSsQqTtAaZz]*)", data
    )):
        if command.islower() and not (index == 0 and command == "m"):
            result.append(command + arguments)
            continue
        values = re.findall(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?", arguments)
        for position, value in enumerate(values):
            # Only the first pair of an initial relative moveto is absolute.
            if command == "m" and position >= 2:
                break
            offset = offsets[command.upper()][position % len(offsets[command.upper()])]
            if offset:
                number = format(Decimal(value) + offset, "f")
                values[position] = number.rstrip("0").rstrip(".") if "." in number else number
        result.append(command + " ".join(values))
    return "".join(result)


def main():
    sources = []
    for name in ICON_NAMES:
        slug = name.lower().replace(" ", "_")
        sources.append(f"assets/{quote(name, safe='')}/SVG/ic_fluent_{slug}_{SIZE}_filled.svg")
    notice = (ROOT / "NOTICE.txt").read_text(encoding="utf-8").strip()
    if "--" in notice:
        raise ValueError("The notice cannot contain '--' inside an SVG comment")

    with ThreadPoolExecutor(max_workers=4) as executor:
        drawings = list(executor.map(load_icon, sources))

    icons = []
    sprite_paths = []
    for index, (name, source, paths) in enumerate(zip(ICON_NAMES, sources, drawings)):
        icons.append({
            "index": index,
            "name": name,
            "source": f"{PROJECT}/blob/{REVISION}/{source}",
        })
        for path in paths:
            path.set("d", translate_path(path.get("d"), index % COLUMNS * SIZE, index // COLUMNS * SIZE))
            sprite_paths.append("    " + ET.tostring(path, encoding="unicode").replace(f' xmlns="{NAMESPACE}"', ""))

    rows = (len(icons) + COLUMNS - 1) // COLUMNS
    width, height = COLUMNS * SIZE, rows * SIZE
    maximum = len(icons) - 1
    svg = f'''<svg xmlns="{NAMESPACE}" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <!--
{notice}
  -->
  <title>Fluent UI System Icons sprite sheet</title>
  <desc>{len(icons)} filled icons by Microsoft Corporation, MIT licensed. Source: {escape(PROJECT)}
    Revision: {REVISION}.
    Ten columns of {SIZE}-unit cells. Pass --icon-index (0 through {maximum}) via CSS Linked Parameters.
    The default view shows the full sheet. Use #icon for a single icon. See NOTICE.txt for attribution.</desc>
  <view id="sheet" viewBox="0 0 {width} {height}"/>
  <view id="icon" viewBox="0 0 {SIZE} {SIZE}"/>
  <style>
    :root {{
      --icon-index: clamp(0, round(down, env(--icon-index, 0), 1), {maximum});
      --column: mod(var(--icon-index), {COLUMNS});
      --row: round(down, calc(var(--icon-index) / {COLUMNS}), 1);
      overflow: hidden;
    }}
    #icons {{
      fill: env(--icon-color, #172554);
      transform: translate(
        calc(var(--column) * -{SIZE}px),
        calc(var(--row) * -{SIZE}px)
      );
    }}
  </style>
  <g id="icons">
{chr(10).join(sprite_paths)}
  </g>
</svg>
'''
    (ROOT / "sprite.svg").write_text(svg, encoding="utf-8", newline="\n")
    (ROOT / "icons.js").write_text("const icons = " + json.dumps(icons, indent=2) + ";\n", encoding="utf-8", newline="\n")
    print(f"Built {len(icons)} Fluent icons in a {COLUMNS} by {rows} sheet.")


if __name__ == "__main__":
    main()
