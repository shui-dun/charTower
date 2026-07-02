"""Combat UI - pure compact text"""

import customtkinter as ctk
from ..config import (
    FONT_FAMILY, FONT_SIZE, TRANSPARENT_COLOR,
    COLOR_TEXT, COLOR_TEXT_DIM,
)
from ..models.effect import EffectType


class CombatView:
    def __init__(self, parent: ctk.CTkFrame):
        self.parent = parent
        self._showing_detail = False
        f = (FONT_FAMILY, FONT_SIZE)

        self.label = ctk.CTkLabel(
            parent, text="", font=f, text_color=COLOR_TEXT,
            fg_color=TRANSPARENT_COLOR, justify="left", anchor="w",
        )
        self.label.pack(anchor="w", padx=2, pady=1)

        self.detail_label = ctk.CTkLabel(
            parent, text="", font=f, text_color=COLOR_TEXT_DIM,
            fg_color=TRANSPARENT_COLOR, justify="left", anchor="w",
        )

    def update(self, enemy, player, energy: int, deck, log: str) -> None:
        lines = []

        # Enemy line
        e_st = _fmt_statuses(enemy.statuses)
        intent = enemy.current_intent
        if intent:
            it = f"意图:{intent.name}"
            for eff in intent.effects:
                if eff.type == EffectType.DEAL_DAMAGE:
                    it += str(eff.value)
                elif eff.type == EffectType.GAIN_BLOCK:
                    it += f"防{eff.value}"
                elif eff.type == EffectType.APPLY_STATUS:
                    it += f"{eff.status_name}{eff.status_amount}"
        else:
            it = ""
        lines.append(f"{enemy.name} HP:{enemy.hp}/{enemy.max_hp} {it} {e_st}".strip())

        # Player line
        p_st = _fmt_statuses(player.statuses)
        lines.append(f"HP:{player.hp}/{player.max_hp} 能:{energy}/3 {p_st}".strip())

        # Hand line
        if deck:
            parts = []
            for i, c in enumerate(deck.hand):
                num = str(i + 1 if i < 9 else 0)
                up = "+" if c.upgraded else ""
                cost = str(c.cost)
                parts.append(f"[{num}]{c.name}{up}({cost})")
            lines.append(" ".join(parts) if parts else "(手牌空)")
        else:
            lines.append("")

        # Info line
        if deck:
            pi = f"抽{len(deck.draw_pile)} 弃{len(deck.discard_pile)} 耗{len(deck.exhaust_pile)}"
        else:
            pi = ""
        lines.append(f"{pi} | [1-0]出牌 [E]结束 [C]详情")

        if log:
            lines.append(log)

        self.label.configure(text="\n".join(lines))

        # Detail
        if self._showing_detail and deck:
            dl = []
            for i, c in enumerate(deck.hand):
                num = str(i + 1 if i < 9 else 0)
                up = "+" if c.upgraded else ""
                dl.append(f"[{num}]{c.name}{up} 费{c.cost} {c.desc}")
            self.detail_label.configure(text="\n".join(dl))
            self.detail_label.pack(anchor="w", padx=2, pady=(0, 1))
        else:
            self.detail_label.pack_forget()
            self.detail_label.configure(text="")

    def toggle_detail(self) -> None:
        self._showing_detail = not self._showing_detail


def _fmt_statuses(statuses) -> str:
    parts = []
    for name, val in statuses.all_items():
        if val > 0:
            parts.append(f"[{name}{val}]")
    return "".join(parts)
