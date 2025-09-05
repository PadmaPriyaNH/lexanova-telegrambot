"""
Kids learning handlers
Author: N H Padma Priya
License: MIT (see LICENSE)
"""
import requests
import random
import re
from gtts import gTTS
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, CallbackContext

# Fetch a random short rhyme
def get_rhyme():
    url = "https://poetrydb.org/linecount/4"
    response = requests.get(url)
    if response.status_code == 200:
        poems = response.json()
        poem = random.choice(poems)  # Pick a random poem
        title = poem.get("title", "Unknown Poem")
        lines = "\n".join(poem.get("lines", []))
        return f"{title}\n\n{lines}"
    return "Sorry, I couldn't find a rhyme right now."

# A to Z (ABC Song)
def get_abc_song():
    return ("A B C D E F G,\n"
            "H I J K L M N O P,\n"
            "Q R S, T U V,\n"
            "W X Y and Z,\n"
            "Now I know my ABCs,\n"
            "Next time won't you sing with me!")

# A for Apple, B for Ball, ... Z
def get_alphabet_words():
    words = {
        "A": "Apple", "B": "Ball", "C": "Cat", "D": "Dog", "E": "Elephant",
        "F": "Fish", "G": "Goat", "H": "Hat", "I": "Ice-cream", "J": "Jug",
        "K": "Kite", "L": "Lion", "M": "Monkey", "N": "Nest", "O": "Orange",
        "P": "Parrot", "Q": "Queen", "R": "Rabbit", "S": "Sun", "T": "Tiger",
        "U": "Umbrella", "V": "Violin", "W": "Watch", "X": "Xylophone", "Y": "Yak", "Z": "Zebra"
    }
    return "\n".join([f"{letter} for {word}" for letter, word in words.items()])

# Numbers 1 to 50 (One 1, Two 2, ...)
def get_numbers():
    num_words = [
        "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten",
        "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen", "Twenty",
        "Twenty-one", "Twenty-two", "Twenty-three", "Twenty-four", "Twenty-five",
        "Twenty-six", "Twenty-seven", "Twenty-eight", "Twenty-nine", "Thirty",
        "Thirty-one", "Thirty-two", "Thirty-three", "Thirty-four", "Thirty-five",
        "Thirty-six", "Thirty-seven", "Thirty-eight", "Thirty-nine", "Forty",
        "Forty-one", "Forty-two", "Forty-three", "Forty-four", "Forty-five",
        "Forty-six", "Forty-seven", "Forty-eight", "Forty-nine", "Fifty"
    ]
    return "\n".join([f"{num_words[i-1]} {i}" for i in range(1, 51)])

# ✅ Multiplication Tables (Up to 100)
def get_multiplication_table(number, limit=10):
    return "\n".join([f"{number} × {i} = {number * i}" for i in range(1, limit + 1)])

# Convert text to speech
def text_to_speech(text, filename="output.mp3"):
    tts = gTTS(text=text, lang="en", slow=False)
    tts.save(filename)

# Send Rhymes
async def send_rhyme(update: Update, context: CallbackContext):
    rhyme = get_rhyme()
    await update.message.reply_text(rhyme)
    text_to_speech(rhyme)
    with open("output.mp3", "rb") as audio:
        await update.message.reply_voice(voice=audio)

# Send ABC Song
async def send_abc(update: Update, context: CallbackContext):
    abc_song = get_abc_song()
    await update.message.reply_text(abc_song)
    text_to_speech(abc_song)
    with open("output.mp3", "rb") as audio:
        await update.message.reply_voice(voice=audio)

# Send Alphabet Words (A for Apple, B for Ball, ...)
async def send_alphabet_words(update: Update, context: CallbackContext):
    alphabet_text = get_alphabet_words()
    await update.message.reply_text(alphabet_text)
    text_to_speech(alphabet_text)
    with open("output.mp3", "rb") as audio:
        await update.message.reply_voice(voice=audio)

# Send Numbers 1 to 50
async def send_numbers(update: Update, context: CallbackContext):
    numbers_text = get_numbers()
    await update.message.reply_text(numbers_text)
    text_to_speech(numbers_text)
    with open("output.mp3", "rb") as audio:
        await update.message.reply_voice(voice=audio)

# Send Multiplication Tables
async def send_table(update: Update, context: CallbackContext):
    message = update.message.text.lower()
    match = re.search(r"(?i)(\d+)\s*(table|times table|multiplication)", message)
    if match:
        number = int(match.group(1))
        table_text = get_multiplication_table(number, limit=100)
        await update.message.reply_text(f"Multiplication Table of {number} (up to 100):\n\n{table_text}")
        text_to_speech(table_text)
        with open("output.mp3", "rb") as audio:
            await update.message.reply_voice(voice=audio)
    else:
        await update.message.reply_text("Please specify a number. Example: '5 table' or '12 times table'.")

# Main function to run the bot
# Register handlers in the provided Application instance
def register_handlers(app):
    app.add_handler(MessageHandler(filters.TEXT & filters.Regex(r"(?i)rhyme"), send_rhyme))
    app.add_handler(MessageHandler(filters.TEXT & filters.Regex(r"(?i)abc song"), send_abc))
    app.add_handler(MessageHandler(filters.TEXT & filters.Regex(r"(?i)alphabet|a for apple"), send_alphabet_words))
    app.add_handler(MessageHandler(filters.TEXT & filters.Regex(r"(?i)numbers"), send_numbers))
    app.add_handler(MessageHandler(filters.TEXT & filters.Regex(r"(?i)(\d+)\s*(table|times table|multiplication)"), send_table))
    # application.run_polling()
#
# if __name__ == "__main__":
#     main()