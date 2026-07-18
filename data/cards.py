from typing import Union
import random as rnd
from models.card import AttackCard, SkillCard, PowerCard, AoEAttackCard, Card
import copy
STRIKE = AttackCard("Удар", 1, 6, "Наносит 6 урона.")


class DefendCard(SkillCard):
    def __init__(self, name, cost, block, description, rarity=1, is_temporary=False):
        super().__init__(name, cost, block, description, rarity, is_temporary)

    def play(self, player, target=None):
        if self.block > 0:
            block = self.block + player.dexterity
            player.block += block
            player.energy -= self.cost
            return f"🛡️ Заблокировано {block} урона."

    def get_descr(self, player, target=None):
        block = self.block + player.dexterity
        return f"Дает {block} блока."


DEFEND = DefendCard("Защита", 1, 5, "Даёт 5 блока.")


class BashCard(AttackCard):
    def __init__(self, name: str, cost: int, damage: int, description: str, rarity: int = 1, is_temporary: bool = False):
        super().__init__(name, cost, damage, description, rarity, is_temporary)

    def play(self, player, target=None):
        a = super().play(player, target)
        if target:
            target.vulnerable += 2
            
        return a 
    
    def get_descr(self, player, target=None):
        a = super().get_descr(player, target)
        return f"{a} | Накладывает уязвимость (2 хода)"
        
    
    
                

BASH = BashCard("Проломить", 2, 8,
                "Наносит 8 урона. Накладывает Уязвимость (2 хода)")
FLAMMABILITY = PowerCard(
    "Воспламенение", 1, "strength", "Даёт персонажу 2 силы")

CLEAVE = AoEAttackCard("Рассечение", 1, 11, "Наносит 11 урона всем врагам.")

class Anger(AttackCard):
    def __init__(self, name, cost, damage, description, rarity=1, is_temporary: bool = False):
        super().__init__(name, cost, damage, description, rarity, is_temporary)
    
    
    def play(self, player, target=None):
        
        a = super().play(player, target)
        if a != "Нет цели.":
            x = copy.copy(self)
            x.is_temporary = True
            player.discard.append(x)
            
        return a
    
    def get_descr(self, player, target=None):
        a = super().get_descr(player, target)
        return f"{a} | Добавляет свою копию в стопку сброса."

ANGER = Anger("Гнев", 0, 6, "Наносит 6 урона противнику. Добавляет свою копию в стопку сброса.")

class BodySlam(AttackCard):
    def __init__(self, name, cost, damage, description, rarity = 1, is_temporary = False):
        super().__init__(name, cost, damage, description, rarity, is_temporary)
        self.damage = 0
    
    def play(self, player, target=None):
        self.damage = player.block
        print (self.damage)
        a = super().play(player, target)
        return a
    
    def get_descr(self, player, target=None):
        self.damage = player.block
        
        return f"Наносит противнику урон, равный вашей броне ({self.calculate_damage(player, target)})."
    
BODYSLAM = BodySlam("Толчок корпусом", 1, 0, "Наносит противнику урон, равный вашей броне.")


class Clothesline(AttackCard):
    def __init__(self, name, cost, damage, description, rarity = 1, is_temporary = False):
        super().__init__(name, cost, description, rarity, is_temporary)
        self.damage = 12
        
    def play(self, player, target=None):
        a = super().play(player, target)
        if target:
            target.weakness += 2
    
    def get_descr(self, player, target = None):
        a = super().get_descr(player, target)
        return f"{a} | Применяет слабость (2 хода)"

CLOTHESLINE = Clothesline("Удар наотмашь", 2, 12, "Наносит 12 урона цели. Накладывает 2 слабости", 1)

class Flex(SkillCard):
    def __init__(self, name, cost, block, description, rarity = 1, is_temporary = False):
        super().__init__(name, cost, block, description, rarity, is_temporary)
    
    def play(self, player, target=None):
        player.temp_str += 2
        player.strength += 2
    
    def get_descr(self, player, target=None):
        return "Дает 2 силы на этот ход."
        
FLEX = Flex("Игра мышцами", 0, 0, "Дает 2 силы на этот ход")

class Clash(AttackCard):
    def __init__(self, name, cost, damage, description, rarity = 1, is_temporary = False):
        super().__init__(name, cost, damage, description, rarity, is_temporary)
        self.damage = 14
    
    def play(self, player, target = None):
        if target:
            if all(x.card_type == 'attack' for x in player.hand):
                a = super().play(player, target)
            else:
                a = 'Нельзя разыграть! В руке не только атаки.'
        else:
            a = 'Нет цели.'
        return a

    def get_descr(self, player, target = None):
        a = super().get_descr(player, target)
        return f"{a} | Можно разыграть, если в руке только атаки."
    
