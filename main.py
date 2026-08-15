import telebot
import os
import time
import json
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, KeyboardButton, ReplyKeyboardMarkup, WebAppInfo

print("🚀 Загрузка переменных окружения...")

# --- ЗАГРУЗКА ПЕРЕМЕННЫХ ---
BOT_TOKEN = os.getenv('BOT_TOKEN')
CHANNEL_ID = os.getenv('CHANNEL_ID')
SELLER_ID = os.getenv('SELLER_ID')
WEBAPP_URL = os.getenv('WEBAPP_URL')

print(f"✅ Токен загружен: {'ДА' if BOT_TOKEN else 'НЕТ'}")
print(f"✅ CHANNEL_ID загружен: {'ДА' if CHANNEL_ID else 'НЕТ'}")
print(f"✅ SELLER_ID загружен: {'ДА' if SELLER_ID else 'НЕТ'}")
print(f"✅ WEBAPP_URL загружен: {'ДА' if WEBAPP_URL else 'НЕТ'}")

if not all([BOT_TOKEN, CHANNEL_ID, SELLER_ID, WEBAPP_URL]):
    print("❌ ОШИБКА: Не все переменные загружены!")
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
    """Кнопка подписки на канал @fluxsshop"""
    keyboard = InlineKeyboardMarkup()
    btn = InlineKeyboardButton("📢 Подписаться на канал", url="https://t.me/fluxsshop")
    keyboard.add(btn)
    return keyboard

def get_check_button():
    """Кнопка проверки подписки"""
    keyboard = InlineKeyboardMarkup()
    btn = InlineKeyboardButton("✅ Проверить подписку", callback_data="check_sub")
    keyboard.add(btn)
    return keyboard

def get_webapp_button():
    """Кнопка для открытия мини-приложения"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=False)
    btn = KeyboardButton("🛒 Сделать заказ", web_app=WebAppInfo(WEBAPP_URL))
    keyboard.add(btn)
    return keyboard

def get_webapp_inline_button():
    """Инлайн-кнопка для открытия мини-приложения (под сообщением)"""
    keyboard = InlineKeyboardMarkup()
    btn = InlineKeyboardButton("🚀 Перейти в мини-приложение", web_app=WebAppInfo(WEBAPP_URL))
    keyboard.add(btn)
    return keyboard

def get_buy_button():
    """Кнопка 'Купить' для связи с продавцом"""
    keyboard = InlineKeyboardMarkup()
    btn = InlineKeyboardButton("🛒 Купить", url="https://t.me/iadza")
    keyboard.add(btn)
    return keyboard

def get_main_menu():
    """Главное меню для подписанных пользователей"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True, row_width=1)
    btn1 = KeyboardButton("🛒 Сделать заказ", web_app=WebAppInfo(WEBAPP_URL))
    btn2 = KeyboardButton("📋 Список стран")
    btn3 = KeyboardButton("🛒 Купить (связь с продавцом)")
    keyboard.add(btn1, btn2, btn3)
    return keyboard

# --- ОБРАБОТЧИКИ КОМАНД ---

@bot.message_handler(commands=['start'])
def start_command(message):
    """Команда /start"""
    print(f"📨 /start от {message.from_user.id}")
    user_id = message.from_user.id
    
    if is_subscribed(user_id):
        # ОТПРАВЛЯЕМ ПРИВЕТСТВИЕ + ССЫЛКУ НА МИНИ-ПРИЛОЖЕНИЕ
        bot.send_message(
            message.chat.id,
            "👋 Здравствуйте, перейдите пожалуйста в мини приложение.",
            reply_markup=get_webapp_inline_button()
        )
        # Дополнительно показываем главное меню
        bot.send_message(
            message.chat.id,
            "Или выберите действие в меню ниже:",
            reply_markup=get_main_menu()
        )
    else:
        bot.send_message(
            message.chat.id,
            "❌ Для доступа к боту подпишитесь на наш канал @fluxsshop.",
            reply_markup=get_subscribe_button()
        )
        bot.send_message(
            message.chat.id,
            "После подписки нажмите кнопку ниже для проверки:",
            reply_markup=get_check_button()
        )

