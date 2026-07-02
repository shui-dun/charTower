"""遗物系统：遗物定义、遗物实例"""

from dataclasses import dataclass


@dataclass
class RelicDefinition:
    """遗物模板定义"""
    relic_id: str
    name: str
    description: str
    effect_type: str
    effect_value: int


class RelicInstance:
    """遗物实例，追踪计数器状态"""

    def __init__(self, definition: RelicDefinition, counter: int | None = None):
        self.definition = definition
        self.counter = counter

    def decrement_counter(self) -> None:
        if self.counter is not None:
            self.counter = max(0, self.counter - 1)

    def reset_counter(self) -> None:
        if self.definition.effect_type == "every_n_turns":
            self.counter = 3  # hardcoded for now, can be configurable

    def is_ready(self) -> bool:
        if self.counter is None:
            return True
        return self.counter <= 0
