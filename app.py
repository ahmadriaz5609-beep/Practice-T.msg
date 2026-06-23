"""
TradingView → Telegram Signal Bot
==================================
Setup:
  pip install flask requests python-dotenv

Run:
  python app.py

Deploy to Railway.app for lifetime free hosting.
"""

from flask import Flask, request, jsonify
import requests
import os
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

app = Flask(__name__)

# ─── CONFIG (from .env file) ───────────────────────────────────────────────
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")   # BotFather se mila token
CHAT_ID   = os.getenv("TELEGRAM_CHAT_ID")     # Channel ka chat ID (-100...)
SECRET    = os.getenv("WEBHOOK_SECRET", "")   # Optional security key

# ─── MESSAGE FORMATTER ─────────────────────────────────────────────────────
def format_signal(data: dict) -> str:
    """
    TradingView se aane wale JSON ko
    sundar Telegram message mein badalta hai.
    """
    signal = data.get("signal", "UNKNOWN").upper()
    ticker = data.get("ticker", "N/A")
    price  = data.get("price", "N/A")
    sl     = data.get("sl", "N/A")
    tp     = data.get("tp", "N/A")
    tf     = data.get("timeframe", "N/A")
    time   = data.get("time", datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"))

    # BUY = green, SELL = red
    if signal in ("BUY", "LONG"):
        emoji   = "🟢"
        direction = "BUY / LONG"
    elif signal in ("SELL", "SHORT"):
        emoji   = "🔴"
        direction = "SELL / SHORT"
    else:
        emoji   = "🔵"
        direction = signal

    msg = (
        f"{emoji} *{direction} Signal*\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"📊 *Pair:*  `{ticker}`\n"
        f"💰 *Entry:* `{price}`\n"
        f"🛑 *SL:*    `{sl}`\n"
        f"🎯 *TP:*    `{tp}`\n"
        f"⏱ *TF:*    `{tf}`\n"
        f"🕐 *Time:*  `{time}`\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"_Powered by your own bot_ 🤖"
    )
    return msg


# ─── SEND TO TELEGRAM ──────────────────────────────────────────────────────
def send_telegram(text: str) -> bool:
    url  = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    resp = requests.post(url, json={
        "chat_id":    CHAT_ID,
        "text":       text,
        "parse_mode": "Markdown"
    }, timeout=10)
    return resp.ok


# ─── WEBHOOK ENDPOINT ──────────────────────────────────────────────────────
@app.route("/webhook", methods=["POST"])
def webhook():
    # Optional: secret key check (TradingView alert URL mein ?secret=xxx lagao)
    if SECRET and request.args.get("secret") != SECRET:
        return jsonify({"error": "Unauthorized"}), 403

    data = request.get_json(force=True, silent=True)
    if not data:
        return jsonify({"error": "No JSON received"}), 400

    print(f"[{datetime.utcnow()}] Signal received: {data}")

    message = format_signal(data)
    success = send_telegram(message)

    if success:
        return jsonify({"status": "ok", "sent": True}), 200
    else:
        return jsonify({"status": "error", "sent": False}), 500


# ─── HEALTH CHECK ──────────────────────────────────────────────────────────
@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "running", "bot": "TradingView Signal Bot"}), 200


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    print(f"✅ Bot server starting on port {port}")
    app.run(host="0.0.0.0", port=port, debug=False)
