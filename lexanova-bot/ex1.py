"""
Media and utilities handlers
Author: N H Padma Priya
License: MIT (see LICENSE)
"""
import requests
import yt_dlp
from bs4 import BeautifulSoup
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, MessageHandler, CommandHandler, filters, CallbackContext, ConversationHandler
from config.settings import ORS_API_KEY, UNSPLASH_ACCESS_KEY

# API keys are read from environment via config.settings

# Conversation states
CHOOSING_FORMAT = 1


# 🎵 Fetch song link
def get_direct_media_link(song_name, media_type):
    search_query = f"ytsearch1:{song_name} song"
    ydl_opts = {"quiet": True, "noplaylist": True}

    if media_type == "audio":
        ydl_opts["format"] = "bestaudio/best"
    else:
        ydl_opts["format"] = "best"

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(search_query, download=False)
        if "entries" in info and len(info["entries"]) > 0:
            return info["entries"][0]["url"]
    return None


def get_recipe_instructions(recipe_name):
    """Fetch recipe details from TheMealDB API"""
    BASE_URL = "https://www.themealdb.com/api/json/v1/1/search.php"

    params = {"s": recipe_name}
    response = requests.get(BASE_URL, params=params)

    if response.status_code == 200:
        data = response.json()
        if data["meals"]:
            meal = data["meals"][0]  # Get the first recipe match
            instructions = meal['strInstructions'].replace("\r", "").split(".")  # Ensuring proper splitting
            formatted_instructions = "\n".join([f"⭐ {step.strip()}." for step in instructions if step.strip()])

            recipe_details = (
                f"🍽 {meal['strMeal']}\n"
                f"📌 Category: {meal['strCategory']}\n"
                f"🌍 Cuisine: {meal['strArea']}\n\n"
                f"📜 Instructions:\n{formatted_instructions}\n\n"
                f"🛒 Ingredients:\n"
            )

            # Add ingredients dynamically
            for i in range(1, 21):
                ingredient = meal[f"strIngredient{i}"]
                measure = meal[f"strMeasure{i}"]
                if ingredient and ingredient.strip():
                    recipe_details += f"  - {measure} {ingredient}\n"

            # Add image and YouTube link
            recipe_details += f"\n🖼 Image: [Click Here]({meal['strMealThumb']})\n"
            if meal["strYoutube"]:
                recipe_details += f"▶ YouTube Tutorial: [Watch Here]({meal['strYoutube']})"

            return recipe_details
        else:
            return "❌ Sorry, no recipe found for that name."
    else:
        return "⚠ Error fetching recipe. Please try again later."




# 📌 Handle song request - Step 1: Ask for format
async def play_song(update: Update, context: CallbackContext) -> int:
    text = update.message.text.lower()

    if text.startswith("play the song "):
        song_name = text[14:].strip()
        context.user_data["song_name"] = song_name

        keyboard = [["Audio 🎵", "Video 🎥"]]
        reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True)
        await update.message.reply_text("Do you want audio or video?", reply_markup=reply_markup)

        return CHOOSING_FORMAT

    # 📌 Handle song request - Step 2: Provide Link


async def play_in_browser(update: Update, context: CallbackContext) -> int:
    media_type = "audio" if "audio" in update.message.text.lower() else "video"
    song_name = context.user_data.get("song_name", "")

    direct_link = get_direct_media_link(song_name, media_type)
    if direct_link:
        await update.message.reply_text(
            f"🎶 Here is your {media_type} link:\n[Click to Play]({direct_link})",
            parse_mode="Markdown"
        )
    else:
        await update.message.reply_text("⚠ Could not find the song!")

    return ConversationHandler.END


# 📌 Handle recipe request
async def handle_recipe(update: Update, context: CallbackContext) -> None:
    text = update.message.text.lower()

    if text.startswith("recipe for "):
        recipe_name = text[11:].strip()
        recipe_result = get_recipe_instructions(recipe_name)
        await update.message.reply_text(recipe_result)


# 🌍 Fetch image from Unsplash
def fetch_image(query):
    url = f"https://api.unsplash.com/photos/random?query={query}&client_id={UNSPLASH_ACCESS_KEY}"
    response = requests.get(url)

    if response.status_code == 200:
        return response.json()["urls"]["regular"]
    return None


