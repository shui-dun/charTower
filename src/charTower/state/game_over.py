"""Game over - compact text"""

import customtkinter as ctk
from ..config import (
    FONT_FAMILY, FONT_SIZE, TRANSPARENT_COLOR,
    COLOR_TEXT,
    KEY_CONFIRM, KEY_QUIT,
)
from .base import GameState


class GameOverState(GameState):
    def __init__(self, game, victory: bool):
        super().__init__(game)
        self.victory = victory

    def on_enter(self) -> None:
        for w in self.game.main_frame.winfo_children():
            w.destroy()

        title = "通关!" if self.victory else "败北"
        p = self.game.player
        rn = " ".join(r.name for r in p.relics) if p.relics else "无"
        text = "\n".join([
            title,
            f"HP:{p.hp}/{p.max_hp} 金币:{p.gold} 牌组:{len(self.game.deck_cards)}张",
            f"遗物:{rn}",
            "[Enter]返回标题 [Esc]退出",
        ])

        ctk.CTkLabel(
            self.game.main_frame, text=text,
            font=(FONT_FAMILY, FONT_SIZE), text_color=COLOR_TEXT,
            fg_color=TRANSPARENT_COLOR, justify="left", anchor="w",
        ).pack(anchor="w", padx=2, pady=1)

    def on_exit(self) -> None:
        for w in self.game.main_frame.winfo_children():
            w.destroy()

    def handle_key(self, key: str) -> None:
        if key == KEY_CONFIRM or key.lower() == "enter":
            from .menu import MenuState
            self.game.transition_to(MenuState(self.game))
        elif key == KEY_QUIT:
            self.game.quit_game()

    def render(self) -> None:
        pass
