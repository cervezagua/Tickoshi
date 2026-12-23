# Tickoshi for PhoneBox: a Bitcoin clock on an old Android phone

[Tickoshi](../README.md), the Bitcoin price ticker, as a full page on a phone running [PhoneBox](https://github.com/ersinkoc/phonebox): the same cards, colours,
split-flap digits and flashes as the desktop widget, sideways or upright.

![Tickoshi as a PhoneBox page: Bitcoin price, mempool fees, news, chart and block height](screenshot.png)

## Install

1. In PhoneBox's settings (<http://127.0.0.1:8765>), open **Pages**, click **Import** and choose `tickoshi-page.json`.
2. PhoneBox says the file contains widgets that run code: a command and custom HTML. Click **OK** to keep them.
3. When it asks about replacing your pages, click **Cancel** to add Tickoshi after them. **OK replaces all your pages.**
4. Click **Save**.

The page reads its data over the phone's own internet connection. A phone that is only on USB has none: turn on its
Wi-Fi.

On Android older than 7.1.1 the phone doesn't trust the certificates of CoinGecko and alternative.me. The price, chart,
24h change and all-time high then come from mempool.space (USD, EUR, GBP and JPY), and F&G comes through the computer.

## Updating

Import the new `tickoshi-page.json` as above, then delete the old Tickoshi page. Choices made with `tickoshi-setup.html`
have to be made again.

## Headlines and Fear & Greed

A web page isn't allowed to read the news sites, so PhoneBox fetches the headlines on the computer, with Fear & Greed
as a backup for old phones. A small Command widget on the same page does it: it lies behind the ticker, runs every
10 minutes while the page is on screen, and passes the result to the page through PhoneBox. There is nothing to install
or keep running. The NEWS row appears once the first headlines arrive.

The command is `fetch.ps1` on Windows and `fetch.sh` on macOS and Linux. It expects PhoneBox on its usual port, 8765.
If NEWS or F&G stays empty, move the ticker aside in PhoneBox's page editor: the Command widget shows what it last
fetched, such as `Fear & Greed: 1, headlines: 40`, or the error.

## Settings

Open `tickoshi-setup.html` in a browser on the computer. It has buttons for the currency, colour, finish, tiles, price
interval and flashes, with a preview. Click **Copy for PhoneBox**, then paste over everything in the widget's **HTML**
box in PhoneBox's settings and click **Save**.

The same choices can be edited by hand: the widget's HTML starts with a `SETTINGS` block.

## Phones without internet

Optional: `tickoshi_feed.py` sends the page all of its data through PhoneBox, for a phone that has no internet of its
own. It needs Python 3.10+ and no packages, and has to be left running:

```bash
python3 tickoshi_feed.py
```

Add `--currency EUR` if the page shows something other than USD, and `--port` if PhoneBox isn't on port 8765.

## What it contacts

| Who | Host | For |
|---|---|---|
| Phone | `api.coingecko.com` | Price, 24h change, chart, all-time high |
| Phone | `mempool.space` | Fees, blocks, difficulty, hashrate, mempool, and the price, chart, 24h change and all-time high when CoinGecko fails (not TRY or RUB) |
| Phone | `api.alternative.me` | Fear & Greed |
| Computer | `api.alternative.me` | Fear & Greed |
| Computer | `bitcoinmagazine.com`, `www.coindesk.com`, `cointelegraph.com` | Headlines |
| Computer, only with `tickoshi_feed.py` | All of the above | The same data |

The phone requests nothing while another page is on screen. The computer's command also runs while a neighbouring page is
showing.

## Changing it

Edit `tickoshi.html`, `setup.html` or the `fetch` files, then run `python3 build_page.py` to rebuild `tickoshi-page.json` and
`tickoshi-setup.html`. The page carries a subset of
DejaVu Sans Bold ([licence](FONT-LICENSE.txt)).
