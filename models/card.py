"""Card primitives and the combat damage rules shared by all cards."""

from __future__ import annotations

import copy
from typing import TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .enemy import Enemy
    from .player import Player


class Card:
    def __init__(self, name: str, cost: int, description: str, card_type: str,
                 rarity: int = 1, is_temporary: bool = False):
        self.name = name
        self.cost = cost
        self.description = description
        self.card_type = card_type
        self.rarity = rarity
        self.is_temporary = is_temporary

    def play(self, player: "Player", target=None) -> str:
        raise NotImplementedError(f"{self.name} has no play effect")

    def get_descr(self, player: "Player", target: "Enemy" = None) -> str:
        return self.description

    def clone(self):
        return copy.copy(self)


class AttackCard(Card):
    def __init__(self, name: str, cost: int, damage: int, description: str,
                 rarity: int = 1, is_temporary: bool = False):
        super().__init__(name, cost, description, "attack", rarity, is_temporary)
        self.damage = damage

    def calculate_damage(self, player: "Player", target: "Enemy" = None,
                         base_damage: int | None = None) -> int:
        """Calculate one hit, applying Strength, Weak and Vulnerable once."""
        damage = max(0, (self.damage if base_damage is None else base_damage) + player.strength)
        if player.weakness > 0:
            damage = int(damage * 0.75)
        if target is not None and target.vulnerable > 0:
            damage = int(damage * 1.5)
        return max(0, damage)

    def deal_damage(self, player: "Player", target: "Enemy",
                    base_damage: int | None = None) -> tuple[int, int]:
        damage = self.calculate_damage(player, target, base_damage)
        actual = target.take_damage(damage)
        thorns_damage = player.take_damage(target.thorns) if target.thorns > 0 else 0
        return actual, thorns_damage

    def play(self, player: "Player", target: "Enemy" = None) -> str:
        if target is None:
            return "Нет цели."
        actual, thorns_damage = self.deal_damage(player, target)
        player.energy -= self.cost
        log = f"⚔️ Нанесено {actual} урона {target.name}."
        if thorns_damage:
            log += f"\n🩸 Получено {thorns_damage} урона от шипов."
        return log

    def get_descr(self, player: "Player", target: "Enemy" = None) -> str:
        return f"Наносит {self.calculate_damage(player, target)} урона."


class AoEAttackCard(AttackCard):
    def play(self, player: "Player", targets=None) -> str:
        if not targets:
            return "Нет целей."
        total = 0
        for target in targets:
            if target.is_alive():
                actual, _ = self.deal_damage(player, target)
                total += actual
        player.energy -= self.cost
        return f"⚔️ {self.name}: нанесено {total} урона всем врагам."

    def get_descr(self, player: "Player", target: Union["Enemy", list["Enemy"], None] = None) -> str:
        sample = target[0] if isinstance(target, list) and target else target
        return f"Наносит {self.calculate_damage(player, sample)} урона всем врагам."


class SkillCard(Card):
    def __init__(self, name: str, cost: int, block: int, description: str,
                 rarity: int = 1, is_temporary: bool = False):
        super().__init__(name, cost, description, "skill", rarity, is_temporary)
        self.block = block


class PowerCard(Card):
    def __init__(self, name: str, cost: int, effect: str, description: str,
                 rarity: int = 1, is_temporary: bool = False):
        super().__init__(name, cost, description, "power", rarity, is_temporary)
        self.effect = effect

    def play(self, player: "Player", target=None) -> str:
        if self.effect == "strength":
            player.strength += 2
        elif self.effect == "dexterity":
            player.dexterity += 2
        else:
            return "Неизвестный эффект силы."
        player.energy -= self.cost
        return f"💪 Применён эффект: {self.effect}."

    def get_descr(self, player: "Player", target=None) -> str:
        return "Даёт 2 силы." if self.effect == "strength" else "Даёт 2 ловкости."