# 📸 Handle image request
async def send_image(update: Update, context: CallbackContext) -> None:
    text = update.message.text.lower()

    if text.startswith("send me an image of "):
        query = text[20:].strip()
        image_url = fetch_image(query)

        if image_url:
            await update.message.reply_photo(photo=image_url, caption=f"🖼 Image of {query}")
        else:
            await update.message.reply_text("⚠ Could not find an image!")


# 🚗 Get coordinates
def get_coordinates(place):
    url = f"https://api.openrouteservice.org/geocode/search?api_key={ORS_API_KEY}&text={place}"
    response = requests.get(url)
    data = response.json()
    if data['features']:
        return data['features'][0]['geometry']['coordinates']
    return None


# 🚗 Fetch step-by-step directions
def get_directions(start, destination):
    start_coords = get_coordinates(start)
    dest_coords = get_coordinates(destination)

    if not start_coords or not dest_coords:
        return "⚠ Couldn't determine one or both locations."

    url = 'https://api.openrouteservice.org/v2/directions/driving-car'
    headers = {'Authorization': ORS_API_KEY, 'Content-Type': 'application/json'}
    body = {'coordinates': [start_coords, dest_coords]}

    response = requests.post(url, json=body, headers=headers)
    data = response.json()

    if 'routes' in data:
        route = data['routes'][0]
        distance = route['summary']['distance'] / 1000
        duration = route['summary']['duration'] / 60

        steps = "\n".join(
            [f"➡ {step['instruction']}" for step in route["segments"][0]["steps"]]
        )

        return f"🚗 Directions from {start} to {destination}:\n\n📏 Distance: {distance:.2f} km\n⏳ Time: {duration:.2f} minutes\n\n🛣 **Route:\n{steps}"

    return "⚠ Sorry, couldn't fetch directions."


# 📍 Handle directions request
async def directions_command(update: Update, context: CallbackContext):
    """Handle the directions command by extracting locations and returning detailed directions."""
    text = update.message.text.lower().strip()

    # Extract places from the input text
    if text.startswith("directions from"):
        parts = text.replace("directions from", "").strip().split(" to ")
        if len(parts) != 2:
            await update.message.reply_text("⚠ Please use the format: directions from [start] to [destination]", parse_mode="Markdown")
            return
        start, destination = parts
    elif len(context.args) >= 2:
        start = context.args[0]
        destination = " ".join(context.args[1:])
    else:
        await update.message.reply_text("⚠ Usage: directions from [start] to [destination]", parse_mode="Markdown")
        return

    # Fetch directions
    result = get_directions(start, destination)
    await update.message.reply_text(result, parse_mode="Markdown")


def register_handlers(app):
    """Register handlers from File 1."""
    # app.add_handler(CommandHandler("start", start_command))

    # Conversation handler for song requests
    conv_handler = ConversationHandler(
        entry_points=[MessageHandler(filters.TEXT & filters.Regex("^play the song "), play_song)],
        states={CHOOSING_FORMAT: [MessageHandler(filters.TEXT & filters.Regex("^(Audio|Video)"), play_in_browser)]},
        fallbacks=[],
    )

    app.add_handler(conv_handler)
    app.add_handler(MessageHandler(filters.TEXT & filters.Regex("^recipe for "), handle_recipe))
    app.add_handler(MessageHandler(filters.TEXT & filters.Regex("^send me an image of "), send_image))
    app.add_handler(MessageHandler(filters.TEXT & filters.Regex("^directions "), directions_command))

# 🚀 Start the bot
# def main():
#     app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
#
#     conv_handler = ConversationHandler(
#         entry_points=[MessageHandler(filters.TEXT & filters.Regex("^play the song "), play_song)],
#         states={CHOOSING_FORMAT: [MessageHandler(filters.TEXT & ~filters.COMMAND, play_in_browser)]},
#         fallbacks=[],
#     )
#
#     app.add_handler(conv_handler)
#     app.add_handler(MessageHandler(filters.TEXT & filters.Regex("^recipe for "), handle_recipe))
#     app.add_handler(MessageHandler(filters.TEXT & filters.Regex("^send me an image of "), send_image))
#     app.add_handler(MessageHandler(filters.TEXT & filters.Regex("^directions "), directions_command))
#     # app.add_handler(CommandHandler("directions", directions_command))
#
#     print("🤖 Bot is running...")
#     app.run_polling()
#
#
# if __name__ == "__main__":
#     main()