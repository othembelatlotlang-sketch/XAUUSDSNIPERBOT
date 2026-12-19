import os, time, random, threading, urllib.request, urllib.parse, json

TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")
BASE = f"https://api.telegram.org/bot{TOKEN}"

def get_updates(offset):
    try:
        url = f"{BASE}/getUpdates?offset={offset}&timeout=30"
        with urllib.request.urlopen(url, timeout=35) as r:
            return json.loads(r.read())["result"]
    except Exception as e:
        print("Polling error:", e, flush=True)
        return []

def send(chat_id, text):
    try:
        data = urllib.parse.urlencode({"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}).encode()
        req = urllib.request.Request(f"{BASE}/sendMessage", data=data)
        with urllib.request.urlopen(req, timeout=15) as r:
            print("Sent OK", flush=True)
            return True
    except Exception as e:
        print("Send error:", e, flush=True)
        return False

def make_signal():
    direction = random.choice(["BUY", "SELL"])
    entry = round(random.uniform(2620, 2660), 2)
    if direction == "BUY":
        tp = round(entry + 12, 2)
        sl = round(entry - 8, 2)
    else:
        tp = round(entry - 12, 2)
        sl = round(entry + 8, 2)
    return f"⚡ *XAUUSD {direction}*\nEntry: {entry}\nTP: {tp}\nSL: {sl}\nConfidence: High"

def auto_loop():
