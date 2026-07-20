
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .player import Player
    from .game import Game

class Relic:
    def __init__(self, name: str, description: str, rarity: int = 1, req: list[str] | None = None):
        self.name = name
        self.description = description
        self.rarity = rarity
        self.req = req or ['player']
        self.action_text = ""

    def on_battle_start(self, player: "Player" = None, game: "Game" = None): pass

    def on_turn_start(self, player: "Player" = None, game: "Game" = None): pass

    def on_turn_end(self, player: "Player" = None, game: "Game" = None): pass
    
    def on_battle_end(self, player: "Player" = None, game: "Game" = None): pass

    def activate(self, player: "Player" = None, game: "Game" = None): pass


class BurningBlood(Relic):
    def __init__(self):
        super().__init__("Горящая кровь", "В конце боя +6 HP")
        self.action_text ="Восстановлено 6 HP"

    def on_battle_end(self, player: "Player"):
        player.hp = min(player.max_hp, player.hp + 6)


class SnakeRing(Relic):
    def __init__(self):
        super().__init__("Кольцо змеи", "В начале боя +2 карты")
        self.action_text = "Вы добрали 2 карты (Кольцо змеи)"
    def on_battle_start(self, player: "Player"):
        player.draw_cards(2)


class AncientTeaSet(Relic):
    def __init__(self):
        super().__init__("Древний чайный набор", "В начале боя +2 энергии, если предыдущая комната была Костром", req=["player", "game"])
        self.action_text = "Получено 2 энергии"
        
    def on_battle_start(self, player: "Player", game: "Game"):
        
        if game.is_rest_for_teaset:
            game.is_rest_for_teaset = False
            player.energy += 2

class Anchor(Relic):
    def __init__(self):
        super().__init__("Якорь", "В начале боя дает 10 защиты")
        self.action_text = ""
        
    def on_battle_start(self, player: "Player"):
        player.block += 10


class BagOfMarbles(Relic):
    def __init__(self,):
        super().__init__("Мешочек с шариками", "В начале сражения накладывает 1 уязвимости на ВСЕХ врагов", 1, ["game"])
        self.action_text = ""
    
    def on_battle_start(self, game: "Game"):
        for e in game.enemies:
            e.vulnerable += 1


class BagOfPreparation(Relic):
    def __init__(self):
        super().__init__("Сумка готовности", "В начале боя +2 карты")
        self.action_text = ""

    def on_battle_start(self, player: "Player"):
        player.draw_cards(2)


class BloodVial(Relic):
    def __init__(self):
        super().__init__("Кровавый фиал", "В начале боя лечит 2 хп")
        self.action_text = ""

    def on_battle_start(self, player: "Player"):
        player.hp = min(player.max_hp, player.hp+2)


class BronzeScales(Relic):
    def __init__(self):
        super().__init__("Бронзовая чешуя", "В начале боя Шипы + 3")
        self.action_text = ""

    def on_battle_start(self, player: "Player"):
        player.thorns += 3



##################################################

# -------------------- Common --------------------


class HappyFlower(Relic): #+
    def __init__(self):
        super().__init__("Счастливый цветок", "Каждые 3 хода даёт 1 Энергию")
        self.action_text = ""
        self.turn_counter = 0

    def on_turn_start(self, player: "Player"):
        self.turn_counter += 1
        if self.turn_counter % 3 == 0:
            player.energy += 1

    def on_battle_start(self, player: "Player"):
        self.turn_counter = 0

class Lantern(Relic): #+
    def __init__(self):
        super().__init__("Фонарь", "В первом ходу боя даёт 1 Энергию")
        self.action_text = ""

    def on_battle_start(self, player: "Player"):
        player.energy += 1


class OddlySmoothStone(Relic): #+
    def __init__(self):
        super().__init__("Странно гладкий камень", "В начале боя +1 Ловкость")
        self.action_text = ""

    def on_battle_start(self, player: "Player"):
        player.dexterity += 1

class Orichalcum(Relic): #+
    def __init__(self):
        super().__init__("Орихалк", "Если вы заканчиваете ход без Защиты, получаете 6 Защиты")
        self.action_text = ""

    def on_turn_end(self, player: "Player"):

        if player.block == 0:
            player.block += 6


