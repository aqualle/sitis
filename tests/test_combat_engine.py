import unittest

from data.cards import BODYSLAM, CLOTHESLINE, FLEX, HEAVYBLADE, WAVE
from models.enemy import Enemy
from models.game import Game
from models.relic import Calipers


class CombatEngineTests(unittest.TestCase):
    def game_with_card(self, card, enemy=None):
        game = Game("test")
        game.start_battle(enemy or Enemy("dummy", 100, 0))
        game.player.hand = [card.clone()]
        game.player.energy = 10
        return game

    def test_failed_targeted_play_stays_in_hand_and_costs_nothing(self):
        game = self.game_with_card(CLOTHESLINE)
        result = game.player_turn(0)
        self.assertEqual(result, "Нет цели.")
        self.assertEqual(len(game.player.hand), 1)
        self.assertEqual(game.player.energy, 10)

    def test_clothesline_resolves_and_applies_weakness(self):
        game = self.game_with_card(CLOTHESLINE)
        enemy = game.enemies[0]
        game.player_turn(0, 0)
        self.assertEqual(enemy.hp, 88)
        self.assertEqual(enemy.weakness, 2)
        self.assertEqual(game.player.energy, 8)
        self.assertEqual(len(game.player.discard), 1)

    def test_flex_costs_energy_and_expires_at_end_of_turn(self):
        game = self.game_with_card(FLEX)
        game.player_turn(0)
        self.assertEqual((game.player.strength, game.player.energy), (2, 10))
        game.end_turn()
        self.assertEqual(game.player.strength, 0)

    def test_body_slam_uses_current_block_without_mutating_card(self):
        game = self.game_with_card(BODYSLAM)
        game.player.block = 17
        game.player_turn(0, 0)
        self.assertEqual(game.enemies[0].hp, 83)
        self.assertEqual(game.player.discard[0].damage, 0)

    def test_heavy_blade_counts_strength_three_times(self):
        game = self.game_with_card(HEAVYBLADE)
        game.player.strength = 2
        game.player_turn(0, 0)
        self.assertEqual(game.enemies[0].hp, 80)

    def test_wave_adds_block_and_only_spends_one_energy(self):
        game = self.game_with_card(WAVE)
        game.player_turn(0, 0)
        self.assertEqual(game.player.block, 5)
        self.assertEqual(game.player.energy, 9)

    def test_calipers_retains_block_then_loses_fifteen(self):
        game = self.game_with_card(FLEX)
        game.player.relics = [Calipers()]
        game.player.block = 23
        game.end_turn()
        self.assertEqual(game.player.block, 8)


if __name__ == "__main__":
    unittest.main()
