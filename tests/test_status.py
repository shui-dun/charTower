"""Status 系统测试"""

import pytest
from charTower.models.status import StatusType, StatusDefinition, StatusInstance, StatusRegistry


class TestStatusDefinition:
    def test_create_debuff_status(self):
        """测试创建持续型减益状态"""
        weak = StatusDefinition("弱", StatusType.DEBUFF, "造成的伤害减少25%")
        assert weak.name == "弱"
        assert weak.status_type == StatusType.DEBUFF
        assert weak.description == "造成的伤害减少25%"

    def test_create_strength_status(self):
        """测试创建强度型状态（永久不衰减）"""
        strength = StatusDefinition("力", StatusType.PERMANENT, "每层+1攻击伤害")
        assert strength.name == "力"
        assert strength.status_type == StatusType.PERMANENT

    def test_create_transient_status(self):
        """测试创建瞬时型状态（每回合清空）"""
        block = StatusDefinition("挡", StatusType.TRANSIENT, "抵消伤害")
        assert block.name == "挡"
        assert block.status_type == StatusType.TRANSIENT


class TestStatusInstance:
    def test_create_instance(self):
        """测试创建状态实例"""
        weak_def = StatusDefinition("弱", StatusType.DEBUFF, "造成的伤害减少25%")
        instance = StatusInstance(weak_def, 2)
        assert instance.definition == weak_def
        assert instance.stacks == 2

    def test_default_stacks_is_one(self):
        """测试默认层数为1"""
        weak_def = StatusDefinition("弱", StatusType.DEBUFF, "造成的伤害减少25%")
        instance = StatusInstance(weak_def)
        assert instance.stacks == 1

    def test_add_stacks(self):
        """测试叠加层数"""
        weak_def = StatusDefinition("弱", StatusType.DEBUFF, "造成的伤害减少25%")
        instance = StatusInstance(weak_def, 2)
        instance.add_stacks(3)
        assert instance.stacks == 5

    def test_is_expired_debuff_at_zero(self):
        """测试持续型状态层数为0时过期"""
        weak_def = StatusDefinition("弱", StatusType.DEBUFF, "造成的伤害减少25%")
        instance = StatusInstance(weak_def, 1)
        instance.tick_down()
        assert instance.stacks == 0
        assert instance.is_expired()

    def test_permanent_never_expires(self):
        """测试强度型状态不衰减、不过期"""
        str_def = StatusDefinition("力", StatusType.PERMANENT, "每层+1攻击伤害")
        instance = StatusInstance(str_def, 3)
        instance.tick_down()
        # PERMANENT 类型不衰减
        assert instance.stacks == 3
        assert not instance.is_expired()

    def test_transient_never_expires(self):
        """测试瞬时型状态 tick_down 不减少但每回合清空"""
        block_def = StatusDefinition("挡", StatusType.TRANSIENT, "抵消伤害")
        instance = StatusInstance(block_def, 5)
        instance.tick_down()
        # TRANSIENT 不逐层减少，只在回合开始时统一清空
        assert instance.stacks == 5
        assert not instance.is_expired()

    def test_clear_transient(self):
        """测试清空瞬时型状态"""
        block_def = StatusDefinition("挡", StatusType.TRANSIENT, "抵消伤害")
        instance = StatusInstance(block_def, 5)
        instance.clear()
        assert instance.stacks == 0


class TestStatusRegistry:
    def test_register_and_get(self):
        """测试注册和获取状态定义"""
        registry = StatusRegistry()
        weak = StatusDefinition("弱", StatusType.DEBUFF, "造成的伤害减少25%")
        registry.register(weak)
        assert registry.get("弱") == weak

    def test_get_nonexistent_returns_none(self):
        """测试获取不存在的状态返回None"""
        registry = StatusRegistry()
        assert registry.get("不存在") is None

    def test_get_all(self):
        """测试获取所有状态"""
        registry = StatusRegistry()
        weak = StatusDefinition("弱", StatusType.DEBUFF, "造成的伤害减少25%")
        strength = StatusDefinition("力", StatusType.PERMANENT, "每层+1攻击伤害")
        registry.register(weak)
        registry.register(strength)
        all_statuses = registry.get_all()
        assert len(all_statuses) == 2
        assert weak in all_statuses
        assert strength in all_statuses
