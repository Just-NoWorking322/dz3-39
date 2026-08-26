import asyncio
import os
import random

from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

load_dotenv()

TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN', '')

MENU = ReplyKeyboardMarkup(
    [
        [KeyboardButton("🎲 Угадай число"), KeyboardButton("⭕ Крестики-нолики")],
        [KeyboardButton("✊ КНБ"), KeyboardButton("🔤 Виселица")],
        [KeyboardButton("🎲 Битва костей"), KeyboardButton("🏠 Меню")],
    ],
    resize_keyboard=True,
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "Привет! 👋\n\n"
        "Игры:\n"
        "🎲 Угадай число\n"
        "⭕ Крестики-нолики\n"
        "✊ Камень-ножницы-бумага\n"
        "🔤 Виселица\n"
        "🎲 Битва костей\n\n"
        "Команды: /guess /tictactoe /rps /hangman /dice /cancel",
        reply_markup=MENU,
    )


async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text("Выбери игру 👇", reply_markup=MENU)


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text("Игра отменена. Выбери новую 👇", reply_markup=MENU)


# ==================== УГАДАЙ ЧИСЛО ====================

async def start_guess(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    context.user_data["game"] = "guess"
    context.user_data["number"] = random.randint(1, 100)
    context.user_data["attempts"] = 0
    await update.message.reply_text(
        "🎲 Я загадал число от 1 до 100!\n"
        "Пиши числа в чат. Для отмены: /cancel",
        reply_markup=MENU,
    )


async def handle_guess(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
    if not text.isdigit():
        await update.message.reply_text("Нужно целое число от 1 до 100!")
        return
    guess = int(text)
    if guess < 1 or guess > 100:
        await update.message.reply_text("Число должно быть от 1 до 100!")
        return

    context.user_data["attempts"] += 1
    secret = context.user_data["number"]
    attempts = context.user_data["attempts"]

    if guess < secret:
        await update.message.reply_text(f"📈 Больше! (попытка {attempts})")
    elif guess > secret:
        await update.message.reply_text(f"📉 Меньше! (попытка {attempts})")
    else:
        context.user_data.clear()
        await update.message.reply_text(
            f"🎉 Верно! Это {secret}. Угадал за {attempts} попыток!",
            reply_markup=MENU,
        )


# ==================== КРЕСТИКИ-НОЛИКИ ====================

EMPTY, X, O = "⬜", "❌", "⭕"
WINS = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6),
]


def board_keyboard(board: list[str]) -> InlineKeyboardMarkup:
    rows = []
    for r in range(3):
        rows.append([
            InlineKeyboardButton(board[r * 3 + c], callback_data=f"ttt:{r * 3 + c}")
            for c in range(3)
        ])
    rows.append([InlineKeyboardButton("🔄 Новая игра", callback_data="ttt:new")])
    return InlineKeyboardMarkup(rows)


def check_winner(board: list[str]) -> str | None:
    for a, b, c in WINS:
        if board[a] == board[b] == board[c] != EMPTY:
            return board[a]
    if EMPTY not in board:
        return "draw"
    return None


def bot_move(board: list[str]) -> int:
    for mark in (O, X):
        for i in range(9):
            if board[i] == EMPTY:
                board[i] = mark
                won = check_winner(board) == mark
                board[i] = EMPTY
                if won:
                    return i
    if board[4] == EMPTY:
        return 4
    corners = [i for i in (0, 2, 6, 8) if board[i] == EMPTY]
    if corners:
        return random.choice(corners)
    return random.choice([i for i in range(9) if board[i] == EMPTY])


async def start_tictactoe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    board = [EMPTY] * 9
    context.user_data.clear()
    context.user_data["game"] = "tictactoe"
    context.user_data["board"] = board
    await update.message.reply_text(
        "⭕ Крестики-нолики\nТы — ❌, я — ⭕. Жми на клетку!",
        reply_markup=board_keyboard(board),
    )


