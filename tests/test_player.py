"""Player 系统测试"""

import pytest
from charTower.models.status import StatusType, StatusDefinition, StatusInstance
from charTower.models.player import PlayerStats


@pytest.fixture
def block_def() -> StatusDefinition:
    return StatusDefinition("挡", StatusType.TRANSIENT, "抵消伤害")


@pytest.fixture
def strength_def() -> StatusDefinition:
    return StatusDefinition("力", StatusType.PERMANENT, "每层+1攻击伤害")


@pytest.fixture
def weak_def() -> StatusDefinition:
    return StatusDefinition("弱", StatusType.DEBUFF, "造成的伤害减少25%")


class TestPlayerStats:
    def test_initial_stats(self):
        """测试初始属性"""
        player = PlayerStats(max_hp=70)
        assert player.max_hp == 70
        assert player.hp == 70
        assert player.energy == 3
        assert player.max_energy == 3
        assert player.gold == 0

    def test_take_damage(self):
        """测试受伤"""
        player = PlayerStats(max_hp=70)
        player.take_damage(15)
        assert player.hp == 55

    def test_take_damage_min_zero(self):
        """测试HP不低于0"""
        player = PlayerStats(max_hp=70)
        player.take_damage(100)
        assert player.hp == 0

    def test_heal(self):
        """测试回复"""
        player = PlayerStats(max_hp=70, hp=50)
        player.heal(10)
        assert player.hp == 60

    def test_heal_no_overflow(self):
        """测试回血不超上限"""
        player = PlayerStats(max_hp=70, hp=65)
        player.heal(20)
        assert player.hp == 70

    def test_is_alive(self):
        """测试存活判断"""
        player = PlayerStats(max_hp=70, hp=10)
        assert player.is_alive()
        player.take_damage(15)
        assert not player.is_alive()

    def test_energy_refill(self):
        """测试能量回复"""
        player = PlayerStats(max_hp=70)
        player.energy = 1
        player.refill_energy()
        assert player.energy == 3

    def test_spend_energy(self):
        """测试消耗能量"""
        player = PlayerStats(max_hp=70)
        result = player.spend_energy(2)
        assert result is True
        assert player.energy == 1

    def test_spend_energy_insufficient(self):
        """测试能量不足"""
        player = PlayerStats(max_hp=70)
        result = player.spend_energy(5)
        assert result is False
        assert player.energy == 3  # 不变

    def test_status_management(self, block_def, strength_def):
        """测试状态管理"""
        player = PlayerStats(max_hp=70)
        player.add_status(block_def, 5)
        player.add_status(strength_def, 2)

        assert player.get_status_stacks("挡") == 5
        assert player.get_status_stacks("力") == 2

    def test_status_update_stack(self, weak_def):
        """测试状态叠加"""
        player = PlayerStats(max_hp=70)
        player.add_status(weak_def, 2)
        player.add_status(weak_def, 3)
        assert player.get_status_stacks("弱") == 5

    def test_tick_statuses(self, weak_def, strength_def, block_def):
        """测试每回合状态衰减"""
        player = PlayerStats(max_hp=70)
        player.add_status(weak_def, 2)
        player.add_status(strength_def, 3)
        player.add_status(block_def, 5)

        player.tick_statuses()

        # DEBUFF 层数-1
        assert player.get_status_stacks("弱") == 1
        # PERMANENT 不变
        assert player.get_status_stacks("力") == 3
        # TRANSIENT 不变（用 clear_blocks 处理）
        assert player.get_status_stacks("挡") == 5

    def test_clear_blocks(self, block_def):
        """测试清空格挡"""
        player = PlayerStats(max_hp=70)
        player.add_status(block_def, 5)
        player.clear_blocks()
        assert player.get_status_stacks("挡") == 0

    def test_remove_expired(self, weak_def):
        """测试移除过期状态"""
        player = PlayerStats(max_hp=70)
        player.add_status(weak_def, 1)
        player.tick_statuses()  # 归零
        player.remove_expired_statuses()
        assert player.get_status_stacks("弱") == 0

    def test_get_status_stacks_nonexistent(self):
        """测试查询不存在的状态"""
        player = PlayerStats(max_hp=70)
        assert player.get_status_stacks("不存在") == 0

    def test_add_gold(self):
        """测试获得金币"""
        player = PlayerStats(max_hp=70)
        player.add_gold(50)
        assert player.gold == 50
