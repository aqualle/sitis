import random
from loguru import logger
from .player import Player
from .potion import BlockPotion
from .enemy import Enemy


class Game:
    def __init__(self, player_name: str):
        self.player = Player(player_name)
        self.enemies: list[Enemy] = []
        self.is_player_turn = True
        self.turn_count = 0
        self.game_over = False
        self.action_log = ""

        # Новые поля для карты и событий
        self.gold = 100
        self.state = "map"  # map, battle, rest, shop, question, boss
        self.previous_state = None
        self.map_nodes = []  # список типов узлов
        self.choice_selecter = []
        self.selected_node = None
        self.previous_nodes = []
        self.previous_selected_node = None
        self.current_node_index = 0
        self.current_question = None
        self.boss_defeated = False

        
        # Блок для проверки специфичных реликвий
        self.is_rest_for_teaset = False
        
        # При создании сразу генерируем карту
        self.generate_map()

    # ---------- Карта ----------
    def generate_map(self):
        """Генерирует 15 случайных узлов (бой, лагерь, торговец, вопросик, босс)."""
        node_types = []
        for i in range(1, 17):
            if i == 1:
                node_types.append ('rest')
            elif i < 9:
                node_types.append('choice')
            elif i == 9:
                node_types.append('chest')
            elif i < 15:
                node_types.append('choice')
            elif i == 15:
                node_types.append('rest')
            else:
                node_types.append('boss')
        
        self.map_nodes = node_types
        self.current_node_index = 0
        self.previous_state = self.state
        self.previous_selected_node = node_types[0]
        self.state = "map"
        self.action_log = "🗺️ Новая карта сгенерирована!"

    def get_current_node(self):
        if self.current_node_index < len(self.map_nodes):
            return self.map_nodes[self.current_node_index]
        return None

    def advance_map(self):
        """Переход к следующему узлу. Если узлы кончились – генерируем новую карту."""
        self.current_node_index += 1
        if self.current_node_index >= len(self.map_nodes):
            self.map_nodes = []
            self.previous_state = self.state
            self.state = "map"
            self.generate_map()
            return "🗺️ Карта пройдена! Сгенерирована новая."
        return None

    # ---------- Бой ----------
    def start_battle(self, enemies):
        self.previous_state = self.state
        self.state = "battle"
        self.game_over = False
        self.turn_count = 0
        self.action_log = ""

        if not isinstance(enemies, list):
            enemies = [enemies]
        self.enemies = enemies

        self.player.reset_for_new_battle()

        for e in self.enemies:
            e.vulnerable = 0
            e.block = 0
            e.weakness = 0
            

        self.trigger_relic_event("on_battle_start")
        self.is_player_turn = True
        self._start_player_turn(first_turn=True)
        enemy_names = ", ".join(e.name for e in self.enemies)
        self.action_log = f"⚔️ Бой с {enemy_names} начат! (Ход {self.turn_count+1})"
        logger.info(f"Battle started. Enemies: {enemy_names}")

    def get_alive_enemies(self):
        return [e for e in self.enemies if e.is_alive()]

    def player_turn(self, card_index: int, target_index: int = None) -> str:
        if not self.get_alive_enemies():
            return "Все враги повержены."
        if not self.is_player_turn:
            return "Сейчас ход врага."
        if self.game_over:
            return "Игра окончена."

        if card_index < 0 or card_index >= len(self.player.hand):
            return "Неверный индекс карты."
        card = self.player.hand[card_index]
        if self.player.energy < card.cost:
            return f"Недостаточно энергии. Нужно {card.cost}, есть {self.player.energy}."

        alive = self.get_alive_enemies()
        from .card import AoEAttackCard

        alive_before_play = set(id(enemy) for enemy in alive)
        if isinstance(card, AoEAttackCard):
            result = card.play(self.player, targets=alive)
        else:
            if target_index is None:
                result = card.play(self.player)
            else:
                if target_index < 0 or target_index >= len(alive):
                    return "Неверный индекс цели."
                target = alive[target_index]
                result = card.play(self.player, target=target)
        failed = result in ["Нельзя разыграть! В руке не только атаки.", "Нет цели.", "Нет целей."] or result.startswith("Неизвестный")
        if not failed:
            self.player.hand.pop(card_index)
        from .card import PowerCard
        if isinstance(card, PowerCard):
            self.player.removed_cards.append(card)
        else:
            if not failed:
                self.player.discard.append(card)

        if not failed:
            self.trigger_relic_event("on_card_played", card=card)
            for enemy in self.enemies:
                if id(enemy) in alive_before_play and not enemy.is_alive():
                    self.trigger_relic_event("on_enemy_death", enemy=enemy)

        self.action_log += f"\n{result}"

        if not self.player.is_alive():
            self.action_log += f"\n💀 {self.player.name} погиб! Игра окончена."
            self.game_over = True
            return result

        if not self.get_alive_enemies():
            self._finish_battle()

        return result

    def use_potion(self, potion_index: int) -> str:
        if not self.get_alive_enemies():
            return "Все враги повержены."
        if not self.is_player_turn:
            return "Сейчас ход врага."
        if self.game_over:
            return "Игра окончена."
        if not self.player.potions:
            return "У вас нет зелий."
        result = self.player.use_potion(potion_index)
        self.action_log += f"\n{result}"
        return result

    def trigger_relic_event(self, event_name, **extra_kwargs):
        for relic in self.player.relics:
            event_method = getattr(relic, event_name, None)

            if event_method is None:
                continue

            kwargs = {}

            if "player" in relic.req:
                kwargs["player"] = self.player
            if "game" in relic.req:
                kwargs["game"] = self
            kwargs.update(extra_kwargs)

            event_method(**kwargs)

    def _start_player_turn(self, first_turn: bool = False):
        """Start a player turn in the order used by Slay the Spire.

        Block normally disappears before drawing.  Calipers is the one relic
        that changes this rule and reduces retained block instead.
        """
        if not first_turn:
            if any(relic.__class__.__name__ == "Calipers" for relic in self.player.relics):
                pass
            else:
                self.player.block = 0
        self.player.start_turn()
        self.trigger_relic_event("on_turn_start")

    def _finish_battle(self):
        self.action_log += "\n🎉 Все враги повержены!"
        gold_reward = 20
        self.gold += gold_reward
        self.action_log += f"\n💰 Получено {gold_reward} золота."
        self.trigger_relic_event("on_battle_end")
        self.previous_state = self.state
        self.state = "map"
        self.advance_map()



    def end_turn(self) -> str:
        if not self.get_alive_enemies():
            return "Все враги повержены."
        if not self.is_player_turn:
            return "Сейчас ход врага."
        if self.game_over:
            return "Игра окончена."

        #в движке уже была осуществлена неполная логика
        #достаточно вызвать метод end_turn у self.player
        self.trigger_relic_event("on_turn_end")
        self.player.end_turn()

        self.is_player_turn = False
        self.turn_count += 1

        alive_before_enemy_phase = set(id(enemy) for enemy in self.get_alive_enemies())
        for enemy in self.enemies:
            if enemy.is_alive():
                enemy_action = enemy.act(self.player)
                self.action_log += f"\n🤖 {enemy.name}: {enemy_action}"

        for enemy in self.enemies:
            if id(enemy) in alive_before_enemy_phase and not enemy.is_alive():
                self.trigger_relic_event("on_enemy_death", enemy=enemy)

        if not self.player.is_alive():
            self.action_log += f"\n💀 {self.player.name} погиб! Игра окончена."
            self.game_over = True
            return self.action_log

        if not self.get_alive_enemies():
            self._finish_battle()
            return self.action_log

        for e in self.enemies:
            e.end_turn()

        self._start_player_turn()

        self.is_player_turn = True



        self.action_log += f"\n🔄 Ваш ход. Энергия: {self.player.energy}. (Ход {self.turn_count+1})"
        return self.action_log

    # ---------- Сундук ----------
    def chest(self):
        #дроп рандомного релика по редкости
        #дроп золота?
        self.action_log = f"Вы обнаружили сундук!"
        return self.action_log
    
    # ---------- Выбор направления ----------
    def choice(self):
        count = random.randrange(2, 5)
        activities = ['rest', 'question', 'shop', 'battle', 'elite']
        chances = {'rest': 12, 
                   'question': 22, 
                   'shop': 5, 
                   'battle': 45, 
                   'elite': 12}
        if self.previous_selected_node in ['rest', 'shop', 'elite']:
            idx = activities.index(self.previous_selected_node)
            del activities[idx]
        calculated_activities = []
        for el in activities:
            for i in range(chances.get(el, 0)):
                calculated_activities.append(el)
        random.shuffle(calculated_activities)
        self.choice_selecter = []
        for i in range(min(count, len(activities))):
            self.choice_selecter.append(calculated_activities.pop())
        self.action_log = f"Выберите дальнейшее направление:"
        return self.action_log
    
    # ---------- Лагерь ----------
    def rest(self):
        for r in self.player.relics:
            if r.name == 'Древний чайный набор':
                self.is_rest_for_teaset = True
                continue
        heal = min(20, self.player.max_hp - self.player.hp)
        self.player.hp += heal
        self.action_log = f"🛌 Отдых в лагере: восстановлено {heal} HP."
        self.previous_state = self.state
        self.state = "map"
        self.advance_map()
        return self.action_log

    # ---------- Торговец ----------
    def buy_potion(self):
        if self.gold < 50:
            return "❌ Недостаточно золота. Нужно 50."
        if len(self.player.potions) >= self.player.potion_slots:
            return f"❌ У вас уже {self.player.potion_slots} зелья (максимум)."
        self.gold -= 50
        self.player.potions.append(BlockPotion())
        self.action_log = "🛒 Куплено зелье защиты за 50 золота."
        self.previous_state = self.state
        self.state = "map"
        self.advance_map()
        return self.action_log

    def skip_shop(self):
        self.action_log = "⏭ Торговец пропущен."
        self.previous_state = self.state
        self.state = "map"
        self.advance_map()
        return self.action_log

    # ---------- Вопросик ----------
    def generate_question(self):
        questions = [
            {
                "text": "Вы встретили странного странника. Он предлагает вам выбрать сундук.",
                "options": [
                    {"text": "Открыть сундук", "effect": "good"},
                    {"text": "Пройти мимо", "effect": "bad"}
                ]
            },
            {
                "text": "Перед вами развилка. Одна дорога ведёт к сокровищам, другая – к ловушке.",
                "options": [
                    {"text": "Пойти налево", "effect": "good"},
                    {"text": "Пойти направо", "effect": "bad"}
                ]
            },
            {
                "text": "Вы нашли древний алтарь. Принести жертву или уйти?",
                "options": [
                    {"text": "Принести жертву (10 HP)", "effect": "good"},
                    {"text": "Уйти", "effect": "bad"}
                ]
            }
        ]
        self.current_question = random.choice(questions)
        self.previous_state = self.state
        self.state = "question"
        self.action_log = "❓ Вопросик!"

    def answer_question(self, choice_index: int):
        if self.current_question is None:
            return "Нет активного вопроса."
        if choice_index < 0 or choice_index >= len(self.current_question["options"]):
            return "Неверный выбор."

        choice = self.current_question["options"][choice_index]
        effect = choice["effect"]

        if effect == "good":
            heal = random.randint(10, 20)
            self.player.hp = min(self.player.max_hp, self.player.hp + heal)
            self.action_log = f"✅ Вы выбрали правильный путь! Восстановлено {heal} HP."
        else:
            damage = random.randint(5, 15)
            self.player.hp -= damage
            if self.player.hp < 0:
                self.player.hp = 0
            self.action_log = f"❌ Вы попали в ловушку! Потеряно {damage} HP."

        self.current_question = None
        self.previous_state = self.state
        self.state = "map"
        self.advance_map()
        return self.action_log

    # ---------- Вспомогательные методы ----------
    def get_target_effects(self, target):
        parts = []
        if getattr(target, 'strength', 0) != 0:
            parts.append(f"Сила +{target.strength}")
        if getattr(target, 'dexterity', 0) != 0:
            parts.append(f"Ловкость +{target.dexterity}")
        if getattr(target, 'block', 0) > 0:
            parts.append(f"Блок {target.block}")
        if getattr(target, 'vulnerable', 0) > 0:
            parts.append(f"Уязвимость: {target.vulnerable}")
        if getattr(target, 'weakness', 0) > 0:
            parts.append(f"Слабость: {target.weakness}")
        if getattr(target, 'thorns', 0) > 0:
            parts.append(f"Шипы: {target.thorns}")
            
        return ", ".join(parts) or "нет"

    def get_status(self, include_log=True) -> str:
        # Если игра окончена и не на карте
        if self.game_over and self.state != "map":
            status = "🏁 Игра окончена.\n\n"
            status += f"🧑 Герой: ❤️ {self.player.hp}/{self.player.max_hp} | ⚡ Энергия {self.player.energy}/{self.player.max_energy}\n"
            status += f"✨ Эффекты: {self.get_target_effects(self.player)}\n"
            for enemy in self.enemies:
                status += f"👾 {enemy.name}: ❤️ {enemy.hp}/{enemy.max_hp}  🛡️ {enemy.block}\n"
            return status

        status = ""
        if include_log and self.action_log:
            status += self.action_log + "\n\n"

        # Состояние карты
        if self.state == "map":
            if not self.map_nodes:
                status += "🗺️ Карта пуста. Начните новый бой командой 'начать <враг>'."
                return status
            status += "🗺️ Карта:\n"
            for i, node in enumerate(self.map_nodes):
                prefix = "👉 " if i == self.current_node_index else "   "
                if node == "rest":
                    status += f"{prefix}🛌 Лагерь\n"
                elif node == "shop":
                    status += f"{prefix}🛒 Торговец\n"
                elif node == "question":
                    status += f"{prefix}❓ Вопросик\n"
                elif node == "battle":
                    status += f"{prefix}⚔️ Бой\n"
                elif node == "boss":
                    status += f"{prefix}👑 Босс\n"
                elif node == "choice":
                    
                    status += f"{prefix}🧭 Направление:\n"
                    if i == self.current_node_index:
                        self.choice()
                        status = f"{status}{', '.join(self.choice_selecter)}\n"
                    
                        
                    
                    
                elif node == "chest":
                    status += f"{prefix}🎁 Сундук\n"
            status += f"\n💰 Золото: {self.gold}"
            status += f"\n❤️ HP: {self.player.hp}/{self.player.max_hp}"
            return status

        # Состояние боя
        if self.state == "battle":
            status += f"⚔️ Ход {self.turn_count+1}\n"
            status += f"🧑 Герой: ❤️ HP {self.player.hp}/{self.player.max_hp} | ⚡ Энергия {self.player.energy}/{self.player.max_energy}\n"
            status += f"✨ Эффекты: {self.get_target_effects(self.player)}\n"
            if self.enemies:
                status += "\n=====Враги=====\n"
                for enemy in self.enemies:
                    if not enemy.is_alive():
                        status += f"❌ {enemy.name}: Мертв\n"
                        continue
                    intent_text = ""
                    if enemy.intent == "attack":
                        intent_text = f"⚔️ Атака {enemy.damage} урона"
                    elif enemy.intent == "defend":
                        intent_text = f"🛡️ Защита (+5 блок)"
                    elif enemy.intent == "buff":
                        intent_text = f"💪 Усиление (+2 к атаке)"
                    else:
                        intent_text = enemy.intent
                    status += f"👾 {enemy.name}: ❤️ {enemy.hp}/{enemy.max_hp}  🛡️ {enemy.block}\n"
                    status += f"   🎯 Намерение: {intent_text}\n"
                    status += f"   ✨ Эффекты: {self.get_target_effects(enemy)}\n"
            status += "\n=====Колода=====\n"
            status += f"📚 Рука: {len(self.player.hand)}  🃏 Колода: {len(self.player.deck)}  🗑️ Сброс: {len(self.player.discard)}"
            if self.player.potions:
                status += f"\n🧪 Зелья: {', '.join(p.name for p in self.player.potions)}"
            status += f"\n💰 Золото: {self.gold}"
            return status

        # Состояние вопроса
        if self.state == "question" and self.current_question:
            status += "❓ Вопросик:\n"
            status += self.current_question["text"] + "\n"
            for i, opt in enumerate(self.current_question["options"]):
                status += f"{i+1}. {opt['text']}\n"
            return status

        return status
