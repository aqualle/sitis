from models.enemy import Enemy


def create_cultist():
    return Enemy("Культист", 50, 6, "Служитель древнего ужаса.")


def create_jaw_worm():
    return Enemy("Челюстной червь", 42, 7, "Опасный хищник.")


def create_louse():
    return Enemy("Вошь", 30, 5, "Надоедливый паразит.")

# Группы врагов


def create_single_louse():
    return [create_louse()]


def create_two_lice():
    return [create_louse(), create_louse()]


def create_three_lice():
    return [create_louse(), create_louse(), create_louse()]


def create_cultist_and_louse():
    return [create_cultist(), create_louse()]
