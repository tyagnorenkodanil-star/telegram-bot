import random
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = "8638632078:AAEFlHy7KsYE8lBrIbh0LJ1yLBXxvUyzlVI"

user_numbers = {}

# --- КНОПКИ ---
main_menu = ReplyKeyboardMarkup(
    [
        ["🎯 Вгадай число", "✂️ Камінь Ножиці Папір"],
        ["🧠 Вікторина", "🎰 Слот"],
        ["😈 Правда або дія"]
    ],
    resize_keyboard=True
)

rps_menu = ReplyKeyboardMarkup(
    [["камінь", "ножиці", "папір"]],
    resize_keyboard=True
)

# --- START ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🎮 Обери гру:", reply_markup=main_menu)

# --- ВГАДАЙ ЧИСЛО ---
async def guess_game(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # сброс других игр
    context.user_data.pop("answer", None)

    number = random.randint(1, 10)
    user_numbers[update.effective_user.id] = number
    await update.message.reply_text("Я загадав число 1-10 👇")

async def guess(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id not in user_numbers:
        return

    try:
        g = int(update.message.text)
        n = user_numbers[user_id]

        if g == n:
            await update.message.reply_text("🔥 Вгадав!", reply_markup=main_menu)
            del user_numbers[user_id]
        elif g < n:
            await update.message.reply_text("Більше ⬆️")
        else:
            await update.message.reply_text("Менше ⬇️")
    except ValueError:
        await update.message.reply_text("Введи число!")

# --- КАМІНЬ НОЖИЦІ ПАПІР ---
async def rps_game(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # сброс других игр
    user_numbers.pop(update.effective_user.id, None)
    context.user_data.pop("answer", None)

    await update.message.reply_text("Обери:", reply_markup=rps_menu)

async def rps_play(update: Update, context: ContextTypes.DEFAULT_TYPE):
    choices = ["камінь", "ножиці", "папір"]
    user = update.message.text.lower()

    if user not in choices:
        return

    bot = random.choice(choices)

    if user == bot:
        result = "Нічия 🤝"
    elif (user == "камінь" and bot == "ножиці") or \
         (user == "ножиці" and bot == "папір") or \
         (user == "папір" and bot == "камінь"):
        result = "Ти виграв 😎"
    else:
        result = "Я виграв 😈"

    await update.message.reply_text(f"Я: {bot}\n{result}", reply_markup=main_menu)

# --- ВІКТОРИНА ---
questions = [
    ("Столиця України?", "київ"),
    ("2+2?", "4"),
    ("Колір неба?", "синій")
]

async def quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # сброс других игр
    user_numbers.pop(update.effective_user.id, None)

    q = random.choice(questions)
    context.user_data["answer"] = q[1]
    await update.message.reply_text(q[0])

async def quiz_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if "answer" not in context.user_data:
        return

    if update.message.text.lower() == context.user_data["answer"]:
        await update.message.reply_text("✅ Правильно!", reply_markup=main_menu)
    else:
        await update.message.reply_text("❌ Неправильно", reply_markup=main_menu)

    del context.user_data["answer"]

# --- СЛОТ ---
async def slot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # сброс игр
    user_numbers.pop(update.effective_user.id, None)
    context.user_data.pop("answer", None)

    symbols = ["🍒", "🍋", "💎", "🔥"]
    roll = [random.choice(symbols) for _ in range(3)]

    if len(set(roll)) == 1:
        result = "💰 ДЖЕКПОТ!"
    else:
        result = "😢 Спробуй ще"

    await update.message.reply_text(" | ".join(roll) + "\n" + result, reply_markup=main_menu)

# --- ПРАВДА АБО ДІЯ ---
truths = ["Твій секрет?", "Кого любиш?", "Чого боїшся?"]
dares = ["Заспівай пісню", "Напиши комусь ❤️", "Зроби 10 присідань"]

async def tod(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # сброс игр
    user_numbers.pop(update.effective_user.id, None)
    context.user_data.pop("answer", None)

    if random.choice([True, False]):
        await update.message.reply_text("Правда:\n" + random.choice(truths), reply_markup=main_menu)
    else:
        await update.message.reply_text("Дія:\n" + random.choice(dares), reply_markup=main_menu)

# --- ОБРАБОТКА ТЕКСТА ---
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    if text == "🎯 Вгадай число":
        await guess_game(update, context)
    elif text == "✂️ Камінь Ножиці Папір":
        await rps_game(update, context)
    elif text in ["камінь", "ножиці", "папір"]:
        await rps_play(update, context)
    elif text == "🧠 Вікторина":
        await quiz(update, context)
    elif text == "🎰 Слот":
        await slot(update, context)
    elif text == "😈 Правда або дія":
        await tod(update, context)
    elif "answer" in context.user_data:
        await quiz_answer(update, context)
    elif update.effective_user.id in user_numbers:
        await guess(update, context)

# --- MAIN ---
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

app.run_polling()
