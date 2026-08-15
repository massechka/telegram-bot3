import telebot
import os
import time
import json
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, KeyboardButton, ReplyKeyboardMarkup, WebAppInfo

print("🚀 Запуск бота в ОБХОДНОМ РЕЖИМЕ (без переменных)...")

# ==========================================
# 🔥 ВСТАВЬТЕ ВАШИ ДАННЫЕ СЮДА (БЕЗ КАВЫЧЕК):
# ==========================================
BOT_TOKEN = "8917418368:AAFzB9LzRbNnYUF8YCK7ILKoGhWWnBLvXs4"   # Например: 123456:ABC...
CHANNEL_ID = "-1004393648334"          # ID канала (обязательно в кавычках)
SELLER_ID = "7389526173"                # ID продавца (в кавычках)
WEBAPP_URL = "https://keen-pika-acbb17.netlify.app/"  # Ссылка на мини-приложение
# ==========================================

print(f"✅ Токен загружен: {'ДА' if BOT_TOKEN else 'НЕТ'}")
print(f"✅ CHANNEL_ID загружен: {'ДА' if CHANNEL_ID else 'НЕТ'}")
print(f"✅ SELLER_ID загружен: {'ДА' if SELLER_ID else 'НЕТ'}")
print(f"✅ WEBAPP_URL загружен: {'ДА' if WEBAPP_URL else 'НЕТ'}")

if not all([BOT_TOKEN, CHANNEL_ID, SELLER_ID, WEBAPP_URL]):
    print("❌ ОШИБКА: Не все данные введены в коде!")
    exit(1)

bot = telebot.TeleBot(BOT_TOKEN)
print("🤖 Бот создан")

# --- СПИСОК СТРАН ---
COUNTRIES_LIST = """
🇺🇸 - Сша (+1)
🇮🇳 - Индия (+91)
🇵🇭 - Филлипины (+63)
🇨🇴 - Колумбия (+57)
🇳🇮 - Никарагуа (+505)
🇮🇷 - Иран (+98)
🇲🇽 - Мексика (+52)
🇧🇩 - Бангалдеш (+880)
"""

# --- ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ---

def is_subscribed(user_id):
    """Проверка подписки на канал"""
    try:
        member = bot.get_chat_member(CHANNEL_ID, user_id)
        return member.status in ['creator', 'administrator', 'member']
    except Exception as e:
        print(f"❌ Ошибка проверки подписки: {e}")
        return False

# --- КНОПКИ ---

def get_subscribe_button():
    keyboard = InlineKeyboardMarkup()
    btn = InlineKeyboardButton("📢 Подписаться на канал", url="https://t.me/fluxsshop")
    keyboard.add(btn)
    return keyboard

def get_check_button():
    keyboard = InlineKeyboardMarkup()
    btn = InlineKeyboardButton("✅ Проверить подписку", callback_data="check_sub")
    keyboard.add(btn)
    return keyboard

def get_webapp_inline_button():
    keyboard = InlineKeyboardMarkup()
    btn = InlineKeyboardButton("🚀 Перейти в мини-приложение", web_app=WebAppInfo(WEBAPP_URL))
    keyboard.add(btn)
    return keyboard

def get_buy_button():
    keyboard = InlineKeyboardMarkup()
    btn = InlineKeyboardButton("🛒 Купить", url="https://t.me/iadza")
    keyboard.add(btn)
    return keyboard

def get_main_menu():
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True, row_width=1)
    btn1 = KeyboardButton("🛒 Сделать заказ", web_app=WebAppInfo(WEBAPP_URL))
    btn2 = KeyboardButton("📋 Список стран")
    btn3 = KeyboardButton("🛒 Купить (связь с продавцом)")
    keyboard.add(btn1, btn2, btn3)
    return keyboard

# --- ОБРАБОТЧИКИ ---

