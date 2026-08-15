import telebot
import os
import time
import json
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, KeyboardButton, ReplyKeyboardMarkup, WebAppInfo

print("🚀 Запуск бота...")

# ==========================================
# 🔥 ВАШИ ДАННЫЕ (исправлены):
# ==========================================
BOT_TOKEN = "8917418368:AAFzB9LzRbNnYUF8YCK7ILKoGhWWnBLvXs4"
CHANNEL_ID = "-1004393648334"  # ⚠️ ПРОВЕРЬТЕ ЭТО ЧЕРЕЗ @getmyid_bot
SELLER_ID = "7389526173"       # ⚠️ ПРОВЕРЬТЕ ЭТО (ID @iadza)
WEBAPP_URL = "https://keen-pika-acbb17.netlify.app"  # ⚠️ УБРАЛ СЛЕШ В КОНЦЕ
# ==========================================

print(f"✅ Токен: {'ДА' if BOT_TOKEN else 'НЕТ'}")
print(f"✅ CHANNEL_ID: {'ДА' if CHANNEL_ID else 'НЕТ'}")
print(f"✅ SELLER_ID: {'ДА' if SELLER_ID else 'НЕТ'}")
print(f"✅ WEBAPP_URL: {'ДА' if WEBAPP_URL else 'НЕТ'}")

if not all([BOT_TOKEN, CHANNEL_ID, SELLER_ID, WEBAPP_URL]):
    print("❌ ОШИБКА: Не все данные введены!")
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

# --- ФУНКЦИИ КНОПОК ---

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

# --- ПРОВЕРКА ПОДПИСКИ (С ЗАЩИТОЙ ОТ ОШИБОК) ---

def is_subscribed(user_id):
    try:
        member = bot.get_chat_member(CHANNEL_ID, user_id)
        return member.status in ['creator', 'administrator', 'member']
    except Exception as e:
        print(f"❌ Ошибка проверки подписки: {e}")
        # Если бот не может проверить (нет прав или неверный ID) - возвращаем False
        return False

# --- ОБРАБОТЧИК КОМАНДЫ /start ---

@bot.message_handler(commands=['start'])
def start_command(message):
    try:
        print(f"📨 /start от {message.from_user.id}")
        user_id = message.from_user.id
        
        if is_subscribed(user_id):
            bot.send_message(
                message.chat.id,
                "👋 Здравствуйте! Выберите действие:",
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
    except Exception as e:
        print(f"❌ Ошибка в start_command: {e}")

# --- ОБРАБОТЧИК ТЕКСТОВЫХ СООБЩЕНИЙ ---

@bot.message_handler(func=lambda message: True)
def all_messages(message):
    try:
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
                "👋 Используйте кнопки меню.",
                reply_markup=get_main_menu()
            )
    except Exception as e:
        print(f"❌ Ошибка в all_messages: {e}")

# --- ОБРАБОТЧИК КНОПКИ "ПРОВЕРИТЬ ПОДПИСКУ" ---

@bot.callback_query_handler(func=lambda call: call.data == "check_sub")
def check_subscription(call):
    try:
        print(f"📨 Проверка подписки от {call.from_user.id}")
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
                "👋 Выберите действие:",
                reply_markup=get_main_menu()
            )
        else:
            bot.answer_callback_query(call.id, "❌ Вы ещё не подписались!", show_alert=True)
    except Exception as e:
        print(f"❌ Ошибка в check_subscription: {e}")

# --- ОБРАБОТЧИК ДАННЫХ ИЗ МИНИ-ПРИЛОЖЕНИЯ (САМЫЙ ВАЖНЫЙ) ---

@bot.message_handler(content_types=['web_app_data'])
def handle_webapp_data(message):
    try:
        print(f"📨 Данные из Mini App от {message.from_user.id}")
        user_id = message.from_user.id
        
        # Проверяем подписку
        if not is_subscribed(user_id):
            bot.send_message(
                user_id,
                "❌ Для заказа подпишитесь на канал @fluxsshop.",
                reply_markup=get_subscribe_button()
            )
            return
        
        # Парсим данные
        data = json.loads(message.web_app_data.data)
        print(f"📦 Получены данные: {data}")
        
        if data.get('action') == 'order':
            country = data.get('country', 'Неизвестно')
            code = data.get('code', '')
            username = data.get('username', 'Неизвестно')
            
            # Отправляем заказ продавцу
            order_text = f"""📦 НОВЫЙ ЗАКАЗ!

👤 Покупатель: @{username} (ID: {user_id})
🌍 Страна: {country}
📱 Код: {code}
🕐 Время: {time.strftime('%Y-%m-%d %H:%M:%S')}"""
            
            # ПЫТАЕМСЯ ОТПРАВИТЬ ПРОДАВЦУ
            try:
                bot.send_message(SELLER_ID, order_text)
                print(f"✅ Заказ отправлен продавцу {SELLER_ID}")
                # Подтверждение пользователю
                bot.send_message(
                    user_id,
                    f"✅ Заказ на {country} отправлен продавцу!\nОжидайте, с вами свяжутся.",
                    reply_markup=get_main_menu()
                )
            except Exception as e:
                print(f"❌ НЕ УДАЛОСЬ ОТПРАВИТЬ ПРОДАВЦУ: {e}")
                bot.send_message(
                    user_id,
                    "❌ Ошибка отправки заказа. Попробуйте позже или свяжитесь с продавцом вручную: @iadza",
                    reply_markup=get_main_menu()
                )
            
        else:
            bot.send_message(
                user_id,
                "⚠️ Неизвестная команда.",
                reply_markup=get_main_menu()
            )
            
    except json.JSONDecodeError as e:
        print(f"❌ Ошибка JSON: {e}")
        try:
            bot.send_message(
                message.chat.id,
                "❌ Ошибка обработки заказа. Попробуйте снова.",
                reply_markup=get_main_menu()
            )
        except:
            pass
    except Exception as e:
        print(f"❌ Ошибка в handle_webapp_data: {e}")
        try:
            bot.send_message(
                message.chat.id,
                "❌ Произошла ошибка. Попробуйте снова.",
                reply_markup=get_main_menu()
            )
        except:
            pass

# --- ЗАПУСК БОТА С АВТОПЕРЕЗАПУСКОМ ---

print("🔄 Запуск polling...")

while True:
    try:
        print("✅ Бот запущен и ждёт сообщения!")
        bot.polling(non_stop=True, interval=1, timeout=30)
    except Exception as e:
        print(f"❌ Ошибка в polling: {e}")
        print("🔄 Перезапуск через 5 секунд...")
        time.sleep(5)
