from abc import ABC, abstractmethod
import copy
import json
import random


from laba5 import (
    Companion, GameEvent, GameEventPublisher, ConsoleListener, ScoreResetListener,
    BuffHandler, BarrierHandler, InvulnerabilityHandler
)


# ЛАБА 3

# 1. SINGLETON
class GameSystem:
    instance = None

    def __new__(cls):
        if cls.instance is None:
            print("--- singleton создает GameSystem ---")
            cls.instance = super().__new__(cls)
        return cls.instance

    def message(self, text):
        print(f"[СИСТЕМА]: {text}")


# 2. BUILDER
class Player:
    def __init__(self):
        self.name = ""
        self.health = 0
        self.weapon = ""
        self.armor = ""

    def take_damage(self, damage):
        self.health -= damage
        if self.health < 0: self.health = 0

    def is_alive(self):
        return self.health > 0


class PlayerBuilder:
    def __init__(self): self.player = Player()

    def set_name(self, name):
        print(f"BUILDER: устанавливаем имя: {name}")
        self.player.name = name
        return self

    def set_health(self, hp):
        print(f"BUILDER: устанавливаем здоровье: {hp}")
        self.player.health = hp
        return self

    def set_weapon(self, weapon):
        print(f"BUILDER: устанавливаем оружие: {weapon}")
        self.player.weapon = weapon
        return self

    def set_armor(self, armor):
        print(f"BUILDER: устанавливаем броню: {armor}")
        self.player.armor = armor
        return self

    def build(self):
        print("BUILDER: игрок создан!")
        return self.player


# 3. FACTORY METHOD
class Enemy:
    def __init__(self, name, hp, damage=20):
        self.name = name
        self.hp = hp
        self.damage = damage

    def get_name(self): return self.name

    def is_alive(self): return self.hp > 0

    def take_damage(self, damage):
        system = GameSystem()
        system.message(f"{self.name} получает {damage} урона!")
        self.hp -= damage
        if self.hp > 0: system.message(f"У {self.name} осталось {self.hp} HP")

    def attack(self, player):
        system = GameSystem()
        system.message(f"{self.name} атакует {player.name}!")
        player.take_damage(self.damage)


class Zone(ABC):
    @abstractmethod
    def create_enemy(self): pass

    def enter(self):
        enemy = self.create_enemy()
        return enemy


class StreetZone(Zone):
    def create_enemy(self):
        print("FACTORY METHOD: StreetZone создает Бандита")
        return Enemy("Бандит", 50, 15)


class CorpZone(Zone):
    def create_enemy(self):
        print("FACTORY METHOD: CorpZone создает Охранника")
        return Enemy("Охранник корпорации", 80, 20)


# 4. ABSTRACT FACTORY
class Weapon:
    def __init__(self, name, damage=15):
        self.name = name
        self.damage = damage


class Armor:
    def __init__(self, name):
        self.name = name


class EquipFactory(ABC):
    @abstractmethod
    def make_weapon(self): pass

    @abstractmethod
    def make_armor(self): pass


class CheapEquip(EquipFactory):
    def make_weapon(self):
        print("ABSTRACT FACTORY: CheapEquip создает Пистолет")
        return Weapon("Пистолет", 15)

    def make_armor(self):
        print("ABSTRACT FACTORY: CheapEquip создает Куртку")
        return Armor("Куртка")


class ExpensiveEquip(EquipFactory):
    def make_weapon(self):
        print("ABSTRACT FACTORY: ExpensiveEquip создает Плазменную винтовку")
        return Weapon("Плазменная винтовка", 25)

    def make_armor(self):
        print("ABSTRACT FACTORY: ExpensiveEquip создает Броню")
        return Armor("Броня")


# 5. PROTOTYPE
class Item:
    def __init__(self, name):
        self.name = name
        self.data = {"count": 1}

    def clone(self):
        print(f"PROTOTYPE: клонируем {self.name}")
        return copy.deepcopy(self)


# ЛАБА 4

# 1. DECORATOR
class EnemyDecorator(Enemy):
    def __init__(self, wrapee):
        self.wrapee = wrapee
        self.system = GameSystem()

    def get_name(self): return self.wrapee.get_name()

    def is_alive(self): return self.wrapee.is_alive()

    def take_damage(self, damage): self.wrapee.take_damage(damage)

    def attack(self, player): self.wrapee.attack(player)


