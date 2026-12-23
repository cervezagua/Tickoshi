#!/usr/bin/env python3
"""Sends Bitcoin headlines to the Tickoshi page in PhoneBox.

The news sites don't let a web page read their feeds, so the computer reads
them and hands the headlines to PhoneBox, which passes them to the phone. The
page shows its NEWS row once the first ones arrive.

    python3 tickoshi_news.py            # every 10 minutes, until stopped
    python3 tickoshi_news.py --once     # one round, for cron or Task Scheduler

Needs Python 3.10+ and no packages. It reads the three feeds below and talks
to PhoneBox on this computer (127.0.0.1) only.
"""
import argparse, datetime, html, json, re, sys, time, urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

# (name, url, bitcoin_only): the same feeds as Tickoshi.py
FEEDS = [
    ("Bitcoin Magazine", "https://bitcoinmagazine.com/feed", False),
    ("CoinDesk", "https://www.coindesk.com/arc/outboundfeeds/rss/", True),
    ("Cointelegraph", "https://cointelegraph.com/rss/tag/bitcoin", False),
]
MAX_ITEMS, TITLE_MAX = 15, 110
EVERY_S, RETRY_S = 600, 60
TTL_S = 6 * 3600        # PhoneBox drops the headlines when this script stops
AGENT = {"User-Agent": "Mozilla/5.0 (compatible; Tickoshi/1.4)"}


def local(tag):
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def when(text):
    text = (text or "").strip()
    try:
        return parsedate_to_datetime(text).timestamp()
    except Exception:
        pass
    try:
        dt = datetime.datetime.fromisoformat(text.replace("Z", "+00:00"))
        return (dt if dt.tzinfo else dt.replace(tzinfo=datetime.timezone.utc)).timestamp()
    except Exception:
        return 0.0


def parse(raw, bitcoin_only):
    """[(unix_time, title)] from RSS 2.0 or Atom bytes."""
    out = []
    for el in ET.fromstring(raw).iter():
        if local(el.tag) not in ("item", "entry"):
            continue
        title, at = "", ""
        for ch in el:
            name = local(ch.tag)
            if name == "title" and not title:
                title = "".join(ch.itertext())
            elif name in ("pubDate", "published", "updated", "date") and not at:
                at = ch.text or ""
        title = " ".join(html.unescape(re.sub(r"<[^>]+>", "", title)).split())
        if len(title) > TITLE_MAX:
            title = title[:TITLE_MAX - 1].rstrip() + "\u2026"
        if title and not (bitcoin_only and not re.search(r"\b(bitcoin|btc)\b", title, re.I)):
            out.append((when(at), title))
    return out


def headlines():
    """Newest first, without repeats. One feed being down must not empty the ticker."""
    found = []
    for name, url, bitcoin_only in FEEDS:
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=10) as r:
                found += parse(r.read(2_000_000), bitcoin_only)
        except Exception as e:
            print(f"{name}: {type(e).__name__}: {e}", file=sys.stderr)
    items = {}
    for _, title in sorted(found, key=lambda it: it[0], reverse=True):
        items.setdefault(title.lower(), title)
    return list(items.values())[:MAX_ITEMS]


def send(items, port):
    req = urllib.request.Request(f"http://127.0.0.1:{port}/api/push/tickoshi-news?ttl={TTL_S}",
                                 data=json.dumps({"items": items}).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    # straight to this computer, whatever proxy the system uses for the web
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=5) as r:
        r.read()


def main():
    ap = argparse.ArgumentParser(description="Send Bitcoin headlines to the Tickoshi page in PhoneBox.")
    ap.add_argument("--once", action="store_true", help="one round, then exit")
    ap.add_argument("--port", type=int, default=8765, help="PhoneBox's local port (default 8765)")
    args = ap.parse_args()
    while True:
        ok = False
        items = headlines()
        if items:
            try:
                send(items, args.port)
                ok = True
                print(f"sent {len(items)} headlines")
            except Exception as e:
                print(f"PhoneBox on port {args.port}: {type(e).__name__}: {e}", file=sys.stderr)
        if args.once:
            return 0 if ok else 1
        time.sleep(EVERY_S if ok else RETRY_S)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        pass
