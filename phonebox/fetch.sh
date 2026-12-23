to=http://127.0.0.1:8765/api/push; got=0
f=$(curl -fsS -m 3 'https://api.alternative.me/fng/?limit=1') && printf '%s' "$f" | curl -fsS -m 2 --noproxy '*' -o /dev/null -H 'Content-Type: application/json' --data-binary @- "$to/tickoshi-fng?ttl=172800" && got=1
feed() {
  curl -fsSL -m 4 -A 'Mozilla/5.0 (compatible; Tickoshi)' "$1" | tr '\n\r\t' '   ' | awk -v only="$2" '
    function tag(s, k,  p, q) { p = index(s, "<" k ">"); if (!p) return ""; s = substr(s, p + length(k) + 2); q = index(s, "</" k ">"); return substr(s, 1, q - 1) }
    { n = split($0, a, /<item[ >]/); for (i = 2; i <= n; i++) print tag(a[i], "title") "\t" tag(a[i], "pubDate") "\t" only }'
}
n=$(feed https://bitcoinmagazine.com/feed; feed https://cointelegraph.com/rss/tag/bitcoin; feed https://www.coindesk.com/arc/outboundfeeds/rss/ bitcoin)
[ -n "$n" ] && printf '%s' "$n" | curl -fsS -m 2 --noproxy '*' -o /dev/null -H 'Content-Type: text/plain; charset=utf-8' --data-binary @- "$to/tickoshi-news?ttl=21600"
echo "Fear & Greed: $got, headlines: $(printf '%s' "$n" | grep -c .)"
