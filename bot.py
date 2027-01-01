import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import telebot
from huggingface_hub import InferenceClient

BOT_TOKEN = os.environ.get("BOT_TOKEN")
HF_TOKEN = os.environ.get("HF_TOKEN")

bot = telebot.TeleBot(BOT_TOKEN)
client = InferenceClient("Qwen/Qwen2.5-72B-Instruct", token=HF_TOKEN)

class HealthCheck(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running!")

def run_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthCheck)
    server.serve_forever()

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "Салом! Ман ёрдамчии ҳушманд ҳастам. Саволи худро нависед:")

@bot.message_handler(func=lambda message: True)
def reply_ai(message):
    try:
        response = client.chat_completion(
            messages=[
                {"role": "system", "content": "Ту ёрдамчии ҳушманд ҳастӣ. Ба забони тоҷикӣ ва русӣ дақиқ, кӯтоҳ ва фаҳмо ҷавоб деҳ."},
                {"role": "user", "content": message.text}
            ],
            max_tokens=600
        )
        bot.reply_to(message, response.choices[0].message.content)
    except Exception as e:
        bot.reply_to(message, f"Хатогӣ: {e}")

if __name__ == "__main__":
    threading.Thread(target=run_server, daemon=True).start()
    bot.infinity_polling()
