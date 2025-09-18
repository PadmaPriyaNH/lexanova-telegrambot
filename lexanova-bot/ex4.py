"""
Code generator handlers
Author: N H Padma Priya
License: MIT (see LICENSE)
"""
import os
import pandas as pd
import numpy as np
from telegram import Update
from telegram.ext import CommandHandler, MessageHandler, ContextTypes, filters
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import html
import logging
import re
from pathlib import Path

# Configure environment and paths via centralized settings
from config.settings import TRANSFORMERS_CACHE, CODEBANKER_CSV_PATH, DEFAULT_CODEBANKER_CSV

if TRANSFORMERS_CACHE:
    os.environ['TRANSFORMERS_CACHE'] = TRANSFORMERS_CACHE

CSV_PATH = CODEBANKER_CSV_PATH

# Set up logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Resolve CSV path robustly (env may be set to invalid absolute path)
if not Path(CSV_PATH).is_file():
    alt1 = str(DEFAULT_CODEBANKER_CSV)
    if Path(alt1).is_file():
        logger.info(f"Using default codebanker path: {alt1}")
        CSV_PATH = alt1
    else:
        alt2 = os.path.join(os.path.dirname(__file__), "codebanker.csv")
        if Path(alt2).is_file():
            logger.info(f"Using local codebanker path: {alt2}")
            CSV_PATH = alt2
        else:
            logger.warning(
                f"codebanker.csv not found at {CSV_PATH}, {alt1}, or {alt2}. The next read may fail."
            )

try:
    # Load and prepare CSV data
    df = pd.read_csv(
        CSV_PATH,
        quotechar='"',
        quoting=1,
        on_bad_lines='warn',
        engine='python'
    )
    df = df.dropna(subset=['Code Snippet'])
    df['search_text'] = df['Purpose/Tag'] + ' ' + df['Code Snippet']

    # Load ML model
    model = SentenceTransformer('all-MiniLM-L6-v2')
    embeddings = model.encode(df['search_text'].tolist())

except Exception as e:
    logger.error(f"Initialization failed: {str(e)}")
    raise


async def generatecode_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler for /generatecode command"""
    help_text = (
        "🤖 Code Generation Bot\n\n"
        "Use the format:\n"
        "• generate python code for reversing a string\n"
        "• generate java code for binary search\n"
        "• generate c++ code for sorting\n\n"
        "I'll find the best matching code snippet!"
    )
    await update.message.reply_text(help_text)


async def handle_query(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Process structured code generation queries"""
    try:
        query = update.message.text.lower().strip()
        if not re.match(r'^generate\s+\w+\s+code\s+for\s+.+', query):
            return  # Skip if query is not in the right format

        query_embed = model.encode([query])
        similarities = cosine_similarity(query_embed, embeddings)
        best_idx = np.argmax(similarities)
        best_match = df.iloc[best_idx]

        response = (
            f"<b>{best_match['Language']}: {best_match['Purpose/Tag']}</b>\n"
            f"<pre>{html.escape(best_match['Code Snippet'].strip())}</pre>"
        )
        await update.message.reply_text(response, parse_mode='HTML')

    except Exception as e:
        logger.error(f"Query error: {str(e)}")
        await update.message.reply_text("⚠ Error processing request. Please try again with different wording.")


def register_handlers(app):
    """Register handlers for the code generation module"""
    app.add_handler(CommandHandler("generatecode", generatecode_command))

    # Only handle messages that begin with 'generate' and mention 'code'
    generate_filter = filters.TEXT & filters.Regex(r'(?i)^generate\s+\w+\s+code\s+for\s+.+')
    app.add_handler(MessageHandler(generate_filter, handle_query))