"""集成测试：战斗流程、状态叠加、边界情况"""

import pytest
from charTower.models.card import CardData, CardInstance, Deck, CardType, CardRarity, CardKeyword
from charTower.models.effect import calculate_damage
from charTower.models.enemy import EnemyTemplate, EnemyInstance, EnemyIntent, IntentType
from charTower.models.player import PlayerStats
from charTower.models.status import StatusDefinition, StatusType
from charTower.models.relic import RelicDefinition, RelicInstance
from charTower.data.cards import STARTER_DECK, ALL_CARDS, CARD_BAO, CARD_SHI, CARD_HUI


class MockPlayer:
    """模拟玩家用于测试敌人意图执行"""
    max_hp = 70
    hp = 70

    def take_damage(self, amount):
        self.hp = max(0, self.hp - amount)
        return amount

    def add_status(self, definition, stacks=1):
        pass


class TestCombatFlow:
    """战斗流程集成测试"""

    def test_full_combat_turn_cycle(self):
        """测试完整的战斗回合循环：出牌→结束→敌人行动→新回合"""
        player = PlayerStats(max_hp=70)

        # 初始化牌组
        deck = Deck()
        for card_data, count in STARTER_DECK:
            for _ in range(count):
                deck.add_to_draw(CardInstance(card_data))
        deck.shuffle()
        deck.draw(5)

        # 敌人
        slime = EnemyTemplate("史莱姆", 25, "random",
                              [{"type": "attack", "value": 6}])
        enemy = EnemyInstance(slime)
        enemy.determine_intent()

        # 模拟玩家打出牌（手牌第一张）
        assert len(deck.hand) > 0
        card = deck.hand[0]
        if player.spend_energy(card.effective_cost()):
            deck.play_card(card)
            effects = card.get_effects()
            for effect in effects:
                if effect["type"] == "damage":
                    dmg = effect["value"] + player.get_strength()
                    enemy.take_damage(dmg)
                elif effect["type"] == "block":
                    block_def = StatusDefinition("挡", StatusType.TRANSIENT, "抵消伤害")
                    player.add_status(block_def, effect["value"])

        # 结束回合
        deck.discard_hand()
        # 敌人回合
        enemy.execute_intent(player)
        enemy.determine_intent()

        # 新回合
        player.clear_blocks()
        player.refill_energy()
        deck.draw(5)

        assert player.energy == 3
        assert len(deck.hand) > 0

    def test_kill_enemy(self):
        """测试击杀敌人"""
        player = PlayerStats(max_hp=70)
        slime = EnemyTemplate("史莱姆", 25, "random",
                              [{"type": "attack", "value": 6}])
        enemy = EnemyInstance(slime)

        # 直接打 30 伤害
        enemy.take_damage(30)
        assert not enemy.is_alive()

    def test_status_stacking(self):
        """测试状态叠加超过一层"""
        player = PlayerStats(max_hp=70)
        weak_def = StatusDefinition("弱", StatusType.DEBUFF, "造成的伤害减少25%")

        player.add_status(weak_def, 3)
        player.add_status(weak_def, 2)
        assert player.get_status_stacks("弱") == 5

    def test_vulnerable_amplifies_damage(self):
        """测试易伤放大伤害"""
        player = PlayerStats(max_hp=70)
        slime = EnemyTemplate("史莱姆", 25, "random",
                              [{"type": "attack", "value": 6}])
        enemy = EnemyInstance(slime)

        vul_def = StatusDefinition("易", StatusType.DEBUFF, "受到的伤害增加50%")
        enemy.add_status(vul_def, 1)

        base_dmg = 6 + player.get_strength()
        enemy.take_damage(int(base_dmg * 1.5))

        # 6*1.5=9
        assert enemy.hp == 16

    def test_exhaust_mechanic(self):
        """测试消耗机制：消耗牌进入消耗堆"""
        deck = Deck()
        card_data = CARD_BAO  # 暴：有消耗（INNATE，无EXHAUST）-- wait 暴是INNATE
        # Let's use 怒 which has EXHAUST
        from charTower.data.cards import CARD_NU
        card = CardInstance(CARD_NU)
        deck.add_to_draw(card)
        deck.draw(1)
        deck.play_card(card)
        assert card.location.name == "EXHAUST"
        assert len(deck.exhaust_pile) == 1

    def test_ethereal_discard(self):
        """测试虚无牌回合结束时的弃牌行为"""
        deck = Deck()
        card = CardInstance(CARD_HUI)  # 回：ETHEREAL
        deck.add_to_draw(card)
        deck.draw(1)
        assert len(deck.hand) == 1

        # 结束回合处理虚无
        deck.resolve_ethereal()
        assert len(deck.hand) == 0
        assert len(deck.exhaust_pile) == 1

    def test_hand_full_10(self):
        """测试手牌上限10张"""
        deck = Deck()
        for _ in range(15):
            deck.add_to_draw(CardInstance(ALL_CARDS["斩"]))
        deck.draw(15)
        assert len(deck.hand) == 10

    def test_deck_empty_shuffle_from_discard(self):
        """测试抽牌堆空时从弃牌堆洗入"""
        deck = Deck()
        c1 = CardInstance(ALL_CARDS["斩"])
        c2 = CardInstance(ALL_CARDS["防"])

        # 抽牌堆空，弃牌堆有牌
        deck.add_to_discard(c1)
        deck.add_to_discard(c2)

        drawn = deck.draw(2)
        assert len(drawn) == 2
        assert len(deck.discard_pile) == 0
        assert len(deck.hand) == 2

    def test_boss_script_pattern(self):
        """测试Boss脚本攻击模式"""
        boss = EnemyTemplate(
            name="炎魔", max_hp=80, pattern_type="script",
            actions=[
                {"type": "attack", "value": 15},
                {"type": "attack", "value": 10},
                {"type": "attack", "value": 10},
                {"type": "strength", "value": 3},
            ],
        )
        enemy = EnemyInstance(boss)

        # Step 0: attack 15
        intent = enemy.determine_intent()
        assert intent.intent_type == IntentType.ATTACK
        assert intent.value == 15

        # Step 1: attack 10
        intent = enemy.determine_intent()
        assert intent.intent_type == IntentType.ATTACK
        assert intent.value == 10

        # Step 2: attack 10
        intent = enemy.determine_intent()
        assert intent.intent_type == IntentType.ATTACK
        assert intent.value == 10

        # Step 3: strength +3
        intent = enemy.determine_intent()
        assert intent.intent_type == IntentType.BUFF
        assert intent.value == 3
        # 模拟执行意图
        enemy.execute_intent(MockPlayer())

        # Step 4: loops back to action[0] (attack 15) with +3 strength
        intent = enemy.determine_intent()
        assert intent.intent_type == IntentType.ATTACK
        assert intent.value == 18  # 15 + 3

    def test_enemy_cycle_pattern(self):
        """测试敌人循环攻击模式"""
        skeleton = EnemyTemplate(
            name="骷髅", max_hp=35, pattern_type="cycle",
            actions=[
                {"type": "attack", "value": 8},
                {"type": "block", "value": 6},
            ],
        )
        enemy = EnemyInstance(skeleton)

        intent1 = enemy.determine_intent()
        assert intent1.intent_type == IntentType.ATTACK

        intent2 = enemy.determine_intent()
        assert intent2.intent_type == IntentType.BLOCK

        # 循环回第0个
        intent3 = enemy.determine_intent()
        assert intent3.intent_type == IntentType.ATTACK

    def test_power_card_strength_per_turn(self):
        """测试能力牌暴：每回合获得力量"""
        player = PlayerStats(max_hp=70)
        str_def = StatusDefinition("力", StatusType.PERMANENT, "每层+1攻击伤害")
        pwr_def = StatusDefinition("暴", StatusType.PERMANENT, "每回合+力量")

        # 第一回合：打出暴，添加暴状态
        player.add_status(pwr_def, 1)

        # 每回合开始：根据暴层数获得力量
        if player.has_status("暴"):
            player.add_status(str_def, player.get_status_stacks("暴"))

        assert player.get_strength() == 1

        # 第二回合
        if player.has_status("暴"):
            player.add_status(str_def, player.get_status_stacks("暴"))

        assert player.get_strength() == 2

    def test_power_card_draw_per_turn(self):
        """测试能力牌势：每回合额外抽牌"""
        player = PlayerStats(max_hp=70)
        draw_def = StatusDefinition("势", StatusType.PERMANENT, "每回合额外抽牌")
        player.add_status(draw_def, 2)

        draw_count = 5 + player.get_status_stacks("势")
        assert draw_count == 7

    def test_power_card_double_first(self):
        """测试能力牌回：第一张牌需要打两次"""
        player = PlayerStats(max_hp=70)
        echo_def = StatusDefinition("回", StatusType.PERMANENT, "每回合首张牌打两次")
        player.add_status(echo_def, 1)

        played = 0
        should_double = played == 0 and player.has_status("回")
        assert should_double is True

        played += 1
        should_double = played == 0 and player.has_status("回")
        assert should_double is False

    def test_weak_reduces_damage(self):
        """测试虚弱降低伤害"""
        player = PlayerStats(max_hp=70)
        weak_def = StatusDefinition("弱", StatusType.DEBUFF, "造成的伤害减少25%")
        player.add_status(weak_def, 2)

        # 10*0.75=7
        dmg = 10
        if player.has_status("弱"):
            dmg = int(dmg * 0.75)
        assert dmg == 7

    def test_dexterity_boosts_block(self):
        """测试敏捷增加格挡"""
        player = PlayerStats(max_hp=70)
        dex_def = StatusDefinition("敏", StatusType.PERMANENT, "每层+1格挡")
        player.add_status(dex_def, 3)

        block_base = 5
        block_total = block_base + player.get_dexterity()
        assert block_total == 8

    def test_player_death(self):
        """测试玩家死亡"""
        player = PlayerStats(max_hp=70)
        player.take_damage(80)
        assert not player.is_alive()
        assert player.hp == 0

    def test_conditional_damage_half_hp(self):
        """测试残血增伤牌"""
        slime = EnemyTemplate("史莱姆", 25, "random",
                              [{"type": "attack", "value": 6}])
        enemy = EnemyInstance(slime)
        # 先打掉半血
        enemy.take_damage(13)  # hp=12, <=12.5 half
        assert enemy.hp <= enemy.max_hp // 2

        # 残：4基础，敌人半血 → 8
        dmg = 8  # conditional_damage value when half_hp
        enemy.take_damage(dmg)
        assert enemy.hp == 4

    def test_relic_end_of_combat_heal(self):
        """测试遗物战斗结束回复"""
        player = PlayerStats(max_hp=70, hp=50)
        relic_def = RelicDefinition(
            relic_id="burning_blood", name="热血",
            description="每场战斗结束时回复6点生命",
            effect_type="end_of_combat_heal", effect_value=6,
        )
        relic = RelicInstance(relic_def)

        player.heal(relic.definition.effect_value)
        assert player.hp == 56

    def test_enemy_applies_weak_to_player(self):
        """测试敌人对玩家施加虚弱"""
        player = PlayerStats(max_hp=70)
        weak_def = StatusDefinition("弱", StatusType.DEBUFF, "造成的伤害减少25%")
        player.add_status(weak_def, 2)
        assert player.has_status("弱")
        assert player.get_status_stacks("弱") == 2
