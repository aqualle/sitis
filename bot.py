import asyncio
from vkbottle import Bot
from vkbottle.bot import BotLabeler

from config import TOKEN
from database import init_db, load_all_games, load_all_messages, load_all_cache
from utils.logger import setup_logging
from handlers.commands import (
    set_globals as set_commands_globals,
    set_bot as set_commands_bot,
    cmd_start, cmd_start_battle, cmd_status, cmd_help, cmd_reset, cmd_show_relics
)
from handlers.callbacks import set_globals as set_callbacks_globals, set_bot as set_callbacks_bot, handle_callback

# Настройка логирования
setup_logging()

# Инициализация БД
init_db()

# Загрузка данных
games = load_all_games()
user_messages = load_all_messages()
last_status_text = {}
last_carousel_text = {}
cache_data = load_all_cache()
for key, value in cache_data.items():
    if key.startswith("status_"):
        last_status_text[key] = value
    elif key.startswith("carousel_"):
        last_carousel_text[key] = value

# Создание бота
bot = Bot(token=TOKEN)

# Передаём бота в хендлеры
set_commands_bot(bot)
set_callbacks_bot(bot)

# Проброс глобальных переменных в хендлеры
set_commands_globals(games, user_messages,
                     last_status_text, last_carousel_text)
set_callbacks_globals(games, user_messages,
                      last_status_text, last_carousel_text)

labeler = BotLabeler()
bot.labeler = labeler

# Регистрация команд
labeler.message(text="начать")(cmd_start)
labeler.message(text="начать <enemy>")(cmd_start_battle)
labeler.message(text=["статус", "status"])(cmd_status)
labeler.message(text="помощь")(cmd_help)
labeler.message(text=["сбросить", "завершить бой", "reset"])(cmd_reset)
labeler.message(text="релики")(cmd_show_relics)

# Регистрация callback'ов (передаём только event)


@bot.on.raw_event("message_event")
async def callback_wrapper(event):
    await handle_callback(event)

# Запуск


async def main():
    await bot.run_polling()

if __name__ == "__main__":
    asyncio.run(main())