CLASH = Clash('Скрестить мечи', 0, 14, "Наносит 14 урона. Можно разыграть, если в руке только атаки")

class HeavyBlade(AttackCard):
    def __init__(self, name, cost, damage, description, rarity = 1, is_temporary = False):
        super().__init__(name, cost, damage, description, rarity, is_temporary)
        self.damage = 14
    
    def play(self, player, target = None):
        self.damage += player.strength * 2
        a = super().play(player, target)
        self.damage -= player.strength * 2
        return a
    
    def get_descr(self, player, target = None):
        damage = self.damage + player.strength * 3
        if player.weakness > 0:
            damage = int(damage * 0.75)
        if isinstance(target, list):
            target = target[0]
        if hasattr(target, 'vulnerable') and target.vulnerable > 0:
            damage = int(damage * 1.5)
        return f"Наносит {damage} урона. Сила влияет на эту карту 3 раза."

HEAVYBLADE = HeavyBlade("Тяжелый удар?", 2, 14, "Наносит 14 урона. Сила влияет на эту карту 3 раза.")

class Wave(AttackCard):
    def __init__(self, name, cost, damage, block, description, rarity = 1, is_temporary = False):
        super().__init__(name, cost, damage, description, rarity, is_temporary)
        self.block = block

    def play(self, player, target = None):

        if target is None:
            return "Нет цели."

        block = self.block + player.dexterity
        player.block += block

        a = super().play(player, target)

        return f"Вы получили {block} блока.\n{a}"

    def get_descr(self, player: "Player", target = None):

        block = self.block + player.dexterity
        damage = self.calculate_damage(player, target)

        return f"Даёт {block} блока. Наносит {damage} урона."

WAVE = Wave(
    name="Волна",
    cost=1,
    damage=5,
    block=5,
    description="Даёт 5 блока. Наносит 5 урона."
)

class PommelStrike(AttackCard):
    def __init__(self, name, cost, damage, description, rarity = 1, is_temporary = False):
        super().__init__(name, cost, damage, description, rarity, is_temporary)

    def play(self, player, target = None):

        if target is None:
            return "Нет цели."

        a = super().play(player, target)

        player.draw_cards(1)

        return f"{a}\nВы взяли 1 карту из колоды."

    def get_descr(self, player, target = None):

        damage = self.calculate_damage(player, target)

        return f"Наносит {damage} урона. Вы получите одну карту из колоды."

POMMEL_STRIKE = PommelStrike(
    name="Удар рукоятью",
    cost=1,
    damage=9,
    description="Наносит 9 урона. Позволяет взять одну карту из колоды."
)

class ShrugItOff(SkillCard):
    def __init__(self, name, cost, block, description, rarity = 1, is_temporary = False):
        super().__init__(name, cost, block, description, rarity, is_temporary)

    def play(self, player, target = None):

        block = self.block + player.dexterity
        player.block += block
        player.energy -= self.cost

        player.draw_cards(1)

        return f"Вы получили {block} блока. Вы взяли одну карту из колоды."

    def get_descr(self, player, target = None):

        block = self.block + player.dexterity

        return f"Вы получите {block} блока. Вы получите одну карту из колоды."

SHRUG_IT_OFF = ShrugItOff(
    name="Пожать плечами",
    cost=1,
    block=8,
    description="Даёт 8 блока. Позволяет взять одну карту."
)

class PerfectedStrike(AttackCard):

    def calculate_damage(self, player: "Player", target: "Enemy" = None) -> int:
        all_cards = player.hand + player.deck + player.discard # в вики написано, что урон берётся от всех карт, кроме removed_cards
        strike_count = 0

        for card in all_cards:
            if "удар" in card.name.lower():
                strike_count += 1

        base_card_damage = self.damage
        bonus_damage = strike_count * 2
        self.damage = base_card_damage + bonus_damage # расчёт бонусного урона от всех карт, содержащих в названии "удар"
        final_damage = super().calculate_damage(player, target)
        self.damage = base_card_damage

        return final_damage

    def get_descr(self, player, target = None):

        damage = self.calculate_damage(player, target)

        return f"Наносит {damage} урона. Бонусный урон +2 за каждую карту со словом 'Удар' в названии."

PERFECTED_STRIKE = PerfectedStrike(name="Идеальный удар", cost=2, damage=6, rarity=1, description="Наносит 6 урона. +2 урона за каждую карту, содержащую 'Удар' в названии.")

BLUDGEON = AttackCard(
    name="Дубина",
    cost=3,
    damage=32,
    description="Наносит 32 урона",
    rarity=3
)

class Bloodletting(SkillCard):
    def play(self, player, target = None):

        player.hp -= 3
        player.energy += 2
        player.energy -= self.cost

        return f'Потеряно 3 HP. Получено 2 энергии.'

    def get_descr(self, player, target = None):

        return "Потеряете 3 HP в обмен на 2 очка энергии."