class LegendaryDecorator(EnemyDecorator):
    def get_name(self):
        print("DECORATOR: LegendaryDecorator изменяет имя")
        return f"Легендарный {super().get_name()}"

    def attack(self, player):
        super().attack(player)
        print("DECORATOR: LegendaryDecorator добавляет урон")
        self.system.message("Враг легендарный! Дополнительный урон +20!")
        player.take_damage(20)


class WindfuryDecorator(EnemyDecorator):
    def get_name(self):
        print("DECORATOR: WindfuryDecorator изменяет имя")
        return f"яростный {super().get_name()}"

    def attack(self, player):
        super().attack(player)
        print("DECORATOR: WindfuryDecorator добавляет вторую атаку")
        self.system.message("Враг атакует второй раз!")
        super().attack(player)


# 2. ADAPTER
class WeaponToEnemyAdapter(Enemy):
    def __init__(self, weapon):
        print(f"ADAPTER: превращаем оружие '{weapon.name}' во врага")
        super().__init__("Зачарованное оружие", 40, weapon.damage)
        self.weapon = weapon
        self.system = GameSystem()

    def take_damage(self, damage):
        self.system.message(f"{self.name} получает {damage} урона!")
        self.hp -= damage
        if random.random() <= 0.2:
            self.system.message("Магия рассеяна! Оружие падает на землю!")
            self.hp = 0
        if self.hp > 0:
            self.system.message(f"У {self.name} осталось {self.hp} HP")

    def attack(self, player):
        self.system.message(f"{self.name} ({self.weapon.name}) атакует!")
        player.take_damage(self.damage)


# 3. FACADE
class WeaponFacade:
    def __init__(self):
        print("FACADE: создаем фасад для оружия")

    def get_random_weapon(self):
        print("FACADE: получаем случайное оружие")
        weapon_type = random.choice(["cheap", "expensive"])
        if weapon_type == "cheap":
            factory = CheapEquip()
        else:
            factory = ExpensiveEquip()
        weapon = factory.make_weapon()
        print(f"FACADE: выбрано {weapon.name}")
        return weapon


# 4. PROXY
class PlayerProfile:
    def __init__(self, name, score=0):
        self.name = name
        self.score = score


class ProfileDatabase:
    def __init__(self):
        self.filename = "profiles.json"
        try:
            with open(self.filename, 'r') as f:
                pass
        except FileNotFoundError:
            with open(self.filename, 'w') as f:
                json.dump({}, f)

    def get_profile(self, name):
        print("    >>> БД: читает файл...")
        with open(self.filename, 'r') as f: profiles = json.load(f)
        if name not in profiles:
            print(f"    >>> БД: создаем профиль для {name}")
            profiles[name] = {"name": name, "score": 0}
            with open(self.filename, 'w') as f: json.dump(profiles, f)
        data = profiles[name]
        return PlayerProfile(data["name"], data["score"])

    def update_score(self, name, score):
        print("    >>> БД: записывает в файл")
        with open(self.filename, 'r') as f:
            profiles = json.load(f)
        if name not in profiles:
            profiles[name] = {"name": name, "score": score}
        else:
            profiles[name]["score"] = score
        with open(self.filename, 'w') as f:
            json.dump(profiles, f)


class CachedProfileProxy:
    def __init__(self):
        print("PROXY: создаем кеширующую прокси")
        self.cache = {}
        self.database = ProfileDatabase()

    def get_profile(self, name):
        if name not in self.cache:
            print(f"PROXY: профиля нет в кеше, обращаемся к БД")
            profile = self.database.get_profile(name)
            self.cache[name] = profile
        else:
            print(f"PROXY: берем профиль из кеша")
        return self.cache[name]

    def update_score(self, name, score):
        print(f"PROXY: обновляем счет")
        if name in self.cache: self.cache[name].score = score
        self.database.update_score(name, score)


# НОВАЯ ЛОКАЦИЯ
class HackerZone(Zone):
    def __init__(self):
        print("ZONE: создаем зону хакеров")
        self.weapon_facade = WeaponFacade()

    def create_enemy(self):
        print("FACTORY METHOD: HackerZone создает зачарованное оружие")
        weapon = self.weapon_facade.get_random_weapon()
        return WeaponToEnemyAdapter(weapon)


