import telebot
import os
import time

print("🚀 Загрузка переменных окружения...")

BOT_TOKEN = os.getenv('BOT_TOKEN')
CHANNEL_ID = os.getenv('CHANNEL_ID')

print(f"✅ Токен загружен: {'ДА' if BOT_TOKEN else 'НЕТ'}")
print(f"✅ CHANNEL_ID загружен: {'ДА' if CHANNEL_ID else 'НЕТ'}")

if not BOT_TOKEN or not CHANNEL_ID:
    print("❌ ОШИБКА: Не удалось загрузить переменные окружения!")
    print("❌ Проверьте, что в Render добавлены BOT_TOKEN и CHANNEL_ID")
    exit(1)

bot = telebot.TeleBot(BOT_TOKEN)
print("🤖 Бот создан")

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

@bot.message_handler(func=lambda message: True)
def all_messages(message):
    print(f"📨 Получено сообщение от {message.from_user.id}: {message.text}")
    try:
        if is_subscribed(message.from_user.id):
            bot.reply_to(message, "Здравствуйте, вот что есть в наличии")
            print("✅ Ответ отправлен")
        else:
            keyboard = telebot.types.InlineKeyboardMarkup()
            btn = telebot.types.InlineKeyboardButton("📢 Подписаться на канал", url="https://t.me/FluxSshop")
            keyboard.add(btn)
            bot.send_message(message.chat.id, "Подпишитесь на канал для доступа.", reply_markup=keyboard)
            print("❌ Пользователь не подписан")
    except Exception as e:
        print(f"❌ Ошибка при обработке сообщения: {e}")

@bot.message_handler(commands=['start'])
def start_command(message):
    print(f"📨 Получена команда /start от {message.from_user.id}")
    all_messages(message)

print("🔄 Запуск polling...")
while True:
    try:
        print("✅ Бот запущен и ждёт сообщения!")
        bot.polling(non_stop=True, interval=0, timeout=20)
    except Exception as e:
        print(f"❌ Ошибка в polling: {e}. Перезапуск через 5 секунд...")
        time.sleep(5)
