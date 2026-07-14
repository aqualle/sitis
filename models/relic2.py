from .relic import Relic, TYPE_CHECKING
if TYPE_CHECKING:
    from .player import Player
    from .game import Game

class CentennialPuzzle(Relic):
    def __init__(self):
        super().__init__("Столетняя головоломка",
                         "При первой потере HP в бою возьмите 3 карты")
        self.action_text = ""
        self.used = False

    def on_battle_start(self, player: "Player"):
        self.used = False

    def on_player_lose_hp(self, player: "Player", amount: int, source):
        if not self.used:
            self.used = True
            player.draw_cards(3)


class CeramicFish(Relic):
    def __init__(self):
        super().__init__("Керамическая рыба", "При добавлении карты в колоду получите 9 золота")
        self.action_text = ""

    def on_card_added_to_deck(self, player: "Player", card):
        player.gold += 9


class JuzuBracelet(Relic):
    def __init__(self):
        super().__init__("Браслет дзюдзу", "В ? комнатах не встречаются обычные враги")
        self.action_text = ""
        # Эффект реализуется на уровне генерации карты, здесь заглушка


class MawBank(Relic):
    def __init__(self):
        super().__init__("Банк Мау",
                         "При подъёме на этаж +12 золота. Перестаёт работать после траты в магазине")
        self.action_text = ""
        self.active = True

    def on_floor_climb(self, player: "Player"):
        if self.active:
            player.gold += 12

    def on_gold_spent_at_shop(self, player: "Player"):
        self.active = False


class MealTicket(Relic):
    def __init__(self):
        super().__init__("Талон на обед", "При входе в магазин вылечивает 15 HP")
        self.action_text = ""

    def activate(self, player: "Player"):
        player.hp = min(player.max_hp, player.hp + 15)


class Omamori(Relic):
    def __init__(self):
        super().__init__("Омамори", "Отменяет следующие 2 проклятия")
        self.action_text = ""
        self.charges = 2

    def activate(self, player: "Player", curse_card):
        if self.charges > 0:
            self.charges -= 1
            return False  # не даёт получить проклятие
        return True


class PotionBelt(Relic):
    def __init__(self):
        super().__init__("Пояс для зелий", "При получении +2 слота для зелий")
        self.action_text = ""

    def on_pickup(self, player: "Player"):
        player.potion_slots += 2


class PreservedInsect(Relic):
    def __init__(self):
        super().__init__("Консервированное насекомое", "У элитных врагов на 25% меньше HP")
        self.action_text = ""

    def activate(self, enemy: "Enemy") -> int:
        return int(enemy.max_hp * 0.75)


class RegalPillow(Relic):
    def __init__(self):
        super().__init__("Королевская подушка", "При отдыхе дополнительно +15 HP")
        self.action_text = ""

    def on_rest(self, player: "Player"):
        player.hp = min(player.max_hp, player.hp + 15)


class SmilingMask(Relic):
    def __init__(self):
        super().__init__("Улыбающаяся маска", "Удаление карт у торговца всегда стоит 50 золота")
        self.action_text = ""

    def get_card_removal_cost(self, player: "Player") -> int:
        return 50


class Strawberry(Relic):
    def __init__(self):
        super().__init__("Клубника", "+7 к макс. HP при получении")
        self.action_text = ""

    def on_pickup(self, player: "Player"):
        player.max_hp += 7
        player.hp += 7  # или только макс, обычно восстанавливается


class TheBoot(Relic):
    def __init__(self):
        super().__init__("Сапог", "Неблокированный урон ≤4 становится 5")
        self.action_text = ""

    def modify_unblocked_damage(self, damage: int) -> int:
        return max(damage, 5) if damage <= 4 else damage


class TinyChest(Relic):
    def __init__(self):
        super().__init__("Маленький сундук", "Каждая 4-я ? комната становится сокровищницей")
        self.action_text = ""
        self.room_counter = 0

    def on_enter_question_room(self, player: "Player"):
        self.room_counter += 1
        if self.room_counter % 4 == 0:
            # Превращаем комнату в сокровищницу
            player.force_treasure_room()


class ToyOrnithopter(Relic):
    def __init__(self):
        super().__init__("Игрушечный орнитоптер", "При использовании зелья +5 HP")
        self.action_text = ""

    def on_potion_used(self, player: "Player"):
        player.hp = min(player.max_hp, player.hp + 5)


