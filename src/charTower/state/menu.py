"""Title screen - compact text"""

import customtkinter as ctk
from ..config import (
    FONT_FAMILY, FONT_SIZE, TRANSPARENT_COLOR,
    COLOR_TEXT, KEY_QUIT,
)
from .base import GameState


class MenuState(GameState):
    def on_enter(self) -> None:
        for w in self.game.main_frame.winfo_children():
            w.destroy()

        text = "\n".join([
            "charTower 字符之塔",
            "[Space]开始 [H]帮助 [Esc]退出",
            "",
            "1-0出牌 E结束回合 C卡牌详情",
            "方向键选择 Enter确认 拖动窗口移动",
        ])
        self.label = ctk.CTkLabel(
            self.game.main_frame, text=text,
            font=(FONT_FAMILY, FONT_SIZE), text_color=COLOR_TEXT,
            fg_color=TRANSPARENT_COLOR, justify="left", anchor="w",
        )
        self.label.pack(anchor="w", padx=2, pady=1)

    def on_exit(self) -> None:
        for w in self.game.main_frame.winfo_children():
            w.destroy()

    def handle_key(self, key: str) -> None:
        if key == " " or key.lower() == "space":
            from .map import MapState
            self.game.new_run()
            self.game.transition_to(MapState(self.game))
        elif key == KEY_QUIT:
            self.game.quit_game()

    def render(self) -> None:
        pass
