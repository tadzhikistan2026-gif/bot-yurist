import os
import threading
from flask import Flask
import telebot
from google import genai
from google.genai import types

BOT_TOKEN = os.environ.get("BOT_TOKEN")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

bot = telebot.TeleBot(BOT_TOKEN)
client = genai.Client(api_key=GEMINI_API_KEY)

SYSTEM_PROMPT = (
    "Ту юрист-ёрдамчии касбӣ ҳастӣ. Ба саволҳои ҳуқуқӣ бо забони тоҷикӣ ё русӣ "
    "(вобаста ба забони корбар) дақиқ, фаҳмо ва бо такя ба қонунгузорӣ посух деҳ."
)

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "Салом! Ман юрист-боти шумо ҳастам. Саволи ҳуқуқии худро нависед.")

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=message.text,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
            )
        )
        bot.reply_to(message, response.text)
    except Exception as e:
        bot.reply_to(message, "Хатогӣ рух дод. Лутфан баъдтар кӯшиш кунед.")

app = Flask(__name__)

@app.route('/')
def index():
    return "Bot is running!"

def run_bot():
    bot.infinity_polling()

if __name__ == "__main__":
    threading.Thread(target=run_bot).start()
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
