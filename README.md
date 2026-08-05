# MusicTG

Telegram-бот принимает ссылку на трек Яндекс Музыки и возвращает название, исполнителя и длительность. Метаданные извлекаются из HTML-страницы трека.

## Возможности

- Приём ссылок вида `music.yandex.ru/album/.../track/...` и `music.yandex.com/album/.../track/...`.
- Извлечение метаданных из JSON-LD и Open Graph.
- Асинхронная обработка сообщений через aiogram.
- Локальный запуск и сборка Docker-образа.

## Стек

- Python 3.11
- aiogram 3
- aiohttp
- Beautiful Soup и lxml
- python-dotenv
- Docker

## Быстрый старт

```bash
git clone https://github.com/VernaculusF/MusicTG.git
cd MusicTG
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Укажите токен Telegram-бота в `.env`:

```dotenv
BOT_TOKEN=your_telegram_bot_token_here
```

Запустите бота:

```bash
python bot.py
```

Запуск в Docker:

```bash
docker build -t music-tg-bot .
docker run --env-file .env music-tg-bot
```

## Структура проекта

```text
bot.py             обработчики Telegram и парсинг метаданных
requirements.txt   зависимости Python
Dockerfile         сборка контейнера
.env.example       пример переменных окружения
docs/              дополнительные материалы
```

## Ограничения

- Парсинг зависит от HTML, JSON-LD и Open Graph Яндекс Музыки и может перестать работать после изменения страницы.
- Доступ к Яндекс Музыке может зависеть от региона и сетевого окружения сервера.
- Бот не загружает и не передаёт аудиофайлы.

## Лицензия

MIT