class Vajra(Relic): #+
    def __init__(self):
        super().__init__("Ваджра", "В начале боя +1 Сила")
        self.action_text = ""

    def on_battle_start(self, player: "Player"):
        player.strength += 1



# -------------------- Uncommon --------------------


class HornCleat(Relic):
    def __init__(self):
        super().__init__("Крюк-рог", "В начале 2-го хода +14 Защиты", rarity = 2)
        self.action_text = ""
        self.turn_counter = 0

    def on_turn_start(self, player: "Player"):
        self.turn_counter += 1
        if self.turn_counter == 2:
            player.block += 14

    def on_battle_start(self, player: "Player"):
        self.turn_counter = 0



class MeatOnTheBone(Relic):
    def __init__(self):
        super().__init__("Мясо на кости", "Если HP ≤50% в конце боя, вылечивает 12 HP", rarity=2)
        self.action_text = ""

    def on_battle_end(self, player: "Player"):
        if player.hp <= player.max_hp // 2:
            player.hp = min(player.max_hp, player.hp + 12)


class MercuryHourglass(Relic):
    def __init__(self):
        super().__init__("Ртутные песочные часы",
                         "В начале хода 3 урона всем врагам", rarity=2, req=['player', 'game'])
        self.action_text = ""

    def on_turn_start(self, player: "Player", game: "Game"):
        for enemy in game.enemies:
            enemy.take_damage(3)


class Pantograph(Relic):
    def __init__(self):
        super().__init__("Пантограф", "В начале боя с боссом +25 HP", rarity=2, req=['player', 'game'])
        self.action_text = ""

    def on_battle_start(self, player: "Player", game: "Game"):
        if game.get_current_node() == "boss":
            player.hp = min(player.max_hp, player.hp + 25)




# -------------------- Rare --------------------


class Calipers(Relic):
    def __init__(self):
        super().__init__("Штангенциркуль", "В начале хода теряете 15 Защиты вместо всей", rarity=3)
        self.action_text = ""

    def on_turn_start(self, player: "Player"):
        player.block = max(0, player.block - 15)


class CaptainsWheel(Relic):
    def __init__(self):
        super().__init__("Штурвал капитана", "В начале 3-го хода +18 Защиты", rarity=3)
        self.action_text = ""
        self.turn_counter = 0

    def on_turn_start(self, player: "Player"):
        self.turn_counter += 1
        if self.turn_counter == 3:
            player.block += 18

    def on_battle_start(self, player: "Player"):
        self.turn_counter = 0






class StoneCalendar(Relic):
    def __init__(self):
        super().__init__("Каменный календарь",
                         "В конце 7-го хода 52 урона всем врагам", rarity=3, req=['player', 'game'])
        self.action_text = ""
        self.turn_counter = 0

    def on_turn_end(self, player: "Player", game: "Game"):
        self.turn_counter += 1
        if self.turn_counter == 7:
            for enemy in game.enemies:
                enemy.take_damage(52)

    def on_battle_start(self, player: "Player", game: "Game"):
        self.turn_counter = 0






# # -------------------- Boss --------------------
# class Astrolabe(Relic):
#     def __init__(self):
#         super().__init__("Астролябия", "Преобразует 3 карты и улучшает их")
#         self.action_text = ""

#     def on_pickup(self, player: "Player"):
#         cards = player.choose_cards_to_transform(3)
#         for card in cards:
#             new_card = transform_card(card)
#             new_card.upgrade()
#             player.deck.replace(card, new_card)


# class BlackStar(Relic):
#     def __init__(self):
#         super().__init__("Чёрная звезда", "Элиты дают дополнительную реликвию")
#         self.action_text = ""

#     def modify_elite_reward(self, rewards):
#         rewards.append("relic")


# class BustedCrown(Relic):
#     def __init__(self):
#         super().__init__("Сломанная корона", "+1 Энергия, но в наградах на 2 карты меньше")
#         self.action_text = ""

#     def on_turn_start(self, player: "Player"):
#         player.energy += 1

