"""Text formatting helpers - no widgets, just strings"""

from ..config import (
    COLOR_ATTACK, COLOR_SKILL, COLOR_POWER,
    COLOR_RARE, COLOR_UNCOMMON, COLOR_COMMON,
)
from ..models.card import CardType, Rarity


def rarity_color(rarity: Rarity) -> str:
    if rarity == Rarity.RARE:
        return COLOR_RARE
    elif rarity == Rarity.UNCOMMON:
        return COLOR_UNCOMMON
    return COLOR_COMMON


def type_color(ct: CardType) -> str:
    if ct == CardType.ATTACK:
        return COLOR_ATTACK
    elif ct == CardType.SKILL:
        return COLOR_SKILL
    return COLOR_POWER


def hp_bar(current: int, maximum: int, width: int = 10) -> str:
    ratio = current / maximum if maximum > 0 else 0
    filled = int(width * ratio)
    return "|" * filled + "." * (width - filled)


def fmt_statuses(statuses) -> str:
    parts = []
    for name, val in statuses.all_items():
        if val > 0:
            parts.append(f"[{name}{val}]")
    return "".join(parts) if parts else ""


def fmt_card(card, idx: int, energy: int) -> str:
    """Format a single card for hand display"""
    num = str(idx + 1 if idx < 9 else 0)
    can_play = energy >= card.cost
    prefix = num if can_play else num.lower()
    up = "+" if card.upgraded else ""
    return f"[{prefix}]{card.name}{up}({card.cost})"
