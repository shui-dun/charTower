"""敌人系统：敌人模板、敌人实例、敌人意图"""

import random
from dataclasses import dataclass, field
from enum import Enum, auto

from charTower.models.status import StatusDefinition, StatusInstance, StatusType


class IntentType(Enum):
    ATTACK = auto()
    BLOCK = auto()
    BUFF = auto()
    DEBUFF = auto()


@dataclass
class EnemyIntent:
    """敌人意图：告知玩家下回合行动"""
    intent_type: IntentType
    value: int = 0
    description: str = ""

    def display(self) -> str:
        if self.intent_type == IntentType.ATTACK:
            return f"攻{self.value}"
        elif self.intent_type == IntentType.BLOCK:
            return f"防{self.value}"
        elif self.intent_type == IntentType.BUFF:
            return "增益"
        elif self.intent_type == IntentType.DEBUFF:
            return f"弱{self.value}"
        return "?"


@dataclass
class EnemyTemplate:
    """敌人模板定义"""
    name: str
    max_hp: int
    pattern_type: str  # "random", "cycle", "script"
    actions: list[dict]
    is_boss: bool = False

    def get_action(self, step_index: int) -> dict:
        """根据行动模式和步骤索引获取行动"""
        if self.pattern_type == "random":
            return random.choice(self.actions)
        elif self.pattern_type == "cycle":
            return self.actions[step_index % len(self.actions)]
        elif self.pattern_type == "script":
            if step_index < len(self.actions):
                return self.actions[step_index]
            else:
                # 脚本完成后循环
                return self.actions[step_index % len(self.actions)]
        return self.actions[0]


class EnemyInstance:
    """敌人实例：追踪HP、格挡、状态、当前意图"""

    def __init__(self, template: EnemyTemplate):
        self.template = template
        self.hp = template.max_hp
        self.max_hp = template.max_hp
        self.block = 0
        self.strength = 0
        self._statuses: dict[str, StatusInstance] = {}
        self.current_intent: EnemyIntent | None = None
        self.action_step = 0

    def take_damage(self, amount: int) -> int:
        """受到伤害，先扣格挡再扣HP，返回实际HP减少量"""
        if self.block > 0:
            if self.block >= amount:
                self.block -= amount
                return 0
            else:
                amount -= self.block
                self.block = 0

        old_hp = self.hp
        self.hp = max(0, self.hp - amount)
        return old_hp - self.hp

    def is_alive(self) -> bool:
        return self.hp > 0

    def clear_block(self) -> None:
        self.block = 0

    def add_strength(self, amount: int) -> None:
        self.strength += amount

    def add_status(self, definition: StatusDefinition, stacks: int = 1) -> None:
        existing = self._statuses.get(definition.name)
        if existing:
            existing.add_stacks(stacks)
        else:
            self._statuses[definition.name] = StatusInstance(definition, stacks)

    def get_status_stacks(self, name: str) -> int:
        inst = self._statuses.get(name)
        return inst.stacks if inst else 0

    def has_status(self, name: str) -> bool:
        inst = self._statuses.get(name)
        return inst is not None and inst.stacks > 0

    def tick_statuses(self) -> None:
        """回合结束时衰减所有状态"""
        for inst in self._statuses.values():
            inst.tick_down()
        expired = [
            name for name, inst in self._statuses.items()
            if inst.is_expired()
        ]
        for name in expired:
            del self._statuses[name]

    def add_block(self, amount: int) -> None:
        self.block += amount

    def determine_intent(self) -> EnemyIntent:
        """根据行动模式决定本回合意图"""
        action = self.template.get_action(self.action_step)
        self.action_step += 1

        atype = action["type"]
        value = action["value"]

        # 实际伤害值需加上力量
        if atype == "attack":
            intent = EnemyIntent(
                IntentType.ATTACK,
                value=value + self.strength,
            )
        elif atype == "block":
            intent = EnemyIntent(IntentType.BLOCK, value=value)
        elif atype == "strength":
            intent = EnemyIntent(IntentType.BUFF, value=value, description=f"+{value}力")
        elif atype == "weak":
            intent = EnemyIntent(IntentType.DEBUFF, value=value, description=f"虚弱{value}")
        else:
            intent = EnemyIntent(IntentType.ATTACK, value=value)

        self.current_intent = intent
        return intent

    def execute_intent(self, player) -> None:
        """执行当前意图"""
        if self.current_intent is None:
            return

        if self.current_intent.intent_type == IntentType.ATTACK:
            # 计算攻击方虚弱
            weak_stacks = self.get_status_stacks("弱")
            damage = self.current_intent.value
            if weak_stacks > 0:
                damage = int(damage * 0.75)
            player.take_damage(damage)
        elif self.current_intent.intent_type == IntentType.BLOCK:
            self.add_block(self.current_intent.value)
        elif self.current_intent.intent_type == IntentType.BUFF:
            self.add_strength(self.current_intent.value)
        elif self.current_intent.intent_type == IntentType.DEBUFF:
            weak_def = StatusDefinition("弱", StatusType.DEBUFF, "造成的伤害减少25%")
            player.add_status(weak_def, self.current_intent.value)
