"""战后奖励"""

import random

from charTower.state.base import GameState
from charTower.models.card import CardInstance


class RewardState(GameState):
    def enter(self) -> None:
        from charTower.data.cards import CARD_POOL_ALL
        pool = [c for c in CARD_POOL_ALL if c.name not in ("斩", "防", "冲")]
        chosen = random.sample(pool, min(3, len(pool)))
        self._choices = [CardInstance(c) for c in chosen]

        parts = [f"选牌 | 金:{self.game.player.gold} |"]
        for i, c in enumerate(self._choices):
            parts.append(f"[{i + 1}]{c.data.name}({c.effective_cost()})")
        parts.append("| [1-3]选 [Esc]退")
        self.game.window.set_text("  ".join(parts))

    def handle_key(self, key: str) -> None:
        k = key.lower()
        if k == "escape":
            self.game.window._on_close()
        elif k.isdigit():
            idx = 9 if k == "0" else int(k) - 1
            if 0 <= idx < len(self._choices):
                self.game._deck.add_to_discard(CardInstance(self._choices[idx].data))
                self._go_map()

    def _go_map(self):
        self.game._current_layer = min(
            self.game._current_layer + 1, len(self.game._map_layers) - 1)
        self.game.transition_to("map")
