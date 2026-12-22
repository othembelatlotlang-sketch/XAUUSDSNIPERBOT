import os, time, json, urllib.request
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
def _serve():
    port = int(os.environ.get("PORT", "10000"))
    HTTPServer(("0.0.0.0", port), BaseHTTPRequestHandler).serve_forever()
threading.Thread(target=_serve, daemon=True).start()
TOKEN = (os.environ.get("TELEGRAM_TOKEN") or os.environ.get("BOT_TOKEN") or os.environ.get("TOKEN") or "").strip()
API = "https://api.telegram.org/bot" + TOKEN
def get_url(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read().decode())
def get_price():
    try:
        d = get_url("https://query2.finance.yahoo.com/v8/finance/chart/GC=F?range=1d&interval=1m")
        return float(d["chart"]["result"][0]["meta"]["regularMarketPrice"])
    except:
        pass
    try:
        d = get_url("https://api.coinbase.com/v2/prices/PAXG-USD/spot")
        return float(d["data"]["amount"])
    except:
        pass
    try:
        d = get_url("https://api.binance.com/api/v3/ticker/price?symbol=PAXGUSDT")
        return float(d["price"])
    except:
        pass
    try:
        d = get_url("https://data-asg.goldprice.org/db_XAU.json")
        return float(d["items"][0]["curr"])
    except:
        return None
        d = get_url("https://api.binance.com/api/v3/ticker/price?symbol=PAXGUSDT")
        return float(d["price"])
    except:
        pass
    # Try 2: Binance US
    try:
        d = get_url("https://api.binance.us/api/v3/ticker/price?symbol=PAXGUSDT")
        return float(d["price"])
    except:
        pass
    # Try 3: Coinbase
    try:
        d = get_url("https://api.coinbase.com/v2/prices/PAXG-USD/spot")
        return float(d["data"]["amount"])
    except:
        pass
    # Try 4: Yahoo Gold Futures
    try:
        d = get_url("https://query2.finance.yahoo.com/v8/finance/chart/GC=F?range=1d&interval=1m")
        return float(d["chart"]["result"][0]["meta"]["regularMarketPrice"])
    except:
        pass
    # Try 5: goldprice.org
    try:
        d = get_url("https://data-asg.goldprice.org/db_XAU.json")
        return float(d["items"][0]["curr"])
    except:
        return None
def get_closes():
    urls = [
        "https://query2.finance.yahoo.com/v8/finance/chart/GC=F?range=2d&interval=15m",
        "https://query1.finance.yahoo.com/v8/finance/chart/GC=F?range=2d&interval=15m",
        "https://api.binance.com/api/v3/klines?symbol=PAXGUSDT&interval=15m&limit=100",
        "https://api.binance.us/api/v3/klines?symbol=PAXGUSDT&interval=15m&limit=100",
    ]
    for u in urls:
        try:
            d = get_url(u)
            if isinstance(d, dict) and "chart" in d:
                c = d["chart"]["result"][0]["indicators"]["quote"][0]["close"]
                out = [x for x in c if x is not None]
                if len(out) > 20:
                    return out
            elif isinstance(d, list):
                out = [float(x[4]) for x in d]
                if len(out) > 20:
                    return out
        except:
            continue
    return []
def rsi(closes):
    if len(closes) < 16:
        return 50.0
    gains = []
    losses = []
    for i in range(len(closes)-14, len(closes)):
        diff = closes[i] - closes[i-1]
        gains.append(max(diff, 0))
        losses.append(max(-diff, 0))
    ag = sum(gains)/14
    al = sum(losses)/14
    if al == 0:
        return 100.0
    rs = ag/al
    return 100 - (100/(1+rs))
def ema(closes, p):
    if len(closes) < p:
        return closes[-1]
    k = 2/(p+1)
    e = sum(closes[:p])/p
    for c in closes[p:]:
        e = c*k + e*(1-k)
    return e
def signal():
    price = get_price()
    if price is None:
        return "Price feed down, try again in 1 min."
    closes = get_closes()
    if not closes:
        return "XAUUSD SIGNAL\nSignal: WAIT\nPrice: $" + str(round(price,2)) + "\nRSI: --\nTrend: UNKNOWN (candles blocked)\nEntry: $" + str(round(price,2)) + "\nSL: $" + str(round(price-8,2)) + "\nTP: $" + str(round(price+16,2))
    r = rsi(closes)
    e50 = ema(closes, 50)
    e200 = ema(closes, 200)
    if price > e50 and e50 > e200:
        trend = "UP"
    elif price < e50 and e50 < e200:
        trend = "DOWN"
    else:
        trend = "SIDEWAYS"
    if trend == "UP" and 45 < r < 65:
        s = "BUY"
        sl = price - 8
        tp = price + 16
    elif trend == "DOWN" and 35 < r < 55:
        s = "SELL"
        sl = price + 8
        tp = price - 16
    else:
        s = "WAIT"
        sl = price - 8
        tp = price + 16
    return "XAUUSD SIGNAL\nSignal: " + s + "\nPrice: $" + str(round(price,2)) + "\nRSI: " + str(round(r,1)) + "\nTrend: " + trend + "\nEntry: $" + str(round(price,2)) + "\nSL: $" + str(round(sl,2)) + "\nTP: $" + str(round(tp,2))
def send(chat_id, text):
    data = json.dumps({"chat_id": chat_id, "text": text}).encode()
    req = urllib.request.Request(API + "/sendMessage", data=data, headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req, timeout=10)
def main():
    print("Bot started")
    offset = 0
    while True:
        try:
            d = get_url(API + "/getUpdates?offset=" + str(offset) + "&timeout=30")
            for u in d.get("result", []):
                offset = u["update_id"] + 1
                msg = u.get("message", {})
                txt = msg.get("text", "").strip()
                cid = msg.get("chat", {}).get("id")
                if not cid:
                    continue
                if txt == "/start":
                    send(cid, "Bot ready. Send /signal")
                elif txt == "/signal":
                    send(cid, "Checking Gold...")
                    send(cid, signal())
        except Exception as e:
            print("Error:", e)
            time.sleep(5)
main()
