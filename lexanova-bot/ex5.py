"""
Assistant handlers (general Q&A, links, utilities)
Author: N H Padma Priya
License: MIT (see LICENSE)
"""
import re
import logging
import csv
import requests
import datetime
import random
import asyncio
import aiohttp
import math
import io
import os
from deep_translator import GoogleTranslator
from gtts import gTTS
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    MessageHandler,
    filters,
    CommandHandler,
    CallbackContext,
    ContextTypes

)
import cohere
from config.settings import OPENWEATHER_API_KEY, NEWS_API_KEY, COHERE_API_KEY, INTERVIEW_URL, LEXANOVA_URL, TODO_LIST_URL

# Constants
JOKE_API_URL = "https://v2.jokeapi.dev/joke/Any"
CURRENCY_API_URL = "https://api.frankfurter.app/latest"

# Password Generator Constants
LETTERS = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l',
           'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z',
           'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O',
           'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']
NUMBERS = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9']
SYMBOLS = ['!', '#', '$', '%', '&', '(', ')', '*', '+']

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Cohere client
co = cohere.Client(COHERE_API_KEY)

class ParagraphDatabase:
    def __init__(self):
        self.paragraphs = {}

    def load_from_csv(self, file_path):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    topic = row['topic'].strip().lower()
                    self.paragraphs[topic] = row['paragraph']
            logger.info(f"Loaded {len(self.paragraphs)} paragraphs from CSV")
        except Exception as e:
            logger.error(f"Error loading CSV: {e}")

# Initialize paragraph database
CSV_FILE_PATH = os.path.join(os.path.dirname(__file__), "paragraph.csv")
paragraph_db = ParagraphDatabase()
paragraph_db.load_from_csv(CSV_FILE_PATH)


async def start(update: Update, context: CallbackContext) -> None:
    hour = datetime.datetime.now().hour
    greeting = "Good morning! ☀" if 5 <= hour < 12 else \
        "Good afternoon! 🌤" if 12 <= hour < 18 else \
            "Good evening! 🌙"
    intro = f"{greeting} I'm Lexanova, your AI assistant! How can I help you today?"
    await update.message.reply_text(intro)
    await send_voice_message(update, context, intro)

async def get_news():
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                    f"https://newsapi.org/v2/top-headlines?country=us&apiKey={NEWS_API_KEY}"
            ) as response:
                data = await response.json()
                return "\n".join([f"📰 {art['title']}" for art in data['articles'][:3]])
    except Exception as e:
        return f"❌ News error: {str(e)}"


async def show_lexanova(update: Update, context: CallbackContext) -> None:
    await update.message.reply_text(f"Here is the Lexanova link:\n🚀[Lexanova]({LEXANOVA_URL}) ",parse_mode="Markdown")

async def show_todo_list(update: Update, context: CallbackContext) -> None:
    await update.message.reply_text(f"Here is your To-Do List:\n 📋[To-Do List]({TODO_LIST_URL}) ",
                                   parse_mode="Markdown")

async def show_interview_link(update: Update, context: CallbackContext) -> None:
    await update.message.reply_text(
        f"Click below to start the Interview Assistant:\n🎙[Interview Interface]({INTERVIEW_URL})",
        parse_mode="Markdown")


async def get_weather(city: str):
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                    f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={OPENWEATHER_API_KEY}&units=metric"
            ) as response:
                data = await response.json()
                temp = data['main']['temp']
                desc = data['weather'][0]['description']
                return f"🌦 {city.title()}: {temp}°C | {desc.capitalize()}"
    except Exception as e:
        return f"❌ Weather error: {str(e)}"

async def get_joke():
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(JOKE_API_URL) as response:
                data = await response.json()
                return f"😂 {data['setup']}\n{data['delivery']}" if data['type'] == 'twopart' else f"😂 {data['joke']}"
    except Exception as e:
        return f"❌ Joke error: {str(e)}"

