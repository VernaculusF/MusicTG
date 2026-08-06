# MusicTG

A Telegram bot that accepts a Yandex Music track URL and returns the track title, artist, and duration. It extracts metadata from the track's HTML page.

## Features

- Accepts `music.yandex.ru/album/.../track/...` and `music.yandex.com/album/.../track/...` URLs.
- Extracts metadata from JSON-LD and Open Graph fields.
- Processes messages asynchronously with aiogram.
- Supports local execution and Docker image builds.

## Stack

- Python 3.11
- aiogram 3
- aiohttp
- Beautiful Soup and lxml
- python-dotenv
- Docker

## Quick start

```bash
git clone https://github.com/VernaculusF/MusicTG.git
cd MusicTG
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Set the Telegram bot token in `.env`:

```dotenv
BOT_TOKEN=your_telegram_bot_token_here
```

Run the bot:

```bash
python bot.py
```

Run it in Docker:

```bash
docker build -t music-tg-bot .
docker run --env-file .env music-tg-bot
```

## Project structure

```text
bot.py             Telegram handlers and metadata parsing
requirements.txt   Python dependencies
Dockerfile         Container image definition
.env.example       Environment variable template
```

## Limitations

- Parsing depends on Yandex Music HTML, JSON-LD, and Open Graph fields and may fail after page changes.
- Yandex Music availability may depend on the server's region and network environment.
- The bot does not download or transfer audio files.

## License

MIT