class WarPaint(Relic):
    def __init__(self):
        super().__init__("Боевая раскраска", "При получении улучшает 2 случайных Навыка")
        self.action_text = ""

    def on_pickup(self, player: "Player"):
        skills = [c for c in player.deck if c.is_skill]
        import random
        for _ in range(min(2, len(skills))):
            card = random.choice(skills)
            card.upgrade()
            skills.remove(card)


class Whetstone(Relic):
    def __init__(self):
        super().__init__("Оселок", "При получении улучшает 2 случайных Атаки")
        self.action_text = ""

    def on_pickup(self, player: "Player"):
        attacks = [c for c in player.deck if c.is_attack]
        import random
        for _ in range(min(2, len(attacks))):
            card = random.choice(attacks)
            card.upgrade()
            attacks.remove(card)




##################################################################################
class BlueCandle(Relic):
    def __init__(self):
        super().__init__("Синяя свеча",
                         "Проклятия можно разыгрывать; при разыгрывании теряете 1 HP и исчерпываете")
        self.action_text = ""

    def can_play_curse(self, card) -> bool:
        return card.is_curse

    def on_play_curse(self, player: "Player"):
        player.hp -= 1
        # карта исчерпывается автоматически


class BottledFlame(Relic):
    def __init__(self):
        super().__init__("Закупоренное пламя",
                         "В начале боя выбранная Атака оказывается в руке")
        self.action_text = ""
        self.chosen_card = None

    def on_pickup(self, player: "Player"):
        self.chosen_card = player.choose_attack_card()

    def on_battle_start(self, player: "Player"):
        if self.chosen_card:
            player.hand.append(self.chosen_card)


class BottledLightning(Relic):
    def __init__(self):
        super().__init__("Закупоренная молния",
                         "В начале боя выбранный Навык оказывается в руке")
        self.action_text = ""
        self.chosen_card = None

    def on_pickup(self, player: "Player"):
        self.chosen_card = player.choose_skill_card()

    def on_battle_start(self, player: "Player"):
        if self.chosen_card:
            player.hand.append(self.chosen_card)


class BottledTornado(Relic):
    def __init__(self):
        super().__init__("Закупоренный торнадо",
                         "В начале боя выбранная Сила оказывается в руке")
        self.action_text = ""
        self.chosen_card = None

    def on_pickup(self, player: "Player"):
        self.chosen_card = player.choose_power_card()

    def on_battle_start(self, player: "Player"):
        if self.chosen_card:
            player.hand.append(self.chosen_card)


class DarkstonePeriapt(Relic):
    def __init__(self):
        super().__init__("Амулет из тёмного камня", "При получении проклятия +6 макс. HP")
        self.action_text = ""

    def on_obtain_curse(self, player: "Player", curse_card):
        player.max_hp += 6
        player.hp += 6  # или только макс


