import os
import re
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import Message
import aiohttp
from bs4 import BeautifulSoup
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv('BOT_TOKEN')
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN не найден в переменных окружения")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


def parse_yandex_music_url(url: str) -> dict | None:
    """Парсит ссылку Яндекс.Музыки и извлекает ID альбома и трека"""
    pattern = r'music\.yandex\.(ru|com)/album/(\d+)/track/(\d+)'
    match = re.search(pattern, url)
    
    if match:
        return {
            'album_id': match.group(2),
            'track_id': match.group(3)
        }
    return None


async def get_track_info(album_id: str, track_id: str) -> dict | None:
    """Получает информацию о треке из Яндекс.Музыки"""
    url = f'https://music.yandex.ru/album/{album_id}/track/{track_id}'
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers) as response:
                if response.status != 200:
                    logger.error(f"Ошибка при запросе: статус {response.status}")
                    return None
                
                html = await response.text()
                soup = BeautifulSoup(html, 'lxml')
                
                # Сначала пытаемся извлечь данные из JSON-LD
                import json
                json_ld_scripts = soup.find_all('script', type='application/ld+json')
                for script in json_ld_scripts:
                    if script.string and 'MusicRecording' in script.string:
                        try:
                            data = json.loads(script.string)
                            if isinstance(data, dict) and data.get('@type') == 'MusicRecording':
                                title = data.get('name', 'Неизвестно')
                                
                                # Извлекаем артиста
                                artist = 'Неизвестен'
                                by_artist = data.get('byArtist')
                                if by_artist:
                                    if isinstance(by_artist, dict):
                                        artist = by_artist.get('name', 'Неизвестен')
                                    elif isinstance(by_artist, list) and len(by_artist) > 0:
                                        artists = [a.get('name', '') for a in by_artist if isinstance(a, dict)]
                                        artist = ', '.join(filter(None, artists)) or 'Неизвестен'
                                
                                # Извлекаем длительность
                                duration = 'Неизвестна'
                                duration_iso = data.get('duration', '')
                                if duration_iso:
                                    duration = parse_iso_duration(duration_iso)
                                
                                return {
                                    'title': title,
                                    'artist': artist,
                                    'duration': duration
                                }
                        except Exception as e:
                            logger.error(f"Ошибка парсинга JSON-LD: {e}")
                            continue
                
                # Если JSON-LD не сработал, пробуем meta-теги
                title_tag = soup.find('meta', property='og:title')
                description_tag = soup.find('meta', property='og:description')
                
                if title_tag and title_tag.get('content'):
                    title_content = str(title_tag['content'])
                    # Формат обычно: "Артист — Название трека"
                    parts = title_content.split('—')
                    
                    if len(parts) >= 2:
                        artist = parts[0].strip()
                        title = parts[1].strip()
                    else:
                        # Пробуем другой разделитель
                        parts = title_content.split('-')
                        if len(parts) >= 2:
                            artist = parts[0].strip()
                            title = parts[1].strip()
                        else:
                            artist = 'Неизвестен'
                            title = title_content.strip()
                    
                    # Пытаемся извлечь артиста из description
                    if artist == 'Неизвестен' and description_tag and description_tag.get('content'):
                        desc = str(description_tag['content'])
                        # Формат: "Слушайте «Название» — Артист на Яндекс Музыке"
                        if '—' in desc:
                            desc_parts = desc.split('—')
                            if len(desc_parts) >= 2:
                                artist_part = desc_parts[1].split(' на ')[0].strip()
                                if artist_part:
                                    artist = artist_part
                    
                    return {
                        'title': title,
                        'artist': artist,
                        'duration': 'Неизвестна'
                    }
                
                return None
                
    except Exception as e:
        logger.error(f"Ошибка при получении информации о треке: {e}")
        return None


def parse_iso_duration(duration: str) -> str:
    """Конвертирует ISO 8601 duration в читаемый формат"""
    # Формат: PT3M45S -> 3:45
    match = re.search(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', duration)
    if match:
        hours, minutes, seconds = match.groups()
        hours = int(hours) if hours else 0
        minutes = int(minutes) if minutes else 0
        seconds = int(seconds) if seconds else 0
        
        if hours > 0:
            return f"{hours}:{minutes:02d}:{seconds:02d}"
        else:
            return f"{minutes}:{seconds:02d}"
    return duration


@dp.message(Command('start'))
async def cmd_start(message: Message):
    """Обработчик команды /start"""
    await message.answer(
        "Привет! 👋\n\n"
        "Отправь мне ссылку на трек из Яндекс.Музыки, "
        "и я верну информацию о нём (название, артист, длительность)."
    )


@dp.message(F.text)
async def handle_message(message: Message):
    """Обработчик текстовых сообщений"""
    text = message.text
    
    if text and 'music.yandex' in text:
        parsed = parse_yandex_music_url(text)
        
        if not parsed:
            await message.answer(
                "❌ Не удалось распознать ссылку.\n"
                "Убедитесь, что это ссылка на трек в Яндекс.Музыке."
            )
            return
        
        await message.answer("⏳ Получаю информацию о треке...")
        
        track_info = await get_track_info(parsed['album_id'], parsed['track_id'])
        
        if track_info:
            response = (
                f"🎵 <b>Название:</b> {track_info['title']}\n"
                f"🎤 <b>Артист:</b> {track_info['artist']}\n"
                f"⏱ <b>Длительность:</b> {track_info['duration']}"
            )
            await message.answer(response, parse_mode='HTML')
        else:
            await message.answer(
                "❌ Не удалось получить информацию о треке.\n"
                "Попробуйте другую ссылку."
            )
    else:
        await message.answer(
            "Пожалуйста, отправьте ссылку на трек из Яндекс.Музыки."
        )


async def main():
    """Запуск бота"""
    logger.info("Бот запущен!")
    await dp.start_polling(bot)


if __name__ == '__main__':
    import asyncio
    asyncio.run(main())
