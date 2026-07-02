"""Map state"""

from ..config import (
    KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_CONFIRM, KEY_QUIT,
)
from ..data.enemies import ALL_ENEMIES
from .base import GameState
from ..ui.map_view import MapView


class MapState(GameState):
    def on_enter(self) -> None:
        for w in self.game.main_frame.winfo_children():
            w.destroy()
        self.view = MapView(self.game.main_frame)
        self.view.set_position(self.game.map_row)

    def on_exit(self) -> None:
        pass

    def handle_key(self, key: str) -> None:
        if key == KEY_UP:
            self.view.move_cursor(0, -1)
        elif key == KEY_DOWN:
            self.view.move_cursor(0, 1)
        elif key == KEY_LEFT:
            self.view.move_cursor(-1, 0)
        elif key == KEY_RIGHT:
            self.view.move_cursor(1, 0)
        elif key == KEY_CONFIRM or key.lower() == "enter":
            self._confirm()
        elif key == KEY_QUIT:
            self.game.quit_game()

    def _confirm(self) -> None:
        node = self.view.selected_node()
        if node is None:
            return

        self.game.map_row = self.view.cursor_row

        if node.node_type in ("battle", "boss"):
            from .combat import CombatState
            template = None
            for e in ALL_ENEMIES:
                if e.name == node.enemy_key:
                    template = e
                    break
            if template:
                self.game.transition_to(CombatState(self.game, template))
        elif node.node_type == "campfire":
            from .campfire import CampfireState
            self.game.transition_to(CampfireState(self.game))

    def render(self) -> None:
        pass