async def tictactoe_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    action = query.data.split(":")[1]

    if action == "new":
        board = [EMPTY] * 9
        context.user_data["game"] = "tictactoe"
        context.user_data["board"] = board
        await query.edit_message_text(
            "⭕ Новая партия! Ты — ❌, я — ⭕.",
            reply_markup=board_keyboard(board),
        )
        return

    if context.user_data.get("game") != "tictactoe":
        await query.edit_message_text("Игра не активна. Выбери «Крестики-нолики» в меню.")
        return

    board = context.user_data.get("board")
    if not board:
        await query.edit_message_text("Доска потеряна. Начни новую игру.")
        return

    idx = int(action)
    if board[idx] != EMPTY:
        await query.answer("Клетка занята!", show_alert=True)
        return

    board[idx] = X
    winner = check_winner(board)
    if winner:
        await finish_ttt(query, context, board, winner)
        return

    board[bot_move(board)] = O
    context.user_data["board"] = board
    winner = check_winner(board)
    if winner:
        await finish_ttt(query, context, board, winner)
        return

    await query.edit_message_text("Твой ход! ❌", reply_markup=board_keyboard(board))


async def finish_ttt(query, context, board, winner):
    text = {X: "🎉 Ты победил!", O: "🤖 Я победил!", "draw": "🤝 Ничья!"}[winner]
    context.user_data.clear()
    await query.edit_message_text(text, reply_markup=board_keyboard(board))


# ==================== КАМЕНЬ-НОЖНИЦЫ-БУМАГА ====================

RPS_CHOICES = {
    "rock": ("✊", "Камень"),
    "scissors": ("✌️", "Ножницы"),
    "paper": ("✋", "Бумага"),
}
RPS_BEATS = {"rock": "scissors", "scissors": "paper", "paper": "rock"}


def rps_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✊ Камень", callback_data="rps:rock"),
            InlineKeyboardButton("✌️ Ножницы", callback_data="rps:scissors"),
            InlineKeyboardButton("✋ Бумага", callback_data="rps:paper"),
        ],
        [InlineKeyboardButton("🔄 Ещё раз", callback_data="rps:new")],
    ])


