"""战斗界面 — 黑字透明底，紧凑4-5行，像普通文本段落"""

import customtkinter as ctk

from charTower.config import (
    FONT_SIZE, FONT_SMALL, FONT_TINY,
    COLOR_TEXT, COLOR_DIM, COLOR_ACCENT, TRANSPARENT_COLOR,
)
from charTower.models.enemy import EnemyInstance
from charTower.models.player import PlayerStats
from charTower.ui.widgets import txt, CardSlot

# 行高 = FONT_SIZE × 1.25
LH = round(FONT_SIZE * 1.25)  # 16


class CombatView(ctk.CTkFrame):
    """战斗界面 — 黑字紧凑布局"""

    def __init__(self, parent):
        super().__init__(parent, fg_color=TRANSPARENT_COLOR)
        self.card_slots: list[CardSlot] = []

        y = 2
        self.enemy_line = txt(self, "", color=COLOR_TEXT, size=FONT_SIZE)
        self.enemy_line.place(x=6, y=y)

        y += LH
        self.player_line = txt(self, "", color=COLOR_TEXT, size=FONT_SIZE)
        self.player_line.place(x=6, y=y)

        y += LH
        self.hand_frame = ctk.CTkFrame(self, fg_color=TRANSPARENT_COLOR)
        self.hand_frame.place(x=6, y=y)

        y += LH
        self.info_line = txt(self, "", color=COLOR_DIM, size=FONT_SMALL)
        self.info_line.place(x=6, y=y)

        y += LH
        self.help_line = txt(
            self, "[1-0]牌 [E]结束 [C]详情 [H]帮助 [Esc]退",
            color="#aaaaaa", size=FONT_TINY,
        )
        self.help_line.place(x=6, y=y)

    def refresh_enemy(self, enemy: EnemyInstance):
        intent_text = enemy.current_intent.display() if enemy.current_intent else "?"
        parts = [f"{enemy.template.name}"]
        parts.append(f"HP:{enemy.hp}/{enemy.max_hp}")
        if enemy.block > 0:
            parts.append(f"挡{enemy.block}")
        for inst in enemy._statuses.values():
            if inst.stacks > 0:
                parts.append(f"[{inst.definition.name}{inst.stacks}]")
        parts.append(f">>{intent_text}")
        self.enemy_line.configure(text="  ".join(parts))

    def refresh_player(self, player: PlayerStats):
        parts = [f"HP:{player.hp}/{player.max_hp}"]
        if player.get_block() > 0:
            parts.append(f"挡{player.get_block()}")
        parts.append(f"能:{player.energy}/{player.max_energy}")
        parts.append(f"金:{player.gold}")
        for inst in player.get_all_statuses():
            if inst.stacks > 0:
                parts.append(f"[{inst.definition.name}{inst.stacks}]")
        self.player_line.configure(text="  ".join(parts))

    def refresh_hand(self, hand: list):
        for slot in self.card_slots:
            slot.destroy()
        self.card_slots.clear()
        for i, card in enumerate(hand):
            slot = CardSlot(self.hand_frame, i, card)
            slot.pack(side="left", padx=0)
            self.card_slots.append(slot)

    def set_info(self, draw_count: int, discard_count: int, message: str = ""):
        text = f"抽{draw_count} 弃{discard_count}"
        if message:
            text = f"<{message}>  {text}"
        self.info_line.configure(text=text)
