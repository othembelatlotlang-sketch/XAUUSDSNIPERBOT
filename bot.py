# XAUUSD SNIPER BOT - CLEAN VERSION
# Price from goldprice.org + Yahoo Finance (fast, close to MT5)
# No hidden code, no base64
import os, time, requests, math

TOKEN = os.environ.get("TELEGRAM_TOKEN") or os.environ.get("BOT_TOKEN") or ""
API = f"https://api.telegram.org/bot{TOKEN}"

def get_price():
    # Fast live gold price
    try:
        r = requests.get("https://data-asg.goldprice.org/db_XAU.json", timeout=5).json()
        return float(r["items"][0]["curr"])
    except:
        return None

def get_candles():
    # M15 candles from Yahoo Finance Gold Futures GC=F
    try:
        url = "https://query1.finance.yahoo.com/v8/finance/chart/GC=F?interval=15m&range=5d"
        headers = {"User-Agent": "Mozilla/5.0"}
        d = requests.get(url, headers=headers, timeout=10).json()
        closes = d["chart"]["result"][0]["indicators"]["quote"][0]["close"]
        closes = [c for c in closes if c is not None]
        return closes
    except:
        return []

def rsi(closes, period=14):
    if len(closes) < period + 2:
        return 50
    gains, losses = [], []
    for i in range(len(closes)-period, len(closes)):
        diff = closes[i] - closes[i-1]
        gains.append(max(diff, 0))
        losses.append(max(-diff, 0))
    avg_gain = sum(gains)/period
    avg_loss = sum(losses)/period
    if avg_loss == 0:
        return 100
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

def ema(closes, period):
    if len(closes) < period:
        return closes[-1]
    k = 2 / (period + 1)
    e = sum(closes[:period]) / period
    for c in closes[period:]:
        e = c * k + e * (1 - k)
    return e

def make_signal():
    price = get_price()
    closes = get_candles()
    if price is None or not closes:
        return "⚠️ Price feed down, try again in 1 min."
    r = rsi(closes)
    e50 = ema(closes, 50)
    e200 = ema(closes, 200)
    trend = "UP 🟢" if price > e50 and e50 > e200 else "DOWN 🔴" if price < e50 and e50 < e200 else "SIDEWAYS ⚪"
    # Simple sniper logic - same as before
    if trend == "UP 🟢" and 45 < r < 65:
        sig, emoji = "BUY ✅", "🟢"
        sl = price - 8
        tp = price + 16
    elif trend == "DOWN 🔴" and 35 < r < 55:
        sig, emoji = "SELL ✅", "🔴"
        sl = price + 8
        tp = price - 16
    else:
        sig, emoji = "WAIT ⏳", "⏳"
        sl = price - 8
        tp = price + 16
    return (
        f"📊 *XAUUSD SIGNAL*\n\n"
        f"Signal: {sig}\n"
        f"Price: ${price:.2f}\n"
        f"RSI (14): {r:.1f}\n"
        f"Trend: {trend}\n"
        f"EMA50: ${e50:.2f}\n"
        f"EMA200: ${e200:.2f}\n\n"
        f"🎯 Entry: ${price:.2f}\n"
        f"🛑 SL: ${sl:.2f}\n"
        f"✅ TP: ${tp:.2f}\n\n"
        f"⚠️ Always confirm on MT5 - price can differ $1-2 by broker."
    )

def send(chat_id, text):
    requests.post(f"{API}/sendMessage", json={"chat_id": chat_id, "text": text, "parse_mode": "Markdown"})

def main():
    print("Bot started - clean version")
    offset = 0
    while True:
        try:
            r = requests.get(f"{API}/getUpdates", params={"offset": offset, "timeout": 30}, timeout=35).json()
            for u in r.get("result", []):
                offset = u["update_id"] + 1
                msg = u.get("message", {})
                text = msg.get("text", "").strip()
                chat_id = msg.get("chat", {}).get("id")
                if not chat_id:
                    continue
                if text == "/start":
                    send(chat_id, "👋 XAUUSD Sniper Bot ready.\nSend /signal for live signal.")
                elif text == "/signal":
                    send(chat_id, "⏳ Checking Gold...")
                    send(chat_id, make_signal())
        except Exception as e:
            print("Error:", e)
            time.sleep(5)

if __name__ == "__main__":
    main()
