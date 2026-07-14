from typing import TYPE_CHECKING

from vkbottle import Keyboard, KeyboardButtonColor, Callback, template_gen, TemplateElement
from data.cards import *

if TYPE_CHECKING:
    from ..models.game import Game

def build_carousel_template(game: "Game"):
    if game.game_over or not game.is_player_turn or not game.player.hand or game.state != "battle":
        return None

    elements = []
    alive_enemies = game.get_alive_enemies()
    for i, card in enumerate(game.player.hand):
        can_play = game.player.energy >= card.cost

        # # Описание карты
        # if isinstance(card, AttackCard):
        #     base_damage = card.damage
        #     total_damage = base_damage + game.player.strength
        #     if isinstance(card, BodySlam):
        #         total_damage += game.player.block

        #     if len(alive_enemies) == 1:
        #         enemy = alive_enemies[0]
        #         final_damage = total_damage
        #         if enemy.vulnerable > 0:
        #             final_damage = int(final_damage * 1.5)
        #         if final_damage != base_damage:
        #             parts = []
        #             if game.player.strength:
        #                 parts.append(f"{game.player.strength} силы")
        #             if enemy.vulnerable > 0:
        #                 parts.append("уязвимость +50%")
        #             bonus = " + ".join(parts) if parts else ""
        #             description = f"Наносит {final_damage} урона"
        #         else:
        #             description = f"Наносит {final_damage} урона"
        #     else:
        #         if total_damage != base_damage:
        #             description = f"Наносит {total_damage} урона"
        #         else:
        #             description = f"Наносит {total_damage} урона"

        #     if isinstance(card, BashCard):
        #         description += " | Накладывает Уязвимость (2 хода)"

        # elif isinstance(card, Defend):
        #     base_block = card.block
        #     total_block = base_block + game.player.dexterity
        #     if total_block != base_block:
        #         description = f"Даёт {total_block} блока (база {base_block} + {game.player.dexterity} ловкости)"
        #     else:
        #         description = f"Даёт {total_block} блока"
        # else:
        #     description = card.description
        
        description = card.get_descr(game.player, alive_enemies)
        if not description:
            print (card.name)
            print (type(card))
            description = "ЗАГЛУШКА"

        keyboard = Keyboard(inline=True)

        is_single_target_attack = isinstance(
            card, AttackCard) and not isinstance(card, AoEAttackCard)
        if is_single_target_attack and len(alive_enemies) > 1:
            num_enemies = min(len(alive_enemies), 3)
            for idx in range(num_enemies):
                enemy = alive_enemies[idx]
                damage = card.damage + game.player.strength
                if enemy.vulnerable > 0:
                    damage = int(damage * 1.5)
                label = f"⚔️ {enemy.name} (-{damage})"
                payload = {"action": "play", "index": i, "target": idx}
                keyboard.add(Callback(label, payload=payload),
                             color=KeyboardButtonColor.PRIMARY)
            for _ in range(3 - num_enemies):
                keyboard.add(Callback(
                    "—", payload={"action": "dummy"}), color=KeyboardButtonColor.SECONDARY)
        else:
            label = "✅ Сыграть" if can_play else f"⛔ {card.cost} эн."
            payload = {"action": "play", "index": i}
            keyboard.add(Callback(label, payload=payload),
                         color=KeyboardButtonColor.POSITIVE if can_play else KeyboardButtonColor.SECONDARY)
            keyboard.add(Callback(
                "—", payload={"action": "dummy"}), color=KeyboardButtonColor.SECONDARY)
            keyboard.add(Callback(
                "—", payload={"action": "dummy"}), color=KeyboardButtonColor.SECONDARY)

        element = TemplateElement(
            card.name,
            description,
            None,
            keyboard.get_json()
        )
        elements.append(element)

    return template_gen(*elements)