@bot.message_handler(commands=['start'])
def start_command(message):
    print(f"📨 /start от {message.from_user.id}")
    user_id = message.from_user.id
    if is_subscribed(user_id):
        bot.send_message(
            message.chat.id,
            "👋 Здравствуйте, перейдите пожалуйста в мини приложение.",
            reply_markup=get_webapp_inline_button()
        )
        bot.send_message(
            message.chat.id,
            "Или выберите действие в меню ниже:",
            reply_markup=get_main_menu()
        )
    else:
        bot.send_message(
            message.chat.id,
            "❌ Для доступа подпишитесь на канал @fluxsshop.",
            reply_markup=get_subscribe_button()
        )
        bot.send_message(
            message.chat.id,
            "После подписки нажмите кнопку ниже:",
            reply_markup=get_check_button()
        )

@bot.message_handler(func=lambda message: True)
def all_messages(message):
    print(f"📨 Сообщение от {message.from_user.id}: {message.text}")
    user_id = message.from_user.id
    if not is_subscribed(user_id):
        bot.send_message(
            message.chat.id,
            "❌ Для доступа подпишитесь на канал @fluxsshop.",
            reply_markup=get_subscribe_button()
        )
        return
    text = message.text
    if text == "🛒 Сделать заказ":
        bot.send_message(message.chat.id, "📱 Открываю каталог...")
    elif text == "📋 Список стран":
        bot.send_message(
            message.chat.id,
            f"📋 Вот что есть в наличии:\n{COUNTRIES_LIST}",
            reply_markup=get_buy_button()
        )
    elif text == "🛒 Купить (связь с продавцом)":
        bot.send_message(
            message.chat.id,
            "📞 Свяжитесь с продавцом:",
            reply_markup=get_buy_button()
        )
    else:
        bot.send_message(
            message.chat.id,
            "👋 Здравствуйте, перейдите пожалуйста в мини приложение.",
            reply_markup=get_webapp_inline_button()
        )
        bot.send_message(
            message.chat.id,
            "Или используйте кнопки меню.",
            reply_markup=get_main_menu()
        )

@bot.callback_query_handler(func=lambda call: call.data == "check_sub")
def check_subscription(call):
    user_id = call.from_user.id
    if is_subscribed(user_id):
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text="✅ Подписка подтверждена! Добро пожаловать!",
            reply_markup=None
        )
        bot.send_message(
            user_id,
            "👋 Здравствуйте, перейдите в мини приложение.",
            reply_markup=get_webapp_inline_button()
        )
        bot.send_message(
            user_id,
            "Или выберите действие в меню:",
            reply_markup=get_main_menu()
        )
    else:
        bot.answer_callback_query(call.id, "❌ Вы ещё не подписались!", show_alert=True)

@bot.message_handler(content_types=['web_app_data'])
def handle_webapp_data(message):
    print(f"📨 Данные из Mini App от {message.from_user.id}")
    if not is_subscribed(message.from_user.id):
        bot.send_message(
            message.chat.id,
            "❌ Подпишитесь на канал.",
            reply_markup=get_subscribe_button()
        )
        return
    try:
        data = json.loads(message.web_app_data.data)
        if data.get('action') == 'order':
            country = data.get('country', 'Неизвестно')
            code = data.get('code', '')
            username = data.get('username', 'Неизвестно')
            user_id = message.from_user.id
            order_text = f"""📦 НОВЫЙ ЗАКАЗ!

👤 Покупатель: @{username} (ID: {user_id})
🌍 Страна: {country}
📱 Код: {code}
🕐 Время: {time.strftime('%Y-%m-%d %H:%M:%S')}"""
            bot.send_message(SELLER_ID, order_text)
            bot.send_message(
                user_id,
                f"✅ Заказ на {country} отправлен!",
                reply_markup=get_main_menu()
            )
    except Exception as e:
        print(f"❌ Ошибка: {e}")

print("🔄 Запуск polling...")
while True:
    try:
        print("✅ Бот запущен и ждёт сообщения!")
        bot.polling(non_stop=True, interval=0, timeout=20)
    except Exception as e:
        print(f"❌ Ошибка: {e}. Перезапуск через 5 секунд...")
        time.sleep(5)
