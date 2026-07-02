"""15 cards data"""

from ..models.card import CardData, CardType, Rarity, CardKeyword
from ..models.effect import EffectDef, EffectType as ET

# Common
CARD_斩 = CardData(
    name="斩", card_type=CardType.ATTACK, cost=1, rarity=Rarity.COMMON,
    effects=[EffectDef(ET.DEAL_DAMAGE, 6, "enemy")],
    desc="造成6点伤害",
    upgraded_effects=[EffectDef(ET.DEAL_DAMAGE, 9, "enemy")],
    upgraded_desc="造成9点伤害",
)

CARD_防 = CardData(
    name="防", card_type=CardType.SKILL, cost=1, rarity=Rarity.COMMON,
    effects=[EffectDef(ET.GAIN_BLOCK, 5, "self")],
    desc="获得5点格挡",
    upgraded_effects=[EffectDef(ET.GAIN_BLOCK, 8, "self")],
    upgraded_desc="获得8点格挡",
)

CARD_冲 = CardData(
    name="冲", card_type=CardType.ATTACK, cost=2, rarity=Rarity.COMMON,
    effects=[
        EffectDef(ET.DEAL_DAMAGE, 8, "enemy"),
        EffectDef(ET.APPLY_STATUS, 0, "enemy", "易", 2),
    ],
    desc="造成8点伤害，施加2层易伤",
    upgraded_effects=[
        EffectDef(ET.DEAL_DAMAGE, 11, "enemy"),
        EffectDef(ET.APPLY_STATUS, 0, "enemy", "易", 3),
    ],
    upgraded_desc="造成11点伤害，施加3层易伤",
)

CARD_闪 = CardData(
    name="闪", card_type=CardType.SKILL, cost=1, rarity=Rarity.COMMON,
    effects=[
        EffectDef(ET.GAIN_BLOCK, 3, "self"),
        EffectDef(ET.DRAW_CARDS, 1, "self"),
    ],
    desc="获得3点格挡，抽1张牌",
    upgraded_effects=[
        EffectDef(ET.GAIN_BLOCK, 5, "self"),
        EffectDef(ET.DRAW_CARDS, 2, "self"),
    ],
    upgraded_desc="获得5点格挡，抽2张牌",
)

CARD_垒 = CardData(
    name="垒", card_type=CardType.SKILL, cost=2, rarity=Rarity.COMMON,
    effects=[EffectDef(ET.GAIN_BLOCK, 12, "self")],
    desc="获得12点格挡",
    upgraded_effects=[EffectDef(ET.GAIN_BLOCK, 16, "self")],
    upgraded_desc="获得16点格挡",
)

# Uncommon
CARD_怒 = CardData(
    name="怒", card_type=CardType.ATTACK, cost=1, rarity=Rarity.UNCOMMON,
    effects=[
        EffectDef(ET.DEAL_DAMAGE, 5, "enemy"),
        EffectDef(ET.GAIN_STRENGTH, 2, "self"),
    ],
    keywords={CardKeyword.EXHAUST},
    desc="造成5点伤害，获得2点力量。消耗",
    upgraded_effects=[
        EffectDef(ET.DEAL_DAMAGE, 7, "enemy"),
        EffectDef(ET.GAIN_STRENGTH, 3, "self"),
    ],
    upgraded_desc="造成7点伤害，获得3点力量。消耗",
)

CARD_愈 = CardData(
    name="愈", card_type=CardType.SKILL, cost=1, rarity=Rarity.UNCOMMON,
    effects=[EffectDef(ET.HEAL, 4, "self")],
    keywords={CardKeyword.EXHAUST},
    desc="回复4点生命。消耗",
    upgraded_effects=[EffectDef(ET.HEAL, 6, "self")],
    upgraded_desc="回复6点生命。消耗",
)

CARD_血 = CardData(
    name="血", card_type=CardType.ATTACK, cost=1, rarity=Rarity.UNCOMMON,
    effects=[
        EffectDef(ET.DEAL_DAMAGE, 4, "enemy"),
        EffectDef(ET.HEAL, 2, "self"),
    ],
    desc="造成4点伤害，回复2点生命",
    upgraded_effects=[
        EffectDef(ET.DEAL_DAMAGE, 6, "enemy"),
        EffectDef(ET.HEAL, 3, "self"),
    ],
    upgraded_desc="造成6点伤害，回复3点生命",
)

