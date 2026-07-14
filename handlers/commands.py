import asyncio
from vkbottle.bot import Message
from models import Game
from data.enemies import (
    create_cultist, create_jaw_worm, create_louse,
    create_two_lice, create_three_lice
)
from database import delete_game, delete_messages, delete_cache, save_messages, save_cache, save_game
from keyboards.keyboards import build_status_keyboard
from keyboards.carousel import build_carousel_template

# Глобальные переменные
games = {}
user_messages = {}
last_status_text = {}
last_carousel_text = {}
BOT = None  # будет установлен из bot.py


def set_globals(g, u, lst, lct):
    global games, user_messages, last_status_text, last_carousel_text
    games = g
    user_messages = u
    last_status_text = lst
    last_carousel_text = lct


def set_bot(bot_instance):
    global BOT
    BOT = bot_instance


# ---------- Вспомогательные функции отправки ----------
async def send_or_edit_status(peer_id: int, user_id: int, game: Game):
    from keyboards.keyboards import build_status_keyboard
    status_text = game.get_status(include_log=True)
    keyboard = build_status_keyboard(game)

    cache_key = f"status_{peer_id}_{user_id}"
    if cache_key in last_status_text and last_status_text[cache_key] == (status_text, keyboard):
        return

    if user_id in user_messages and "status" in user_messages[user_id]:
        msg_id = user_messages[user_id]["status"]
        try:
            from loguru import logger
            logger.info(f"States: p - {game.previous_state}, n - {game.state}")
            if game.state == game.previous_state or game.state == 'battle':
                await BOT.api.messages.edit(
                    peer_id=peer_id,
                    message_id=msg_id,
                    message=status_text,
                    keyboard=keyboard
                )
            else:
                response = await BOT.api.messages.send(
                    peer_id=peer_id,
                    message=status_text,
                    keyboard=keyboard,
                    random_id=0
                )
                msg_id = response.get("message_id") if isinstance(
                    response, dict) else response
                if user_id not in user_messages:
                    user_messages[user_id] = {}
                user_messages[user_id]["status"] = msg_id
                save_messages(user_id, msg_id,
                            user_messages[user_id].get("carousel", 0))
            last_status_text[cache_key] = (status_text, keyboard)
            save_cache(cache_key, (status_text, keyboard))
        except Exception as e:
            from loguru import logger
            logger.warning(f"Status edit error: {e}")
    else:
        try:
            response = await BOT.api.messages.send(
                peer_id=peer_id,
                message=status_text,
                keyboard=keyboard,
                random_id=0
            )
            msg_id = response.get("message_id") if isinstance(
                response, dict) else response
            if user_id not in user_messages:
                user_messages[user_id] = {}
            user_messages[user_id]["status"] = msg_id
            save_messages(user_id, msg_id,
                          user_messages[user_id].get("carousel", 0))
            last_status_text[cache_key] = (status_text, keyboard)
            save_cache(cache_key, (status_text, keyboard))
        except Exception as e:
            from loguru import logger
            logger.warning(f"Status send error: {e}")