# --- ОБРАБОТЧИК ТЕКСТОВЫХ СООБЩЕНИЙ ---

@bot.message_handler(func=lambda message: True)
def all_messages(message):
    """Обработка всех текстовых сообщений"""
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
        bot.send_message(
            message.chat.id,
            "📱 Открываю каталог..."
        )
    
    elif text == "📋 Список стран":
        bot.send_message(
            message.chat.id,
            f"📋 Вот что есть в наличии:\n{COUNTRIES_LIST}",
            reply_markup=get_buy_button()
        )
    
    elif text == "🛒 Купить (связь с продавцом)":
        bot.send_message(
            message.chat.id,
            "📞 Свяжитесь с продавцом по кнопке ниже:",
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
            "Или используйте кнопки меню для заказа.",
            reply_markup=get_main_menu()
        )

# --- ОБРАБОТЧИК КНОПКИ "ПРОВЕРИТЬ ПОДПИСКУ" ---

@bot.callback_query_handler(func=lambda call: call.data == "check_sub")
def check_subscription(call):
    """Проверка подписки по нажатию кнопки"""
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
            "👋 Здравствуйте, перейдите пожалуйста в мини приложение.",
            reply_markup=get_webapp_inline_button()
        )
        bot.send_message(
            user_id,
            "Или выберите действие в меню ниже:",
            reply_markup=get_main_menu()
        )
    else:
        bot.answer_callback_query(call.id, "❌ Вы ещё не подписались на @fluxsshop!", show_alert=True)

# --- ОБРАБОТЧИК ДАННЫХ ИЗ МИНИ-ПРИЛОЖЕНИЯ ---

@bot.message_handler(content_types=['web_app_data'])
def handle_webapp_data(message):
    """Получение данных из мини-приложения"""
    print(f"📨 Получены данные из Mini App от {message.from_user.id}")
    
    if not is_subscribed(message.from_user.id):
        bot.send_message(
            message.chat.id,
            "❌ Для заказа подпишитесь на канал @fluxsshop.",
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
            
            order_text = f"""📦 НОВЫЙ ЗАКАЗ (Mini App)!

👤 Покупатель: @{username} (ID: {user_id})
🌍 Страна: {country}
📱 Код: {code}
🕐 Время: {time.strftime('%Y-%m-%d %H:%M:%S')}

Свяжитесь с покупателем!"""
            
            bot.send_message(SELLER_ID, order_text)
            
            bot.send_message(
                user_id,
                f"✅ Заказ на {country} отправлен продавцу!\nОжидайте, с вами свяжутся.",
                reply_markup=get_webapp_inline_button()
            )
            bot.send_message(
                user_id,
                "Для нового заказа перейдите в мини-приложение или выберите действие:",
                reply_markup=get_main_menu()
            )
            
        else:
            bot.send_message(
                message.chat.id,
                "⚠️ Неизвестная команда из приложения.",
                reply_markup=get_main_menu()
            )
            
    except json.JSONDecodeError as e:
        print(f"❌ Ошибка парсинга JSON: {e}")
        bot.send_message(message.chat.id, "❌ Ошибка обработки заказа.", reply_markup=get_main_menu())
    except Exception as e:
        print(f"❌ Общая ошибка: {e}")
        bot.send_message(message.chat.id, "❌ Произошла ошибка.", reply_markup=get_main_menu())

# --- ЗАПУСК БОТА ---

print("🔄 Запуск polling...")
while True:
    try:
        print("✅ Бот запущен и ждёт сообщения!")
        bot.polling(non_stop=True, interval=0, timeout=20)
    except Exception as e:
        print(f"❌ Ошибка в polling: {e}. Перезапуск через 5 секунд...")
        time.sleep(5)
