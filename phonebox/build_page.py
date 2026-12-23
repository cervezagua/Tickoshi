#!/usr/bin/env python3
"""Builds tickoshi-page.json, the file PhoneBox imports, from tickoshi.html, and
tickoshi-setup.html, the page of buttons that changes its settings, from setup.html.

    python3 phonebox/build_page.py

Needs nothing but Python. font.woff2 is a subset of DejaVu Sans Bold (see
FONT-LICENSE.txt), carried inside the page so it looks the same on every phone.
"""
import base64, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
font = base64.b64encode((HERE / "font.woff2").read_bytes()).decode()
html = (HERE / "tickoshi.html").read_text(encoding="utf-8")
assert html.count("/*FONT*/") == 1
html = html.replace("/*FONT*/", "@font-face { font-family: TickoshiFace; font-weight: 700; "
                    f"src: url(data:font/woff2;base64,{font}) format('woff2'); }}")

options = {"html": html, "url": "", "transparent": True, "swipe": True, "spectrum": False}
page = {
    "id": "tickoshi", "title": "Tickoshi", "icon": "\u20bf", "enabled": True, "upright": True,
    # The Command widget has PhoneBox fetch what the phone can't: the headlines, and Fear & Greed for old Android. It runs
    # while the page is on screen and lies behind the ticker, which covers it. First in the list, so it is drawn first.
    "widgets": [{"id": "tickoshi-fetch", "type": "command", "x": 5, "y": 2, "w": 2, "h": 1,
                 "upright": {"x": 2, "y": 5, "w": 2, "h": 1},
                 "options": {"title": "Tickoshi", "interval": 600,
                             "command": (HERE / "fetch.ps1").read_text(encoding="utf-8").strip(),
                             "commandUnix": (HERE / "fetch.sh").read_text(encoding="utf-8").strip()}},
                {"id": "tickoshi", "type": "html", "x": 0, "y": 0, "w": 12, "h": 6,
                 "upright": {"x": 0, "y": 0, "w": 6, "h": 12}, "options": options}],
}
export = {"phonebox": "pages", "version": 1, "pages": [page]}
setup = (HERE / "setup.html").read_text(encoding="utf-8")
assert setup.count("/*PAGE*/") == 1
# inside a <script> tag: no "<" may appear, or the page's own </script> would end it
carried = json.dumps(export, ensure_ascii=False).replace("<", "\\u003c")

for name, text in (("tickoshi-page.json", json.dumps(export, ensure_ascii=False, indent=1) + "\n"),
                   ("tickoshi-setup.html", setup.replace("/*PAGE*/", carried))):
    (HERE / name).write_bytes(text.encode("utf-8"))  # not write_text: on Windows it would change the line endings
    print(f"{name}: {(HERE / name).stat().st_size / 1024:.0f} KB")
