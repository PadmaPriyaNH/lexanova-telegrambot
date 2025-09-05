"""
Lexanova Telegram Bot entrypoint
Author: N H Padma Priya
License: MIT (see LICENSE)
"""
from telegram.ext import Application, CommandHandler, ContextTypes
import os
import sys
# Ensure project root is on sys.path for absolute imports like 'config.settings'
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
from telegram import Update, BotCommand, InlineKeyboardButton, InlineKeyboardMarkup
import logging
import html
from ex1 import register_handlers as register_file1_handlers
from ex2 import register_handlers as register_file2_handlers
from ex3 import register_handlers as register_file3_handlers
from ex4 import register_handlers as register_file4_handlers
from ex5 import register_handlers as register_file5, show_lexanova, show_todo_list, show_interview_link

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Telegram Bot token is read from environment for security
TOKEN = os.getenv("BOT_TOKEN")

async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    menu_text = (
        "<b>Lexanova Bot — Menu</b>\n\n"
        "<b>Core commands</b>\n"
        "• /start — Start the bot and greeting\n"
        "• /menu — Show this menu\n"
        "• /help — Help and features\n"
        "• /playgames — Open mini games chooser\n"
        "• /generatecode — Retrieve code snippets by intent\n"
        "• /lexanova — Open the Lexanova site\n"
        "• /todo — Open the To‑Do list\n"
        "• /interview — Open the Interview Interface\n\n"
        "<b>Smart assistant (type these)</b>\n"
        "• News: <code>news</code>\n"
        "• Weather: <code>weather in &lt;city&gt;</code>\n"
        "• Joke: <code>joke</code>\n"
        "• Time: <code>time</code>   Date: <code>date</code>\n"
        "• Currency: <code>convert 100 USD to INR</code>\n"
        "• Reminder: <code>remind me in 15 minutes to drink water</code>\n"
        "• Password: <code>password</code> (guided)\n"
        "• Translate: <code>translate hello to spanish</code>\n"
        "• Paragraph: <code>paragraph on the solar system</code>\n"
        "• Calculate: <code>calculate (2+3*4)/5</code>\n"
        "• Q&A: ask <i>what/who/where/why/when/how</i> questions\n\n"
        "<b>Media and info</b>\n"
        "• Music: <code>play the song shape of you</code> → choose Audio/Video\n"
        "• Recipe: <code>recipe for chicken-your preference</code>\n"
        "• Image: <code>send me an image of sunset beach</code>\n"
        "• Directions: <code>directions from bangalore to chennai-your preference</code>\n\n"
        "<b>Kids learning</b>\n"
        "• <code>rhyme</code>   • <code>abc song</code>   • <code>alphabet</code>   • <code>numbers</code>\n"
        "• <code>5 table</code>   • <code>12 times table</code>\n\n"
        "<b>Code generator</b>\n"
        "• <code>generate python code for reversing a string</code>\n"
        "• <code>generate java code for binary search</code>\n\n"
        "Shortcuts: use the buttons below to open Lexanova, To‑Do, or the Interview UI.\n"
    )

    keyboard = [
        [
            InlineKeyboardButton("🚀 Lexanova", url="https://padmapriyanh.github.io/lexanova/"),
            InlineKeyboardButton("📋 To‑Do", url="https://padmapriyanh.github.io/todo-list/")
        ],
        [InlineKeyboardButton("🎙 Interview", url="http://127.0.0.1:8000")]
    ]

    await update.message.reply_text(menu_text, parse_mode='HTML', reply_markup=InlineKeyboardMarkup(keyboard))

async def post_init(app: Application):
    # Configure the Telegram commands menu shown in the client
    await app.bot.set_my_commands([
        BotCommand("start", "Start the bot"),
        BotCommand("menu", "Show available features"),
        BotCommand("help", "Help and features"),
        BotCommand("playgames", "Open mini games menu"),
        BotCommand("generatecode", "Generate code from examples"),
        BotCommand("lexanova", "Open the Lexanova site"),
        BotCommand("todo", "Open the To-Do list"),
        BotCommand("interview", "Open the Interview Interface"),
    ])

def main():
    """Initialize the Telegram bot and register all handlers."""
    if not TOKEN:
        logger.error("BOT_TOKEN environment variable is not set. Aborting.")
        return
    app = Application.builder().token(TOKEN).build()

    # Register handlers from both files

    register_file1_handlers(app)
    register_file2_handlers(app)
    register_file3_handlers(app)
    register_file4_handlers(app)
    register_file5(app)

    # /menu command and set up bot commands menu
    app.add_handler(CommandHandler("menu", menu))
    app.add_handler(CommandHandler("help", menu))
    # Map commands in menu to real handlers
    app.add_handler(CommandHandler("lexanova", show_lexanova))
    app.add_handler(CommandHandler("todo", show_todo_list))
    app.add_handler(CommandHandler("interview", show_interview_link))

    app.post_init = post_init

    logger.info("🤖 Bot is running...")
    try:
        app.run_polling()
    except Exception as e:
        logger.exception(f"Bot terminated due to an error: {e}")


if __name__ == "__main__":
    main()