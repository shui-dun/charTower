"""Card 系统测试"""

import pytest
from charTower.models.card import (
    CardType,
    CardRarity,
    CardKeyword,
    CardData,
    CardInstance,
    CardLocation,
    Deck,
)


class TestCardData:
    def test_create_attack_card(self):
        """测试创建攻击牌"""
        card = CardData(
            name="斩",
            card_type=CardType.ATTACK,
            cost=1,
            rarity=CardRarity.COMMON,
            effects=[{"type": "damage", "value": 6}],
        )
        assert card.name == "斩"
        assert card.card_type == CardType.ATTACK
        assert card.cost == 1
        assert card.rarity == CardRarity.COMMON
        assert card.effects == [{"type": "damage", "value": 6}]

    def test_card_with_keywords(self):
        """测试带关键词的卡牌"""
        card = CardData(
            name="暴",
            card_type=CardType.POWER,
            cost=0,
            rarity=CardRarity.RARE,
            effects=[{"type": "strength_per_turn", "value": 1}],
            keywords=[CardKeyword.INNATE],
        )
        assert CardKeyword.INNATE in card.keywords

    def test_card_with_upgrade(self):
        """测试卡牌升级数据"""
        card = CardData(
            name="斩",
            card_type=CardType.ATTACK,
            cost=1,
            rarity=CardRarity.COMMON,
            effects=[{"type": "damage", "value": 6}],
            upgraded_effects=[{"type": "damage", "value": 9}],
        )
        assert card.upgraded_effects == [{"type": "damage", "value": 9}]

    def test_upgraded_cost_can_differ(self):
        """测试升级后费用可不同（如灵：2费→1费升级不适用，但某些卡升级降费）"""
        card = CardData(
            name="灵",
            card_type=CardType.SKILL,
            cost=0,
            rarity=CardRarity.RARE,
            effects=[{"type": "draw", "value": 3}, {"type": "lose_hp", "value": 3}],
            upgraded_cost=0,
            upgraded_effects=[{"type": "draw", "value": 5}, {"type": "lose_hp", "value": 2}],
        )
        assert card.upgraded_cost == 0


class TestCardInstance:
    @pytest.fixture
    def slash_card(self) -> CardData:
        return CardData(
            name="斩",
            card_type=CardType.ATTACK,
            cost=1,
            rarity=CardRarity.COMMON,
            effects=[{"type": "damage", "value": 6}],
            upgraded_effects=[{"type": "damage", "value": 9}],
        )

    def test_create_instance(self, slash_card):
        """测试创建卡牌实例"""
        instance = CardInstance(slash_card)
        assert instance.data == slash_card
        assert instance.upgraded is False
        assert instance.location == CardLocation.DRAW

    def test_effective_cost_uses_base(self, slash_card):
        """测试费用：未升级时使用基础费用"""
        instance = CardInstance(slash_card)
        assert instance.effective_cost() == 1

    def test_effective_cost_with_upgraded_cost(self):
        """测试升级后的专属费用"""
        card = CardData(
            name="灵",
            card_type=CardType.SKILL,
            cost=0,
            rarity=CardRarity.RARE,
            effects=[{"type": "draw", "value": 3}],
            upgraded_cost=0,
        )
        instance = CardInstance(card, upgraded=True)
        assert instance.effective_cost() == 0

    def test_effective_cost_when_upgraded_no_special_cost(self, slash_card):
        """测试升级但无专属费用时使用基础费用"""
        instance = CardInstance(slash_card, upgraded=True)
        assert instance.effective_cost() == 1

    def test_effective_cost_from_upgraded_effects(self, slash_card):
        """通过升级版效果判断费用差异"""
        # 斩 升级后仍 1费，effective_cost 不变
        instance = CardInstance(slash_card, upgraded=True)
        assert instance.effective_cost() == 1

    def test_get_effects_uses_base(self, slash_card):
        """未升级时使用基础效果"""
        instance = CardInstance(slash_card)
        assert instance.get_effects() == [{"type": "damage", "value": 6}]

    def test_get_effects_uses_upgraded(self, slash_card):
        """升级后使用升级效果"""
        instance = CardInstance(slash_card, upgraded=True)
        assert instance.get_effects() == [{"type": "damage", "value": 9}]


