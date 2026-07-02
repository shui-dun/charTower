"""Post-combat reward - compact text"""

import random
import customtkinter as ctk
from ..config import (
    FONT_FAMILY, FONT_SIZE, TRANSPARENT_COLOR,
    COLOR_TEXT,
    KEY_UP, KEY_DOWN, KEY_CONFIRM, KEY_QUIT,
)
from ..data.cards import ALL_CARDS
from ..data.relics import ALL_RELICS
from ..models.card import CardInstance, Rarity
from ..models.relic import RelicInstance
from .base import GameState


class RewardState(GameState):
    def __init__(self, game, is_boss: bool = False):
        super().__init__(game)
        self.is_boss = is_boss
        self._choices: list[CardInstance] = []
        self._selected = 0
        self._picked = False
        self._reward_gold = 0
        self._reward_relic = None

    def on_enter(self) -> None:
        for w in self.game.main_frame.winfo_children():
            w.destroy()
        self._picked = False
        self._selected = 0
        self._choices = self._gen_choices()
        self._reward_gold = self.game.pending_gold
        self._reward_relic = None
        if self.is_boss or random.random() < 0.4:
            available = [r for r in ALL_RELICS
                         if not any(rr.defn.name == r.name for rr in self.game.player.relics)]
            if available:
                chosen_def = random.choice(available)
                self._reward_relic = RelicInstance(chosen_def)
                self.game.player.relics.append(self._reward_relic)
        self._render()

    def _gen_choices(self) -> list[CardInstance]:
        pool = list(ALL_CARDS)
        choices = []
        for _ in range(3):
            weights = []
            for c in pool:
                if c.rarity == Rarity.RARE:
                    weights.append(0.5)
                elif c.rarity == Rarity.UNCOMMON:
                    weights.append(1.5)
                else:
                    weights.append(3.0)
            picked = random.choices(pool, weights=weights, k=1)[0]
            choices.append(CardInstance(picked))
            pool.remove(picked)
            if not pool:
                break
        return choices

    def _render(self) -> None:
        for w in self.game.main_frame.winfo_children():
            w.destroy()

        lines = []
        title = "首领战利品!" if self.is_boss else "战斗胜利!"
        lines.append(f"{title} +{self._reward_gold}金币")
        if self._reward_relic:
            lines.append(f"遗物:{self._reward_relic.name} {self._reward_relic.desc}")
        lines.append("选牌:")

        if self._picked:
            for i, c in enumerate(self._choices):
                mark = " <" if i == self._selected else ""
                lines.append(f" {c.name} 费{c.cost} {c.desc}{mark}")
            lines.append("[Enter]继续")
        else:
            for i, c in enumerate(self._choices):
                prefix = ">" if i == self._selected else " "
                lines.append(f"{prefix}{c.name} 费{c.cost} {c.desc}")
            lines.append("[Up/Down]选择 [Enter]确认")

        ctk.CTkLabel(
            self.game.main_frame, text="\n".join(lines),
            font=(FONT_FAMILY, FONT_SIZE), text_color=COLOR_TEXT,
            fg_color=TRANSPARENT_COLOR, justify="left", anchor="w",
        ).pack(anchor="w", padx=2, pady=1)

    def _pick_card(self) -> None:
        self._picked = True
        card = self._choices[self._selected]
        self.game.deck_cards.append(card)
        self._render()

    def handle_key(self, key: str) -> None:
        if self._picked:
            if key == KEY_CONFIRM or key.lower() == "enter":
                self._proceed()
            return
        if key == KEY_UP:
            self._selected = max(0, self._selected - 1)
            self._render()
        elif key == KEY_DOWN:
            self._selected = min(len(self._choices) - 1, self._selected + 1)
            self._render()
        elif key == KEY_CONFIRM or key.lower() == "enter":
            self._pick_card()
        elif key == KEY_QUIT:
            self._proceed()

    def _proceed(self) -> None:
        self.game.map_row += 1
        if self.game.map_row >= 5:
            from .game_over import GameOverState
            self.game.transition_to(GameOverState(self.game, victory=True))
        else:
            from .map import MapState
            self.game.transition_to(MapState(self.game))

    def render(self) -> None:
        pass
