import os, time, json, urllib.request, urllib.parse, threading, random

TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")
URL = f"https://api.telegram.org/bot{TOKEN}"

def send(chat_id, text):
    try:
        data = urllib.parse.urlencode({"chat_id": chat_id, "text": text}).encode()
        urllib.request.urlopen(URL + "/sendMessage", data)
    except Exception as e:
        print("send error", e)

def get_updates(offset):
    try:
        with urllib.request.urlopen(f"{URL}/getUpdates?timeout=30&offset={offset}") as r:
            return json.loads(r.read())["result"]
    except:
        return []

def make_signal():
    direction = random.choice(["BUY 🟢", "SELL 🔴", "WAIT ⏳"])
    return f"📊 XAUUSD AUTO SIGNAL\n\nDirection: {direction}\nEntry: Watch 2650.00\nTP: 2660.00\nSL: 2640.00\n\nTimeframe: M15\nSession: London / New York"

def auto_loop():
    print("Auto loop started, CHAT_ID =", CHAT_ID)
    while True:
        time.sleep(1800)
        if CHAT_ID:
            send(CHAT_ID, make_signal())
            print("Auto signal sent")

threading.Thread(target=auto_loop, daemon=True).start()

print("XAUUSD SNIPER BOT started - auto signals ON")
offset = 0
while True:
    for u in get_updates(offset):
        offset = u["update_id"] + 1
        msg = u.get("message")
        if not msg: continue
        chat_id = msg["chat"]["id"]
        text = msg.get("text", "")
        if text == "/start":
            send(chat_id, "🔥 XAUUSD SNIPER BOT is LIVE!\n\nCommands:\n/signal - Get XAUUSD signal\n/id - Get your Chat ID\n/help - Help\n\nAuto signals: Every 30 min")
        elif text == "/signal":
            send(chat_id, make_signal())
        elif text == "/id":
            send(chat_id, f"Your Chat ID is:\n{chat_id}\n\nCopy this and put it in Render as TELEGRAM_CHAT_ID")
        elif text == "/help":
            send(chat_id, "Use /start, /signal, /id")
    time.sleep(2)