#     def modify_card_reward_count(self, count: int) -> int:
#         return max(0, count - 2)


# class CallingBell(Relic):
#     def __init__(self):
#         super().__init__("Зовущий колокол", "При получении даёт 3 реликвии и 1 проклятие")
#         self.action_text = ""

#     def on_pickup(self, player: "Player"):
#         for _ in range(3):
#             player.add_relic(random_relic())
#         player.add_curse(random_curse())


# class CoffeeDripper(Relic):
#     def __init__(self):
#         super().__init__("Кофеварка", "+1 Энергия, нельзя отдыхать")
#         self.action_text = ""

#     def on_turn_start(self, player: "Player"):
#         player.energy += 1

#     def can_rest(self) -> bool:
#         return False


# class CursedKey(Relic):
#     def __init__(self):
#         super().__init__("Проклятый ключ",
#                          "+1 Энергия, но при открытии сундука получаете проклятие")
#         self.action_text = ""

#     def on_turn_start(self, player: "Player"):
#         player.energy += 1

#     def on_open_chest(self, player: "Player", chest_type):
#         if chest_type != "boss":
#             player.add_curse(random_curse())


# class Ectoplasm(Relic):
#     def __init__(self):
#         super().__init__("Эктоплазма", "+1 Энергия, нельзя получать золото")
#         self.action_text = ""

#     def on_turn_start(self, player: "Player"):
#         player.energy += 1

#     def can_gain_gold(self) -> bool:
#         return False


# class EmptyCage(Relic):
#     def __init__(self):
#         super().__init__("Пустая клетка", "Удаляет 2 карты из колоды")
#         self.action_text = ""

#     def on_pickup(self, player: "Player"):
#         for _ in range(2):
#             player.remove_card_from_deck()


# class FusionHammer(Relic):
#     def __init__(self):
#         super().__init__("Молот слияния", "+1 Энергия, нельзя улучшать карты на костре")
#         self.action_text = ""

#     def on_turn_start(self, player: "Player"):
#         player.energy += 1

#     def can_smith(self) -> bool:
#         return False


# class PandorasBox(Relic):
#     def __init__(self):
#         super().__init__("Ящик Пандоры", "Преобразует все Удары и Защиты")
#         self.action_text = ""

#     def on_pickup(self, player: "Player"):
#         for card in player.deck[:]:
#             if card.is_strike or card.is_defend:
#                 new_card = random_nonbasic_card()
#                 player.deck.replace(card, new_card)


# class PhilosophersStone(Relic):
#     def __init__(self):
#         super().__init__("Камень философов", "+1 Энергия, все враги получают +1 Силу")
#         self.action_text = ""

#     def on_turn_start(self, player: "Player"):
#         player.energy += 1

#     def on_battle_start(self, player: "Player", game: "Game"):
#         for enemy in game.enemies:
#             enemy.strength += 1


# class RunicDome(Relic):
#     def __init__(self):
#         super().__init__("Рунический купол", "+1 Энергия, нельзя видеть намерения врагов")
#         self.action_text = ""

#     def on_turn_start(self, player: "Player"):
#         player.energy += 1

#     def can_see_intents(self) -> bool:
#         return False


# class RunicPyramid(Relic):
#     def __init__(self):
#         super().__init__("Руническая пирамида", "В конце хода карты не сбрасываются")
#         self.action_text = ""

#     def on_turn_end(self, player: "Player"):
#         # Не сбрасываем руку
#         pass


# class SacredBark(Relic):
#     def __init__(self):
#         super().__init__("Священная кора", "Эффективность зелий удвоена")
#         self.action_text = ""

#     def modify_potion_effect(self, effect: int) -> int:
#         return effect * 2


# class SlaversCollar(Relic):
#     def __init__(self):
#         super().__init__("Ошейник рабовладельца", "+1 Энергия в боях с боссами и элитами")
#         self.action_text = ""

#     def on_battle_start(self, player: "Player", is_elite_or_boss: bool):
#         if is_elite_or_boss:
#             player.energy += 1


# class SneckoEye(Relic):
#     def __init__(self):
#         super().__init__("Глаз снеко", "+2 карты в начале хода, в начале боя даёт Замешательство")
#         self.action_text = ""

