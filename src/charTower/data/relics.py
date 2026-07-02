"""3 个遗物数据"""

from charTower.models.relic import RelicDefinition

RELIC_BURNING_BLOOD = RelicDefinition(
    relic_id="burning_blood",
    name="热血",
    description="每场战斗结束时回复6点生命",
    effect_type="end_of_combat_heal",
    effect_value=6,
)

RELIC_HAPPY_FLOWER = RelicDefinition(
    relic_id="happy_flower",
    name="乐花",
    description="每3回合获得1点能量",
    effect_type="every_n_turns",
    effect_value=1,
)

RELIC_STRENGTH_AMULET = RelicDefinition(
    relic_id="strength_amulet",
    name="力符",
    description="战斗开始时获得2点力量",
    effect_type="start_of_combat_strength",
    effect_value=2,
)

ALL_RELICS = [RELIC_BURNING_BLOOD, RELIC_HAPPY_FLOWER, RELIC_STRENGTH_AMULET]
