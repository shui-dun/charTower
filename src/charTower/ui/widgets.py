"""UI 组件 — 黑字、透明底、紧凑"""

import customtkinter as ctk

from charTower.config import (
    FONT_FAMILY, FONT_SIZE, FONT_SMALL, FONT_TINY,
    COLOR_TEXT, COLOR_DIM, COLOR_HP, COLOR_BLOCK, TRANSPARENT_COLOR,
    COLOR_ATTACK, COLOR_SKILL, COLOR_POWER,
)


def txt(parent, text="", color=COLOR_TEXT, size=FONT_SIZE, **kw):
    """快捷创建透明黑字标签"""
    return ctk.CTkLabel(
        parent, text=text,
        font=(FONT_FAMILY, size),
        text_color=color,
        fg_color=TRANSPARENT_COLOR,
        **kw,
    )


class CardSlot(ctk.CTkFrame):
    """手牌 — 纯文字：1.斩(1)"""

    TYPE_COLORS = {
        "attack": COLOR_ATTACK,
        "skill": COLOR_SKILL,
        "power": COLOR_POWER,
    }

    def __init__(self, parent, index: int, card_instance=None):
        super().__init__(parent, fg_color=TRANSPARENT_COLOR)
        self.index = index
        self.card_instance = card_instance
        self._label = txt(self, "", size=FONT_SIZE)
        self._label.pack(side="left")
        if card_instance:
            self.set_card(card_instance)
        else:
            key_str = str(index + 1) if index < 9 else "0"
            self._label.configure(text=f"{key_str}._")

    def set_card(self, card_instance):
        self.card_instance = card_instance
        data = card_instance.data
        cost = card_instance.effective_cost()
        key_str = str(self.index + 1) if self.index < 9 else "0"
        type_name = data.card_type.name.lower()
        color = self.TYPE_COLORS.get(type_name, COLOR_TEXT)
        self._label.configure(
            text=f"{key_str}.{data.name}({cost})",
            text_color=color,
        )

    def clear(self):
        self.card_instance = None
        key_str = str(self.index + 1) if self.index < 9 else "0"
        self._label.configure(text=f"{key_str}._", text_color=COLOR_DIM)
