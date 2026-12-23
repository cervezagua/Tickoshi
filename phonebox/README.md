# Tickoshi for PhoneBox

Tickoshi as a full page on a phone running [PhoneBox](https://github.com/ersinkoc/phonebox): the same cards, colours,
split-flap digits and flashes as the desktop widget, sideways or upright.

![Tickoshi as a PhoneBox page](screenshot.png)

## Install

1. In PhoneBox's settings (<http://127.0.0.1:8765>), open **Pages**, click **Import** and choose `tickoshi-page.json`.
2. PhoneBox says the file contains custom HTML: click **OK** to keep it.
3. When it asks about replacing your pages, click **Cancel** to add Tickoshi after them. **OK replaces all your pages.**
4. Click **Save**.

The phone needs its own internet connection.

## Settings

Select the widget on the Tickoshi page. Its HTML has a `SETTINGS` block near the top, after the long font line:
currency, border colour, finish, which tiles to show and in what order, the price interval and the two flashes.

## News (optional)

The news sites don't let a web page read their feeds, so a small script on the computer does it. The NEWS row appears
once the first headlines arrive. It needs Python 3.10+ and no packages:

```bash
python3 tickoshi_news.py
```

It sends new headlines every 10 minutes for as long as it runs; `--once` sends one round, for cron or Task Scheduler.
Use `--port` if PhoneBox isn't on port 8765.

## What it contacts

| Who | Host | For |
|---|---|---|
| Phone | `api.coingecko.com` | Price, 24h change, chart, all-time high |
| Phone | `mempool.space` | Fees, blocks, difficulty, hashrate, mempool, and the price when CoinGecko fails (not TRY or RUB) |
| Phone | `api.alternative.me` | Fear & Greed |
| Computer, only with the news script | `bitcoinmagazine.com`, `www.coindesk.com`, `cointelegraph.com` | Headlines |

Nothing is requested while another page is on screen.

## Changing it

Edit `tickoshi.html`, then run `python3 build_page.py` to rebuild `tickoshi-page.json`. The page carries a subset of
DejaVu Sans Bold ([licence](FONT-LICENSE.txt)).
