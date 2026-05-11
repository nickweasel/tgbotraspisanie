import telebot
import datetime
import schedule
import time
from threading import Thread

# Твой токен от BotFather
TOKEN = '8648692768:AAGuHlqYkASI2uoxRWY6rASESWUSKCHv6ls'
bot = telebot.TeleBot(TOKEN)

# Переменная для хранения твоего ID (бот должен знать, кому писать в 20:00)
USER_CHAT_ID = None

# Твое расписание (Знаменатель)
znamenatel = {
    0: "куликов, бейнар",
    1: "дешина",
    2: "нихуя",
    3: "рыжая, москаль",
    4: "дешина, лопата, бейнар, мокроус",
    5: "🎉 Выходной!",
    6: "🎉 Выходной!"
}

# Твое расписание (Числитель)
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
    # Получаем завтрашнюю дату, день недели и номер недели
    tomorrow = datetime.datetime.now() + datetime.timedelta(days=1)
    weekday = tomorrow.weekday()
    week_number = tomorrow.isocalendar()[1]
    
    # Определяем четность недели (Четная = Числитель, Нечетная = Знаменатель)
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
    USER_CHAT_ID = message.chat.id # Запоминаем твой ID
    bot.send_message(
        message.chat.id, 
        "Привет! Я запомнил твой чат. Теперь я буду автоматически присылать расписание каждый вечер в 20:00.\n"
        "Если захочешь проверить вручную, пиши /zavtra."
    )

@bot.message_handler(commands=['zavtra'])
def send_tomorrow_schedule(message):
    text = get_tomorrow_schedule_text()
    bot.send_message(message.chat.id, text, parse_mode="Markdown")

# Функция, которая будет срабатывать в 20:00
def job_send_schedule():
    if USER_CHAT_ID is not None:
        text = get_tomorrow_schedule_text()
        bot.send_message(USER_CHAT_ID, text, parse_mode="Markdown")
    else:
        print("Пришло время отправки, но никто не нажал /start в боте!")

# Настраиваем время (берется с часов твоего компьютера)
schedule.every().day.at("20:00").do(job_send_schedule)

# Бесконечный цикл, который проверяет, не наступило ли время отправки
def schedule_checker():
    while True:
        schedule.run_pending()
        time.sleep(1)

# Запускаем таймер в отдельном фоновом потоке
Thread(target=schedule_checker, daemon=True).start()

print("Бот запущен! Зайди в Telegram и нажми /start, чтобы он тебя запомнил.")
bot.polling(none_stop=True)