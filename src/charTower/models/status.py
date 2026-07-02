"""Status effects"""

from dataclasses import dataclass
from enum import Enum, auto


class StackType(Enum):
    DURATION = auto()
    INTENSITY = auto()


@dataclass
class StatusDef:
    name: str
    stack_type: StackType
    color: str
    desc: str


STATUS_LIBRARY: dict[str, StatusDef] = {
    "挡": StatusDef("挡", StackType.INTENSITY, "#3399CC", "Block damage"),
    "弱": StatusDef("弱", StackType.DURATION, "#9933CC", "Deal 25%% less damage"),
    "易": StatusDef("易", StackType.DURATION, "#CC3333", "Take 50%% more damage"),
    "力": StatusDef("力", StackType.INTENSITY, "#CC3333", "Add N to attack damage"),
    "敏": StatusDef("敏", StackType.INTENSITY, "#3399CC", "Add N to block gained"),
}


class StatusTracker:
    def __init__(self):
        self._statuses: dict[str, int] = {}

    def get(self, name: str) -> int:
        return self._statuses.get(name, 0)

    def apply(self, name: str, amount: int) -> None:
        if name not in STATUS_LIBRARY:
            return
        current = self._statuses.get(name, 0)
        self._statuses[name] = current + amount
        if self._statuses[name] <= 0:
            del self._statuses[name]

    def remove(self, name: str) -> None:
        self._statuses.pop(name, None)

    def set_value(self, name: str, value: int) -> None:
        if value <= 0:
            self._statuses.pop(name, None)
        else:
            self._statuses[name] = value

    def tick_duration(self) -> None:
        expired = []
        for name, val in self._statuses.items():
            defn = STATUS_LIBRARY.get(name)
            if defn and defn.stack_type == StackType.DURATION:
                if val <= 1:
                    expired.append(name)
                else:
                    self._statuses[name] = val - 1
        for name in expired:
            del self._statuses[name]

    def all_items(self) -> list[tuple[str, int]]:
        return [(k, v) for k, v in self._statuses.items() if v > 0]

    def clear_block(self) -> None:
        self._statuses.pop("挡", None)
