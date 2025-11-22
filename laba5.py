from abc import ABC, abstractmethod


# 1. STRATEGY


class AttackStrategy(ABC):
    @abstractmethod
    def execute(self, enemy):
        pass

class MeleeStrategy(AttackStrategy):
    def execute(self, enemy):
        print("  [Компаньон]: Бьет врага мечом (Урон 10)")
        enemy.take_damage(10)

class RangedStrategy(AttackStrategy):
    def execute(self, enemy):
        print("  [Компаньон]: Стреляет из лука (Урон 7)")
        enemy.take_damage(7)

class Companion:
    def __init__(self, strategy_type):
        if strategy_type == "1":
            self.strategy = MeleeStrategy()
        else:
            self.strategy = RangedStrategy()

    def attack(self, enemy):
        self.strategy.execute(enemy)



# 2. OBSERVER


class GameEvent:
    START = "START"
    GAME_OVER = "GAME_OVER"
    VICTORY = "VICTORY"

class GameEventListener(ABC):
    @abstractmethod
    def update(self, event_type, data):
        pass


class ConsoleListener(GameEventListener):
    def update(self, event_type, data):
        print(f"\n>>> [OBSERVER]: Событие {event_type}. Инфо: {data}")


class ScoreResetListener(GameEventListener):
    def __init__(self, repository, player_name):
        self.repo = repository
        self.name = player_name

    def update(self, event_type, data):
        if event_type == GameEvent.GAME_OVER:
            print(">>> [OBSERVER]: Игрок погиб. Обнуляем счет в базе...")
            self.repo.update_score(self.name, 0)

class GameEventPublisher:
    def __init__(self):
        self.listeners = {GameEvent.START: [], GameEvent.GAME_OVER: [], GameEvent.VICTORY: []}

    def subscribe(self, event_type, listener):
        self.listeners[event_type].append(listener)

    def notify(self, event_type, data):
        for listener in self.listeners[event_type]:
            listener.update(event_type, data)



# 3. CHAIN OF RESPONSIBILITY


class DamageHandler(ABC):
    def __init__(self):
        self.next = None

    def set_next(self, handler):
        self.next = handler
        return handler

    @abstractmethod
    def handle(self, damage):
        if self.next:
            return self.next.handle(damage)
        return damage


class BuffHandler(DamageHandler):
    def __init__(self, multiplier):
        super().__init__()
        self.multiplier = multiplier

    def handle(self, damage):
        new_damage = int(damage * self.multiplier)
        print(f"  [CHAIN]: Множитель x{self.multiplier}. Урон: {damage} -> {new_damage}")
        return super().handle(new_damage)


class BarrierHandler(DamageHandler):
    def __init__(self, barrier_hp):
        super().__init__()
        self.barrier_hp = barrier_hp

    def handle(self, damage):
        if self.barrier_hp > 0:
            if self.barrier_hp >= damage:
                print(f"  [CHAIN]: Щит ({self.barrier_hp}) поглотил весь урон ({damage}).")
                self.barrier_hp -= damage
                return 0
            else:
                reduced = damage - self.barrier_hp
                print(f"  [CHAIN]: Щит сломан! Прошло урона: {reduced}")
                self.barrier_hp = 0
                return super().handle(reduced)
        return super().handle(damage)


class InvulnerabilityHandler(DamageHandler):
    def __init__(self, active=False):
        super().__init__()
        self.active = active

    def handle(self, damage):
        if self.active:
            print("  [CHAIN]: НЕУЯЗВИМОСТЬ! Урон заблокирован.")
            return 0
        return super().handle(damage)