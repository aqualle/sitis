from typing import TYPE_CHECKING, Union
if TYPE_CHECKING:
    from .player import Player
    from .game import Game
    from .enemy import Enemy
import copy

class Card:
    """_summary_

    Args:
        name - имя карты. Максимум 80 символов, но столько никогда не будет, ха-ха
        cost - стоимость в энергии
        description - не подсчитанное описание, для списка карт
        card_type = attack, power, skill
        rarity = 1, 2, 3 (common, uncommon, rare)
        is_temporary - переключатель для карт, полученных из зелий карт, копий карт и других приколов
    """
    def __init__(self, name: str, cost: int, description: str, card_type: str, rarity: int = 1, is_temporary: bool = False):
        self.name = name
        self.cost = cost
        self.description = description
        self.card_type = card_type
        self.rarity = rarity
        self.is_temporary = is_temporary

    
    def play(self, player, target=None): #метод, который вызывается, когда нужно применить эффект карты
        pass

    def __str__(self):
        return f"{self.name} ({self.cost} эн.)"

    def get_descr(self, player: "Player", target: "Enemy" = None): #получение описания с подсчитанными цифрами. Лимит 80 символов
        pass

    """метод клонирования объекта"""
    def clone(self):
        card_clone = copy.copy(self)
        return card_clone


class AttackCard(Card):
    
    def __init__(self, name: str, cost: int, damage: int, description: str, rarity: int = 1, is_temporary: bool = False):
        super().__init__(name, cost, description, "attack", rarity, is_temporary)
        self.damage = damage

    def calculate_damage(self, player: "Player", target: "Enemy" = None) -> int:
        damage = self.damage + player.strength
        if player.weakness > 0:
            damage = int(damage * 0.75)
        if isinstance(target, list):
            target = target[0]
        if hasattr(target, 'vulnerable') and target.vulnerable > 0:
            damage = int(damage * 1.5)
        return damage
    
    def play(self, player: "Player", target: "Enemy" = None):
        if target:
            damage = self.calculate_damage(player, target)
            target.take_damage(damage)
            player.energy -= self.cost
            log = f"⚔️ Нанесено {damage} урона {target.name}."
            if target.thorns > 0:
                damage_taken = player.take_damage(target.thorns)
                log = f"{log}\n Нанесено {target.thorns} урона от шипов противника! ({damage_taken} по хп)"
            return log
        return "Нет цели."

    def get_descr(self, player: "Player", target: Union["Enemy", list["Enemy"]] = None):
        
        return f"Наносит {self.calculate_damage(player, target)} урона."

class AoEAttackCard(AttackCard):
    """Карта, наносящая урон всем врагам."""

    def __init__(self, name: str, cost: int, damage: int, description: str, rarity: int = 1, is_temporary: bool = False):
        super().__init__(name, cost, damage, description, rarity, is_temporary)

    def play(self, player, targets=None):
        if not targets:
            return "Нет целей."
        for target in targets:
            if target.is_alive():
                dmg = super().calculate_damage(player, target)
                target.take_damage(dmg)
        player.energy -= self.cost
        return f"⚔️ Применено {self.name} по всем врагам."

    def get_descr(self, player, target=None):
        damage = self.damage + player.strength
        if player.weakness > 0:
            damage = int(damage * 0.75)
        if isinstance(target, list):
            if all(hasattr(x, 'vulnerable') for x in target) and all(x.vulnerable > 0 for x in target):
                damage = int(damage * 1.5)
            else:
                pass
        if hasattr(target, 'vulnerable') and target.vulnerable > 0:
            damage = int(damage * 1.5)
        return f"Наносит {damage} урона по всем врагам."


class SkillCard(Card):
    def __init__(self, name: str, cost: int, block: int, description: str, rarity: int = 1, is_temporary: bool = False):
        super().__init__(name, cost, description, "skill", rarity, is_temporary)
        self.block = block

    
    def play(self, player: "Player", target: "Enemy" =None):
        
        return ""
    
    def get_descr(self, player, target = None):
        return super().get_descr(player, target)


class PowerCard(Card):
    def __init__(self, name: str, cost: int, effect: str, description: str, rarity: int = 1, is_temporary: bool = False):
        super().__init__(name, cost, description, "power", rarity, is_temporary)
        self.effect = effect

    def play(self, player, target=None):
        if self.effect == "strength":
            player.strength += 2
        elif self.effect == "dexterity":
            player.dexterity += 2
        player.energy -= self.cost
        return f"💪 Применён эффект: {self.effect}."

    def get_descr(self, player, target = None):
        return f"💪 Применяет эффект: {self.effect} в количестве 2."

