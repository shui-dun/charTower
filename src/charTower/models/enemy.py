"""Enemy model"""

import random
from dataclasses import dataclass

from .effect import EffectDef
from .status import StatusTracker


@dataclass
class EnemyAction:
    name: str
    effects: list
    weight: float = 1.0


@dataclass
class EnemyTemplate:
    name: str
    max_hp: int
    actions: list
    ai_pattern: str = "random"
    script: list | None = None


class EnemyInstance:
    def __init__(self, template: EnemyTemplate):
        self.template = template
        self.name = template.name
        self.max_hp = template.max_hp
        self.hp = template.max_hp
        self.statuses = StatusTracker()
        self.current_intent: EnemyAction | None = None
        self._cycle_idx = 0
        self._script_idx = 0

    @property
    def alive(self) -> bool:
        return self.hp > 0

    def choose_intent(self) -> EnemyAction:
        if self.template.ai_pattern == "cycle":
            actions = self.template.actions
            action = actions[self._cycle_idx % len(actions)]
            self._cycle_idx += 1
        elif self.template.ai_pattern == "scripted" and self.template.script:
            idx = self.template.script[self._script_idx % len(self.template.script)]
            action = self.template.actions[idx]
            self._script_idx += 1
        else:
            weights = [a.weight for a in self.template.actions]
            action = random.choices(self.template.actions, weights=weights, k=1)[0]
        self.current_intent = action
        return action

    def start_turn(self) -> None:
        self.statuses.clear_block()

    def end_turn(self) -> None:
        self.statuses.tick_duration()

