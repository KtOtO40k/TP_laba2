from abc import ABC, abstractmethod
import copy

# 1. ПАТТЕРН SINGLETON
class GameSystem:
    instance = None
    def __new__(cls):
        if cls.instance is None:
            print("--- singleton создает GameSystem ---")
            cls.instance = super().__new__(cls)
        return cls.instance

    def message(self, text):
        print(f"[СИСТЕМА]: {text}")


# 2. ПАТТЕРН BUILDER
class Player:
    def __init__(self):
        self.name = ""
        self.health = 0
        self.weapon = ""
        self.armor = ""


class PlayerBuilder:

    def __init__(self):
        self.player = Player()

    def set_name(self, name):
        print(f"BUILDER: устанавливаем имя: {name}")
        self.player.name = name
        return self

    def set_health(self, hp):
        print(f"BUILDER: устанавливаем здоровье: {hp} ")
        self.player.health = hp
        return self

    def set_weapon(self, weapon):
        print(f"BUILDER: устанавливаем оружие: {weapon} ")
        self.player.weapon = weapon
        return self

    def set_armor(self, armor):
        print(f"BUILDER: устанавливаем броню: {armor}")
        self.player.armor = armor
        return self

    def build(self):
        print("BUILDER: игрок создан!")
        return self.player


# 3. ПАТТЕРН FACTORY METHOD

class Enemy:

    def __init__(self, name, hp):
        self.name = name
        self.hp = hp


class Zone(ABC):

    @abstractmethod
    def create_enemy(self):
        pass

    def enter(self):
        enemy = self.create_enemy()
        return enemy


class StreetZone(Zone):

    def create_enemy(self):
        print("FACTORY METHOD: StreetZone создает Бандита")
        return Enemy("Бандит", 50)


class CorpZone(Zone):

    def create_enemy(self):
        print("FACTORY METHOD: CorpZone создает Охранника")
        return Enemy("Охранник корпорации", 80)


# 4. ПАТТЕРН ABSTRACT FACTORY

class Weapon:

    def __init__(self, name):
        self.name = name

class Armor:

    def __init__(self, name):
        self.name = name


class EquipFactory(ABC):

    @abstractmethod
    def make_weapon(self):
        pass

    @abstractmethod
    def make_armor(self):
        pass


class CheapEquip(EquipFactory):

    def make_weapon(self):
        print("ABSTRACT FACTORY: CheapEquip создает Пистолет")
        return Weapon("Пистолет")

    def make_armor(self):
        print("ABSTRACT FACTORY: CheapEquip создает Куртку")
        return Armor("Куртка")


class ExpensiveEquip(EquipFactory):
    """Подкласс 2: Дорогая экипировка"""

    def make_weapon(self):
        print("ABSTRACT FACTORY: ExpensiveEquip создает Плазменную винтовку")
        return Weapon("Плазменная винтовка")

    def make_armor(self):
        print("ABSTRACT FACTORY: ExpensiveEquip создает Броню")
        return Armor("Броня")



# 5. ПАТТЕРН PROTOTYPE


class Item:


    def __init__(self, name):
        self.name = name
        self.data = {"count": 1}

    def clone(self):
        return copy.deepcopy(self)



def main():
    #1.SINGLETON
    system = GameSystem()

    # 2.BUILDER
    print("\n--- Создание персонажа (Builder) ---")
    name = input("Введите имя: ")

    player = (PlayerBuilder()
              .set_name(name)
              .set_health(100)
              .set_weapon("Пока без оружия")
              .set_armor("Пока без защиты")
              .build())

    system.message(f"Создан игрок: {player.name}, HP: {player.health}")

    # 3.ABSTRACT FACTORY
    print("\n--- Выбор экипировки (Abstract Factory) ---")
    print("1. Дешевая экипировка")
    print("2. Дорогая экипировка")
    choice = input("Выбор (1-2): ")

    if choice == "2":
        factory = ExpensiveEquip()
    else:
        factory = CheapEquip()

    weapon = factory.make_weapon()
    armor = factory.make_armor()

    player.weapon = weapon.name
    player.armor = armor.name

    system.message(f"Экипировка: {player.weapon} + {player.armor}")


    # 5. FACTORY METHOD
    print("\n--- Начало игры ---")
    print("Выберите локацию:")
    print("1. Улицы")
    print("2. Корпорация")
    loc = input("Выбор (1-2): ")

    if loc == "2":
        zone = CorpZone()
    else:
        zone = StreetZone()

    enemy = zone.enter()
    system.message(f"Появился враг: {enemy.name} (HP: {enemy.hp})")

    print("\n--- Бой ---")
    while player.health > 0 and enemy.hp > 0:
        input("Нажмите Enter для атаки...")

        damage = 30
        enemy.hp -= damage
        system.message(f"Вы атакуете! Урон: {damage}. У врага осталось {enemy.hp} HP")

        if enemy.hp <= 0:
            system.message("Враг повержен!")
            break

        enemy_damage = 20
        player.health -= enemy_damage
        system.message(f"Враг атакует! Урон: {enemy_damage}. У вас осталось {player.health} HP")

        if player.health <= 0:
            system.message("Вы погибли...")
            break

    if player.health > 0:
        print("\n" + "=" * 50)
        print("ПОБЕДА!")
        print("=" * 50)


if __name__ == "__main__":
    main()