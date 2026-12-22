import os, time, json, urllib.request
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
def _serve():
    p = int(os.environ.get("PORT", "10000"))
    HTTPServer(("0.0.0.0", p), BaseHTTPRequestHandler).serve_forever()
threading.Thread(target=_serve, daemon=True).start()
TOKEN = (os.environ.get("TELEGRAM_TOKEN") or os.environ.get("BOT_TOKEN") or os.environ.get("TOKEN") or "").strip()
API = "https://api.telegram.org/bot" + TOKEN
def get_url(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read().decode())
def get_price():
    try:
        d = get_url("https://query2.finance.yahoo.com/v8/finance/chart/XAUUSD=X?range=1d&interval=1m")
        return float(d["chart"]["result"][0]["meta"]["regularMarketPrice"])
    except:
        pass
    try:
        d = get_url("https://query2.finance.yahoo.com/v8/finance/chart/GC=F?range=1d&interval=1m")
        return float(d["chart"]["result"][0]["meta"]["regularMarketPrice"]) - 16
    except:
        pass
    try:
        d = get_url("https://api.coinbase.com/v2/prices/PAXG-USD/spot")
        return float(d["data"]["amount"])
    except:
        pass
    try:
        d = get_url("https://data-asg.goldprice.org/db_XAU.json")
        return float(d["items"][0]["curr"])
    except:
        return None
def get_closes():
    urls = [
        "https://query2.finance.yahoo.com/v8/finance/chart/XAUUSD=X?range=2d&interval=15m",
        "https://query1.finance.yahoo.com/v8/finance/chart/XAUUSD=X?range=2d&interval=15m",
        "https://query2.finance.yahoo.com/v8/finance/chart/GC=F?range=2d&interval=15m",
    ]
    for u in urls:
        try:
            d = get_url(u)
            if isinstance(d, dict) and "chart" in d:
                c = d["chart"]["result"][0]["indicators"]["quote"][0]["close"]
                out = [x for x in c if x is not None]
                if len(out) > 20:
                    return out
        except:
            continue
    return []
def rsi(closes):
    if len(closes) < 16:
        return 50.0
    g = 0.0
    l = 0.0
    for i in range(len(closes)-14, len(closes)):
        diff = closes[i] - closes[i-1]
                if diff > 0: g = g + diff
                   else: l = l - diff
