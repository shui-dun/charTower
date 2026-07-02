"""Campfire state - compact text"""

import customtkinter as ctk
from ..config import (
    FONT_FAMILY, FONT_SIZE, TRANSPARENT_COLOR,
    COLOR_TEXT,
    KEY_UP, KEY_DOWN, KEY_REST, KEY_UPGRADE, KEY_CONFIRM, KEY_QUIT,
)
from .base import GameState


class CampfireState(GameState):
    def __init__(self, game):
        super().__init__(game)
        self._mode = "choose"
        self._upgrade_idx = 0

    def on_enter(self) -> None:
        for w in self.game.main_frame.winfo_children():
            w.destroy()
        self._mode = "choose"
        self._render()

    def on_exit(self) -> None:
        pass

    def _make_label(self, text: str) -> ctk.CTkLabel:
        lbl = ctk.CTkLabel(
            self.game.main_frame, text=text,
            font=(FONT_FAMILY, FONT_SIZE), text_color=COLOR_TEXT,
            fg_color=TRANSPARENT_COLOR, justify="left", anchor="w",
        )
        lbl.pack(anchor="w", padx=2, pady=1)
        return lbl

    def _render(self) -> None:
        for w in self.game.main_frame.winfo_children():
            w.destroy()

        if self._mode == "choose":
            text = "\n".join([
                f"营火 HP:{self.game.player.hp}/{self.game.player.max_hp}",
                "[R]休息 +30%HP [U]升级 [Esc]跳过",
            ])
        elif self._mode == "upgrade":
            lines = ["选择升级的牌:"]
            cards = self.game.deck_cards
            for i, c in enumerate(cards):
                prefix = ">" if i == self._upgrade_idx else " "
                up = "+" if c.upgraded else ""
                lines.append(f"{prefix}{c.name}{up} 费{c.cost} {c.desc}")
            lines.append("[Up/Down]选择 [Enter]确认 [Esc]返回")
            text = "\n".join(lines)
        else:
            text = "[Enter]继续前进"
        self._make_label(text)

    def _do_rest(self) -> None:
        heal_amount = int(self.game.player.max_hp * 0.3)
        for r in self.game.player.relics:
            if r.trigger == "on_campfire_rest":
                heal_amount += r.effect_value
        actual = self.game.player.heal(heal_amount)
        for w in self.game.main_frame.winfo_children():
            w.destroy()
        self._mode = "done"
        self._make_label(f"+{actual}HP [Enter]继续")

    def _do_upgrade(self) -> None:
        cards = self.game.deck_cards
        if 0 <= self._upgrade_idx < len(cards):
            cards[self._upgrade_idx].upgraded = True
            name = cards[self._upgrade_idx].name
        else:
            name = "?"
        for w in self.game.main_frame.winfo_children():
            w.destroy()
        self._mode = "done"
        self._make_label(f"{name}已升级 [Enter]继续")

    def handle_key(self, key: str) -> None:
        kl = key.lower()
        if self._mode == "choose":
            if kl == KEY_REST:
                self._do_rest()
            elif kl == KEY_UPGRADE:
                self._mode = "upgrade"
                self._upgrade_idx = 0
                self._render()
            elif key == KEY_QUIT:
                self._go_next()
        elif self._mode == "upgrade":
            if key == KEY_UP:
                self._upgrade_idx = max(0, self._upgrade_idx - 1)
                self._render()
            elif key == KEY_DOWN:
                cards = self.game.deck_cards
                self._upgrade_idx = min(len(cards) - 1, self._upgrade_idx + 1)
                self._render()
            elif key == KEY_CONFIRM or kl == "enter":
                self._do_upgrade()
            elif key == KEY_QUIT:
                self._mode = "choose"
                self._render()
        elif self._mode == "done":
            if key == KEY_CONFIRM or kl == "enter":
                self._go_next()

    def _go_next(self) -> None:
        self.game.map_row += 1
        if self.game.map_row >= 5:
            from .game_over import GameOverState
            self.game.transition_to(GameOverState(self.game, victory=True))
        else:
            from .map import MapState
            self.game.transition_to(MapState(self.game))

    def render(self) -> None:
        pass
