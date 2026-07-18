import random
from .relic import *
from data.cards import *


class Player:
    def __init__(self, name: str):
        self.name = name
        self.max_hp = 80
        self.hp = 80
        self.block = 0
        self.energy = 3
        self.max_energy = 3
        
        self.strength = 0
        self.temp_str = 0
        self.dexterity = 0
        self.temp_dex = 0
        self.vulnerable = 0
        self.weakness = 0
        self.thorns = 0
        
        
        self.deck = []
        self.hand: list[Card] = []
        self.discard = []
        self.removed_cards = []   # карты, удалённые из игры на этот бой
        self.temporary_deck = []

        self.relics: list[Relic] = [el() for el in Relic.__subclasses__()
            ]
        # BurningBlood(), SnakeRing(), AncientTeaSet(), Anchor(), BagOfMarbles(), BagOfPreparation(), BloodVial(), BronzeScales()
        self.potions = []
        self.potion_slots = 3

        self._init_deck()

    def _init_deck(self):
        from data.cards import STRIKE, DEFEND, BASH, FLAMMABILITY, CLEAVE
        self.deck = [
            STRIKE, STRIKE, STRIKE, STRIKE,
            DEFEND, DEFEND, DEFEND, DEFEND,
            BASH,
            FLAMMABILITY,
            CLEAVE
        ]
        
        self.deck = [
            DEFEND, BODYSLAM, CLASH, FLEX, HEAVYBLADE,
            WAVE, POMMEL_STRIKE, SHRUG_IT_OFF, PERFECTED_STRIKE, BLUDGEON,
            BLOODLETTING, ENTRENCH, HEMOKINESIS, TWIN_STRIKE, DROPKICK,
            SWORD_BOOMERANG, THUNDER_CLAP

        ]
        self.shuffle()

    def shuffle(self):
        random.shuffle(self.deck)

    def reset_for_new_battle(self):
        """Собирает все карты (включая удалённые) в колоду и перемешивает."""
        all_cards = self.hand + self.deck + self.discard + self.removed_cards
        self.deck = []
        for card in all_cards:
            if not card.is_temporary:
                self.deck.append(card)
        #self.deck = all_cards
        self.hand = []
        self.discard = []
        self.removed_cards = []
        self.shuffle()

    def draw_cards(self, count: int):
        for _ in range(count):
            if not self.deck:
                self.deck = self.discard[:]
                self.discard = []
                
                self.shuffle()
            if self.deck:
                self.hand.append(self.deck.pop())

    def play_card(self, index: int, enemy):
        if index < 0 or index >= len(self.hand):
            return "❌ Неверный индекс карты."
        card = self.hand[index]
        if self.energy < card.cost:
            return "❌ Недостаточно энергии."

        # Применяем эффект карты
        result = card.play(self, enemy)
        print (result)
        if result not in ["Нельзя разыграть! В руке не только атаки.", "Нет цели."]:
            # Удаляем карту из руки
            self.hand.pop(index)
        else:
            return result
        # Если это PowerCard – удаляем из игры до конца боя
        if isinstance(card, PowerCard):
            self.removed_cards.append(card)
        else:
            if result not in ["Нельзя разыграть! В руке не только атаки.", "Нет цели."]:
                self.discard.append(card)

        return result

    def use_potion(self, index: int):
        if index < 0 or index >= len(self.potions):
            return "❌ Неверный индекс зелья."
        potion = self.potions[index]
        result = potion.use(self)
        self.potions.pop(index)
        return result

    def end_turn(self):
        self.discard.extend(self.hand)
        self.hand = []
        self.energy = self.max_energy
        if self.vulnerable > 0:
            self.vulnerable -= 1

    def take_damage(self, amount: int):
        actual = max(0, amount - self.block)
        self.hp -= actual
        self.block = max(0, self.block - amount)
        return actual

    def is_alive(self) -> bool:
        return self.hp > 0

    def get_effects(self) -> str:
        parts = []
        if self.strength:
            parts.append(f"Сила +{self.strength}")
        if self.dexterity:
            parts.append(f"Ловкость +{self.dexterity}")
        if self.block:
            parts.append(f"Блок {self.block}")
        if self.vulnerable:
            parts.append(f"Уязвимость {self.vulnerable} ходов")
        return ", ".join(parts) or "нет"
