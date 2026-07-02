"""覆盖层 — 黑字透明底"""

import customtkinter as ctk

from charTower.config import FONT_SIZE, FONT_SMALL, COLOR_TEXT, COLOR_DIM, TRANSPARENT_COLOR
from charTower.ui.widgets import txt


class CardDetailOverlay(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color=TRANSPARENT_COLOR)
        self._label = txt(self, "", color=COLOR_TEXT, size=FONT_SMALL)
        self._label.place(x=4, y=0)

    def show_details(self, card_instance):
        data = card_instance.data
        effects = card_instance.get_effects()
        kw = ",".join(k.name for k in data.keywords) if data.keywords else "-"
        self._label.configure(
            text=f"[{data.name}] {data.card_type.name} 费{card_instance.effective_cost()} "
                 f"{data.rarity.name} 效:{effects} 词:{kw}"
        )


class HelpOverlay(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color=TRANSPARENT_COLOR)
        lines = " | ".join([
            "[1-0]牌 [E]结束 [C]详情 [H]帮助 [Esc]退",
            "地图:方向键+Enter 火堆:R/U",
        ])
        lbl = txt(self, lines, color=COLOR_DIM, size=FONT_SMALL)
        lbl.place(x=4, y=0)
