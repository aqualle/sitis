from vkbottle import Keyboard, KeyboardButtonColor, Callback
from loguru import logger

def build_map_keyboard(game):
    if game.state != "map" or not game.map_nodes:
        return None

    node = game.get_current_node()
    if node is None:
        return None

    keyboard = Keyboard(inline=True)

    if node == "rest":
        keyboard.add(Callback("🛌 Отдохнуть (+20 HP)",
                     payload={"action": "rest"}), color=KeyboardButtonColor.POSITIVE)
    elif node == "shop":
        keyboard.add(Callback("🛒 Купить зелье (50 золота)", payload={
                     "action": "buy_potion"}), color=KeyboardButtonColor.PRIMARY)
        keyboard.add(Callback("⏭ Пропустить", payload={
                     "action": "skip_shop"}), color=KeyboardButtonColor.SECONDARY)
    elif node == "question":
        # Если вопрос уже сгенерирован, показываем варианты ответа
        if game.current_question:
            for i, opt in enumerate(game.current_question["options"]):
                keyboard.add(Callback(opt['text'], payload={
                             "action": "answer_question", "choice": i}), color=KeyboardButtonColor.PRIMARY)
        else:
            keyboard.add(Callback("❓ Задать вопрос", payload={
                         "action": "generate_question"}), color=KeyboardButtonColor.PRIMARY)
    elif node == "battle":
        keyboard.add(Callback("⚔️ Начать бой", payload={
                     "action": "start_battle"}), color=KeyboardButtonColor.NEGATIVE)
    elif node == "boss":
        keyboard.add(Callback("👑 Начать бой с боссом", payload={
                     "action": "start_boss"}), color=KeyboardButtonColor.NEGATIVE)
    elif node == 'choice':
        logger.info (node)
        
        game.choice()
        return build_choice_keyboard(game)
    elif node == 'chest':
        pass
    return keyboard.get_json() if keyboard.buttons else None


def build_choice_keyboard(game):

    logger.info(game.choice_selecter)
    if game.state != "map" or game.choice_selecter == []:
        return None
    keyboard = Keyboard(inline=True)
    for node in game.choice_selecter:
        if node == "rest":
            keyboard.row()
            keyboard.add(Callback("🛌 Отдохнуть (+20 HP)",
                     payload={"action": "choice_rest"}), color=KeyboardButtonColor.POSITIVE)
        elif node == "shop":
            keyboard.row()
            keyboard.add(Callback("🛒 Купить зелье (50 золота)", payload={
                        "action": "choice_buy_potion"}), color=KeyboardButtonColor.PRIMARY)
            keyboard.add(Callback("⏭ Пропустить", payload={
                        "action": "choice_skip_shop"}), color=KeyboardButtonColor.SECONDARY)
        elif node == "question":
            keyboard.row()
            # Если вопрос уже сгенерирован, показываем варианты ответа
            if game.current_question:
                for i, opt in enumerate(game.current_question["options"]):
                    keyboard.add(Callback(opt['text'], payload={
                                "action": "choice_answer_question", "choice": i}), color=KeyboardButtonColor.PRIMARY)
            else:
                keyboard.add(Callback("❓ Задать вопрос", payload={
                            "action": "choice_generate_question"}), color=KeyboardButtonColor.PRIMARY)
        elif node == "battle":
            keyboard.row()
            keyboard.add(Callback("⚔️ Начать бой", payload={
                        "action": "choice_start_battle"}), color=KeyboardButtonColor.NEGATIVE)
    return keyboard.get_json() if keyboard.buttons else None

def build_battle_keyboard(game):
    if game.game_over or game.state != "battle":
        return None

    keyboard = Keyboard(inline=True)
    has_buttons = False

    if game.is_player_turn and game.player.potions:
        for i, potion in enumerate(game.player.potions):
            keyboard.add(
                Callback(f"🧪 {potion.name}", payload={
                         "action": "potion", "index": i}),
                color=KeyboardButtonColor.PRIMARY
            )
            has_buttons = True

    if game.is_player_turn:
        keyboard.add(
            Callback("⏭ Завершить ход", payload={"action": "end_turn"}),
            color=KeyboardButtonColor.NEGATIVE
        )
        has_buttons = True

    return keyboard.get_json() if has_buttons else None


def build_question_keyboard(game):
    """Клавиатура для состояния вопроса (если вдруг мы не на карте, но вопрос активен)."""
    if game.state != "question" or not game.current_question:
        return None

    keyboard = Keyboard(inline=True)
    for i, opt in enumerate(game.current_question["options"]):
        keyboard.add(
            Callback(opt['text'], payload={
                     "action": "answer_question", "choice": i}),
            color=KeyboardButtonColor.PRIMARY
        )
    return keyboard.get_json() if keyboard.buttons else None

#ТОЧКА ВХОДА
def build_status_keyboard(game):
    if game.game_over and game.state != 'map':
        return None

    if game.state == "map":
        return build_map_keyboard(game)

    if game.state == "battle":
        return build_battle_keyboard(game)

    if game.state == "question":
        return build_question_keyboard(game)

    
    
    
    
    return None
