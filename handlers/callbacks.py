import json
import random
from models.card import AttackCard, AoEAttackCard
from data.cards import Clash
from data.enemies import create_cultist, create_jaw_worm, create_louse
from database import save_game
from handlers.commands import update_game_display
from utils.helpers import parse_payload

# Глобальные переменные
games = {}
user_messages = {}
last_status_text = {}
last_carousel_text = {}
BOT = None


def set_globals(g, u, lst, lct):
    global games, user_messages, last_status_text, last_carousel_text
    games = g
    user_messages = u
    last_status_text = lst
    last_carousel_text = lct


def set_bot(bot_instance):
    global BOT
    BOT = bot_instance


async def handle_callback(event: dict):
    obj = event["object"]
    user_id = obj["user_id"]
    peer_id = obj["peer_id"]

    payload = parse_payload(obj.get("payload"))

    async def answer(text: str, snackbar: str = None):
        event_data = json.dumps(
            {"type": "show_snackbar", "text": snackbar or text})
        await BOT.api.messages.send_message_event_answer(
            event_id=obj["event_id"],
            user_id=user_id,
            peer_id=peer_id,
            event_data=event_data
        )

    async def update_cache_keys_n_display(peer_id, user_id, game):
        cache_key_status = f"status_{peer_id}_{user_id}"
        if cache_key_status in last_status_text:
            del last_status_text[cache_key_status]
        cache_key_carousel = f"carousel_{peer_id}_{user_id}"
        if cache_key_carousel in last_carousel_text:
            del last_carousel_text[cache_key_carousel]
        await update_game_display(peer_id, user_id, game)

    
    if user_id not in games:
        await answer("❌ Игра не начата. Напишите 'начать'.")
        return

    game = games[user_id]
    action = payload.get("action")
    if 'choice_' in action:
        action = action.partition("choice_")[2]
        game.previous_selected_node = action
    if action == "dummy":
        await answer("·", snackbar="·")
        return
    
    # ---------- Карта ----------
    if game.state == "map":
        if action == "rest":
            game.rest()
            await answer("🛌 Отдых!", snackbar="🛌 Отдых!")
            # Сбрасываем кэш, чтобы обновить карту
            await update_cache_keys_n_display(peer_id, user_id, game)
            return

        elif action == "buy_potion":
            game.buy_potion()
            await answer("🛒 Покупка!", snackbar="🛒 Покупка!")
            await update_cache_keys_n_display(peer_id, user_id, game)
            return

        elif action == "skip_shop":
            game.skip_shop()
            await answer("⏭ Пропущено", snackbar="⏭ Пропущено")
            await update_cache_keys_n_display(peer_id, user_id, game)
            return

        elif action == "generate_question":
            # На карте, но вопрос ещё не сгенерирован (кнопка "Задать вопрос")
            game.generate_question()
            await answer("❓ Вопрос сгенерирован!", snackbar="❓ Вопрос!")
            # После генерации вопроса состояние меняется на "question", обновляем отображение
            await update_cache_keys_n_display(peer_id, user_id, game)
            return

        elif action == "start_battle":
            enemy = random.choice(
                [create_cultist, create_jaw_worm, create_louse])()
            game.start_battle([enemy])
            await answer("⚔️ Бой начат!", snackbar="⚔️ Бой!")
            # После начала боя состояние "battle", обновляем
            await update_cache_keys_n_display(peer_id, user_id, game)
            return

        elif action == "start_boss":
            boss = create_cultist()
            boss.hp = 80
            boss.damage = 12
            boss.name = "Босс Культист"
            game.start_battle([boss])
            await answer("👑 Бой с боссом!", snackbar="👑 Босс!")
            await update_cache_keys_n_display(peer_id, user_id, game)
            return

        
        elif action == 'choice':
            
            await answer("Направление", snackbar="Направление!")
            await update_cache_keys_n_display(peer_id, user_id, game)
            return
        
    # ---------- Вопрос ----------
    elif game.state == "question":
        if action == "answer_question":
            choice = payload.get("choice")
            if choice is None:
                await answer("❌ Не указан выбор.")
                return
            game.answer_question(choice)
            await answer("✅ Ответ принят!", snackbar="✅ Ответ!")
            # После ответа состояние меняется на "map", сбрасываем кэш
            await update_cache_keys_n_display(peer_id, user_id, game)
            return

        # Если вдруг пришло generate_question в состоянии вопроса (перегенерация)
        elif action == "generate_question":
            game.generate_question()
            await answer("❓ Вопрос обновлён!", snackbar="❓ Вопрос!")
            await update_cache_keys_n_display(peer_id, user_id, game)
            return

    # ---------- Бой ----------
    if game.state == "battle":
        if action == "play":
            index = payload.get("index")
            if index is None:
                await answer("❌ Ошибка: не указана карта.")
                return

            if game.game_over:
                await answer("❌ Игра окончена.")
                return

            if not game.is_player_turn:
                await answer("❌ Сейчас ход врага.")
                return

            if index >= len(game.player.hand):
                await answer("❌ Такой карты нет в руке.")
                return

            card = game.player.hand[index]
            if game.player.energy < card.cost:
                await answer(f"❌ Недостаточно энергии. Нужно {card.cost}, есть {game.player.energy}.")
                return

            target_index = payload.get("target")
            if isinstance(card, AttackCard) and not isinstance(card, AoEAttackCard):
                if isinstance(card, Clash):
                    if all(x.card_type == 'attack' for x in game.player.hand):
                        pass
                    else:
                        await answer("❌ В руке не только карты атак!")
                        return
                alive = game.get_alive_enemies()
                if target_index is None:
                    if len(alive) == 1:
                        target_index = 0
                    else:
                        await answer("❌ Не выбрана цель.")
                        return
                else:
                    if target_index >= len(alive):
                        await answer("❌ Неверная цель.")
                        return

            game.player_turn(index, target_index)
            await answer("✅ Карта сыграна!", snackbar="✅ Карта сыграна!")

            # Сбрасываем кэш после хода (возможно, бой завершился)
            await update_cache_keys_n_display(peer_id, user_id, game)
            return

        elif action == "potion":
            index = payload.get("index")
            if index is None:
                await answer("❌ Ошибка: не указано зелье.")
                return

            if game.game_over:
                await answer("❌ Игра окончена.")
                return

            if not game.is_player_turn:
                await answer("❌ Сейчас ход врага.")
                return

            if index >= len(game.player.potions):
                await answer("❌ Такого зелья нет.")
                return

            game.use_potion(index)
            await answer("🧪 Зелье применено!", snackbar="🧪 Зелье применено!")
            # Зелье не меняет состояние боя, но обновим отображение (могло измениться HP/блок)
            await update_cache_keys_n_display(peer_id, user_id, game)
            return

        elif action == "end_turn":
            if game.game_over:
                await answer("❌ Игра окончена.")
                return

            if not game.is_player_turn:
                await answer("❌ Сейчас не ваш ход.")
                return

            game.end_turn()
            await answer("⏭ Ход завершён", snackbar="⏭ Ход завершён")

            # Сбрасываем кэш после хода врага (возможно, бой завершился или изменилось состояние)
            await update_cache_keys_n_display(peer_id, user_id, game)
            return

    
    
    
    # Если действие не распознано
    await answer("❌ Неизвестное действие.")
