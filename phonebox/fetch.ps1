$to = 'http://127.0.0.1:8765/api/push/'; $got = 0; $rows = @()
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
function Read-Url($url, $sec) {
  $r = Invoke-WebRequest $url -UseBasicParsing -TimeoutSec $sec -UserAgent 'Mozilla/5.0 (compatible; Tickoshi)' -ErrorAction Stop
  [Text.Encoding]::UTF8.GetString($r.RawContentStream.ToArray())
}
function Send-Text($key, $type, $text) {
  $null = Invoke-WebRequest ($to + $key) -UseBasicParsing -TimeoutSec 2 -Method Post -ContentType $type -Body ([Text.Encoding]::UTF8.GetBytes($text)) -ErrorAction Stop
}
try { Send-Text 'tickoshi-fng?ttl=172800' 'application/json' (Read-Url 'https://api.alternative.me/fng/?limit=1' 3); $got = 1 } catch { }
foreach ($f in @(@('https://bitcoinmagazine.com/feed', ''), @('https://cointelegraph.com/rss/tag/bitcoin', ''), @('https://www.coindesk.com/arc/outboundfeeds/rss/', 'bitcoin'))) {
  try {
    foreach ($m in [regex]::Matches((Read-Url $f[0] 4), '(?s)<item[ >].*?</item>')) {
      $title = [regex]::Match($m.Value, '(?s)<title>(.*?)</title>').Groups[1].Value -replace '\s+', ' '
      $date = [regex]::Match($m.Value, '<pubDate>(.*?)</pubDate>').Groups[1].Value
      $rows += ($title, $date, $f[1]) -join [char]9
    }
  } catch { }
}
if ($rows.Count) { try { Send-Text 'tickoshi-news?ttl=21600' 'text/plain; charset=utf-8' ($rows -join [char]10) } catch { } }
'Fear & Greed: ' + $got + ', headlines: ' + $rows.Count