async def convert_currency(amount: float, from_curr: str, to_curr: str):
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                    f"{CURRENCY_API_URL}?amount={amount}&from={from_curr.upper()}&to={to_curr.upper()}"
            ) as response:
                data = await response.json()
                return f"💱 {amount} {from_curr.upper()} = {data['rates'][to_curr.upper()]} {to_curr.upper()}"
    except Exception as e:
        return f"❌ Currency error: {str(e)}"

async def process_reminder(update: Update, context: CallbackContext):
    match = re.search(r"remind me in (\d+) (minute|hour|day)s? to (.+)", update.message.text, re.IGNORECASE)
    if not match:
        return "❌ Format: 'remind me in X minutes/hours/days to ...'"

    quantity, unit, message = match.groups()
    multipliers = {'minute': 60, 'hour': 3600, 'day': 86400}

    context.job_queue.run_once(
        send_reminder,
        int(quantity) * multipliers[unit],
        chat_id=update.effective_chat.id,
        data=message
    )
    return f"⏰ Reminder set for {quantity} {unit}(s)!"

async def send_reminder(context: CallbackContext):
    await context.bot.send_message(context.job.chat_id, text=f"⏰ REMINDER: {context.job.data}")
    await send_voice_message(context.bot, context, f"Reminder: {context.job.data}")

async def generate_password(update: Update, context: CallbackContext):
    context.user_data.update({
        'password_state': 'letters',
        'nr_letters': 0,
        'nr_symbols': 0,
        'nr_numbers': 0
    })
    await update.message.reply_text("🔐 Password Generator\nHow many letters?")

async def handle_password_input(update: Update, context: CallbackContext):
    state = context.user_data['password_state']

    try:
        if state == 'letters':
            context.user_data['nr_letters'] = int(update.message.text)
            context.user_data['password_state'] = 'symbols'
            await update.message.reply_text("How many symbols?")

        elif state == 'symbols':
            context.user_data['nr_symbols'] = int(update.message.text)
            context.user_data['password_state'] = 'numbers'
            await update.message.reply_text("How many numbers?")

        elif state == 'numbers':
            context.user_data['nr_numbers'] = int(update.message.text)
            context.user_data['password_state'] = 'tough'
            await update.message.reply_text("Shuffle for stronger password? (y/n)")

        elif state == 'tough':
            password = [
                *random.choices(LETTERS, k=context.user_data['nr_letters']),
                *random.choices(SYMBOLS, k=context.user_data['nr_symbols']),
                *random.choices(NUMBERS, k=context.user_data['nr_numbers'])
            ]
            if update.message.text.lower() == 'y':
                random.shuffle(password)

            await update.message.reply_text(f"🔑 Generated Password:\n{''.join(password)}")
            context.user_data.clear()
    except ValueError:
        await update.message.reply_text("Please enter a valid number!")

async def send_voice_message(update_or_bot, context, text):
    try:
        tts = gTTS(text=text, lang='en')
        with io.BytesIO() as audio_file:
            tts.write_to_fp(audio_file)
            audio_file.seek(0)
            if isinstance(update_or_bot, Update):
                await update_or_bot.message.reply_voice(voice=audio_file)
            else:
                await update_or_bot.send_voice(chat_id=context.job.chat_id, voice=audio_file)
    except Exception as e:
        logger.error(f"Voice message error: {str(e)}")

def is_wh_question(text):
    text = text.lower().strip()
    return any(text.startswith(w) for w in ['what', 'who', 'where', 'why', 'when', 'how', 'define'])

async def get_answer_from_cohere(question):
    try:
        response = await asyncio.to_thread(co.generate,
            model='command-light-nightly',
            prompt=f"Answer briefly: {question}",
            max_tokens=100,
            temperature=0.3,
        )
        return response.generations[0].text.strip()
    except Exception as e:
        logger.error(f"Error talking to Cohere: {e}")
        return "⚠ Sorry, couldn't get an answer."

