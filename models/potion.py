class Potion:
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description

    def use(self, player):
        pass


class BlockPotion(Potion):
    def __init__(self):
        super().__init__("🧪 Зелье защиты", "Даёт 12 блока")

    def use(self, player):
        player.block += 12
        return "🧪 Применено зелье защиты: +12 блока"
