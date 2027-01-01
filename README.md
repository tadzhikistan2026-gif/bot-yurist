import os
import threading
import urllib.request
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
import telebot

bot = telebot.TeleBot(os.environ.get("BOT_TOKEN"))
API_KEY = os.environ.get("GEMINI_API_KEY")

def ask_gemini(text):
    u = "https://googleapis.com" + str(API_KEY)
    data = json.dumps({
        "system_instruction": {"parts": [{"text": "Ту ҳуқуқшинос-мушовир ҳастӣ. Ба саволҳои муҳоҷирон кӯтоҳ ва фаҳмо бо забони тоҷикӣ ё русӣ ҷавоб деҳ."}]},
        "contents": [{"parts": [{"text": text}]}]
    }).encode("utf-8")
    req = urllib.request.Request(u, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as res:
        return json.loads(res.read().decode())["candidates"][0]["content"]["parts"][0]["text"]

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "Салом! Ман ҳуқуқшинос-мушовир ҳастам. Саволи худро нависед.")

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    try:
        answer = ask_gemini(message.text)
        bot.reply_to(message, answer)
    except Exception:
        bot.reply_to(message, "Хатогӣ рух дод. Лутфан баъдтар кӯшиш кунед.")

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

def run_server():
    port = int(os.environ.get("PORT", 10000))
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()

threading.Thread(target=run_server, daemon=True).start()
bot.infinity_polling()

