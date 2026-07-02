"""Relic 系统测试"""

import pytest
from charTower.models.relic import RelicDefinition, RelicInstance


class TestRelicDefinition:
    def test_create_relic(self):
        """测试创建遗物定义"""
        relic = RelicDefinition(
            relic_id="burning_blood",
            name="热血",
            description="每场战斗结束时回复6点生命",
            effect_type="end_of_combat_heal",
            effect_value=6,
        )
        assert relic.relic_id == "burning_blood"
        assert relic.name == "热血"
        assert relic.effect_value == 6

    def test_relic_trigger_events(self):
        """测试遗物触发时机"""
        relic = RelicDefinition(
            relic_id="test_relic",
            name="测试",
            description="测试遗物",
            effect_type="on_attack",
            effect_value=2,
        )
        assert relic.effect_type == "on_attack"


class TestRelicInstance:
    def test_create_instance(self):
        """测试创建遗物实例"""
        definition = RelicDefinition(
            relic_id="burning_blood",
            name="热血",
            description="每场战斗结束时回复6点生命",
            effect_type="end_of_combat_heal",
            effect_value=6,
        )
        instance = RelicInstance(definition)
        assert instance.definition == definition
        assert instance.counter is None  # 无计数器

    def test_counter_relic(self):
        """测试带计数器的遗物"""
        definition = RelicDefinition(
            relic_id="happy_flower",
            name="乐花",
            description="每3回合获得1点能量",
            effect_type="every_n_turns",
            effect_value=1,
        )
        instance = RelicInstance(definition, counter=3)
        assert instance.counter == 3
        instance.decrement_counter()
        assert instance.counter == 2
        instance.reset_counter()
        assert instance.counter == 3
