import logging
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from collections import defaultdict
from datetime import datetime
import pytz
from groq import Groq
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler

# --- 1. SERVER WEB MINI (Untuk Menipu Koyeb) ---
class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is alive!")

def run_health_server():
    # Koyeb secara default memberikan port 8000
    port = int(os.environ.get("PORT", 8000))
    server = HTTPServer(('0.0.0.0', port), HealthCheckHandler)
    print(f"Health check server jalan di port {port}")
    server.serve_forever()

# --- 2. KONFIGURASI BOT ---
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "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")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_TOKEN", "8267164523:AAE-4CYAULYNdMY3SpFbHnqKSN8LHttfCEI")
TIMEZONE = "Asia/Bangkok"
chat_histories = defaultdict(list)

async def bos_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_query = " ".join(context.args)
    if not user_query:
        await update.message.reply_text("Halo Bos! Mau tanya apa?")
        return

    try:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": user_query}],
        )
        await update.message.reply_text(completion.choices[0].message.content)
    except Exception as e:
        await update.message.reply_text("Ada error, Bos.")

if __name__ == '__main__':
    # Jalankan server web di thread terpisah supaya tidak mengganggu bot
    threading.Thread(target=run_health_server, daemon=True).start()

    # Jalankan Bot Telegram
    client = Groq(api_key=GROQ_API_KEY)
    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("bos", bos_command))
    
    print("BOT SHEZAN RUNNING...")
    app.run_polling(drop_pending_updates=True)