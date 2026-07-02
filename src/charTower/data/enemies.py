"""Enemy definitions"""

from ..models.enemy import EnemyTemplate, EnemyAction
from ..models.effect import EffectDef, EffectType as ET


ENEMY_史莱姆 = EnemyTemplate(
    name="史莱姆", max_hp=25,
    actions=[
        EnemyAction("攻", [EffectDef(ET.DEAL_DAMAGE, 5, "player")], weight=1),
        EnemyAction("攻", [EffectDef(ET.DEAL_DAMAGE, 7, "player")], weight=1),
    ],
    ai_pattern="random",
)

ENEMY_骷髅 = EnemyTemplate(
    name="骷髅", max_hp=35,
    actions=[
        EnemyAction("攻", [EffectDef(ET.DEAL_DAMAGE, 8, "player")]),
        EnemyAction("防", [
            EffectDef(ET.GAIN_BLOCK, 6, "self"),
            EffectDef(ET.DEAL_DAMAGE, 4, "player"),
        ]),
    ],
    ai_pattern="cycle",
)

ENEMY_盗贼 = EnemyTemplate(
    name="盗贼", max_hp=28,
    actions=[
        EnemyAction("攻", [EffectDef(ET.DEAL_DAMAGE, 10, "player")], weight=3),
        EnemyAction("弱", [
            EffectDef(ET.DEAL_DAMAGE, 5, "player"),
            EffectDef(ET.APPLY_STATUS, 0, "player", "弱", 2),
        ], weight=1),
    ],
    ai_pattern="random",
)

ENEMY_石像 = EnemyTemplate(
    name="石像", max_hp=50,
    actions=[
        EnemyAction("攻", [EffectDef(ET.DEAL_DAMAGE, 12, "player")]),
        EnemyAction("强", [
            EffectDef(ET.GAIN_STRENGTH, 3, "self"),
            EffectDef(ET.GAIN_BLOCK, 5, "self"),
        ]),
    ],
    ai_pattern="cycle",
)

ENEMY_炎魔 = EnemyTemplate(
    name="炎魔", max_hp=80,
    actions=[
        EnemyAction("猛攻", [EffectDef(ET.DEAL_DAMAGE, 15, "player")]),
        EnemyAction("连击", [
            EffectDef(ET.DEAL_DAMAGE, 10, "player"),
            EffectDef(ET.DEAL_DAMAGE, 10, "player"),
        ]),
        EnemyAction("蓄力", [EffectDef(ET.GAIN_STRENGTH, 3, "self")]),
    ],
    ai_pattern="scripted",
    script=[0, 1, 2],
)

ALL_ENEMIES = [ENEMY_史莱姆, ENEMY_骷髅, ENEMY_盗贼, ENEMY_石像, ENEMY_炎魔]