async def send_or_edit_carousel(peer_id: int, user_id: int, game: Game):
    from keyboards.carousel import build_carousel_template
    from database import save_messages, save_cache, delete_cache

    if game.game_over:
        if user_id in user_messages and "carousel" in user_messages[user_id]:
            msg_id = user_messages[user_id]["carousel"]
            try:
                await BOT.api.messages.delete(peer_id=peer_id, message_ids=[msg_id], delete_for_all=True)
            except:
                pass
            del user_messages[user_id]["carousel"]
            save_messages(user_id, user_messages[user_id].get("status", 0), 0)
            cache_key = f"carousel_{peer_id}_{user_id}"
            if cache_key in last_carousel_text:
                del last_carousel_text[cache_key]
                delete_cache(cache_key)
        return

    if game.state != "battle":
        if user_id in user_messages and "carousel" in user_messages[user_id]:
            msg_id = user_messages[user_id]["carousel"]
            try:
                await BOT.api.messages.delete(peer_id=peer_id, message_ids=[msg_id], delete_for_all=True)
            except:
                pass
            del user_messages[user_id]["carousel"]
            save_messages(user_id, user_messages[user_id].get("status", 0), 0)
            cache_key = f"carousel_{peer_id}_{user_id}"
            if cache_key in last_carousel_text:
                del last_carousel_text[cache_key]
                delete_cache(cache_key)
        return

    if game.player.hand:
        cards_list = "\n".join(
            f"{i+1}. {card.name} (Цена: {card.cost})"
            for i, card in enumerate(game.player.hand)
        )
        message_text = f"🃏 Ваши карты:\n{cards_list}"
    else:
        message_text = "🃏 Нет карт в руке."

    carousel = build_carousel_template(game)
    hand_len = len(game.player.hand)
    alive_count = len(game.get_alive_enemies())
    cache_key = f"carousel_{peer_id}_{user_id}"
    signature = (hand_len, alive_count)

    if cache_key in last_carousel_text:
        old_text, old_carousel, old_signature = last_carousel_text[cache_key]
        if old_signature != signature:
            if user_id in user_messages and "carousel" in user_messages[user_id]:
                msg_id = user_messages[user_id]["carousel"]
                try:
                    await BOT.api.messages.delete(peer_id=peer_id, message_ids=[msg_id], delete_for_all=True)
                except:
                    pass
                del user_messages[user_id]["carousel"]
                save_messages(
                    user_id, user_messages[user_id].get("status", 0), 0)
            if cache_key in last_carousel_text:
                del last_carousel_text[cache_key]
                delete_cache(cache_key)

    if user_id in user_messages and "carousel" in user_messages[user_id]:
        msg_id = user_messages[user_id]["carousel"]
        try:
            await BOT.api.messages.edit(
                peer_id=peer_id,
                message_id=msg_id,
                message=message_text,
                template=carousel
            )
            last_carousel_text[cache_key] = (message_text, carousel, signature)
            save_cache(cache_key, (message_text, carousel, signature))
        except Exception as e:
            from loguru import logger
            logger.warning(f"Carousel edit error (will resend): {e}")
            try:
                await BOT.api.messages.delete(peer_id=peer_id, message_ids=[msg_id], delete_for_all=True)
            except:
                pass
            del user_messages[user_id]["carousel"]
            save_messages(user_id, user_messages[user_id].get("status", 0), 0)
            if cache_key in last_carousel_text:
                del last_carousel_text[cache_key]
                delete_cache(cache_key)
            await send_or_edit_carousel(peer_id, user_id, game)
            return
    else:
        try:
            if carousel is not None:
                response = await BOT.api.messages.send(
                    peer_id=peer_id,
                    message=message_text,
                    template=carousel,
                    random_id=0
                )
            else:
                response = await BOT.api.messages.send(
                    peer_id=peer_id,
                    message=message_text,
                    random_id=0
                )
            msg_id = response.get("message_id") if isinstance(
                response, dict) else response
            if user_id not in user_messages:
                user_messages[user_id] = {}
            user_messages[user_id]["carousel"] = msg_id
            save_messages(user_id, user_messages[user_id].get(
                "status", 0), msg_id)
            last_carousel_text[cache_key] = (message_text, carousel, signature)
            save_cache(cache_key, (message_text, carousel, signature))
        except Exception as e:
            from loguru import logger
            logger.warning(f"Carousel send error: {e}")


async def update_game_display(peer_id: int, user_id: int, game: Game):
    await send_or_edit_status(peer_id, user_id, game)
    await asyncio.sleep(0.8)
    await send_or_edit_carousel(peer_id, user_id, game)
    save_game(user_id, game)


# ---------- Команды ----------
async def cmd_start(message: Message):
    user_id = message.from_id

    if user_id in games and not games[user_id].game_over and games[user_id].state != "map":
        await message.answer("У вас уже идёт бой. Завершите его или используйте 'начать [враг]' для нового.")
        return

    games[user_id] = Game("Игрок")
    if user_id in user_messages:
        del user_messages[user_id]
    delete_game(user_id)
    delete_messages(user_id)

    # Сразу показываем карту
    await update_game_display(message.peer_id, user_id, games[user_id])


