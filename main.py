import telebot
import os
import time
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

print("🚀 Загрузка переменных окружения...")

BOT_TOKEN = os.getenv('BOT_TOKEN')
CHANNEL_ID = os.getenv('CHANNEL_ID')

print(f"✅ Токен загружен: {'ДА' if BOT_TOKEN else 'НЕТ'}")
print(f"✅ CHANNEL_ID загружен: {'ДА' if CHANNEL_ID else 'НЕТ'}")

if not BOT_TOKEN or not CHANNEL_ID:
    print("❌ ОШИБКА: Не удалось загрузить переменные окружения!")
    exit(1)

bot = telebot.TeleBot(BOT_TOKEN)
print("🤖 Бот создан")

# Список стран
COUNTRIES = """
🇺🇸 - Сша (+1)
🇮🇳 - Индия (+91)
🇵🇭 - Филлипины (+63)
🇨🇴 - Колумбия (+57)
🇳🇮 - Никарагуа (+505)
🇮🇷 - Иран (+98)
🇲🇽 - Мексика (+52)
🇧🇩 - Бангалдеш (+880)
"""

def is_subscribed(user_id):
    try:
        print(f"🔍 Проверяем подписку пользователя {user_id}...")
        member = bot.get_chat_member(CHANNEL_ID, user_id)
        result = member.status in ['creator', 'administrator', 'member']
        print(f"📊 Статус пользователя: {member.status}, Подписан: {result}")
        return result
    except Exception as e:
        print(f"❌ Ошибка проверки подписки: {e}")
        return False

# Кнопка "Проверить подписку"
def get_check_button():
    keyboard = InlineKeyboardMarkup()
    btn = InlineKeyboardButton("✅ Проверить подписку", callback_data="check_subscription")
    keyboard.add(btn)
    return keyboard

# Кнопка "Подписаться на канал"
def get_subscribe_button():
    keyboard = InlineKeyboardMarkup()
    btn = InlineKeyboardButton("📢 Подписаться на канал", url="https://t.me/FluxSshop")  # ЗАМЕНИТЕ на ваш канал
    keyboard.add(btn)
    return keyboard

# Кнопка "Купить" с ссылкой на @iadza
def get_buy_button():
    keyboard = InlineKeyboardMarkup()
    btn = InlineKeyboardButton("🛒 Купить", url="https://t.me/iadza")
    keyboard.add(btn)
    return keyboard

# Обработчик команды /start
@bot.message_handler(commands=['start'])
def start_command(message):
    print(f"📨 Получена команда /start от {message.from_user.id}")
    user_id = message.from_user.id
    
    if is_subscribed(user_id):
        bot.send_message(
            message.chat.id, 
            f"Здравствуйте, вот что есть в наличии:\n{COUNTRIES}",
            reply_markup=get_buy_button()
        )
    else:
        bot.send_message(
            message.chat.id,
            "Для доступа к списку стран, пожалуйста, подпишитесь на наш канал.",
            reply_markup=get_subscribe_button()
        )

# Обработчик нажатия на инлайн-кнопку
@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    print(f"📨 Нажата кнопка: {call.data} от {call.from_user.id}")
    
    if call.data == "check_subscription":
        user_id = call.from_user.id
        
        if is_subscribed(user_id):
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=f"✅ Подписка подтверждена!\n\nЗдравствуйте, вот что есть в наличии:\n{COUNTRIES}",
                reply_markup=get_buy_button()
            )
        else:
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text="❌ Вы ещё не подписались на канал. Пожалуйста, подпишитесь и нажмите 'Проверить подписку' снова.",
                reply_markup=get_subscribe_button()
            )

# Обработчик всех текстовых сообщений
@bot.message_handler(func=lambda message: True)
def all_messages(message):
    print(f"📨 Получено сообщение от {message.from_user.id}: {message.text}")
    user_id = message.from_user.id
    
    if is_subscribed(user_id):
        bot.send_message(
            message.chat.id, 
            f"Здравствуйте, вот что есть в наличии:\n{COUNTRIES}",
            reply_markup=get_buy_button()
        )
    else:
        bot.send_message(
            message.chat.id,
            "Для доступа к списку стран, пожалуйста, подпишитесь на наш канал.",
            reply_markup=get_subscribe_button()
        )

print("🔄 Запуск polling...")
while True:
    try:
        print("✅ Бот запущен и ждёт сообщения!")
        bot.polling(non_stop=True, interval=0, timeout=20)
    except Exception as e:
        print(f"❌ Ошибка в polling: {e}. Перезапуск через 5 секунд...")
        time.sleep(5)
