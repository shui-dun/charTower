"""状态系统：状态定义、状态实例、状态注册表"""

from dataclasses import dataclass
from enum import Enum, auto


class StatusType(Enum):
    DEBUFF = auto()     # 持续型：每回合层数-1，归零移除（弱、易）
    PERMANENT = auto()  # 强度型：永久存在，不衰减（力、敏）
    TRANSIENT = auto()  # 瞬时型：每回合开始时清零（挡）


@dataclass(frozen=True)
class StatusDefinition:
    """状态模板定义"""
    name: str
    status_type: StatusType
    description: str


class StatusInstance:
    """状态实例，追踪当前层数"""

    def __init__(self, definition: StatusDefinition, stacks: int = 1):
        self.definition = definition
        self.stacks = stacks

    def add_stacks(self, amount: int) -> None:
        self.stacks += amount

    def tick_down(self) -> None:
        """每回合结束触发：DEBUFF 层数-1，其他类型不变"""
        if self.definition.status_type == StatusType.DEBUFF:
            self.stacks = max(0, self.stacks - 1)

    def clear(self) -> None:
        """清空层数（TRANSIENT 每回合开始时调用）"""
        self.stacks = 0

    def is_expired(self) -> bool:
        return self.stacks <= 0


class StatusRegistry:
    """状态注册表，管理所有 StatusDefinition"""

    def __init__(self):
        self._definitions: dict[str, StatusDefinition] = {}

    def register(self, definition: StatusDefinition) -> None:
        self._definitions[definition.name] = definition

    def get(self, name: str) -> StatusDefinition | None:
        return self._definitions.get(name)

    def get_all(self) -> list[StatusDefinition]:
        return list(self._definitions.values())
