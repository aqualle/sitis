from models.player import Player
from models.game import Game
from models.enemy import Enemy
from models.relic import Orichalcum, HappyFlower
from models import Relic

flower = HappyFlower()
flower.turn_counter = 2

test_game = Game("Даня Трибунал")

test_player1 = Player("Великий Трибунал")
test_player2 = (
    Player("Акакий Альбертович"))

test_enemy = Enemy(
    "Пидрила лесной",
    5,
    2
)

test_game.player.relics = [flower]

test_game.start_battle([test_enemy])

print(test_game.action_log)
print(f"Карт в руке: {len(test_game.player.hand)}")
print(f"Энергия: {test_game.player.energy}")
print("Завершение хода")
result = test_game.end_turn()
print(result)

#for card1, card2 in zip(test_player1.deck, test_player2.deck):
#    print(f"p1: {card1.name} p2: {card2.name}")

cards_player1 = [
    card for card in test_player1.deck
    if card.name == "Удар"
]

cards_player2 = [
    card for card in test_player2.deck
    if card.name == "Удар"
]

