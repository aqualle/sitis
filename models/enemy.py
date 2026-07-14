from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .player import Player

class Enemy:
    def __init__(self, name: str, hp: int, damage: int, description: str = ""):
        self.name = name
        self.max_hp = hp
        self.hp = hp
        self.damage = damage
        self.description = description
        self.block = 0
        self.intent = "attack"  # attack, defend, buff
        
        self.vulnerable = 0     # количество ходов уязвимости
        self.weakness = 0
        self.thorns = 0
        
        
    def take_damage(self, amount: int):
        actual = max(0, amount - self.block)
        self.hp -= actual
        self.block = max(0, self.block - amount)
        return actual

    def is_alive(self) -> bool:
        return self.hp > 0

    def act(self, player: "Player"):
        # Уменьшаем уязвимость в конце хода врага (но здесь мы не вызываем end_turn, сделаем в game)
        if self.intent == "attack":
            damage = self.damage
            if self.weakness > 0:
                damage = int(damage * 0.75)
            if player.vulnerable > 0:
                damage = int(damage * 1.5)
            actual = max(0, damage - player.block)
            blocked = damage - actual
            player.hp -= actual
            player.block = max(0, player.block - damage)
            log = f"👾 {self.name} атакует! Нанесено {actual} урона ({blocked} заблокировано)."
            if player.thorns > 0:
                damage_taken = self.take_damage(player.thorns)
                log = f"{log}\n {self.name} получил {player.thorns} урона от шипов игрока! ({damage_taken} по хп)"
            return log
        elif self.intent == "defend":
            self.block += 5
            return f"🛡️ {self.name} защищается (+5 блока)."
        elif self.intent == "buff":
            self.damage += 2
            return f"💢 {self.name} усиливается (+2 к атаке)."
        return ""

    def end_turn(self):
        if self.vulnerable > 0:
            self.vulnerable -= 1
        if self.weakness > 0:
            self.weakness -= 1