#     def on_battle_start(self, player: "Player"):
#         player.confused = True

#     def on_turn_start(self, player: "Player"):
#         player.draw_cards(2)


# class Sozu(Relic):
#     def __init__(self):
#         super().__init__("Содзу", "+1 Энергия, нельзя получать зелья")
#         self.action_text = ""

#     def on_turn_start(self, player: "Player"):
#         player.energy += 1

#     def can_obtain_potion(self) -> bool:
#         return False


# class TinyHouse(Relic):
#     def __init__(self):
#         super().__init__("Крошечный дом",
#                          "+1 зелье, +50 золота, +5 макс. HP, +1 карта, улучшение 1 случайной карты")
#         self.action_text = ""

#     def on_pickup(self, player: "Player"):
#         player.add_potion(random_potion())
#         player.gold += 50
#         player.max_hp += 5
#         player.hp += 5
#         player.add_card_to_deck(random_card())
#         random_card_from_deck(player).upgrade()


# class VelvetChoker(Relic):
#     def __init__(self):
#         super().__init__("Бархатный шнурок", "+1 Энергия, но не более 6 карт за ход")
#         self.action_text = ""
#         self.cards_played_this_turn = 0

#     def on_turn_start(self, player: "Player"):
#         player.energy += 1
#         self.cards_played_this_turn = 0

#     def on_card_played(self, player: "Player", card):
#         self.cards_played_this_turn += 1
#         if self.cards_played_this_turn > 6:
#             # Запрещаем играть больше
#             return False
#         return True


# # -------------------- Shop --------------------
# class Cauldron(Relic):
#     def __init__(self):
#         super().__init__("Котёл", "При получении даёт 5 случайных зелий")
#         self.action_text = ""

#     def on_pickup(self, player: "Player"):
#         for _ in range(5):
#             player.add_potion(random_potion())


# class ChemicalX(Relic):
#     def __init__(self):
#         super().__init__("Химикат X", "Эффекты карт с X увеличены на 2")
#         self.action_text = ""

#     def modify_x_effect(self, effect: int) -> int:
#         return effect + 2


# class ClockworkSouvenir(Relic):
#     def __init__(self):
#         super().__init__("Заводной сувенир", "В начале боя +1 Артефакт")
#         self.action_text = ""

#     def on_battle_start(self, player: "Player"):
#         player.artifact += 1


# class DollysMirror(Relic):
#     def __init__(self):
#         super().__init__("Зеркало Долли", "При получении скопируйте карту из колоды")
#         self.action_text = ""

#     def on_pickup(self, player: "Player"):
#         card = player.choose_card_from_deck()
#         player.deck.append(card.copy())


# class FrozenEye(Relic):
#     def __init__(self):
#         super().__init__("Ледяной глаз", "Показывает порядок карт в колоде")
#         self.action_text = ""

#     # Реализуется в UI


# class HandDrill(Relic):
#     def __init__(self):
#         super().__init__("Ручная дрель", "При пробитии Защиты накладывает 2 Уязвимости")
#         self.action_text = ""

#     def on_block_broken(self, enemy: "Enemy"):
#         enemy.vulnerable += 2


# class LeesWaffle(Relic):
#     def __init__(self):
#         super().__init__("Вафля Ли", "+7 макс. HP и полное исцеление")
#         self.action_text = ""

#     def on_pickup(self, player: "Player"):
#         player.max_hp += 7
#         player.hp = player.max_hp


# class MedicalKit(Relic):
#     def __init__(self):
#         super().__init__("Медицинский набор",
#                          "Статусы можно разыгрывать; при розыгрыше исчерпываются")
#         self.action_text = ""

#     def can_play_status(self, card) -> bool:
#         return card.is_status

#     def on_play_status(self, player: "Player", card):
#         # Исчерпывается автоматически
#         pass


# class MembershipCard(Relic):
#     def __init__(self):
#         super().__init__("Карта участника", "Скидка 50% на все товары")
#         self.action_text = ""

#     def modify_shop_prices(self, price: int) -> int:
#         return price // 2


