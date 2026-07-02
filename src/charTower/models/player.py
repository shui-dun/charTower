"""玩家状态追踪"""

from charTower.models.status import StatusDefinition, StatusInstance, StatusType


class PlayerStats:
    """玩家属性：HP、能量、金币、状态"""

    def __init__(
        self,
        max_hp: int,
        hp: int | None = None,
        max_energy: int = 3,
    ):
        self.max_hp = max_hp
        self.hp = hp if hp is not None else max_hp
        self.max_energy = max_energy
        self.energy = max_energy
        self.gold = 0
        self._statuses: dict[str, StatusInstance] = {}

    def take_damage(self, amount: int) -> int:
        """受到伤害，返回实际伤害值"""
        self.hp = max(0, self.hp - amount)
        return amount

    def heal(self, amount: int) -> int:
        """回复生命，返回实际回复量"""
        old_hp = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        return self.hp - old_hp

    def is_alive(self) -> bool:
        return self.hp > 0

    def refill_energy(self) -> None:
        self.energy = self.max_energy

    def spend_energy(self, amount: int) -> bool:
        """尝试消耗能量，返回是否成功"""
        if self.energy >= amount:
            self.energy -= amount
            return True
        return False

    def add_status(self, definition: StatusDefinition, stacks: int = 1) -> None:
        """添加或叠加状态"""
        existing = self._statuses.get(definition.name)
        if existing:
            existing.add_stacks(stacks)
        else:
            self._statuses[definition.name] = StatusInstance(definition, stacks)

    def get_status_stacks(self, name: str) -> int:
        """获取指定状态的层数"""
        inst = self._statuses.get(name)
        return inst.stacks if inst else 0

    def get_status_instance(self, name: str) -> StatusInstance | None:
        return self._statuses.get(name)

    def get_all_statuses(self) -> list[StatusInstance]:
        return list(self._statuses.values())

    def tick_statuses(self) -> None:
        """回合结束时衰减所有状态"""
        for inst in self._statuses.values():
            inst.tick_down()

    def clear_blocks(self) -> None:
        """回合开始时清空格挡"""
        for inst in self._statuses.values():
            if inst.definition.status_type == StatusType.TRANSIENT:
                inst.clear()

    def remove_expired_statuses(self) -> None:
        """移除所有过期状态"""
        expired = [
            name for name, inst in self._statuses.items()
            if inst.is_expired()
        ]
        for name in expired:
            del self._statuses[name]

    def add_gold(self, amount: int) -> None:
        self.gold += amount

    def get_block(self) -> int:
        """获取当前格挡值"""
        return self.get_status_stacks("挡")

    def get_strength(self) -> int:
        return self.get_status_stacks("力")

    def get_dexterity(self) -> int:
        return self.get_status_stacks("敏")

    def has_status(self, name: str) -> bool:
        inst = self._statuses.get(name)
        return inst is not None and inst.stacks > 0
