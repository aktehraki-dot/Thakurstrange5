import os
import telebot
from flask import Flask
from openai import OpenAI
from threading import Thread

# 1. Load Environment Variables
BOT_TOKEN = os.getenv('BOT_TOKEN')
HF_TOKEN = os.getenv('HF_TOKEN')

# 2. Initialize OpenAI Client (Hugging Face Router)
client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=HF_TOKEN
)

# 3. Initialize Telegram Bot
bot = telebot.TeleBot(BOT_TOKEN)

# 4. Initialize Flask (To keep Render happy)
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is alive!"

def run_web_server():
    # Render provides the PORT environment variable automatically
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)

# 5. Telegram Bot Logic
@bot.message_handler(commands=['start'])
def welcome(message):
    bot.reply_to(message, "Hello! I am an AI Bot hosted on Render. Send me a message!")

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    try:
        # Show "typing..." in Telegram
        bot.send_chat_action(message.chat.id, 'typing')

        # Call Hugging Face API
        chat_completion = client.chat.completions.create(
            model="deepseek-ai/DeepSeek-R1:novita",
            messages=[
                {"role": "user", "content": message.text}
            ],
            max_tokens=500
        )

        # Extract response text
        reply = chat_completion.choices[0].message.content
        
        # Send reply back to Telegram
        bot.reply_to(message, reply)

    except Exception as e:
        print(f"Error: {e}")
        bot.reply_to(message, "Internal error. Check logs.")

# 6. Run both Flask and Bot
if __name__ == "__main__":
    # Start Flask in a background thread
    server_thread = Thread(target=run_web_server)
    server_thread.start()

    # Start Bot Polling
    print("Bot is starting...")
    bot.infinity_polling()
