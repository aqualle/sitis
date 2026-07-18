from models import player
from models import enemy
from data import cards
from models.card import AoEAttackCard, AttackCard

test_cards = [
    cards.WAVE,
    cards.POMMEL_STRIKE,
    cards.SHRUG_IT_OFF,
    cards.PERFECTED_STRIKE,
    cards.BLUDGEON,
    cards.BLOODLETTING,
    cards.ENTRENCH,
    cards.HEMOKINESIS,
    cards.TWIN_STRIKE,
    cards.DROPKICK,
    cards.SWORD_BOOMERANG,
    cards.THUNDER_CLAP
]

def create_test_state():
    test_player = player.Player("Великий Трибунал")
    test_enemy1 = enemy.Enemy("Лох цветочный", 100, 3)
    test_enemy2 = enemy.Enemy("Человеческая пыль", 50, 2)
    test_enemy3 = enemy.Enemy("Рухлядь ебаная", 75, 1)
    test_enemies = [test_enemy1, test_enemy2, test_enemy3]

    return test_player, test_enemy1, test_enemies

def create_test_scenario(card):
    test_player, test_enemy1, test_enemies = create_test_state()

    if card is cards.ENTRENCH:
        test_player.block += 10
    #elif card is cards.DROPKICK:
    #    test_enemy1.vulnerable = 1

    print(f"Название карточки: {card.name}\n"
          f"HP игрока: {test_player.hp}\n"
          f"Energy игрока: {test_player.energy}\n"
          f"Количество противников: {len(test_enemies)}\n"
          f"В руке до: {len(test_player.hand)}\n"
          f"В колоде до: {len(test_player.deck)}\n"
          )
    for enemy in test_enemies:
        print(f"HP противника {enemy.name}, HP: {enemy.hp}, Block: {enemy.block}, Vulnerable: {enemy.vulnerable}")

    if isinstance(card, AoEAttackCard):
        result = card.play(test_player, test_enemies)
    elif isinstance(card, AttackCard):
        result = card.play(test_player, test_enemy1)
    else:
        result = card.play(test_player)


    print(result, f"HP игрока: {test_player.hp}\n"
                  f"Block игрока: {test_player.block}\n"
                  f"Energy игрока: {test_player.energy}\n"
                  f"Количество противников: {len(test_enemies)}\n" 
                  f"В руке после: {len(test_player.hand)}\n"
                  f"В колоде после: {len(test_player.deck)}\n"
          )

    for enemy in test_enemies:
        print(f"HP противника {enemy.name}, HP: {enemy.hp}, Block: {enemy.block}, Vulnerable: {enemy.vulnerable}")

for card in test_cards:
    try:
        create_test_scenario(card)
        print("===============================================================================")
    except Exception as e:
        print(card.name, e)

create_test_scenario(test_cards[-3])