async def start_rps(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    context.user_data["game"] = "rps"
    context.user_data["rps_score"] = {"you": 0, "bot": 0}
    await update.message.reply_text(
        "✊ Камень — ножницы — бумага\nВыбери ход!",
        reply_markup=rps_keyboard(),
    )


async def rps_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    action = query.data.split(":")[1]

    if action == "new":
        if "rps_score" not in context.user_data:
            context.user_data["rps_score"] = {"you": 0, "bot": 0}
        context.user_data["game"] = "rps"
        score = context.user_data["rps_score"]
        await query.edit_message_text(
            f"✊ Счёт: ты {score['you']} — {score['bot']} бот\nВыбери ход!",
            reply_markup=rps_keyboard(),
        )
        return

    if action not in RPS_CHOICES:
        return

    context.user_data.setdefault("rps_score", {"you": 0, "bot": 0})
    context.user_data["game"] = "rps"
    score = context.user_data["rps_score"]

    bot_choice = random.choice(list(RPS_CHOICES))
    you_emoji, you_name = RPS_CHOICES[action]
    bot_emoji, bot_name = RPS_CHOICES[bot_choice]

    if action == bot_choice:
        result = "🤝 Ничья!"
    elif RPS_BEATS[action] == bot_choice:
        score["you"] += 1
        result = "🎉 Ты победил!"
    else:
        score["bot"] += 1
        result = "🤖 Я победил!"

    await query.edit_message_text(
        f"Ты: {you_emoji} {you_name}\n"
        f"Я: {bot_emoji} {bot_name}\n\n"
        f"{result}\n"
        f"Счёт: ты {score['you']} — {score['bot']} бот",
        reply_markup=rps_keyboard(),
    )


# ==================== ВИСЕЛИЦА ====================

HANGMAN_WORDS = [
    "питон", "телеграм", "клавиатура", "программа", "алгоритм",
    "компьютер", "интернет", "робот", "игра", "победа",
    "загадка", "праздник", "вселенная", "путешествие", "приключение",
    "шоколад", "футболист", "библиотека", "космонавт", "динозавр",
]

HANGMAN_STAGES = [
    "😊",
    "😐\n |",
    "😕\n | \n O",
    "😟\n | \n O\n |",
    "😰\n | \n O\n/|",
    "😱\n | \n O\n/|\\\n/",
    "💀\n | \n O\n/|\\\n/ \\",
]


def hangman_text(context) -> str:
    word = context.user_data["word"]
    guessed = context.user_data["guessed"]
    wrong = context.user_data["wrong"]
    masked = " ".join(c if c in guessed else "＿" for c in word)
    stage = HANGMAN_STAGES[min(wrong, len(HANGMAN_STAGES) - 1)]
    letters = ", ".join(sorted(guessed)) or "—"
    return (
        f"🔤 Виселица\n\n"
        f"{stage}\n\n"
        f"Слово: {masked}\n"
        f"Ошибки: {wrong}/6\n"
        f"Буквы: {letters}\n\n"
        f"Пиши одну букву в чат."
    )


async def start_hangman(update: Update, context: ContextTypes.DEFAULT_TYPE):
    word = random.choice(HANGMAN_WORDS)
    context.user_data.clear()
    context.user_data["game"] = "hangman"
    context.user_data["word"] = word
    context.user_data["guessed"] = set()
    context.user_data["wrong"] = 0
    await update.message.reply_text(hangman_text(context), reply_markup=MENU)


async def handle_hangman(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
    letter = text.lower().strip()
    if len(letter) != 1 or not ("а" <= letter <= "я" or letter == "ё"):
        await update.message.reply_text("Нужна одна русская буква!")
        return

    guessed = context.user_data["guessed"]
    if letter in guessed:
        await update.message.reply_text(f"Буква «{letter}» уже была!")
        return

    guessed.add(letter)
    word = context.user_data["word"]

    if letter not in word:
        context.user_data["wrong"] += 1

    wrong = context.user_data["wrong"]
    if all(c in guessed for c in word):
        context.user_data.clear()
        await update.message.reply_text(
            f"🎉 Победа! Слово: {word.upper()}",
            reply_markup=MENU,
        )
        return

    if wrong >= 6:
        context.user_data.clear()
        await update.message.reply_text(
            f"{HANGMAN_STAGES[-1]}\n\n💀 Проигрыш! Слово было: {word.upper()}",
            reply_markup=MENU,
        )
        return

    await update.message.reply_text(hangman_text(context), reply_markup=MENU)


# ==================== БИТВА КОСТЕЙ (нативные анимации TG) ====================
# Результат броска задаёт Telegram — подкрутить нельзя, только выбрать тип анимации.
# 🎲🎯🎳 = 1..6 | 🏀⚽ = 1..5 | 🎰 = 1..64

DICE_TYPES = {
    "cube": ("🎲", "Кубик", 4.0),
    "dart": ("🎯", "Дартс", 3.5),
    "ball": ("🏀", "Баскетбол", 4.0),
    "foot": ("⚽", "Футбол", 3.5),
    "bowl": ("🎳", "Боулинг", 4.0),
    "slot": ("🎰", "Слоты", 2.5),
}


def dice_pick_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🎲 Кубик", callback_data="dice:pick:cube"),
            InlineKeyboardButton("🎯 Дартс", callback_data="dice:pick:dart"),
            InlineKeyboardButton("🏀 Баскет", callback_data="dice:pick:ball"),
        ],
        [
            InlineKeyboardButton("⚽ Футбол", callback_data="dice:pick:foot"),
            InlineKeyboardButton("🎳 Боулинг", callback_data="dice:pick:bowl"),
            InlineKeyboardButton("🎰 Слоты", callback_data="dice:pick:slot"),
        ],
    ])


def dice_roll_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🎲 Бросить!", callback_data="dice:roll")],
        [InlineKeyboardButton("🔀 Сменить анимацию", callback_data="dice:change")],
    ])


async def start_dice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    context.user_data["game"] = "dice"
    context.user_data["dice_score"] = {"you": 0, "bot": 0}
    await update.message.reply_text(
        "🎲 Битва костей\n\n"
        "Используем живые анимации Telegram!\n"
        "Выбери, чем бросаем (результат честный — его задаёт сам TG):",
        reply_markup=dice_pick_keyboard(),
    )