async def handle_message(update: Update, context: CallbackContext):
    text = update.message.text.lower()
    response = ""

    if context.user_data.get('password_state'):
        await handle_password_input(update, context)
        return

    # Exact Q&A matches
    exact_responses = {
        "how are you": "I’m doing great! Thanks for asking. I hope you're doing well too.",
        "what is your name": "My name is Lexanova! Nice to meet you.",
        "who are you": "My name is Lexanova! Nice to meet you.",
        "do you eat food": "I don’t need food like humans, but I do “consume” data to keep learning!",
        "do you sleep": "Nope! I’m always awake and ready to help whenever you need me.",
        "can you feel emotions": "I don’t have real emotions, but I can understand and respond to how you’re feeling.",
        "what do you do for fun": "Helping you is my favorite thing to do! I also enjoy learning new things.",
        "do you have friends": "Well, if you count all the people who talk to me, then yes, I have lots of friends!",
        "can you think for yourself": "I can analyze and generate responses, but I don’t have independent thoughts like humans do.",
        "do you have a favorite color": "I like all colors! But if I had to choose, I’d say blue—it reminds me of the vast sky and the internet.",
        "what is your favorite food": "I don’t eat, but if I could, I think I’d love digital cookies!"
    }

    for phrase in exact_responses:
        if phrase in text:
            response = exact_responses[phrase]
            break

    # Command processing
    if not response:
        if 'news' in text:
            response = await get_news()
        elif 'weather' in text:
            if city := re.search(r'weather in (.+)', text, re.IGNORECASE):
                response = await get_weather(city.group(1).strip())
        elif 'joke' in text:
            response = await get_joke()
        elif 'time' in text:
            response = f"⏰ {datetime.datetime.now().strftime('%I:%M %p')}"
        elif 'date' in text:
            response = f"📅 {datetime.datetime.now().strftime('%A, %B %d, %Y')}"
        elif 'convert' in text:
            if match := re.search(r'convert (\d+\.?\d*) (\w+) to (\w+)', text, re.IGNORECASE):
                response = await convert_currency(*match.groups())
        elif 'remind' in text:
            response = await process_reminder(update, context)
        elif 'password' in text:
            await generate_password(update, context)
            return
        elif 'translate' in text:
            if match := re.search(r'translate (.+) to (\w+)', text, re.IGNORECASE):
                text_to_translate, lang = match.groups()
                try:
                    translated = GoogleTranslator(source='auto', target=lang).translate(text_to_translate)
                    response = f"🌍 {lang.upper()}: {translated}"
                except Exception as e:
                    response = f"❌ Translation error: {str(e)}"
        elif 'paragraph' in text:
            if topic := re.search(r'paragraph on (.+)', text, re.IGNORECASE):
                response = paragraph_db.paragraphs.get(topic.group(1).lower()) or await get_answer_from_cohere(
                    f"Write a paragraph about {topic.group(1)}")
        elif 'exit' in text or 'bye' in text:
            response = "👋 Goodbye! Have a great day!"
        elif 'calculate' in text:
            if expr := re.search(r'calculate (.+)', text, re.IGNORECASE):
                try:
                    cleaned_expr = re.sub(r'[^0-9+\-*/().]', '', expr.group(1))
                    result = eval(cleaned_expr, {"_builtins_": None}, {"math": math})
                    response = f"🧮 Result: {cleaned_expr} = {result}"
                except Exception as e:
                    response = f"❌ Calculation error: {str(e)}"
        elif is_wh_question(text):
            response = await get_answer_from_cohere(text)
        elif "i want to see lexanova" in text:
           response = await show_lexanova(update, context)
        elif "to-do list" in text:
           response = await show_todo_list(update, context)
        elif "practice interview" in text:
           response = await show_interview_link(update, context)
        else:
            response = await get_answer_from_cohere(text)

    if response:
        await update.message.reply_text(response)
        await send_voice_message(update, context, response)

def register_handlers(application):
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))

# def main():
#     app = ApplicationBuilder().token(BOT_TOKEN).build()
#     app.add_handler(CommandHandler("start", start))
#     app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
#     logger.info("Lexanova is running...")
#     app.run_polling()
#
# if __name__ == "__main__":
#     main()