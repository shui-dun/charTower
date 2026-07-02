"""Effect 系统测试 — 伤害计算"""

import pytest
from charTower.models.effect import EffectResolver, calculate_damage


class TestCalculateDamage:
    def test_base_damage_no_modifiers(self):
        """无修正时的基础伤害"""
        assert calculate_damage(6) == 6

    def test_damage_with_weak(self):
        """攻击方虚弱：伤害 ×0.75"""
        assert calculate_damage(10, attacker_weak_stacks=1) == 7  # floor(10*0.75) = 7

    def test_damage_with_strength(self):
        """攻击方力量：伤害 + 力量层数"""
        assert calculate_damage(6, attacker_strength=3) == 9

    def test_damage_with_vulnerable(self):
        """防御方易伤：伤害 ×1.5"""
        assert calculate_damage(6, defender_vulnerable_stacks=1) == 9

    def test_damage_with_block(self):
        """防御方格挡：伤害 - 格挡"""
        # 挡不足以抵消全部伤害
        assert calculate_damage(10, defender_block=4) == 6

    def test_damage_block_exceeds_damage(self):
        """格挡大于伤害时应为0"""
        assert calculate_damage(5, defender_block=10) == 0

    def test_damage_full_chain(self):
        """完整伤害链测试
        10基础 → ×0.75(弱)=7.5→7 → +3(力)=10 → ×1.5(易)=15 → -4(挡)=11
        """
        result = calculate_damage(
            base_damage=10,
            attacker_weak_stacks=1,
            attacker_strength=3,
            defender_vulnerable_stacks=1,
            defender_block=4,
        )
        assert result == 11

    def test_damage_full_chain_floor_at_zero(self):
        """完整链需要floor到0（不能为负）"""
        result = calculate_damage(
            base_damage=3,
            defender_block=100,
        )
        assert result == 0

    def test_weak_reduces_before_strength(self):
        """虚弱先乘0.75再加力量"""
        # 10*0.75=7 + 5=12
        result = calculate_damage(10, attacker_weak_stacks=1, attacker_strength=5)
        assert result == 12

    def test_no_weak_applied_without_stacks(self):
        """无虚弱层数不触发虚弱效果"""
        assert calculate_damage(10, attacker_weak_stacks=0) == 10

    def test_no_vulnerable_without_stacks(self):
        """无易伤层数不触发易伤效果"""
        assert calculate_damage(10, defender_vulnerable_stacks=0) == 10


class TestEffectResolver:
    def test_simple_damage_effect(self):
        """测试简单的伤害效果"""
        resolver = EffectResolver()
        result = resolver.resolve_effect(
            effect={"type": "damage", "value": 6},
            attacker_strength=0,
            attacker_weak_stacks=0,
            defender_vulnerable_stacks=0,
            defender_block=0,
        )
        assert result["damage"] == 6

    def test_block_effect(self):
        """测试格挡效果"""
        resolver = EffectResolver()
        result = resolver.resolve_effect(
            effect={"type": "block", "value": 5},
        )
        assert result["block"] == 5

    def test_heal_effect(self):
        """测试回复效果"""
        resolver = EffectResolver()
        result = resolver.resolve_effect(
            effect={"type": "heal", "value": 4},
        )
        assert result["heal"] == 4

    def test_strength_effect(self):
        """测试力量增益效果"""
        resolver = EffectResolver()
        result = resolver.resolve_effect(
            effect={"type": "strength", "value": 2},
        )
        assert result["strength"] == 2

    def test_dexterity_effect(self):
        """测试敏捷增益效果"""
        resolver = EffectResolver()
        result = resolver.resolve_effect(
            effect={"type": "dexterity", "value": 1},
        )
        assert result["dexterity"] == 1

    def test_vulnerable_effect(self):
        """测试施加易伤效果"""
        resolver = EffectResolver()
        result = resolver.resolve_effect(
            effect={"type": "vulnerable", "value": 2},
        )
        assert result["vulnerable"] == 2

    def test_weak_effect(self):
        """测试施加虚弱效果"""
        resolver = EffectResolver()
        result = resolver.resolve_effect(
            effect={"type": "weak", "value": 2},
        )
        assert result["weak"] == 2

    def test_draw_effect(self):
        """测试抽牌效果"""
        resolver = EffectResolver()
        result = resolver.resolve_effect(
            effect={"type": "draw", "value": 3},
        )
        assert result["draw"] == 3

    def test_resolve_multiple_effects(self):
        """测试多个效果一起结算"""
        resolver = EffectResolver()
        results = resolver.resolve_effects(
            effects=[
                {"type": "damage", "value": 6},
                {"type": "vulnerable", "value": 2},
            ],
            attacker_strength=2,
        )
        assert results["damage"] == 8  # 6 + 2 strength
        assert results["vulnerable"] == 2

    def test_lose_hp_effect(self):
        """测试失去生命效果"""
        resolver = EffectResolver()
        result = resolver.resolve_effect(
            effect={"type": "lose_hp", "value": 3},
        )
        assert result["lose_hp"] == 3

    def test_double_first_effect(self):
        """测试双倍效果标记（回响）"""
        resolver = EffectResolver()
        result = resolver.resolve_effect(
            effect={"type": "double_first", "value": 1},
        )
        assert result["double_first"] == 1
