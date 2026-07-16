from typing import Union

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
            return "Не выбрана цель."

        block = self.block + player.dexterity
        player.block += block

        a = super().play(player, target)

        return f"Вы получили {block} блока.\n{a}"

    def get_descr(self, player: "Player", target = None):

        block = self.block + player.dexterity
        damage = self.calculate_damage(player, target)

        return f"Даёт {block} блока. Наносит {damage} урона."

WAVE = Wave(name="Волна", cost=1, damage=5, block=5, description="Даёт 5 блока. Наносит 5 урона.")

class PommelStrike(AttackCard):
    def __init__(self, name, cost, damage, description, rarity = 1, is_temporary = False):
        super().__init__(name, cost, damage, description, rarity, is_temporary)

    def play(self, player, target = None):

        if target is None:
            return "Не выбрана цель."

        a = super().play(player, target)

        player.draw_cards(1)

        return f"{a}\nВы взяли 1 карту из колоды."

    def get_descr(self, player, target = None):

        damage = self.calculate_damage(player, target)

        return f"Наносит {damage} урона. Вы получите одну карту из колоды."

POMMEL_STRIKE = PommelStrike(name="Удар рукоятью", cost=1, damage=9, description="Наносит 9 урона. Позволяет взять одну карту из колоды.")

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

SHRUG_IT_OFF = ShrugItOff(name="Пожать плечами", cost=1, block=8, description="Даёт 8 блока. Позволяет взять одну карту.")


