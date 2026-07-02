"""Player model"""

from .status import StatusTracker


class Player:
    def __init__(self, max_hp: int = 70):
        self.max_hp = max_hp
        self.hp = max_hp
        self.gold = 0
        self.statuses = StatusTracker()
        self.relics: list = []
        self.powers: list = []

    @property
    def alive(self) -> bool:
        return self.hp > 0

    def heal(self, amount: int) -> int:
        old = self.hp
        self.hp = min(self.hp + amount, self.max_hp)
        return self.hp - old

    def start_turn(self) -> None:
        self.statuses.clear_block()
        for p in self.powers:
            if p.get("trigger") == "on_turn_start":
                p["effect"](self)

    def end_turn(self) -> None:
        self.statuses.tick_duration()

    def has_power(self, name: str) -> bool:
        return any(p["name"] == name for p in self.powers)

    def get_power_value(self, name: str) -> int:
        for p in self.powers:
            if p["name"] == name:
                return p.get("value", 0)
        return 0
