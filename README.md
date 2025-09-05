# Lexanova Telegram Bot

Production-ready, modular, and configurable Telegram bot with multiple features:
- Smart assistant (news, weather, jokes, reminders, translation, Q&A, currency conversion, calculator)
- Media and info (music links, recipes, images, directions)
- Kids learning (rhymes, ABC, alphabet, numbers, multiplication tables)
- Code generator using semantic search
- UI links: Lexanova site, To‑Do app, Interview interface

This repository is organized for security, configurability, and deployment. Secrets are read from environment variables and not hardcoded.


## Table of Contents
- Features
- Architecture
- Requirements
- Configuration (Environment Variables)
- Running Locally
- Running All Services
- Testing and Linting
- Deployment (Docker, Compose)
- Project Structure
- Security Notes


## Features
- /menu and /help provide an index of all capabilities
- Slash commands: /playgames, /generatecode, /lexanova, /todo, /interview
- Message triggers (e.g., "news", "weather in <city>") for assistant features


## Architecture
- Centralized configuration in `config/settings.py`
  - All tokens and API keys are read from environment variables
  - URLs, paths, and model cache locations are configurable
  - Standard logging configuration helper
- Modular handlers located under `lexanova-bot/` (ex1..ex5)
  - Each handler exposes a `register_handlers(app)` function
- Orchestration via `run_all.py` to start the interview UI, analyzer, and bot


## Requirements
- Python 3.10+
- Pip

Install dependencies:

```
pip install -r requirements.txt
```

Optional (for local env file support and dev tooling):

```
pip install python-dotenv pytest pytest-asyncio flake8 black isort
```


## Configuration (Environment Variables)
Set these environment variables before running. Example values are provided below.

Required:
- BOT_TOKEN=telegram_bot_token

Common:
- OPENWEATHER_API_KEY=...
- NEWS_API_KEY=...
- COHERE_API_KEY=...
- ORS_API_KEY=...
- UNSPLASH_ACCESS_KEY=...

Optional:
- TRANSFORMERS_CACHE=/path/to/hf/cache
- CODEBANKER_CSV_PATH=/path/to/codebanker.csv
- INTERVIEW_URL=http://127.0.0.1:8000
- LEXANOVA_URL=https://padmapriyanh.github.io/lexanova/
- TODO_LIST_URL=https://padmapriyanh.github.io/todo-list/
- LOG_LEVEL=INFO

Windows (cmd):
```
set BOT_TOKEN=your_telegram_token
set OPENWEATHER_API_KEY=...
...
```

PowerShell:
```
$env:BOT_TOKEN="your_telegram_token"
```

Linux/macOS:
```
export BOT_TOKEN=your_telegram_token
```


## Running Locally
Run only the bot:

```
set BOT_TOKEN=your_telegram_token
python lexanova-bot\mainfile.py
```

You should see logs indicating the bot is polling.


## Running All Services
The orchestrator will start the analyzer (:5000), the interview UI (:8000), and the Telegram bot:

```
set BOT_TOKEN=your_telegram_token
python run_all.py
```

The orchestrator streams logs from each service and terminates them on Ctrl+C.


## Testing and Linting
Suggested dev setup:

- Install dev dependencies:
  - `python -m pip install python-dotenv pytest pytest-asyncio flake8 black isort`
- Run tests:
  - `pytest -q`
- Format and lint:
  - `black .`
  - `isort .`
  - `flake8`

Test scaffolding (to be added under `tests/`):
- `test_settings.py` — validates environment loading/defaults
- `test_menu_text.py` — menu content builder (refactor menu to a function for testing)
- `test_parsers.py` — parse currency/calculation with input sanitization
- `test_handlers_stub.py` — sanity checks for handler registration


## Deployment
### Heroku
This repo is Heroku-ready:
- Procfile defines two processes:
  - web: runs the interview UI with a production WSGI server (gunicorn) and boots the analyzer in the same dyno
  - worker: runs the Telegram bot (polling)
- runtime.txt pins the Python version
- requirements.txt lists all dependencies

Steps:
1) Ensure you have a Heroku account and the Heroku CLI installed.
2) From the project root, run:
   - heroku create your-app-name
   - heroku buildpacks:set heroku/python
   - heroku addons:create heroku-postgresql:hobby-dev (optional, not required here)
3) Configure config vars (required):
   - heroku config:set BOT_TOKEN=... OPENWEATHER_API_KEY=... NEWS_API_KEY=... COHERE_API_KEY=... ORS_API_KEY=... UNSPLASH_ACCESS_KEY=...
   - (optional) heroku config:set TRANSFORMERS_CACHE=... CODEBANKER_CSV_PATH=... INTERVIEW_URL=... LEXANOVA_URL=... TODO_LIST_URL=...
4) Push to Heroku:
   - git push heroku main  (or master, depending on your default branch)
5) Scale processes:
   - heroku ps:scale web=1 worker=1
6) Open the web UI:
   - heroku open

Notes:
- The analyzer (system_b) binds to 127.0.0.1:5000 and is only used internally by the web dyno.
- The Telegram bot uses long polling. Ensure the BOT_TOKEN is set and that the worker process is scaled to 1.

### Docker (example)
A Dockerfile can follow this pattern:

```
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# The bot reads configuration from environment variables
ENV PYTHONUNBUFFERED=1
CMD ["python", "lexanova-bot/mainfile.py"]
```

Build and run:
```
docker build -t lexanova-bot .
docker run --rm -e BOT_TOKEN=your_telegram_token lexanova-bot
```

### Docker Compose (example)
A docker-compose.yml can orchestrate the bot and interview services, including healthchecks. Pass all required environment variables under the `environment:` section.


## Project Structure
```
lexanova-telegram-bot/
├─ config/
│  └─ settings.py
├─ lexanova-bot/
│  ├─ mainfile.py
│  ├─ ex1.py   # media (music/recipe/image/directions)
│  ├─ ex2.py   # games & tools
│  ├─ ex3.py   # kids learning
│  ├─ ex4.py   # code generator
│  └─ ex5.py   # assistant, links, and general Q&A
├─ interview-interface/
│  ├─ system_a.py
│  └─ system_b.py
├─ run_all.py
├─ requirements.txt
└─ README.md
```

Planned improvements:
- Move `ex1..ex5` into `lexanova-bot/handlers/` package
- Add tests/, Dockerfile, docker-compose.yml, .env.example, .gitignore, pyproject.toml, .editorconfig


## Security Notes
- Do not hardcode secrets; use environment variables
- Never commit `.env` to source control (use `.env.example` for samples)
- Sanitize user inputs (e.g., calculator), and use request timeouts
- Limit external API exposure and validate responses before use


## Author
- N H Padma Priya

## Troubleshooting
- If the bot seems to run but does not respond through the orchestrator, ensure logs are streaming. The `run_all.py` used here streams stdout to avoid Windows pipe deadlocks.
- Ensure all required environment variables are set (see above).
