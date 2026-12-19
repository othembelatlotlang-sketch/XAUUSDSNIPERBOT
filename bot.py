import os, time, json, urllib.request, urllib.parse

TOKEN = os.environ.get("TELEGRAM_TOKEN")
URL = f"https://api.telegram.org/bot{TOKEN}"

def send(chat_id, text):
    data = urllib.parse.urlencode({"chat_id": chat_id, "text": text}).encode()
    urllib.request.urlopen(URL + "/sendMessage", data)

def get_updates(offset):
    try:
        with urllib.request.urlopen(f"{URL}/getUpdates?timeout=30&offset={offset}") as r:
            return json.loads(r.read())["result"]
    except:
        return []

print("XAUUSD SNIPER BOT started - real Telegram bot")
offset = 0
while True:
    for u in get_updates(offset):
        offset = u["update_id"] + 1
        msg = u.get("message")
        if not msg: continue
        chat_id = msg["chat"]["id"]
        text = msg.get("text", "")
        if text == "/start":
            send(chat_id, "🔥 XAUUSD SNIPER BOT is LIVE!\n\nCommands:\n/signal - Get XAUUSD signal\n/help - Help")
        elif text == "/signal":
            send(chat_id, "📊 XAUUSD SIGNAL\n\nDirection: Waiting for setup...\nEntry: Watch 2650.00\nTP: 2660.00\nSL: 2640.00\n\nThis is a test signal. Real strategy next.")
        elif text == "/help":
            send(chat_id, "Use /start and /signal")
    time.sleep(2)
