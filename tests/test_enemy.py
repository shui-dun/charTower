"""Enemy 系统测试"""

import pytest
from charTower.models.enemy import EnemyTemplate, EnemyInstance, EnemyIntent, IntentType
from charTower.models.status import StatusType, StatusDefinition


@pytest.fixture
def slime_template() -> EnemyTemplate:
    return EnemyTemplate(
        name="史莱姆",
        max_hp=25,
        pattern_type="random",
        actions=[
            {"type": "attack", "value": 5},
            {"type": "attack", "value": 6},
            {"type": "attack", "value": 7},
        ],
    )


@pytest.fixture
def skeleton_template() -> EnemyTemplate:
    return EnemyTemplate(
        name="骷髅",
        max_hp=35,
        pattern_type="cycle",
        actions=[
            {"type": "attack", "value": 8},
            {"type": "block", "value": 6},
        ],
    )


class TestEnemyTemplate:
    def test_create_template(self, slime_template):
        """测试创建敌人模板"""
        assert slime_template.name == "史莱姆"
        assert slime_template.max_hp == 25
        assert slime_template.pattern_type == "random"
        assert len(slime_template.actions) == 3

    def test_boss_template(self):
        """测试Boss模板"""
        boss = EnemyTemplate(
            name="炎魔",
            max_hp=80,
            pattern_type="script",
            actions=[
                {"type": "attack", "value": 15},
                {"type": "attack", "value": 10},
                {"type": "attack", "value": 10},
                {"type": "strength", "value": 3},
            ],
            is_boss=True,
        )
        assert boss.is_boss
        assert boss.max_hp == 80


class TestEnemyInstance:
    def test_create_instance(self, slime_template):
        """测试创建敌人实例"""
        enemy = EnemyInstance(slime_template)
        assert enemy.template == slime_template
        assert enemy.hp == 25
        assert enemy.max_hp == 25
        assert enemy.block == 0
        assert enemy.strength == 0

    def test_take_damage(self, slime_template):
        """测试敌人受伤"""
        enemy = EnemyInstance(slime_template)
        enemy.take_damage(10)
        assert enemy.hp == 15

    def test_take_damage_with_block(self, slime_template):
        """测试格挡先被消耗"""
        enemy = EnemyInstance(slime_template)
        enemy.block = 5
        enemy.take_damage(10)
        assert enemy.block == 0
        assert enemy.hp == 20  # 5挡挡了5伤害，剩5伤害打到HP

    def test_take_damage_block_exceeds(self, slime_template):
        """格挡大于伤害"""
        enemy = EnemyInstance(slime_template)
        enemy.block = 10
        enemy.take_damage(5)
        assert enemy.block == 5
        assert enemy.hp == 25

    def test_is_alive(self, slime_template):
        """测试存活判断"""
        enemy = EnemyInstance(slime_template)
        assert enemy.is_alive()
        enemy.take_damage(30)
        assert not enemy.is_alive()

    def test_clear_block(self, slime_template):
        """测试清空格挡"""
        enemy = EnemyInstance(slime_template)
        enemy.block = 8
        enemy.clear_block()
        assert enemy.block == 0

    def test_add_strength(self, slime_template):
        """测试增加力量"""
        enemy = EnemyInstance(slime_template)
        enemy.add_strength(3)
        assert enemy.strength == 3

    def test_add_status(self, slime_template):
        """测试敌人状态管理"""
        weak_def = StatusDefinition("弱", StatusType.DEBUFF, "造成的伤害减少25%")
        enemy = EnemyInstance(slime_template)
        enemy.add_status(weak_def, 2)
        assert enemy.get_status_stacks("弱") == 2

    def test_tick_statuses(self, slime_template):
        """测试敌人状态衰减"""
        weak_def = StatusDefinition("弱", StatusType.DEBUFF, "造成的伤害减少25%")
        enemy = EnemyInstance(slime_template)
        enemy.add_status(weak_def, 2)
        enemy.tick_statuses()
        assert enemy.get_status_stacks("弱") == 1

    def test_has_status(self, slime_template):
        """测试是否有某状态"""
        vul_def = StatusDefinition("易", StatusType.DEBUFF, "受到的伤害增加50%")
        enemy = EnemyInstance(slime_template)
        assert not enemy.has_status("易")
        enemy.add_status(vul_def, 1)
        assert enemy.has_status("易")

    def test_get_status_stacks_default(self, slime_template):
        """不存在的状态返回0"""
        enemy = EnemyInstance(slime_template)
        assert enemy.get_status_stacks("力") == 0


class TestEnemyIntent:
    def test_attack_intent(self):
        """测试攻击意图"""
        intent = EnemyIntent(IntentType.ATTACK, value=10)
        assert intent.intent_type == IntentType.ATTACK
        assert intent.value == 10

    def test_block_intent(self):
        """测试防御意图"""
        intent = EnemyIntent(IntentType.BLOCK, value=6)
        assert intent.intent_type == IntentType.BLOCK

    def test_buff_intent(self):
        """测试增益意图"""
        intent = EnemyIntent(IntentType.BUFF, value=3)
        assert intent.intent_type == IntentType.BUFF

    def test_intent_display(self):
        """测试意图显示文本"""
        intent = EnemyIntent(IntentType.ATTACK, value=10)
        assert "攻" in intent.display()
        assert "10" in intent.display()
