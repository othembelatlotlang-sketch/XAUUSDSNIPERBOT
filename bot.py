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

def