def add_modifiers(enemy):
    system = GameSystem()
    system.message("Враг усилен магией!")
    decorated = enemy
    if random.random() > 0.5: decorated = LegendaryDecorator(decorated)
    if random.random() > 0.5: decorated = WindfuryDecorator(decorated)
    return decorated



# ИГРА


def main():
    # 1. SINGLETON
    system = GameSystem()

    # PROXY
    print("\n--- Загрузка профиля (Proxy) ---")
    repository = CachedProfileProxy()

    # 2. BUILDER
    print("\n--- Создание персонажа (Builder) ---")
    name = input("Введите имя: ")
    profile = repository.get_profile(name)
    system.message(f"Текущий счет: {profile.score}")

    # laba5
    #  1.CHAIN OF RESPONSIBILITY

    print("CHAIN OF RESPONSIBILITY: Тест расчета урона")

    chain = BuffHandler(1.5)
    chain.set_next(BarrierHandler(50)).set_next(InvulnerabilityHandler(False))



    #  2. OBSERVER

    publisher = GameEventPublisher()

    publisher.subscribe(GameEvent.START, ConsoleListener())
    publisher.subscribe(GameEvent.GAME_OVER, ConsoleListener())
    publisher.subscribe(GameEvent.VICTORY, ConsoleListener())

    publisher.subscribe(GameEvent.GAME_OVER, ScoreResetListener(repository, name))


    publisher.notify(GameEvent.START, f"Игрок {name} начал игру")

    player = (PlayerBuilder()
              .set_name(name)
              .set_health(100)
              .set_weapon("Пока без оружия")
              .set_armor("Пока без защиты")
              .build())
    system.message(f"Создан игрок: {player.name}, HP: {player.health}")

    # 3. STRATEGY (COMPANION)
    print("\n--- Выбор компаньона (Strategy) ---")
    print("1. Воин (Ближний бой)")
    print("2. Лучник (Дальний бой)")
    c_choice = input("Кого берем (1-2): ")
    companion = Companion(c_choice)

    # 4. ABSTRACT FACTORY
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

    # 5. PROTOTYPE
    print("\n--- Получение предмета (Prototype) ---")
    medkit = Item("Аптечка")
    medkit2 = medkit.clone()
    system.message(f"Найдено: {medkit.name} и его копия")

    # 3. FACTORY METHOD
    print("\n--- Начало игры ---")
    print("Выберите локацию:")
    print("1. Улицы")
    print("2. Корпорация")
    print("3. Зона хакеров")
    loc = input("Выбор (1-3): ")
    if loc == "2":
        zone = CorpZone()
    elif loc == "3":
        zone = HackerZone()
    else:
        zone = StreetZone()

    enemy = zone.enter()

    # DECORATOR
    if random.random() > 0.3:
        print("\n--- Применение модификаторов (Decorator) ---")
        enemy = add_modifiers(enemy)

    system.message(f"Появился враг: {enemy.get_name()}")

    print("\n--- Бой ---")
    while player.health > 0 and enemy.is_alive():
        input("Нажмите Enter для атаки...")

        damage = 30
        enemy.take_damage(damage)

        # NEW Компаньон помогает
        if enemy.is_alive():
            companion.attack(enemy)

        if not enemy.is_alive():
            system.message("Враг повержен!")
            break

        enemy.attack(player)

        if not player.is_alive():
            system.message("Вы погибли...")
            break

    print("\n" + "=" * 60)
    if player.is_alive():
        print("ПОБЕДА!")
        new_score = profile.score + 100
        repository.update_score(name, new_score)

        # NEW Уведомление о победе
        publisher.notify(GameEvent.VICTORY, f"Очки +100. Всего: {new_score}")
    else:
        print("ПОРАЖЕНИЕ")

        # NEW Уведомление о проигрыше
        publisher.notify(GameEvent.GAME_OVER, "Игрок убит")


        current_prof = repository.get_profile(name)
        print(f"Текущий счет в базе: {current_prof.score}")

    print("=" * 60)


if __name__ == "__main__":
    main()