"""地图选路"""

import random

from charTower.config import KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_CONFIRM
from charTower.data.map_layouts import generate_map, NodeType, MapNode
from charTower.data.enemies import NORMAL_ENEMIES, BOSS_ENEMIES
from charTower.state.base import GameState

NODE_LABEL = {NodeType.START: "起", NodeType.BATTLE: "战",
              NodeType.CAMPFIRE: "火", NodeType.BOSS: "王"}


class MapState(GameState):
    def enter(self) -> None:
        if not hasattr(self.game, '_map_layers') or self.game._map_layers is None:
            self.game._map_layers = generate_map()
            self.game._current_layer = 0
            self.game._player_pos = "start"
        self._refresh()

    def _refresh(self):
        layers = self.game._map_layers
        cur = self.game._current_layer
        layer = layers[cur]

        parts = [f"第{cur + 1}层"]
        for node in layer.nodes:
            mark = ">" if node.node_id == self.game._player_pos else ""
            parts.append(f"{mark}{NODE_LABEL[node.node_type]}")
        parts.append("| [←→]切换 [Enter]确认 [Esc]退")
        self.game.window.set_text("  ".join(parts))

    def handle_key(self, key: str) -> None:
        if key == "Escape":
            self.game.window._on_close()
            return
        if key == KEY_CONFIRM:
            self._confirm()
            return

        layers = self.game._map_layers
        layer = layers[self.game._current_layer]
        node = self._find(self.game._player_pos)
        if node is None:
            return

        if key in (KEY_LEFT, KEY_RIGHT):
            nodes = layer.nodes
            idx = nodes.index(node) if node in nodes else 0
            idx = max(0, idx - 1) if key == KEY_LEFT else min(len(nodes) - 1, idx + 1)
            self.game._player_pos = nodes[idx].node_id
            self._refresh()

    def _confirm(self):
        node = self._find(self.game._player_pos)
        if node is None:
            return
        t = node.node_type
        if t == NodeType.START:
            self._advance()
        elif t == NodeType.BATTLE:
            self.game._pending_enemy = random.choice(NORMAL_ENEMIES)
            self.game.transition_to("combat")
        elif t == NodeType.CAMPFIRE:
            self.game.transition_to("campfire")
        elif t == NodeType.BOSS:
            self.game._pending_enemy = random.choice(BOSS_ENEMIES)
            self.game.transition_to("combat")

    def _advance(self):
        layers = self.game._map_layers
        cur = self.game._current_layer
        if cur + 1 >= len(layers):
            return
        node = self._find(self.game._player_pos)
        if node and node.connections:
            nid = random.choice(node.connections)
            self.game._current_layer = cur + 1
            self.game._player_pos = nid
            self._refresh()

    def _find(self, nid: str) -> MapNode | None:
        for layer in self.game._map_layers:
            for n in layer.nodes:
                if n.node_id == nid:
                    return n
        return None