# class OrangePellets(Relic):
#     def __init__(self):
#         super().__init__("Оранжевые гранулы",
#                          "Если за ход сыграть Силу, Атаку и Навык — снимите все дебаффы")
#         self.action_text = ""
#         self.played_power = False
#         self.played_attack = False
#         self.played_skill = False

#     def on_turn_start(self, player: "Player"):
#         self.played_power = False
#         self.played_attack = False
#         self.played_skill = False

#     def on_card_played(self, player: "Player", card):
#         if card.is_power:
#             self.played_power = True
#         elif card.is_attack:
#             self.played_attack = True
#         elif card.is_skill:
#             self.played_skill = True
#         if self.played_power and self.played_attack and self.played_skill:
#             player.remove_all_debuffs()


# class Orrery(Relic):
#     def __init__(self):
#         super().__init__("Оррерий", "При получении добавьте 5 карт в колоду")
#         self.action_text = ""

#     def on_pickup(self, player: "Player"):
#         for _ in range(5):
#             player.add_card_to_deck(random_card())


# class PrismaticShard(Relic):
#     def __init__(self):
#         super().__init__("Призматический осколок",
#                          "Награды могут содержать карты других цветов")
#         self.action_text = ""

#     # Реализуется в генерации наград


# class SlingOfCourage(Relic):
#     def __init__(self):
#         super().__init__("Праща отваги", "В начале боя с элитами +2 Силы")
#         self.action_text = ""

#     def on_battle_start(self, player: "Player", is_elite: bool):
#         if is_elite:
#             player.strength += 2


# class StrangeSpoon(Relic):
#     def __init__(self):
#         super().__init__("Странная ложка",
#                          "50% шанс, что исчерпываемая карта вместо этого сбрасывается")
#         self.action_text = ""

#     def on_exhaust_card(self, player: "Player", card) -> bool:
#         import random
#         if random.random() < 0.5:
#             player.discard_pile.append(card)
#             return False  # не исчерпывать
#         return True


# class TheAbacus(Relic):
#     def __init__(self):
#         super().__init__("Счёты", "При перетасовке колоды +6 Защиты")
#         self.action_text = ""

#     def on_shuffle(self, player: "Player"):
#         player.block += 6


# class Toolbox(Relic):
#     def __init__(self):
#         super().__init__("Ящик с инструментами",
#                          "В начале боя выберите 1 из 3 бесцветных карт")
#         self.action_text = ""

#     def on_battle_start(self, player: "Player"):
#         cards = [random_colorless_card() for _ in range(3)]
#         chosen = player.choose_card(cards)
#         player.hand.append(chosen)


# # -------------------- Event --------------------
# class BloodyIdol(Relic):
#     def __init__(self):
#         super().__init__("Кровавый идол", "При получении золота +5 HP")
#         self.action_text = ""

#     def on_gold_gain(self, player: "Player", amount: int):
#         player.hp = min(player.max_hp, player.hp + 5)


# class CultistHeadpiece(Relic):
#     def __init__(self):
#         super().__init__("Головной убор культиста", "Вы чувствуете себя более разговорчивым")
#         self.action_text = ""
#         # Игровой эффект только в диалогах


# class Enchiridion(Relic):
#     def __init__(self):
#         super().__init__("Энхиридион",
#                          "В начале боя добавьте случайную Силу в руку (стоит 0 в этом ходу)")
#         self.action_text = ""

#     def on_battle_start(self, player: "Player"):
#         card = random_power_card()
#         card.cost_modifier = 0
#         player.hand.append(card)


# class FaceOfCleric(Relic):
#     def __init__(self):
#         super().__init__("Лицо клирика", "В конце боя +1 макс. HP")
#         self.action_text = ""

#     def on_combat_end(self, player: "Player"):
#         player.max_hp += 1
#         player.hp += 1


# class GoldenIdol(Relic):
#     def __init__(self):
#         super().__init__("Золотой идол", "Враги дают на 25% больше золота")
#         self.action_text = ""

#     def modify_gold_reward(self, gold: int) -> int:
#         return int(gold * 1.25)


# class GremlinMask(Relic):
#     def __init__(self):
#         super().__init__("Личина гремлина", "В начале боя получаете Ослабление")
#         self.action_text = ""

