"""地图视图 — 黑字透明底，紧凑"""

import customtkinter as ctk

from charTower.config import (
    FONT_SIZE, FONT_SMALL, FONT_TINY, TRANSPARENT_COLOR,
    COLOR_TEXT, COLOR_DIM,
    COLOR_ATTACK, COLOR_SKILL, COLOR_POWER, COLOR_ACCENT,
)
from charTower.data.map_layouts import MapLayer, NodeType
from charTower.ui.widgets import txt

LH = round(FONT_SIZE * 1.25)


class MapView(ctk.CTkFrame):
    NODE_COLORS = {
        NodeType.START: COLOR_POWER,
        NodeType.BATTLE: COLOR_ATTACK,
        NodeType.CAMPFIRE: COLOR_SKILL,
        NodeType.BOSS: COLOR_ACCENT,
    }
    NODE_LABELS = {
        NodeType.START: "起",
        NodeType.BATTLE: "战",
        NodeType.CAMPFIRE: "火",
        NodeType.BOSS: "王",
    }

    def __init__(self, parent):
        super().__init__(parent, fg_color=TRANSPARENT_COLOR)
        self._node_labels: dict[str, ctk.CTkLabel] = {}

        self.title_label = txt(self, "", size=FONT_SIZE)
        self.title_label.place(relx=0.5, rely=0.02, anchor="center")

        self.map_frame = ctk.CTkFrame(self, fg_color=TRANSPARENT_COLOR)
        self.map_frame.place(relx=0.02, rely=0.08, relwidth=0.96, relheight=0.82)

        self.help_bar = txt(
            self, "[↑↓←→]移 [Enter]确 [Esc]退",
            color=COLOR_DIM, size=FONT_TINY,
        )
        self.help_bar.place(relx=0.02, rely=0.93)

    def render_layers(self, layers: list[MapLayer], current_layer: int,
                      player_pos: str):
        for w in self.map_frame.winfo_children():
            w.destroy()
        self._node_labels.clear()

        layer_count = len(layers)
        frame_h = 90
        frame_w = 400

        for layer_idx, layer in enumerate(layers):
            y_pos = int(layer_idx / max(layer_count - 1, 1) * (frame_h - LH))

            for node in layer.nodes:
                x_pos = 10 + int((node.x + 0.5) * (frame_w - 20) / 3)
                color = self.NODE_COLORS.get(node.node_type, COLOR_TEXT)
                label_text = self.NODE_LABELS.get(node.node_type, "?")

                prefix = ">" if layer_idx == current_layer else ("·" if layer_idx < current_layer else " ")
                lbl = txt(self.map_frame, f"{prefix}{label_text}", color=color, size=FONT_SIZE)
                lbl.place(x=x_pos, y=y_pos)
                self._node_labels[node.node_id] = lbl

    def set_selected(self, node_id: str):
        pass

    def set_layer_title(self, layer_idx: int):
        self.title_label.configure(text=f"— 第 {layer_idx + 1} 层 —")
