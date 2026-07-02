"""5 个普通敌人 + 1 个 Boss"""

from charTower.models.enemy import EnemyTemplate

ENEMY_SLIME = EnemyTemplate(
    name="史莱姆",
    max_hp=25,
    pattern_type="random",
    actions=[
        {"type": "attack", "value": 5},
        {"type": "attack", "value": 6},
        {"type": "attack", "value": 7},
    ],
)

ENEMY_SKELETON = EnemyTemplate(
    name="骷髅",
    max_hp=35,
    pattern_type="cycle",
    actions=[
        {"type": "attack", "value": 8},
        {"type": "block", "value": 6},
    ],
)

ENEMY_THIEF = EnemyTemplate(
    name="盗贼",
    max_hp=28,
    pattern_type="cycle",
    actions=[
        {"type": "attack", "value": 10},
        {"type": "attack", "value": 5},
        {"type": "weak", "value": 2},
    ],
)

ENEMY_STATUE = EnemyTemplate(
    name="石像",
    max_hp=50,
    pattern_type="cycle",
    actions=[
        {"type": "attack", "value": 12},
        {"type": "strength", "value": 3},
    ],
)

# Boss: 脚本模式
ENEMY_FLAME_DEMON = EnemyTemplate(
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

# 普通敌人池（前4层随机抽取）
NORMAL_ENEMIES = [ENEMY_SLIME, ENEMY_SKELETON, ENEMY_THIEF, ENEMY_STATUE]

# Boss 池（第5层）
BOSS_ENEMIES = [ENEMY_FLAME_DEMON]