async def dice_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    parts = query.data.split(":")
    action = parts[1]

    context.user_data.setdefault("dice_score", {"you": 0, "bot": 0})
    context.user_data["game"] = "dice"
    score = context.user_data["dice_score"]
    chat_id = query.message.chat_id

    if action == "change":
        await query.edit_message_text(
            f"Счёт: ты {score['you']} — {score['bot']} бот\nВыбери анимацию:",
            reply_markup=dice_pick_keyboard(),
        )
        return

    if action == "pick":
        kind = parts[2]
        if kind not in DICE_TYPES:
            return
        emoji, name, _ = DICE_TYPES[kind]
        context.user_data["dice_kind"] = kind
        await query.edit_message_text(
            f"{emoji} Режим: {name}\n"
            f"Счёт: ты {score['you']} — {score['bot']} бот\n\n"
            "Жми «Бросить!» — сначала твой бросок, потом мой.",
            reply_markup=dice_roll_keyboard(),
        )
        return

    if action != "roll":
        return

    kind = context.user_data.get("dice_kind", "cube")
    emoji, name, wait = DICE_TYPES.get(kind, DICE_TYPES["cube"])

    if context.user_data.get("dice_busy"):
        await query.answer("Подожди, раунд ещё идёт!", show_alert=True)
        return
    context.user_data["dice_busy"] = True

    try:
        await query.edit_message_text(f"{emoji} Бросаем ({name})...")

        await context.bot.send_message(chat_id, "Твой бросок:")
        you_msg = await context.bot.send_dice(chat_id, emoji=emoji)
        await asyncio.sleep(wait)

        await context.bot.send_message(chat_id, "Мой бросок:")
        bot_msg = await context.bot.send_dice(chat_id, emoji=emoji)
        await asyncio.sleep(wait)

        you_val = you_msg.dice.value
        bot_val = bot_msg.dice.value

        if you_val > bot_val:
            score["you"] += 1
            result = "🎉 Ты победил!"
        elif you_val < bot_val:
            score["bot"] += 1
            result = "🤖 Я победил!"
        else:
            result = "🤝 Ничья!"

        await context.bot.send_message(
            chat_id,
            f"{emoji} Итог раунда ({name})\n"
            f"Ты: {you_val}  |  Я: {bot_val}\n\n"
            f"{result}\n"
            f"Счёт: ты {score['you']} — {score['bot']} бот",
            reply_markup=dice_roll_keyboard(),
        )
    finally:
        context.user_data["dice_busy"] = False


# ==================== РОУТЕР ====================

async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (update.message.text or "").strip()

    routes = {
        ("🏠 Меню", "Меню"): menu,
        ("🎲 Угадай число", "Угадай число"): start_guess,
        ("⭕ Крестики-нолики", "Крестики-нолики"): start_tictactoe,
        ("✊ КНБ", "КНБ", "Камень ножницы бумага"): start_rps,
        ("🔤 Виселица", "Виселица"): start_hangman,
        ("🎲 Битва костей", "Битва костей"): start_dice,
    }
    for keys, handler in routes.items():
        if text in keys:
            await handler(update, context)
            return

    game = context.user_data.get("game")
    if game == "guess":
        await handle_guess(update, context, text)
        return
    if game == "hangman":
        await handle_hangman(update, context, text)
        return

    await update.message.reply_text("Выбери игру кнопкой ниже 👇", reply_markup=MENU)


def register_handlers(app: Application) -> None:
    app.add_handler(CommandHandler('start', start))
    app.add_handler(CommandHandler('menu', menu))
    app.add_handler(CommandHandler('cancel', cancel))
    app.add_handler(CommandHandler('guess', start_guess))
    app.add_handler(CommandHandler('tictactoe', start_tictactoe))
    app.add_handler(CommandHandler('rps', start_rps))
    app.add_handler(CommandHandler('hangman', start_hangman))
    app.add_handler(CommandHandler('dice', start_dice))
    app.add_handler(CallbackQueryHandler(tictactoe_callback, pattern=r'^ttt:'))
    app.add_handler(CallbackQueryHandler(rps_callback, pattern=r'^rps:'))
    app.add_handler(CallbackQueryHandler(dice_callback, pattern=r'^dice:'))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))


def build_application() -> Application:
    if not TOKEN:
        raise RuntimeError('TELEGRAM_BOT_TOKEN не задан в окружении / .env')
    app = Application.builder().token(TOKEN).build()
    register_handlers(app)
    return app


def main():
    app = build_application()
    print('Бот запущен (polling)...')
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
