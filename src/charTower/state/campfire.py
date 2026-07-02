"""火堆"""

from charTower.state.base import GameState


class CampfireState(GameState):
    def enter(self) -> None:
        p = self.game.player
        self.game.window.set_text(
            f"火堆  HP:{p.hp}/{p.max_hp}  金:{p.gold}"
            f"  |  [R] 休息 (回复30%HP)  |  [U] 升级一张牌  |  [Esc] 退出"
        )

    def handle_key(self, key: str) -> None:
        k = key.lower()
        if k == "escape":
            self.game.window._on_close()
        elif k == "r":
            self.game.player.heal(int(self.game.player.max_hp * 0.3))
            self._go_map()
        elif k == "u":
            deck = self.game._deck
            for c in deck.draw_pile + deck.hand + deck.discard_pile:
                if not c.upgraded:
                    c.upgrade()
                    break
            self._go_map()

    def _go_map(self):
        self.game._current_layer = min(
            self.game._current_layer + 1, len(self.game._map_layers) - 1)
        self.game.transition_to("map")
