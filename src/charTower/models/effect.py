"""效果系统：效果定义、效果结算、伤害计算"""

import math


def calculate_damage(
    base_damage: int,
    attacker_weak_stacks: int = 0,
    attacker_strength: int = 0,
    defender_vulnerable_stacks: int = 0,
    defender_block: int = 0,
) -> int:
    """
    伤害计算公式：
    基础伤害 × 0.75(攻击方有虚弱) → +攻击方力量 → × 1.5(防御方有易伤) → -防御方格挡 → 剩余扣HP
    """
    damage = float(base_damage)

    if attacker_weak_stacks > 0:
        damage *= 0.75
        damage = math.floor(damage)

    damage += attacker_strength

    if defender_vulnerable_stacks > 0:
        damage *= 1.5
        damage = math.floor(damage)

    damage = int(damage)

    damage -= defender_block
    return max(0, damage)


class EffectResolver:
    """效果结算器：将效果定义转换为具体数值"""

    def resolve_effect(
        self,
        effect: dict,
        attacker_strength: int = 0,
        attacker_weak_stacks: int = 0,
        defender_vulnerable_stacks: int = 0,
        defender_block: int = 0,
    ) -> dict:
        """结算单个效果"""
        etype = effect["type"]
        value = effect["value"]

        if etype == "damage":
            dmg = calculate_damage(
                base_damage=value,
                attacker_strength=attacker_strength,
                attacker_weak_stacks=attacker_weak_stacks,
                defender_vulnerable_stacks=defender_vulnerable_stacks,
                defender_block=defender_block,
            )
            return {"damage": dmg}

        if etype == "block":
            return {"block": value}

        if etype == "heal":
            return {"heal": value}

        if etype == "strength":
            return {"strength": value}

        if etype == "dexterity":
            return {"dexterity": value}

        if etype == "vulnerable":
            return {"vulnerable": value}

        if etype == "weak":
            return {"weak": value}

        if etype == "draw":
            return {"draw": value}

        if etype == "lose_hp":
            return {"lose_hp": value}

        if etype == "double_first":
            return {"double_first": value}

        return {}

    def resolve_effects(
        self,
        effects: list[dict],
        attacker_strength: int = 0,
        attacker_weak_stacks: int = 0,
        defender_vulnerable_stacks: int = 0,
        defender_block: int = 0,
    ) -> dict:
        """结算多个效果，合并结果"""
        result: dict = {}
        block_remaining = defender_block

        for effect in effects:
            resolved = self.resolve_effect(
                effect,
                attacker_strength=attacker_strength,
                attacker_weak_stacks=attacker_weak_stacks,
                defender_vulnerable_stacks=defender_vulnerable_stacks,
                defender_block=block_remaining,
            )
            # 伤害效果会消耗格挡
            if "damage" in resolved:
                dmg_raw = calculate_damage(
                    base_damage=effect["value"],
                    attacker_strength=attacker_strength,
                    attacker_weak_stacks=attacker_weak_stacks,
                    defender_vulnerable_stacks=defender_vulnerable_stacks,
                    defender_block=block_remaining,
                )
                old = result.get("damage", 0)
                result["damage"] = old + dmg_raw
                # 消耗掉被吸收的格挡量
                absorbed = min(block_remaining, effect["value"] + attacker_strength)
                block_remaining -= absorbed
                result["block_absorbed"] = result.get("block_absorbed", 0) + absorbed
            else:
                for k, v in resolved.items():
                    old = result.get(k, 0)
                    result[k] = old + v

        return result
