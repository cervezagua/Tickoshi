#!/usr/bin/env python3
"""Sends Bitcoin data and headlines to the Tickoshi page in PhoneBox.

Run it on the computer when
  - the phone has no internet of its own (USB only): the page then takes its
    prices and network figures from here;
  - you want the NEWS row: the news sites don't let a web page read their feeds.

    python3 tickoshi_feed.py                  # until stopped
    python3 tickoshi_feed.py --currency EUR   # the page's currency, if not USD
    python3 tickoshi_feed.py --once           # one round, then exit

Needs Python 3.10+ and no packages. It reads the public services below and
talks to PhoneBox on this computer (127.0.0.1) only.
"""
import argparse, datetime, html, json, os, re, ssl, sys, time, urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

# (name, url, bitcoin_only): the same feeds as Tickoshi.py
FEEDS = [
    ("Bitcoin Magazine", "https://bitcoinmagazine.com/feed", False),
    ("CoinDesk", "https://www.coindesk.com/arc/outboundfeeds/rss/", True),
    ("Cointelegraph", "https://cointelegraph.com/rss/tag/bitcoin", False),
]
MAX_ITEMS, TITLE_MAX = 15, 110
NEWS_EVERY_S, RETRY_S, ROUND_S = 600, 60, 60
NEWS_TTL_S = 6 * 3600   # PhoneBox drops what it was sent when this script stops
DATA_TTL_S = 15 * 60
AGENT = {"User-Agent": "Mozilla/5.0 (compatible; Tickoshi/1.4)"}


def trim_market(rows):
    row = rows[0]
    if not row["current_price"] > 0:
        raise ValueError("no quote")
    out = {k: row.get(k) for k in ("current_price", "price_change_percentage_24h", "ath_change_percentage")}
    out["sparkline_in_7d"] = {"price": ((row.get("sparkline_in_7d") or {}).get("price") or [])[-24:]}
    return [out]


def sources(currency):
    """[(url, seconds between reads, trim)]. The addresses are the ones tickoshi.html asks for, to the letter:
    the page looks an answer up by its address."""
    mempool = "https://mempool.space/api/"
    same = lambda d: d
    return [
        ("https://api.coingecko.com/api/v3/coins/markets?ids=bitcoin&sparkline=true&vs_currency=" + currency.lower(),
         120, trim_market),
        (mempool + "v1/prices", 300, same),
        (mempool + "v1/fees/precise", 60, same),
        (mempool + "mempool", 60, lambda d: {"vsize": d["vsize"]}),
        (mempool + "v1/difficulty-adjustment", 60, same),
        (mempool + "v1/blocks", 60, lambda d: [{"height": d[0]["height"], "timestamp": d[0]["timestamp"]}]),
        (mempool + "v1/mining/hashrate/3d", 600, lambda d: {"currentHashrate": d["currentHashrate"]}),
        ("https://api.alternative.me/fng/?limit=1", 3600, lambda d: {"data": d["data"][:1]}),
    ]


def tls_context():
    """Python on a Mac can start with no root certificates, and every read would then fail (see Tickoshi.py)."""
    ctx = ssl.create_default_context()
    if sys.platform == "darwin" and not ctx.cert_store_stats()["x509_ca"]:
        try:
            import certifi
            ctx.load_verify_locations(certifi.where())
        except ImportError:
            if os.path.exists("/etc/ssl/cert.pem"):   # comes with macOS
                ctx.load_verify_locations("/etc/ssl/cert.pem")
    return ctx


TLS = tls_context()


def read(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=10, context=TLS) as r:
        return r.read(2_000_000)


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
            found += parse(read(url), bitcoin_only)
        except Exception as e:
            print(f"{name}: {type(e).__name__}: {e}", file=sys.stderr)
    items = {}
    for _, title in sorted(found, key=lambda it: it[0], reverse=True):
        items.setdefault(title.lower(), title)
    return list(items.values())[:MAX_ITEMS]


def send(key, value, ttl, port):
    req = urllib.request.Request(f"http://127.0.0.1:{port}/api/push/{key}?ttl={ttl}",
                                 data=json.dumps(value).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    # straight to this computer, whatever proxy the system uses for the web
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=5) as r:
        r.read()


def main():
    ap = argparse.ArgumentParser(description="Send Bitcoin data and headlines to the Tickoshi page in PhoneBox.")
    ap.add_argument("--currency", default="USD", type=str.upper, choices=["USD", "TRY", "EUR", "GBP", "JPY", "RUB"],
                    help="the currency set in the page (default USD)")
    ap.add_argument("--once", action="store_true", help="one round, then exit")
    ap.add_argument("--port", type=int, default=8765, help="PhoneBox's local port (default 8765)")
    args = ap.parse_args()
    feeds, answers, due = sources(args.currency), {}, {}
    news, news_due = [], 0.0
    while True:
        now = time.time()
        for url, every, trim in feeds:
            if now < due.get(url, 0):
                continue
            try:
                answers[url] = (now, trim(json.loads(read(url))))
                due[url] = now + every - 5
            except Exception as e:  # one service being down must not hold up the others
                due[url] = now + RETRY_S - 5
                print(f"{url.split('/')[2]}: {type(e).__name__}: {e}", file=sys.stderr)
        # an answer that could not be renewed is let go rather than shown as current
        good = {u: answers[u][1] for u, every, _ in feeds if u in answers and now - answers[u][0] < every + 1800}
        if now >= news_due:
            latest = headlines()
            news = latest or news
            news_due = now + (NEWS_EVERY_S if latest else RETRY_S) - 5
        ok = bool(good)
        try:
            if good:
                send("tickoshi-data", {"responses": good}, DATA_TTL_S, args.port)
            if news:
                send("tickoshi-news", {"items": news}, NEWS_TTL_S, args.port)
            print(time.strftime("%H:%M:%S"), f"sent {len(good)} of {len(feeds)} readings, {len(news)} headlines", flush=True)
        except Exception as e:
            ok = False
            print(f"PhoneBox on port {args.port}: {type(e).__name__}: {e}", file=sys.stderr)
        if args.once:
            return 0 if ok else 1
        time.sleep(ROUND_S)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        pass