CARD_剑 = CardData(
    name="剑", card_type=CardType.ATTACK, cost=1, rarity=Rarity.UNCOMMON,
    effects=[EffectDef(ET.DEAL_DAMAGE, 9, "enemy")],
    desc="造成9点伤害",
    upgraded_effects=[EffectDef(ET.DEAL_DAMAGE, 13, "enemy")],
    upgraded_desc="造成13点伤害",
)

CARD_残 = CardData(
    name="残", card_type=CardType.ATTACK, cost=1, rarity=Rarity.UNCOMMON,
    effects=[
        EffectDef(ET.DEAL_DAMAGE, 4, "enemy"),
        EffectDef(ET.DEAL_DAMAGE, 4, "enemy", condition="enemy_hp_below_50_percent"),
    ],
    desc="造成4点伤害；敌人半血以下+4",
    upgraded_effects=[
        EffectDef(ET.DEAL_DAMAGE, 6, "enemy"),
        EffectDef(ET.DEAL_DAMAGE, 6, "enemy", condition="enemy_hp_below_50_percent"),
    ],
    upgraded_desc="造成6点伤害；敌人半血以下+6",
)

CARD_盾 = CardData(
    name="盾", card_type=CardType.SKILL, cost=2, rarity=Rarity.UNCOMMON,
    effects=[
        EffectDef(ET.GAIN_BLOCK, 10, "self"),
        EffectDef(ET.GAIN_DEXTERITY, 1, "self"),
    ],
    desc="获得10点格挡，获得1点敏捷",
    upgraded_effects=[
        EffectDef(ET.GAIN_BLOCK, 12, "self"),
        EffectDef(ET.GAIN_DEXTERITY, 2, "self"),
    ],
    upgraded_desc="获得12点格挡，获得2点敏捷",
)

# Rare
CARD_暴 = CardData(
    name="暴", card_type=CardType.POWER, cost=0, rarity=Rarity.RARE,
    effects=[EffectDef(ET.GAIN_STRENGTH, 1, "self")],
    keywords={CardKeyword.INNATE},
    desc="(能力) 每回合获得1点力量",
    upgraded_effects=[EffectDef(ET.GAIN_STRENGTH, 2, "self")],
    upgraded_desc="(能力) 每回合获得2点力量",
)

CARD_势 = CardData(
    name="势", card_type=CardType.POWER, cost=1, rarity=Rarity.RARE,
    effects=[EffectDef(ET.DRAW_CARDS, 1, "self")],
    desc="(能力) 每回合多抽1张牌",
    upgraded_effects=[EffectDef(ET.DRAW_CARDS, 2, "self")],
    upgraded_desc="(能力) 每回合多抽2张牌",
)

CARD_回 = CardData(
    name="回", card_type=CardType.POWER, cost=2, rarity=Rarity.RARE,
    effects=[],
    keywords={CardKeyword.ETHEREAL},
    desc="(能力) 每回合第一张牌打出两次",
    upgraded_desc="(能力) 每回合前两张牌打出两次",
)

CARD_灵 = CardData(
    name="灵", card_type=CardType.SKILL, cost=0, rarity=Rarity.RARE,
    effects=[
        EffectDef(ET.DRAW_CARDS, 3, "self"),
        EffectDef(ET.DEAL_DAMAGE, 3, "self"),
    ],
    keywords={CardKeyword.EXHAUST},
    desc="抽3张牌，失去3点生命。消耗",
    upgraded_effects=[
        EffectDef(ET.DRAW_CARDS, 5, "self"),
        EffectDef(ET.DEAL_DAMAGE, 2, "self"),
    ],
    upgraded_desc="抽5张牌，失去2点生命。消耗",
)

ALL_CARDS: list[CardData] = [
    CARD_斩, CARD_防, CARD_冲, CARD_闪, CARD_垒,
    CARD_怒, CARD_愈, CARD_血, CARD_剑, CARD_残, CARD_盾,
    CARD_暴, CARD_势, CARD_回, CARD_灵,
]

CARD_BY_NAME: dict[str, CardData] = {c.name: c for c in ALL_CARDS}
