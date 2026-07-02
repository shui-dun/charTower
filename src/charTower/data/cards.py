"""15 张卡牌数据"""

from charTower.models.card import CardData, CardType, CardRarity, CardKeyword

# 初始牌组：5×斩 + 4×防 + 1×冲（共 10 张）
STARTER_DECK: list[tuple[CardData, int]] = []  # filled below

# === 普通牌 ===

CARD_ZHAN = CardData(
    name="斩", card_type=CardType.ATTACK, cost=1, rarity=CardRarity.COMMON,
    effects=[{"type": "damage", "value": 6}],
    upgraded_effects=[{"type": "damage", "value": 9}],
)

CARD_FANG = CardData(
    name="防", card_type=CardType.SKILL, cost=1, rarity=CardRarity.COMMON,
    effects=[{"type": "block", "value": 5}],
    upgraded_effects=[{"type": "block", "value": 8}],
)

CARD_CHONG = CardData(
    name="冲", card_type=CardType.ATTACK, cost=2, rarity=CardRarity.COMMON,
    effects=[{"type": "damage", "value": 8}, {"type": "vulnerable", "value": 2}],
    upgraded_effects=[{"type": "damage", "value": 11}, {"type": "vulnerable", "value": 3}],
)

CARD_SHAN = CardData(
    name="闪", card_type=CardType.SKILL, cost=1, rarity=CardRarity.COMMON,
    effects=[{"type": "block", "value": 3}, {"type": "draw", "value": 1}],
    upgraded_effects=[{"type": "block", "value": 5}, {"type": "draw", "value": 2}],
)

CARD_LEI = CardData(
    name="垒", card_type=CardType.SKILL, cost=2, rarity=CardRarity.COMMON,
    effects=[{"type": "block", "value": 12}],
    upgraded_effects=[{"type": "block", "value": 16}],
)

# === 罕见牌 ===

CARD_NU = CardData(
    name="怒", card_type=CardType.ATTACK, cost=1, rarity=CardRarity.UNCOMMON,
    effects=[{"type": "damage", "value": 5}, {"type": "strength", "value": 2}],
    upgraded_effects=[{"type": "damage", "value": 7}, {"type": "strength", "value": 3}],
    keywords=[CardKeyword.EXHAUST],
)

CARD_YU = CardData(
    name="愈", card_type=CardType.SKILL, cost=1, rarity=CardRarity.UNCOMMON,
    effects=[{"type": "heal", "value": 4}],
    upgraded_effects=[{"type": "heal", "value": 6}],
    keywords=[CardKeyword.EXHAUST],
)

CARD_XUE = CardData(
    name="血", card_type=CardType.ATTACK, cost=1, rarity=CardRarity.UNCOMMON,
    effects=[{"type": "damage", "value": 4}, {"type": "heal", "value": 2}],
    upgraded_effects=[{"type": "damage", "value": 6}, {"type": "heal", "value": 3}],
)

CARD_JIAN = CardData(
    name="剑", card_type=CardType.ATTACK, cost=1, rarity=CardRarity.UNCOMMON,
    effects=[{"type": "damage", "value": 9}],
    upgraded_effects=[{"type": "damage", "value": 13}],
)

CARD_CAN = CardData(
    name="残", card_type=CardType.ATTACK, cost=1, rarity=CardRarity.UNCOMMON,
    effects=[{"type": "damage", "value": 4}, {"type": "conditional_damage", "value": 8, "condition": "half_hp"}],
    upgraded_effects=[{"type": "damage", "value": 6}, {"type": "conditional_damage", "value": 12, "condition": "half_hp"}],
)

CARD_DUN = CardData(
    name="盾", card_type=CardType.SKILL, cost=2, rarity=CardRarity.UNCOMMON,
    effects=[{"type": "block", "value": 10}, {"type": "dexterity", "value": 1}],
    upgraded_effects=[{"type": "block", "value": 12}, {"type": "dexterity", "value": 2}],
)

# === 稀有牌 ===

CARD_BAO = CardData(
    name="暴", card_type=CardType.POWER, cost=0, rarity=CardRarity.RARE,
    effects=[{"type": "strength_per_turn", "value": 1}],
    upgraded_effects=[{"type": "strength_per_turn", "value": 2}],
    keywords=[CardKeyword.INNATE],
)

CARD_SHI = CardData(
    name="势", card_type=CardType.POWER, cost=1, rarity=CardRarity.RARE,
    effects=[{"type": "draw_per_turn", "value": 1}],
    upgraded_effects=[{"type": "draw_per_turn", "value": 2}],
)

CARD_HUI = CardData(
    name="回", card_type=CardType.POWER, cost=2, rarity=CardRarity.RARE,
    effects=[{"type": "double_first", "value": 1}],
    keywords=[CardKeyword.ETHEREAL],
)

CARD_LING = CardData(
    name="灵", card_type=CardType.SKILL, cost=0, rarity=CardRarity.RARE,
    effects=[{"type": "draw", "value": 3}, {"type": "lose_hp", "value": 3}],
    upgraded_effects=[{"type": "draw", "value": 5}, {"type": "lose_hp", "value": 2}],
    keywords=[CardKeyword.EXHAUST],
)

ALL_CARDS: dict[str, CardData] = {
    "斩": CARD_ZHAN, "防": CARD_FANG, "冲": CARD_CHONG, "闪": CARD_SHAN,
    "垒": CARD_LEI, "怒": CARD_NU, "愈": CARD_YU, "血": CARD_XUE,
    "剑": CARD_JIAN, "残": CARD_CAN, "盾": CARD_DUN, "暴": CARD_BAO,
    "势": CARD_SHI, "回": CARD_HUI, "灵": CARD_LING,
}

STARTER_DECK = [
    (CARD_ZHAN, 5),
    (CARD_FANG, 4),
    (CARD_CHONG, 1),
]

# 按稀有度分组的可选牌池（战后奖励）
CARD_POOL_COMMON = [CARD_ZHAN, CARD_FANG, CARD_CHONG, CARD_SHAN, CARD_LEI]
CARD_POOL_UNCOMMON = [CARD_NU, CARD_YU, CARD_XUE, CARD_JIAN, CARD_CAN, CARD_DUN]
CARD_POOL_RARE = [CARD_BAO, CARD_SHI, CARD_HUI, CARD_LING]

CARD_POOL_ALL = CARD_POOL_COMMON + CARD_POOL_UNCOMMON + CARD_POOL_RARE
