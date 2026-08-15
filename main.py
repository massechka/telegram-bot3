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
# ЭТА ПЕРЕМЕННАЯ — ССЫЛКА НА ВАШЕ МИНИ-ПРИЛОЖЕНИЕ ИЗ NETLIFY
WEBAPP_URL = os.getenv('WEBAPP_URL') 

print(f"✅ Токен загружен: {'ДА' if BOT_TOKEN else 'НЕТ'}")
print(f"✅ CHANNEL_ID загружен: {'ДА' if CHANNEL_ID else 'НЕТ'}")
print(f"✅ SELLER_ID загружен: {'ДА' if SELLER_ID else 'НЕТ'}")
print(f"✅ WEBAPP_URL загружен: {'ДА' if WEBAPP_URL else 'НЕТ'}")

# Проверка, что все переменные есть
if not all([BOT_TOKEN, CHANNEL_ID, SELLER_ID, WEBAPP_URL]):
    print("❌ ОШИБКА: Не все переменные загружены! Проверьте Render.")
    print("❌ Убедитесь, что добавили WEBAPP_URL")
    exit(1)

bot = telebot.TeleBot(BOT_TOKEN)
print("🤖 Бот создан")

# --- ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ---

def is_subscribed(user_id):
    """Проверка подписки на канал"""
    try:
        member = bot.get_chat_member(CHANNEL_ID, user_id)
        return member.status in ['creator', 'administrator', 'member']
    except Exception as e:
        print(f"❌ Ошибка проверки подписки: {e}")
        return False

def get_subscribe_button():
    """Кнопка подписки на канал"""
    keyboard = InlineKeyboardMarkup()
    btn = InlineKeyboardButton("📢 Подписаться на канал", url="https://t.me/FluxSshop")  # ЗАМЕНИТЕ
    keyboard.add(btn)
    return keyboard

def get_webapp_button():
    """Кнопка для открытия мини-приложения"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=False)
    # Создаем кнопку с типом WebApp и передаем нашу ссылку
    btn = KeyboardButton("🛒 Сделать заказ", web_app=WebAppInfo(WEBAPP_URL))
    keyboard.add(btn)
    return keyboard

def get_buy_button():
    """Кнопка 'Купить' для связи с продавцом (старая логика)"""
    keyboard = InlineKeyboardMarkup()
    btn = InlineKeyboardButton("🛒 Купить", url="https://t.me/iadza")
    keyboard.add(btn)
    return keyboard

# --- ОБРАБОТЧИКИ КОМАНД ---

@bot.message_handler(commands=['start'])
def start_command(message):
    """Команда /start"""
    print(f"📨 /start от {message.from_user.id}")
    user_id = message.from_user.id
    
    if is_subscribed(user_id):
        # Если подписан, показываем кнопку с мини-приложением
        bot.send_message(
            message.chat.id,
            "Здравствуйте! Нажмите кнопку ниже, чтобы выбрать страну и сделать заказ:",
            reply_markup=get_webapp_button()
        )
    else:
        # Если не подписан, просим подписаться
        bot.send_message(
            message.chat.id,
            "❌ Для доступа к боту подпишитесь на наш канал:",
            reply_markup=get_subscribe_button()
        )

@bot.message_handler(func=lambda message: True)
def all_messages(message):
    """Обработка всех текстовых сообщений"""
    print(f"📨 Сообщение от {message.from_user.id}: {message.text}")
    user_id = message.from_user.id
    
    if is_subscribed(user_id):
        # Показываем кнопку с мини-приложением
        bot.send_message(
            message.chat.id,
            "Выберите страну в каталоге:",
            reply_markup=get_webapp_button()
        )
    else:
        bot.send_message(
            message.chat.id,
            "❌ Для доступа подпишитесь на канал.",
            reply_markup=get_subscribe_button()
        )

# --- ОБРАБОТЧИК ДАННЫХ ИЗ МИНИ-ПРИЛОЖЕНИЯ ---
@bot.message_handler(content_types=['web_app_data'])
def handle_webapp_data(message):
    """Получение данных из мини-приложения"""
    print(f"📨 Получены данные из Mini App от {message.from_user.id}")
    
    try:
        # Распаковываем JSON, который отправило приложение
        data = json.loads(message.web_app_data.data)
        
        # Проверяем, что это заказ
        if data.get('action') == 'order':
            country = data.get('country', 'Неизвестно')
            code = data.get('code', '')
            username = data.get('username', 'Неизвестно')
            user_id = message.from_user.id
            
            # Формируем сообщение для продавца
            order_text = f"""📦 НОВЫЙ ЗАКАЗ!

👤 Покупатель: @{username} (ID: {user_id})
🌍 Страна: {country}
📱 Код: {code}
🕐 Время: {time.strftime('%Y-%m-%d %H:%M:%S')}

Свяжитесь с покупателем!"""
            
            # Отправляем заказ продавцу
            bot.send_message(SELLER_ID, order_text)
            
            # Отправляем подтверждение пользователю
            bot.send_message(
                user_id, 
                f"✅ Ваш заказ на {country} отправлен продавцу!\n\nОжидайте, с вами свяжутся в ближайшее время."
            )
            
            # Дополнительно показываем кнопку с каталогом
            bot.send_message(
                user_id,
                "Для нового заказа нажмите кнопку ниже:",
                reply_markup=get_webapp_button()
            )
            
        else:
            print(f"⚠️ Неизвестное действие: {data}")
            
    except json.JSONDecodeError as e:
        print(f"❌ Ошибка парсинга JSON: {e}")
        bot.send_message(message.chat.id, "❌ Произошла ошибка при обработке заказа. Попробуйте снова.")
    except Exception as e:
        print(f"❌ Общая ошибка: {e}")
        bot.send_message(message.chat.id, "❌ Произошла ошибка. Попробуйте позже.")

# --- КНОПКА "ПРОВЕРИТЬ ПОДПИСКУ" (если осталась) ---
@bot.callback_query_handler(func=lambda call: call.data == "check_sub")
def check_subscription(call):
    user_id = call.from_user.id
    if is_subscribed(user_id):
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text="✅ Подписка подтверждена! Выберите страну:",
            reply_markup=get_webapp_button()
        )
    else:
        bot.answer_callback_query(call.id, "❌ Вы ещё не подписались!", show_alert=True)

# --- ЗАПУСК БОТА ---
print("🔄 Запуск polling...")
while True:
    try:
        print("✅ Бот запущен и ждёт сообщения!")
        bot.polling(non_stop=True, interval=0, timeout=20)
    except Exception as e:
        print(f"❌ Ошибка в polling: {e}. Перезапуск через 5 секунд...")
        time.sleep(5)
