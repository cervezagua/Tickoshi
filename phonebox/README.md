# Tickoshi for PhoneBox

Tickoshi as a full page on a phone running [PhoneBox](https://github.com/ersinkoc/phonebox): the same cards, colours,
split-flap digits and flashes as the desktop widget, sideways or upright.

![Tickoshi as a PhoneBox page](screenshot.png)

## Install

1. In PhoneBox's settings (<http://127.0.0.1:8765>), open **Pages**, click **Import** and choose `tickoshi-page.json`.
2. PhoneBox says the file contains custom HTML: click **OK** to keep it.
3. When it asks about replacing your pages, click **Cancel** to add Tickoshi after them. **OK replaces all your pages.**
4. Click **Save**.

The page reads its data over the phone's own internet connection. A phone that is only on USB has none: turn on its
Wi-Fi, or run the script below on the computer.

On Android older than 7.1.1 the phone doesn't trust the certificates of CoinGecko and alternative.me. The price, chart,
24h change and all-time high then come from mempool.space (USD, EUR, GBP and JPY), and F&G needs the script below.

## Settings

Select the widget on the Tickoshi page. Its HTML has a `SETTINGS` block near the top, after the long font line:
currency, border colour, finish, which tiles to show and in what order, the price interval and the two flashes.

## The computer script

`tickoshi_feed.py` sends the page its data through PhoneBox, so the phone needs no internet. It also brings the
headlines, which a web page isn't allowed to read by itself; the NEWS row appears once the first ones arrive. It needs
Python 3.10+ and no packages:

```bash
python3 tickoshi_feed.py
```

Leave it running. Add `--currency EUR` if the page shows something other than USD, and `--port` if PhoneBox isn't on
port 8765.

## What it contacts

| Who | Host | For |
|---|---|---|
| Phone | `api.coingecko.com` | Price, 24h change, chart, all-time high |
| Phone | `mempool.space` | Fees, blocks, difficulty, hashrate, mempool, and the price, chart, 24h change and all-time high when CoinGecko fails (not TRY or RUB) |
| Phone | `api.alternative.me` | Fear & Greed |
| Computer, only with the script | The three hosts above | The same data |
| Computer, only with the script | `bitcoinmagazine.com`, `www.coindesk.com`, `cointelegraph.com` | Headlines |

Nothing is requested while another page is on screen.

## Changing it

Edit `tickoshi.html`, then run `python3 build_page.py` to rebuild `tickoshi-page.json`. The page carries a subset of
DejaVu Sans Bold ([licence](FONT-LICENSE.txt)).
