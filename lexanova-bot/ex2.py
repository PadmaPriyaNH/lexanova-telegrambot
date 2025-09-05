"""
Games & tools handlers
Author: N H Padma Priya
License: MIT (see LICENSE)
"""
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackContext


# Hosted game links on GitHub (Updated with 2 more games)
game_links = {
    "🎮 Snake Game": "https://padmapriyanh.github.io/snake-game/",
    "❌⭕ Tic Tac Toe": "https://padmapriyanh.github.io/tic-tac-toe/",
    "🃏 Memory Card Game": "https://padmapriyanh.github.io/memory-card/",
    "🧠 Quiz Game": "https://padmapriyanh.github.io/quiz-game/",
    "🐦 Flappy Bird Game": "https://padmapriyanh.github.io/flappy-bird/",
    "🚗 Road Rumble Game": "https://padmapriyanh.github.io/car-game/"
}

# Other tool links
calculator_link = "https://padmapriyanh.github.io/calculator/"
analog_clock_link = "https://padmapriyanh.github.io/analog-clock/"
digital_clock_link = "https://padmapriyanh.github.io/digital-clock/"
calendar_link = "https://padmapriyanh.github.io/calendar/"


# 🎮 Show game selection buttons
async def show_games(update: Update, context: CallbackContext) -> None:
    """Sends an inline keyboard with game options."""
    keyboard = [[InlineKeyboardButton(name, url=link)] for name, link in game_links.items()]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text("🎲 Choose a game to play:", parse_mode="Markdown", reply_markup=reply_markup)


# 🖩 Show calculator link
async def show_calculator(update: Update, context: CallbackContext) -> None:
    """Sends the calculator link separately when user types 'calculator'."""
    await update.message.reply_text(f"🖩 Click here to open the Calculator: [Open Calculator]({calculator_link})", parse_mode="Markdown")


# ⏳ Show analog clock link
async def show_analog_clock(update: Update, context: CallbackContext) -> None:
    """Sends the analog clock link when the user types 'analog clock'."""
    await update.message.reply_text(f"⏳ Click here to see the Analog Clock: [Analog Clock]({analog_clock_link})", parse_mode="Markdown")


# 🕒 Show digital clock link
async def show_digital_clock(update: Update, context: CallbackContext) -> None:
    """Sends the digital clock link when the user types 'digital clock'."""
    await update.message.reply_text(f"🕒 Click here to see the Digital Clock: [Digital Clock]({digital_clock_link})", parse_mode="Markdown")


# 📆 Show calendar link
async def send_calendar(update: Update, context: CallbackContext) -> None:
    """Handles calendar requests."""
    await update.message.reply_text(f"📆 Click here to open the Calendar: [Open Calendar]({calendar_link})", parse_mode="Markdown")


def register_handlers(app):
    """Register handlers from File 2 (Games & Tools)."""
    app.add_handler(CommandHandler("playgames", show_games))
    app.add_handler(MessageHandler(filters.TEXT & filters.Regex("(?i)^play games$"), show_games))
    app.add_handler(MessageHandler(filters.TEXT & filters.Regex("(?i)^calculator$"), show_calculator))
    app.add_handler(MessageHandler(filters.TEXT & filters.Regex("(?i)^analog clock$"), show_analog_clock))
    app.add_handler(MessageHandler(filters.TEXT & filters.Regex("(?i)^digital clock$"), show_digital_clock))
    app.add_handler(MessageHandler(filters.TEXT & filters.Regex("(?i)^calendar$"),send_calendar))


# 🚀 Start the bot
# def main():
#     """Start the bot."""
#     app = Application.builder().token(TOKEN).build()
#
#     # 🎮 Command to trigger game selection
#     app.add_handler(CommandHandler("playgames", show_games))
#     app.add_handler(MessageHandler(filters.TEXT & filters.Regex("(?i)^play games$"), show_games))
#
#     # 🖩 Calculator
#     app.add_handler(MessageHandler(filters.TEXT & filters.Regex("(?i)^calculator$"), show_calculator))
#
#     # ⏳ Analog clock
#     app.add_handler(MessageHandler(filters.TEXT & filters.Regex("(?i)^analog clock$"), show_analog_clock))
#
#     # 🕒 Digital clock
#     app.add_handler(MessageHandler(filters.TEXT & filters.Regex("(?i)^digital clock$"), show_digital_clock))
#
#     # 📆 Calendar
#     app.add_handler(MessageHandler(filters.TEXT & filters.Regex("(?i)^calendar$"), send_calendar))


# #     print("🤖 Bot is running...")
# #     app.run_polling()
# #
# #
# # if __name__ == "__main__":
# #     main()