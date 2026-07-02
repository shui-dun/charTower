"""Relic definitions"""

from ..models.relic import RelicDef

RELIC_古币 = RelicDef(name="古币", desc="每场战斗开始时获得1点能量", trigger="on_combat_start", effect_value=1)
RELIC_护符 = RelicDef(name="护符", desc="每场战斗结束后回复2点生命", trigger="on_combat_end", effect_value=2)
RELIC_血瓶 = RelicDef(name="血瓶", desc="火堆休息时额外回复3点生命", trigger="on_campfire_rest", effect_value=3)

ALL_RELICS = [RELIC_古币, RELIC_护符, RELIC_血瓶]
