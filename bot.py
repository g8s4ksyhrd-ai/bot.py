import telebot
from telebot import types
from getpass import getpass

ADMIN_ID = 5585303852  # Замените на ваш цифровой ID из @userinfobot

token = getpass("Введи токен бота (ввод не отображается): ").strip()
bot = telebot.TeleBot(token)

# Словарь для хранения выбранной категории пользователя
user_categories = {}


# Функция создания клавиатуры с категориями (как на фото)
def get_categories_keyboard():
    keyboard = types.InlineKeyboardMarkup(row_width=2)
    btn1 = types.InlineKeyboardButton(
        "📚 Учёба", callback_data="cat_Учёба"
    )
    btn2 = types.InlineKeyboardButton(
        "🏛 Проблема в колледже", callback_data="cat_Проблема в колледже"
    )
    btn3 = types.InlineKeyboardButton(
        "💻 Техническая проблема", callback_data="cat_Техническая проблема"
    )
    btn4 = types.InlineKeyboardButton(
        "💡 Предложение", callback_data="cat_Предложение"
    )
    btn5 = types.InlineKeyboardButton("❓ Другое", callback_data="cat_Другое")

    keyboard.add(btn1, btn2, btn3, btn4, btn5)
    return keyboard


@bot.message_handler(commands=["start"])
def send_welcome(message):
    # Сбрасываем категорию при старте
    user_categories[message.chat.id] = None

    bot.send_message(
        message.chat.id,
        "Привет! Это бот помощи студентам IT STEP.\n\n"
        "Выбери категорию вопроса:",
        reply_markup=get_categories_keyboard(),
    )


# Обработка нажатий на инлайн-кнопки (вкладки)
@bot.callback_query_handler(func=lambda call: call.data.startswith("cat_"))
def callback_category(call):
    category_name = call.data.replace("cat_", "")
    user_categories[call.message.chat.id] = category_name

    # Редактируем сообщение, показывая выбранную категорию (как на скриншоте)
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=f"Категория: 🟢 {category_name}\n\n"
        f"Теперь напиши своё сообщение.\n"
        f"Оно будет отправлено администратору анонимно.",
    )


@bot.message_handler(func=lambda message: True)
def handle_messages(message):
    chat_id = message.chat.id

    # Если пишет студент
    if chat_id != ADMIN_ID:
        # Проверяем, выбрал ли он категорию
        category = user_categories.get(chat_id)
        if not category:
            bot.send_message(
                chat_id,
                "Пожалуйста, сначала выберите категорию с помощью кнопок выше или отправьте /start.",
                reply_markup=get_categories_keyboard(),
            )
            return

        user_info = (
            f"@{message.from_user.username}"
            if message.from_user.username
            else message.from_user.first_name
        )

        # Пересылаем вопрос вам (админу) с указанием категории
        bot.send_message(
            ADMIN_ID,
            f"📩 Новый вопрос!\n"
            f"Категория: {category}\n"
            f"От: {user_info} (ID: {chat_id}):\n\n{message.text}",
        )

        bot.send_message(chat_id, "✅ Сообщение отправлено!\nСпасибо за обратную связь.")

        # Сбрасываем категорию после отправки, чтобы пользователь мог задать новый вопрос
        user_categories[chat_id] = None

    # Если отвечаете вы (админ) через Reply
    elif message.reply_to_message:
        try:
            lines = message.reply_to_message.text.split("\n")
            # Ищем строчку с ID студента в пересланном сообщении
            student_id_line = [l for l in lines if "ID: " in l][0]
            student_id = int(student_id_line.split("ID: ")[1].replace(")", ""))

            bot.send_message(
                student_id,
                f"📥 Ответ от администрации:\n\n{message.text}",
            )
            bot.send_message(chat_id, "✅ Ответ отправлен студенту!")
        except Exception as e:
            bot.send_message(
                chat_id,
                "⚠️ Ошибка при отправке ответа. Убедитесь, что делаете Reply (Ответить) именно на сообщение с вопросом.",
            )


print("Бот с вкладками запущен и работает...")
bot.infinity_polling()