BLOODLETTING = Bloodletting(
    name="Кровопускание",
    cost=0,
    block=0,
    description="Потеряете 3 HP в обмен получите 2 очка энергии.",
    rarity=2,
    is_temporary=False
)

class Entrench(SkillCard):
    def play(self, player, target = None):
        player.block *= 2
        player.energy -= self.cost

        return f"Новое количество блока: {player.block}."

    def get_descr(self, player, target = None):
        return "Удваивает блок."

ENTRENCH = Entrench(
    name="Окопаться",
    cost=2,
    block=0,
    rarity=2,
    is_temporary=False,
    description="Удваивает блок."
)

class Hemokinesis(AttackCard):
    def play(self, player, target = None):
        if target is None:
            return "Нет цели."

        player.hp -= 2

        a = super().play(player, target)

        return f"Потеряно 2 HP.\n{a}"

    def get_descr(self, player, target = None):

        damage = self.calculate_damage(player, target)

        return f"Потеряйте 2 HP. Нанесите {damage} урона."

HEMOKINESIS = Hemokinesis(
    name="Гемокинез",
    cost=1,
    damage=15,
    rarity=2,
    is_temporary=False,
    description="Потеряйте HP, нанесите 15 урона."
)

class TwinStrike(AttackCard):
    def play(self, player, target = None):
        if target is None:
            return "Нет цели."

        damage = self.calculate_damage(player, target)

        total_damage = 0

        for _ in range(2):
            total_damage += target.take_damage(damage)

            if target.thorns > 0:
                player.take_damage(target.thorns)



        player.energy -= self.cost

        return f"Нанесено {total_damage} урона."

    def get_descr(self, player, target = None):

        damage = self.calculate_damage(player, target)

        return f"Наносит {damage} урона 2 раза."

TWIN_STRIKE = TwinStrike(
    name="Двойной удар",
    cost=1,
    damage=5,
    rarity=1,
    is_temporary=False,
    description="Дважды наносит 5 урона."
)

class Dropkick(AttackCard):
    def play(self, player, target = None):
        if target is None:
            return "Нет цели."

        has_vulnerable = target.vulnerable > 0

        a = super().play(player, target)

        if has_vulnerable:
            player.energy += 1
            player.draw_cards(1)

            return f"{a}\nПолучена 1 энергия. Взята одна карта из колоды."

        return a

    def get_descr(self, player, target = None):

        damage = self.calculate_damage(player, target)

        return f"Вы наносите {damage} урона. Если цель уязвима, получите 1 энергию и возьмите 1 карту."

DROPKICK = Dropkick(
    name="Удар ногой",
    cost=1,
    damage=5,
    rarity=2,
    is_temporary=False,
    description="Наносит 5 урона. Если противник уязвим, то получите 1 энергию и возьмите 1 карту."
)

class SwordBoomerang(AoEAttackCard):
    def _get_alive_enemies(self, targets):
        alive_targets = []

        for target in targets:
            if target.is_alive():
                alive_targets.append(target)

        return alive_targets

    def play(self, player, targets = None):
        if not targets:
            return "Нет целей."

        alive_enemies = self._get_alive_enemies(targets)

        total_damage = 0
        for _ in range(3):
            if len(alive_enemies) == 0:
                break
            target = rnd.choice(alive_enemies)
            damage = self.calculate_damage(player, target)
            actual_damage = target.take_damage(damage)
            total_damage += actual_damage
            if target.thorns > 0:
                player.take_damage(target.thorns)
            alive_enemies = self._get_alive_enemies(alive_enemies)

        player.energy -= self.cost

        return f"Нанесено {total_damage} урона."

    def get_descr(self, player, target = None):
        damage = self.calculate_damage(player, target)

        return f"Наносит {damage} урона 3 раза по случайно выбранному противнику."

SWORD_BOOMERANG = SwordBoomerang(
    name="Бумеранг",
    cost=1,
    damage=3,
    rarity=1,
    description="Наносит 3 урона 3 раза случайно выбранному противнику."
)

class Thunderclap(AoEAttackCard):
    def play(self, player, targets = None):
        if not targets:
            return "Нет целей."

        a = super().play(player, targets)

        for target in targets:
            target.vulnerable += 1

        return f"{a}\nНа противников наложена 1 уязвимость."

    def get_descr(self, player, target = None):

        damage = self.calculate_damage(player, target)

        return f"Наносит {damage} урона. Накладывает на противников 1 уязвимость."

THUNDER_CLAP = Thunderclap(
    name="Хлопок",
    cost=1,
    damage=4,
    rarity=1,
    description="Наносит 4 урона. Накладывает на противников 1 уязвимость."
)
