"""Implemented Ironclad cards used by the bot.

Effects mutate state only after their target has been validated; this keeps an
unsuccessful play in hand and lets :class:`models.game.Game` be the sole owner
of discard/exhaust handling.
"""
import copy
import random as rnd

from models.card import AttackCard, SkillCard, PowerCard, AoEAttackCard


STRIKE = AttackCard("Удар", 1, 6, "Наносит 6 урона.")


class DefendCard(SkillCard):
    def play(self, player, target=None):
        block = max(0, self.block + player.dexterity)
        player.block += block
        player.energy -= self.cost
        return f"🛡️ Получено {block} блока."

    def get_descr(self, player, target=None):
        return f"Даёт {max(0, self.block + player.dexterity)} блока."


DEFEND = DefendCard("Защита", 1, 5, "Даёт 5 блока.")


class BashCard(AttackCard):
    def play(self, player, target=None):
        result = super().play(player, target)
        if target is not None:
            target.vulnerable += 2
        return result

    def get_descr(self, player, target=None):
        return f"{super().get_descr(player, target)} Накладывает уязвимость (2 хода)."


BASH = BashCard("Проломить", 2, 8, "Наносит 8 урона. Накладывает Уязвимость (2 хода)")
FLAMMABILITY = PowerCard("Воспламенение", 1, "strength", "Даёт персонажу 2 силы")
CLEAVE = AoEAttackCard("Рассечение", 1, 11, "Наносит 11 урона всем врагам.")


class Anger(AttackCard):
    def play(self, player, target=None):
        result = super().play(player, target)
        if target is not None:
            # Anger copies are real deck cards, not cards exhausted after combat.
            player.discard.append(copy.copy(self))
        return result


ANGER = Anger("Гнев", 0, 6, "Наносит 6 урона и добавляет копию в сброс.")


class BodySlam(AttackCard):
    def play(self, player, target=None):
        if target is None:
            return "Нет цели."
        actual, thorns = self.deal_damage(player, target, base_damage=player.block)
        player.energy -= self.cost
        text = f"⚔️ Нанесено {actual} урона {target.name}."
        return text if not thorns else text + f"\n🩸 Получено {thorns} урона от шипов."

    def get_descr(self, player, target=None):
        return f"Наносит урон, равный вашему блоку ({self.calculate_damage(player, target, player.block)})."


BODYSLAM = BodySlam("Толчок корпусом", 1, 0, "Наносит урон, равный вашему блоку.")


class Clothesline(AttackCard):
    def play(self, player, target=None):
        result = super().play(player, target)
        if target is not None:
            target.weakness += 2
        return result


CLOTHESLINE = Clothesline("Удар наотмашь", 2, 12, "Наносит 12 урона и накладывает 2 слабости.")


class Flex(SkillCard):
    def play(self, player, target=None):
        player.temp_str += 2
        player.strength += 2
        player.energy -= self.cost
        return "💪 Получено 2 силы до конца хода."


FLEX = Flex("Игра мышцами", 0, 0, "Даёт 2 силы на этот ход.")


class Clash(AttackCard):
    def play(self, player, target=None):
        if target is None:
            return "Нет цели."
        if not all(card.card_type == "attack" for card in player.hand):
            return "Нельзя разыграть! В руке не только атаки."
        return super().play(player, target)


CLASH = Clash("Скрестить мечи", 0, 14, "14 урона. Только если в руке одни атаки.")


class HeavyBlade(AttackCard):
    def calculate_damage(self, player, target=None, base_damage=None):
        base = self.damage if base_damage is None else base_damage
        # Base damage plus Strength three times, then normal debuff modifiers.
        damage = max(0, base + player.strength * 3)
        if player.weakness > 0:
            damage = int(damage * .75)
        if target is not None and target.vulnerable > 0:
            damage = int(damage * 1.5)
        return damage


HEAVYBLADE = HeavyBlade("Тяжелый удар", 2, 14, "Сила влияет на эту карту 3 раза.")


class Wave(AttackCard):
    def __init__(self, name, cost, damage, block, description, rarity=1, is_temporary=False):
        super().__init__(name, cost, damage, description, rarity, is_temporary)
        self.block = block

    def play(self, player, target=None):
        if target is None:
            return "Нет цели."
        block = max(0, self.block + player.dexterity)
        player.block += block
        return f"🛡️ Получено {block} блока.\n{super().play(player, target)}"


