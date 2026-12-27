import os, threading, urllib.request, json
from http.server import HTTPServer, BaseHTTPRequestHandler
import telebot

bot = telebot.TeleBot(os.environ.get("BOT_TOKEN"))
API_KEY = os.environ.get("GEMINI_API_KEY")

def ask_gemini(text):
    url = f"https://googleapis.com{API_KEY}"
    data = json.dumps({
        "system_instruction": {"parts": [{"text": "Ту ҳуқуқшинос-мушовир ҳастӣ. Ба саволҳои муҳоҷирон кӯтоҳ ва фаҳмо бо забони тоҷикӣ ё русӣ ҷавоб деҳ."}]},
        "contents": [{"parts": [{"text": text}]}]
    }).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as res:
        return json.loads(res.read().decode())["candidates"][0]["content"]["parts"][0]["text"]

@bot.message_handler(commands=['start'])
def start(m):
    bot.reply_to(m, "Салом! Саволи ҳуқуқии худро нависед.")

@bot.message_handler(func=lambda m: True)
def reply(m):
    try:
        bot.reply_to(m, ask_gemini(m.text))
    except Exception:
        bot.reply_to(m, "Хатогӣ рух дод. Боз кӯшиш кунед.")

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()

threading.Thread(target=lambda: HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), H).serve_forever(), daemon=True).start()
bot.infinity_polling()
