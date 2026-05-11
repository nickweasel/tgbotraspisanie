import telebot
import datetime
import schedule
import time
from threading import Thread
from flask import Flask

# --- Твоя существующая часть кода без изменений ---
TOKEN = '8648692768:AAGuHlqYkASI2uoxRWY6rASESWUSKCHv6ls'
bot = telebot.TeleBot(TOKEN)

USER_CHAT_ID = None

znamenatel = {
    0: "куликов, бейнар",
    1: "дешина",
    2: "нихуя",
    3: "рыжая, москаль",
    4: "дешина, лопата, бейнар, мокроус",
    5: "🎉 Выходной!",
    6: "🎉 Выходной!"
}

chislitel = {
    0: "москаль, дешина",
    1: "лопата",
    2: "нихуя",
    3: "дешина, шампунь",
    4: "москаль, лопата, покудин, мокроус",
    5: "🎉 Выходной!",
    6: "🎉 Выходной!"
}

def get_tomorrow_schedule_text():
    tomorrow = datetime.datetime.now() + datetime.timedelta(days=1)
    weekday = tomorrow.weekday()
    week_number = tomorrow.isocalendar()[1]
    
    if week_number % 2 == 0:
        week_type = "Числитель"
        text = chislitel.get(weekday, "Пар нет")
    else:
        week_type = "Знаменатель"
        text = znamenatel.get(weekday, "Пар нет")
        
    return f"📚 **Пары на завтра ({week_type}):**\n\n{text}"

@bot.message_handler(commands=['start'])
def start_message(message):
    global USER_CHAT_ID
    USER_CHAT_ID = message.chat.id
    bot.send_message(
        message.chat.id, 
        "Привет! Я запомнил твой чат. Теперь я буду автоматически присылать расписание каждый вечер в 20:00.\n"
        "Если захочешь проверить вручную, пиши /zavtra."
    )

@bot.message_handler(commands=['zavtra'])
def send_tomorrow_schedule(message):
    text = get_tomorrow_schedule_text()
    bot.send_message(message.chat.id, text, parse_mode="Markdown")

def job_send_schedule():
    if USER_CHAT_ID is not None:
        text = get_tomorrow_schedule_text()
        bot.send_message(USER_CHAT_ID, text, parse_mode="Markdown")
    else:
        print("Пришло время отправки, но никто не нажал /start в боте!")

schedule.every().day.at("20:00").do(job_send_schedule)
def schedule_checker():
    while True:
        schedule.run_pending()
        time.sleep(1)

Thread(target=schedule_checker, daemon=True).start()
print("Бот запущен! Зайди в Telegram и нажми /start, чтобы он тебя запомнил.")

# --- НОВЫЙ БЛОК — Health Check для Render ---
app = Flask(__name__)

@app.route('/')
def health_check():
    return "Бот работает!"
# ---------------------------------------------

# --- Эта часть тоже новая — запуск бота и веб-сервера в одном процессе ---
if __name__ == '__main__':
    # Запускаем бота в отдельном потоке, чтобы не блокировать Flask
    bot_thread = Thread(target=bot.polling, kwargs={'none_stop': True}, daemon=True)
    bot_thread.start()
    # Запускаем Flask сервер
    app.run(host='0.0.0.0', port=5000)