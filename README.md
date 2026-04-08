# Telegram Бот для Яндекс.Музыки

Telegram-бот, который принимает ссылку на трек в Яндекс.Музыке и возвращает информацию о нём (название, артист, длительность).

## Возможности

- Парсинг ссылок на треки из Яндекс.Музыки
- Получение информации о треке: название, артист, длительность
- Поддержка Docker для развертывания

## Установка и запуск

### Локальный запуск

1. Клонируйте репозиторий
2. Установите зависимости:
```bash
pip install -r requirements.txt
```

3. Создайте файл `.env` на основе `.env.example`:
```bash
cp .env.example .env
```

4. Получите токен бота у [@BotFather](https://t.me/BotFather) в Telegram и добавьте его в `.env`:
```
BOT_TOKEN=your_telegram_bot_token_here
```

5. Запустите бота:
```bash
python bot.py
```

### Запуск через Docker

1. Соберите образ:
```bash
docker build -t music-tg-bot .
```

2. Запустите контейнер:
```bash
docker run -e BOT_TOKEN=your_telegram_bot_token_here music-tg-bot
```

### Развертывание на Railway

1. Создайте новый проект на [Railway](https://railway.app)
2. Подключите ваш GitHub репозиторий
3. Добавьте переменную окружения `BOT_TOKEN` в настройках проекта
4. Railway автоматически обнаружит Dockerfile и развернет бота

## Использование

1. Найдите вашего бота в Telegram
2. Отправьте команду `/start`
3. Отправьте ссылку на трек из Яндекс.Музыки (например: `https://music.yandex.ru/album/12345/track/67890`)
4. Получите информацию о треке

## Технологии

- Python 3.11
- aiogram 3.4.1
- aiohttp
- BeautifulSoup4
- Docker

## Структура проекта

```
.
├── bot.py              # Основной файл бота
├── requirements.txt    # Зависимости Python
├── Dockerfile         # Docker конфигурация
├── .env.example       # Пример файла с переменными окружения
├── .gitignore        # Игнорируемые файлы
└── README.md         # Документация
```