WAVE = Wave("Волна", 1, 5, 5, "Даёт 5 блока. Наносит 5 урона.")


class PommelStrike(AttackCard):
    def play(self, player, target=None):
        result = super().play(player, target)
        if target is not None:
            player.draw_cards(1)
            result += "\nВзята 1 карта."
        return result


POMMEL_STRIKE = PommelStrike("Удар рукоятью", 1, 9, "9 урона. Возьмите карту.")


class ShrugItOff(DefendCard):
    def play(self, player, target=None):
        result = super().play(player, target)
        player.draw_cards(1)
        return result + " Взята 1 карта."


SHRUG_IT_OFF = ShrugItOff("Пожать плечами", 1, 8, "Даёт 8 блока. Возьмите карту.")


class PerfectedStrike(AttackCard):
    def calculate_damage(self, player, target=None, base_damage=None):
        cards = player.hand + player.deck + player.discard
        strikes = sum("удар" in card.name.lower() for card in cards)
        return super().calculate_damage(player, target, (self.damage if base_damage is None else base_damage) + strikes * 2)


PERFECTED_STRIKE = PerfectedStrike("Идеальный удар", 2, 6, "6 урона +2 за каждую карту с «Удар».")
BLUDGEON = AttackCard("Дубина", 3, 32, "Наносит 32 урона.", rarity=3)


class Bloodletting(SkillCard):
    def play(self, player, target=None):
        player.hp = max(0, player.hp - 3)
        player.energy += 2 - self.cost
        return "Потеряно 3 HP. Получено 2 энергии."


BLOODLETTING = Bloodletting("Кровопускание", 0, 0, "Потеряйте 3 HP и получите 2 энергии.", rarity=2)


class Entrench(SkillCard):
    def play(self, player, target=None):
        player.block *= 2
        player.energy -= self.cost
        return f"Блок удвоен: {player.block}."


ENTRENCH = Entrench("Окопаться", 2, 0, "Удваивает блок.", rarity=2)


class Hemokinesis(AttackCard):
    def play(self, player, target=None):
        if target is None:
            return "Нет цели."
        player.hp = max(0, player.hp - 2)
        return "Потеряно 2 HP.\n" + super().play(player, target)


HEMOKINESIS = Hemokinesis("Гемокинез", 1, 15, "Потеряйте 2 HP. Нанесите 15 урона.", rarity=2)


class TwinStrike(AttackCard):
    def play(self, player, target=None):
        if target is None:
            return "Нет цели."
        total = sum(self.deal_damage(player, target)[0] for _ in range(2) if target.is_alive())
        player.energy -= self.cost
        return f"⚔️ Нанесено {total} урона двумя ударами."


TWIN_STRIKE = TwinStrike("Двойной удар", 1, 5, "Дважды наносит 5 урона.")


class Dropkick(AttackCard):
    def play(self, player, target=None):
        if target is None:
            return "Нет цели."
        vulnerable = target.vulnerable > 0
        result = super().play(player, target)
        if vulnerable:
            player.energy += 1
            player.draw_cards(1)
            result += "\nПолучена 1 энергия и взята 1 карта."
        return result


DROPKICK = Dropkick("Удар ногой", 1, 5, "Если цель уязвима: +1 энергия и карта.", rarity=2)


class SwordBoomerang(AoEAttackCard):
    def play(self, player, targets=None):
        alive = [enemy for enemy in (targets or []) if enemy.is_alive()]
        if not alive:
            return "Нет целей."
        total = 0
        for _ in range(3):
            alive = [enemy for enemy in alive if enemy.is_alive()]
            if not alive:
                break
            total += self.deal_damage(player, rnd.choice(alive))[0]
        player.energy -= self.cost
        return f"⚔️ Нанесено {total} урона тремя случайными ударами."


SWORD_BOOMERANG = SwordBoomerang("Бумеранг", 1, 3, "3 урона 3 раза случайной цели.")


class Thunderclap(AoEAttackCard):
    def play(self, player, targets=None):
        result = super().play(player, targets)
        if targets:
            for target in targets:
                if target.is_alive():
                    target.vulnerable += 1
            result += "\nНаложена 1 уязвимость."
        return result


THUNDER_CLAP = Thunderclap("Хлопок", 1, 4, "4 урона всем и 1 уязвимость.")