class TestDeck:
    @pytest.fixture
    def slash_card(self) -> CardData:
        return CardData(
            name="斩",
            card_type=CardType.ATTACK,
            cost=1,
            rarity=CardRarity.COMMON,
            effects=[{"type": "damage", "value": 6}],
        )

    @pytest.fixture
    def defend_card(self) -> CardData:
        return CardData(
            name="防",
            card_type=CardType.SKILL,
            cost=1,
            rarity=CardRarity.COMMON,
            effects=[{"type": "block", "value": 5}],
        )

    def test_draw_to_hand(self, slash_card):
        """测试从抽牌堆抽到手牌"""
        deck = Deck()
        deck.add_to_draw(CardInstance(slash_card))
        deck.draw(1)
        assert len(deck.hand) == 1
        assert len(deck.draw_pile) == 0

    def test_draw_replenish_from_discard(self, slash_card, defend_card):
        """测试抽牌堆空时从弃牌堆洗入"""
        deck = Deck()
        deck.add_to_discard(CardInstance(slash_card))
        deck.add_to_discard(CardInstance(defend_card))
        deck.draw(2)
        assert len(deck.hand) == 2
        assert len(deck.draw_pile) == 0
        assert len(deck.discard_pile) == 0

    def test_hand_limit_10(self, slash_card):
        """测试手牌上限10张"""
        deck = Deck()
        for _ in range(12):
            deck.add_to_draw(CardInstance(slash_card))
        deck.draw(12)
        assert len(deck.hand) == 10

    def test_discard_hand(self, slash_card):
        """测试弃掉手牌"""
        deck = Deck()
        deck.add_to_draw(CardInstance(slash_card))
        deck.draw(1)
        card = deck.hand[0]
        deck.discard_hand()
        assert len(deck.hand) == 0
        assert len(deck.discard_pile) == 1
        assert card.location == CardLocation.DISCARD

    def test_play_card(self, slash_card):
        """测试打出卡牌（进入消耗堆）"""
        deck = Deck()
        instance = CardInstance(slash_card)
        deck.add_to_draw(instance)
        deck.draw(1)
        deck.play_card(instance)
        assert len(deck.hand) == 0
        assert instance.location == CardLocation.EXHAUST

    def test_ethereal_discard_at_turn_end(self, slash_card):
        """测试虚无关键词：回合结束时在手牌中则消耗"""
        card = CardData(
            name="回",
            card_type=CardType.POWER,
            cost=2,
            rarity=CardRarity.RARE,
            effects=[{"type": "double_first", "value": 1}],
            keywords=[CardKeyword.ETHEREAL],
        )
        deck = Deck()
        instance = CardInstance(card)
        deck.add_to_draw(instance)
        deck.draw(1)
        deck.resolve_ethereal()
        assert instance.location == CardLocation.EXHAUST
        assert len(deck.hand) == 0

    def test_innate_starts_in_hand(self, slash_card):
        """测试固有关键词：开局直接放入手牌"""
        card = CardData(
            name="暴",
            card_type=CardType.POWER,
            cost=0,
            rarity=CardRarity.RARE,
            effects=[{"type": "strength_per_turn", "value": 1}],
            keywords=[CardKeyword.INNATE],
        )
        deck = Deck()
        innate_instance = CardInstance(card)
        normal_instance = CardInstance(slash_card)
        deck.add_to_draw(innate_instance)
        deck.add_to_draw(normal_instance)
        deck.resolve_innate()
        # 固有牌应出现在手牌中（从抽牌堆被移入手牌）
        assert innate_instance.location == CardLocation.HAND
        assert len(deck.hand) >= 1

    def test_exhaust_from_hand(self, slash_card):
        """测试消耗手牌中的指定卡牌"""
        deck = Deck()
        instance = CardInstance(slash_card)
        deck.add_to_draw(instance)
        deck.draw(1)
        deck.exhaust_card(instance)
        assert instance.location == CardLocation.EXHAUST
        assert len(deck.hand) == 0