async def cmd_show_relics(message: Message):
    user_id = message.from_id

    if user_id not in games:
        games[user_id] = Game("Игрок")

    game = games[user_id]
    #if user_id in games and not games[user_id].game_over and games[user_id].state != "map":
    msg = ""
    i = 1
    for r in game.player.relics:
        msg = f"{msg}{i}. {r.name}: {r.description}\n"
        i += 1
    await message.answer(msg)
    return
    
    
async def cmd_start_battle(message: Message, enemy: str):
    user_id = message.from_id

    if user_id not in games:
        games[user_id] = Game("Игрок")

    game = games[user_id]

    if not game.game_over and game.enemies and any(e.is_alive() for e in game.enemies):
        await message.answer("У вас уже активный бой. Завершите его сначала.")
        return

    enemy_map = {
        "культист": create_cultist,
        "челюстной_червь": create_jaw_worm,
        "вошь": create_louse,
        "две_вошки": create_two_lice,
        "три_вошки": create_three_lice,
    }
    if enemy not in enemy_map:
        await message.answer("Неизвестный враг. Доступны: культист, челюстной_червь, вошь, две_вошки, три_вошки.")
        return

    # Удаляем старые сообщения и кэш
    if user_id in user_messages:
        for msg_type in ["status", "carousel"]:
            if msg_type in user_messages[user_id]:
                try:
                    await BOT.api.messages.delete(
                        peer_id=message.peer_id,
                        message_ids=[user_messages[user_id][msg_type]],
                        delete_for_all=True
                    )
                except:
                    pass
        del user_messages[user_id]
        delete_messages(user_id)

    cache_key_status = f"status_{message.peer_id}_{user_id}"
    cache_key_carousel = f"carousel_{message.peer_id}_{user_id}"
    if cache_key_status in last_status_text:
        del last_status_text[cache_key_status]
        delete_cache(cache_key_status)
    if cache_key_carousel in last_carousel_text:
        del last_carousel_text[cache_key_carousel]
        delete_cache(cache_key_carousel)

    game.start_battle(enemy_map[enemy]())
    await update_game_display(message.peer_id, user_id, game)


async def cmd_status(message: Message):
    user_id = message.from_id
    if user_id not in games:
        await message.answer("Игра не начата. Напишите 'начать'.")
        return
    game = games[user_id]
    await update_game_display(message.peer_id, user_id, game)


async def cmd_help(message: Message):
    await message.answer(
        "📖 Команды:\n"
        "начать – начать новую игру\n"
        "начать [враг] – начать бой напрямую (для отладки)\n"
        "статус – показать текущее состояние\n"
        "помощь – это сообщение\n"
        "сбросить / завершить бой / reset – принудительно завершить текущий бой и очистить состояние\n\n"
        "Используйте кнопки в статусном сообщении для перемещения по карте,\n"
        "в бою – карусель для выбора карты, кнопки зелий и 'Завершить ход'."
    )


async def cmd_reset(message: Message):
    user_id = message.from_id
    if user_id not in games:
        await message.answer("У вас нет активной игры.")
        return

    if user_id in user_messages:
        for msg_type in ["status", "carousel"]:
            if msg_type in user_messages[user_id]:
                try:
                    await BOT.api.messages.delete(
                        peer_id=message.peer_id,
                        message_ids=[user_messages[user_id][msg_type]],
                        delete_for_all=True
                    )
                except:
                    pass
        del user_messages[user_id]
        delete_messages(user_id)

    cache_key_status = f"status_{message.peer_id}_{user_id}"
    cache_key_carousel = f"carousel_{message.peer_id}_{user_id}"
    if cache_key_status in last_status_text:
        del last_status_text[cache_key_status]
        delete_cache(cache_key_status)
    if cache_key_carousel in last_carousel_text:
        del last_carousel_text[cache_key_carousel]
        delete_cache(cache_key_carousel)

    delete_game(user_id)
    games[user_id] = Game("Игрок")
    await message.answer("✅ Игра сброшена. Вы можете начать новый бой командой 'начать' или 'начать <враг>'.")
