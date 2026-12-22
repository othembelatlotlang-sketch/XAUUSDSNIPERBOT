
    import os, time, threading, json, urllib.request, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
TOKEN = os.environ.get("TELEGRAM_TOKEN") or os.environ.get("BOT_TOKEN")
BASE = f"https://api.telegram.org/bot{TOKEN}"
def send_msg(chat_id, text):
    try:
        data = urllib.parse.urlencode({"chat_id": chat_id, "text": text}).encode()
        req = urllib.request.Request(f"{BASE}/sendMessage", data=data)
        urllib.request.urlopen(req, timeout=10)
        return True
    except Exception as e:
        print(f"Send error: {e}", flush=True)
        return False
def get_price():
    try:
        url = "https://query1.finance.yahoo.com/v8/finance/chart/GC=F"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read())
            closes = data["chart"]["result"][0]["indicators"]["quote"][0]["close"]
            closes = [c for c in closes if c is not None]
            return closes[-1], closes
    except Exception as e:
        print(f"Price API failed: {e}", flush=True)
        return None, []
calc_rsi = lambda closes, p=14: 50 if len(closes) < p+1 else (100 if sum(max(closes[i-1]-closes[i],0) for i in range(len(closes)-p, len(closes)))==0 else round(100-(100/(1+(sum(max(closes[i]-closes[i-1],0) for i in range(len(closes)-p, len(closes)))/p)/(sum(max(closes[i-1]-closes[i],0) for i in range(len(closes)-p, len(closes)))/p))),1))
def poll_loop():
    offset = 0
    print("Bot started, polling...", flush=True)
    while True:
        try:
            url = f"{BASE}/getUpdates?offset={offset}&timeout=30"
            with urllib.request.urlopen(url, timeout=35) as r:
                result = json.loads(r.read())["result"]
            for u in result:
                offset = u["update_id"] + 1
                msg = u.get("message", {})
                chat_id = msg.get("chat", {}).get("id")
                text = msg.get("text", "")
                if text == "/start":
                    send_msg(chat_id, "XAUUSD SNIPER BOT is LIVE ✅\nSend /price for Gold price\nSend /signal for BUY/SELL signal\nSend /status for check")
                elif text == "/price":
                    price, closes = get_price()
                    if price:
                        rsi = calc_rsi(closes)
                        send_msg(chat_id, f"GOLD: ${price:.2f}\nRSI: {rsi}")
                    else:
                        send_msg(chat_id, "Price API failed, try again in 1 min")
                elif text == "/signal":
                    price, closes = get_price()
                    if price:
                        rsi = calc_rsi(closes)
                        if rsi >= 70:
                            sig = "SELL SIGNAL - RSI overbought"
                        elif rsi <= 30:
                            sig = "BUY SIGNAL - RSI oversold"
                        else:
                            sig = "WAIT - No clear signal"
                        send_msg(chat_id, f"GOLD: ${price:.2f}\nRSI: {rsi}\n\n{sig}")
                    else:
                        send_msg(chat_id, "Price API failed, try again in 1 min")
                elif text == "/status":
                    send_msg(chat_id, "Bot is running ✅")
        except Exception as e:
            print(f"Polling error: {e}", flush=True)
            time.sleep(5)
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is live")
    def log_message(self, *a):
        pass
def web_server():
    port = int(os.environ.get("PORT", 10000))
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
threading.Thread(target=web_server, daemon=True).start()
poll_loop()            