class EternalFeather(Relic):
    def __init__(self):
        super().__init__("Вечное перо", "За каждые 5 карт в колоде +3 HP при входе в костёр")
        self.action_text = ""

    def on_enter_rest_site(self, player: "Player"):
        heal = (len(player.deck) // 5) * 3
        player.hp = min(player.max_hp, player.hp + heal)


class FrozenEgg(Relic):
    def __init__(self):
        super().__init__("Замороженное яйцо", "При добавлении карты Силы она улучшается")
        self.action_text = ""

    def on_card_added_to_deck(self, player: "Player", card):
        if card.is_power:
            card.upgrade()


class GremlinHorn(Relic):
    def __init__(self):
        super().__init__("Рог гремлина", "При смерти врага +1 Энергия и возьмите карту")
        self.action_text = ""

    def on_enemy_death(self, player: "Player", enemy):
        player.energy += 1
        player.draw_cards(1)


class InkBottle(Relic):
    def __init__(self):
        super().__init__("Чернильница", "Каждые 10 сыгранных карт — возьмите 1 карту")
        self.action_text = ""
        self.card_counter = 0

    def on_card_played(self, player: "Player", card):
        self.card_counter += 1
        if self.card_counter % 10 == 0:
            player.draw_cards(1)


class Kunai(Relic):
    def __init__(self):
        super().__init__("Кунай", "За 3 атаки за ход +1 Ловкость")
        self.action_text = ""
        self.attack_counter = 0
        self.turn_attack_counter = 0

    def on_turn_start(self, player: "Player"):
        self.turn_attack_counter = 0

    def on_card_played(self, player: "Player", card):
        if card.is_attack:
            self.turn_attack_counter += 1
            if self.turn_attack_counter >= 3:
                self.turn_attack_counter = 0
                player.dexterity += 1


class Matryoshka(Relic):
    def __init__(self):
        super().__init__("Матрёшка", "Следующие 2 не-боссовых сундука содержат 2 реликвии")
        self.action_text = ""
        self.charges = 2

    def on_open_chest(self, chest_type):
        if chest_type != "boss" and self.charges > 0:
            self.charges -= 1
            return 2  # количество реликвий
        return 1


class MoltenEgg(Relic):
    def __init__(self):
        super().__init__("Расплавленное яйцо", "При добавлении карты Атаки она улучшается")
        self.action_text = ""

    def on_card_added_to_deck(self, player: "Player", card):
        if card.is_attack:
            card.upgrade()


class MummifiedHand(Relic):
    def __init__(self):
        super().__init__("Мумифицированная рука",
                         "При розыгрыше Силы случайная карта в руке стоит 0 в этом ходу")
        self.action_text = ""

    def on_card_played(self, player: "Player", card):
        if card.is_power and player.hand:
            import random
            random.choice(player.hand).cost_modifier = 0


class OrnamentalFan(Relic):
    def __init__(self):
        super().__init__("Декоративный веер", "За 3 атаки за ход +4 Защиты")
        self.action_text = ""
        self.attack_counter = 0

    def on_turn_start(self, player: "Player"):
        self.attack_counter = 0

    def on_card_played(self, player: "Player", card):
        if card.is_attack:
            self.attack_counter += 1
            if self.attack_counter >= 3:
                self.attack_counter = 0
                player.block += 4


class Pear(Relic):
    def __init__(self):
        super().__init__("Груша", "+10 макс. HP при получении")
        self.action_text = ""

    def on_pickup(self, player: "Player"):
        player.max_hp += 10
        player.hp += 10


class Shuriken(Relic):
    def __init__(self):
        super().__init__("Сюрикен", "За 3 атаки за ход +1 Сила")
        self.action_text = ""
        self.attack_counter = 0

    def on_turn_start(self, player: "Player"):
        self.attack_counter = 0

    def on_card_played(self, player: "Player", card):
        if card.is_attack:
            self.attack_counter += 1
            if self.attack_counter >= 3:
                self.attack_counter = 0
                player.strength += 1


class StrikeDummy(Relic):
    def __init__(self):
        super().__init__("Чурбан для ударов",
                         "Карты со словом 'Strike' наносят на 3 урона больше")
        self.action_text = ""

    def modify_card_damage(self, card, damage: int) -> int:
        if "Strike" in card.name:
            return damage + 3
        return damage


class TheCourier(Relic):
    def __init__(self):
        super().__init__("Курьер", "Торговец обновляет товары, цены снижены на 20%")
        self.action_text = ""

    def modify_shop_prices(self, price: int) -> int:
        return int(price * 0.8)


class ToxicEgg(Relic):
    def __init__(self):
        super().__init__("Токсичное яйцо", "При добавлении карты Навыка она улучшается")
        self.action_text = ""

    def on_card_added_to_deck(self, player: "Player", card):
        if card.is_skill:
            card.upgrade()


class WhiteBeastStatue(Relic):
    def __init__(self):
        super().__init__("Статуя белого зверя", "После боёв всегда выпадает зелье")
        self.action_text = ""

    def on_combat_reward(self, rewards):
        rewards.append("potion")



##########################################################

class BirdFacedUrn(Relic):
    def __init__(self):
        super().__init__("Урна с лицом птицы", "При розыгрыше Силы +2 HP")
        self.action_text = ""

    def on_card_played(self, player: "Player", card):
        if card.is_power:
            player.hp = min(player.max_hp, player.hp + 2)


class DuVuDoll(Relic):
    def __init__(self):
        super().__init__("Кукла Ву-Ву", "За каждое проклятие в колоде +1 Сила в начале боя")
        self.action_text = ""

    def on_battle_start(self, player: "Player"):
        curses = [c for c in player.deck if c.is_curse]
        player.strength += len(curses)


class FossilizedHelix(Relic):
    def __init__(self):
        super().__init__("Окаменевшая спираль", "Предотвращает первую потерю HP в бою")
        self.action_text = ""
        self.used = False

    def on_battle_start(self, player: "Player"):
        self.used = False

    def on_player_lose_hp(self, player: "Player", amount: int, source):
        if not self.used:
            self.used = True
            return 0  # предотвращает урон
        return amount


class Ginger(Relic):
    def __init__(self):
        super().__init__("Имбирь", "Нельзя получить Ослабление")
        self.action_text = ""

    def prevent_weak(self) -> bool:
        return True


class Girya(Relic):
    def __init__(self):
        super().__init__("Гиря", "На костре можно тренироваться до 3 раз, получая +1 Силу")
        self.action_text = ""
        self.times_used = 0

    def on_rest(self, player: "Player"):
        if self.times_used < 3:
            player.strength += 1
            self.times_used += 1


class IceCream(Relic):
    def __init__(self):
        super().__init__("Мороженое", "Энергия сохраняется между ходами")
        self.action_text = ""

    def conserve_energy(self, player: "Player"):
        player.energy = player.energy  # просто не сбрасываем в конце хода


class IncenseBurner(Relic):
    def __init__(self):
        super().__init__("Курильница", "Каждые 6 ходов — Нетленность на 1 ход")
        self.action_text = ""
        self.turn_counter = 0

    def on_turn_start(self, player: "Player"):
        self.turn_counter += 1
        if self.turn_counter % 6 == 0:
            player.intangible += 1


class LizardTail(Relic):
    def __init__(self):
        super().__init__("Хвост ящерицы", "При смерти воскресает с 50% HP (один раз)")
        self.action_text = ""
        self.used = False

    def on_player_die(self, player: "Player") -> bool:
        if not self.used:
            self.used = True
            player.hp = player.max_hp // 2
            return True  # предотвращает смерть
        return False


class Mango(Relic):
    def __init__(self):
        super().__init__("Манго", "+14 макс. HP при получении")
        self.action_text = ""

    def on_pickup(self, player: "Player"):
        player.max_hp += 14
        player.hp += 14


class OldCoin(Relic):
    def __init__(self):
        super().__init__("Старая монета", "+300 золота при получении")
        self.action_text = ""

    def on_pickup(self, player: "Player"):
        player.gold += 300


class PeacePipe(Relic):
    def __init__(self):
        super().__init__("Трубка мира", "На костре можно удалять карты из колоды")
        self.action_text = ""

    def on_rest(self, player: "Player"):
        player.remove_card_from_deck()


class Pocketwatch(Relic):
    def __init__(self):
        super().__init__("Карманные часы",
                         "Если в ходу сыграно ≤3 карт, в начале следующего хода +3 карты")
        self.action_text = ""
        self.cards_played_this_turn = 0

    def on_turn_start(self, player: "Player"):
        if self.cards_played_this_turn <= 3:
            player.draw_cards(3)
        self.cards_played_this_turn = 0

    def on_card_played(self, player: "Player", card):
        self.cards_played_this_turn += 1


class PrayerWheel(Relic):
    def __init__(self):
        super().__init__("Молитвенное колесо", "Обычные враги дают дополнительную карту")
        self.action_text = ""

    def modify_normal_enemy_reward(self, rewards):
        rewards.append("card")


class Shovel(Relic):
    def __init__(self):
        super().__init__("Лопата", "На костре можно копать для поиска реликвий")
        self.action_text = ""

    def on_rest(self, player: "Player"):
        # Даёт случайную реликвию
        player.add_relic(random_relic())


class Torii(Relic):
    def __init__(self):
        super().__init__("Тории", "Неблокированный урон ≤5 становится 1")
        self.action_text = ""

    def modify_unblocked_damage(self, damage: int) -> int:
        return 1 if damage <= 5 else damage


class TungstenRod(Relic):
    def __init__(self):
        super().__init__("Вольфрамовый стержень", "Потеря HP уменьшается на 1")
        self.action_text = ""

    def modify_hp_loss(self, amount: int) -> int:
        return max(0, amount - 1)


class Turnip(Relic):
    def __init__(self):
        super().__init__("Репа", "Нельзя получить Хрупкость")
        self.action_text = ""

    def prevent_frail(self) -> bool:
        return True


class UnceasingTop(Relic):
    def __init__(self):
        super().__init__("Неутомимый волчок", "Если в руке нет карт в ходу, возьмите карту")
        self.action_text = ""

    def on_turn_start(self, player: "Player"):
        if not player.hand:
            player.draw_cards(1)

    def on_card_played(self, player: "Player", card):
        if not player.hand:
            player.draw_cards(1)


class ThreadAndNeedle(Relic):
    def __init__(self):
        super().__init__("Нитка с иголкой", "В начале боя +4 Брони (Plated Armor)", rarity=3)
        self.action_text = ""

    def on_battle_start(self, player: "Player"):
        player.plated_armor += 4
