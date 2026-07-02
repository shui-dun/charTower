"""Effect definitions and resolution"""

from dataclasses import dataclass
from enum import Enum, auto


class EffectType(Enum):
    DEAL_DAMAGE = auto()
    GAIN_BLOCK = auto()
    APPLY_STATUS = auto()
    DRAW_CARDS = auto()
    GAIN_ENERGY = auto()
    HEAL = auto()
    GAIN_STRENGTH = auto()
    GAIN_DEXTERITY = auto()


@dataclass
class EffectDef:
    type: EffectType
    value: int
    target: str = "enemy"
    status_name: str | None = None
    status_amount: int = 0
    condition: str | None = None


def calculate_damage(attacker_statuses, defender_statuses, base: int) -> tuple[int, int]:
    damage = base
    if attacker_statuses.get("弱") > 0:
        damage = int(damage * 0.75)
    damage += attacker_statuses.get("力")
    if defender_statuses.get("易") > 0:
        damage = int(damage * 1.5)
    damage = max(0, damage)
    block = defender_statuses.get("挡")
    absorbed = min(damage, block)
    block_remaining = block - absorbed
    actual_damage = damage - absorbed
    return actual_damage, block_remaining


class EffectResolver:
    def __init__(self, combat_state):
        self.combat = combat_state

    @property
    def _player(self):
        return self.combat.game.player

    def resolve(self, effects: list[EffectDef], source_is_player: bool = True) -> str:
        logs = []
        for eff in effects:
            result = self._resolve_one(eff, source_is_player)
            if result:
                logs.append(result)
        return " ".join(logs)

    def _resolve_one(self, eff: EffectDef, source_is_player: bool) -> str:
        enemy = self.combat.current_enemy()
        if enemy is None:
            return ""

        p = self._player

        if source_is_player:
            caster_statuses = p.statuses
            target_statuses = enemy.statuses
        else:
            caster_statuses = enemy.statuses
            target_statuses = p.statuses

        if eff.type == EffectType.DEAL_DAMAGE:
            base = eff.value
            if eff.condition == "enemy_hp_below_50_percent":
                t = enemy if source_is_player else p
                if t.hp > t.max_hp // 2:
                    return ""
            actual, remaining_block = calculate_damage(
                caster_statuses, target_statuses, base
            )
            if source_is_player:
                enemy.hp -= actual
            else:
                p.hp -= actual
            target_statuses.set_value("挡", remaining_block)
            return f"-{actual}"

        elif eff.type == EffectType.GAIN_BLOCK:
            amount = eff.value + caster_statuses.get("敏")
            if source_is_player:
                p.statuses.apply("挡", amount)
            else:
                enemy.statuses.apply("挡", amount)
            return f"+{amount}挡"

        elif eff.type == EffectType.APPLY_STATUS:
            t = target_statuses if eff.target != "self" else caster_statuses
            t.apply(eff.status_name, eff.status_amount)
            return f"{eff.status_name}{eff.status_amount}"

        elif eff.type == EffectType.DRAW_CARDS:
            n = self.combat.deck.draw(eff.value)
            return f"抽{n}"

        elif eff.type == EffectType.GAIN_ENERGY:
            if source_is_player:
                self.combat.energy += eff.value
            return f"+{eff.value}能"

        elif eff.type == EffectType.HEAL:
            if source_is_player:
                p.hp = min(p.hp + eff.value, p.max_hp)
            return f"+{eff.value}HP"

        elif eff.type == EffectType.GAIN_STRENGTH:
            caster_statuses.apply("力", eff.value)
            return f"+{eff.value}力"

        elif eff.type == EffectType.GAIN_DEXTERITY:
            caster_statuses.apply("敏", eff.value)
            return f"+{eff.value}敏"

        return ""