#     def on_battle_start(self, player: "Player"):
#         player.weak += 1


# class MarkOfTheBloom(Relic):
#     def __init__(self):
#         super().__init__("Знак цветка", "Нельзя лечиться")
#         self.action_text = ""

#     def can_heal(self) -> bool:
#         return False


# class MutagenicStrength(Relic):
#     def __init__(self):
#         super().__init__("Мутагенная сила", "В начале боя +3 Силы, в конце первого хода -3 Силы")
#         self.action_text = ""

#     def on_battle_start(self, player: "Player"):
#         player.strength += 3

#     def on_turn_end(self, player: "Player", turn: int):
#         if turn == 1:
#             player.strength -= 3


# class NlothsGift(Relic):
#     def __init__(self):
#         super().__init__("Дар Н'лота", "Утроенный шанс на редкие карты")
#         self.action_text = ""

#     def modify_rare_chance(self, chance: float) -> float:
#         return chance * 3


# class NlothsHungryFace(Relic):
#     def __init__(self):
#         super().__init__("Голодное лицо Н'лота", "Следующий сундук будет пуст")
#         self.action_text = ""
#         self.active = True

#     def on_open_chest(self, player: "Player"):
#         if self.active:
#             self.active = False
#             return 0  # пусто
#         return 1


# class Necronomicon(Relic):
#     def __init__(self):
#         super().__init__("Некрономикон", "Первая атака за ход ценой ≥2 разыгрывается дважды")
#         self.action_text = ""
#         self.used_this_turn = False

#     def on_turn_start(self, player: "Player"):
#         self.used_this_turn = False

#     def on_card_played(self, player: "Player", card):
#         if not self.used_this_turn and card.is_attack and card.cost >= 2:
#             self.used_this_turn = True
#             # дублируем эффект
#             player.play_card(card)  # второй раз


# class NeowsLament(Relic):
#     def __init__(self):
#         super().__init__("Плач Нео", "В первых 3 боях у врагов 1 HP")
#         self.action_text = ""
#         self.combats_remaining = 3

#     def on_battle_start(self, player: "Player", game: "Game"):
#         if self.combats_remaining > 0:
#             for enemy in game.enemies:
#                 enemy.max_hp = 1
#                 enemy.hp = 1
#             self.combats_remaining -= 1


# class NilrysCodex(Relic):
#     def __init__(self):
#         super().__init__("Кодекс Нилри",
#                          "В конце хода можно добавить 1 из 3 случайных карт в колоду")
#         self.action_text = ""

#     def on_turn_end(self, player: "Player"):
#         cards = [random_card() for _ in range(3)]
#         chosen = player.choose_card(cards)
#         if chosen:
#             player.draw_pile.append(chosen)


# class OddMushroom(Relic):
#     def __init__(self):
#         super().__init__("Странный гриб", "Уязвимость увеличивает урон только на 25% вместо 50%")
#         self.action_text = ""

#     def modify_vulnerable_damage_multiplier(self) -> float:
#         return 1.25


# class RedMask(Relic):
#     def __init__(self):
#         super().__init__("Красная маска", "В начале боя накладывает Ослабление на всех врагов")
#         self.action_text = ""

#     def on_battle_start(self, player: "Player", game: "Game"):
#         for enemy in game.enemies:
#             enemy.weak += 1


# class SpiritPoop(Relic):
#     def __init__(self):
#         super().__init__("Духовный помёт", "Неприятно")
#         self.action_text = ""
#         # Без эффекта


# class SsserpentHead(Relic):
#     def __init__(self):
#         super().__init__("Голова змея", "При входе в ? комнату +50 золота")
#         self.action_text = ""

#     def on_enter_question_room(self, player: "Player"):
#         player.gold += 50


# class WarpedTongs(Relic):
#     def __init__(self):
#         super().__init__("Искривлённые щипцы",
#                          "В начале хода улучшает случайную карту в руке на время боя")
#         self.action_text = ""

#     def on_turn_start(self, player: "Player"):
#         if player.hand:
#             import random
#             card = random.choice(player.hand)
#             card.temporary_upgrade()
