"""Map UI - compact text"""

import customtkinter as ctk
from ..config import (
    FONT_FAMILY, FONT_SIZE, TRANSPARENT_COLOR,
    COLOR_TEXT,
)
from ..data.map_layouts import MAP_ROWS


class MapView:
    def __init__(self, parent: ctk.CTkFrame):
        self.parent = parent
        self._cursor_row = 1
        self._cursor_col = 0
        self._current_row = 0

        self.label = ctk.CTkLabel(
            parent, text="", font=(FONT_FAMILY, FONT_SIZE),
            text_color=COLOR_TEXT, fg_color=TRANSPARENT_COLOR,
            justify="left", anchor="w",
        )
        self.label.pack(anchor="w", padx=2, pady=1)

    def render(self) -> None:
        lines = []
        for row_idx, nodes in enumerate(MAP_ROWS):
            parts = []
            for col_idx, node in enumerate(nodes):
                text = node.label
                if row_idx == self._cursor_row and col_idx == self._cursor_col:
                    text = f"[{text}]"
                parts.append(text)
            lines.append(" ".join(parts))
        lines.append("[Up/Down/L/R]选择 [Enter]确认")
        self.label.configure(text="\n".join(lines))

    def move_cursor(self, dx: int, dy: int) -> None:
        target_row = self._current_row + 1
        nr = self._cursor_row + dy
        nc = self._cursor_col + dx
        if nr != target_row:
            return
        if nc < 0 or nc >= len(MAP_ROWS[nr]):
            return
        self._cursor_row = nr
        self._cursor_col = nc
        self.render()

    @property
    def cursor_row(self) -> int:
        return self._cursor_row

    @property
    def cursor_col(self) -> int:
        return self._cursor_col

    def selected_node(self):
        r, c = self._cursor_row, self._cursor_col
        if r < len(MAP_ROWS) and c < len(MAP_ROWS[r]):
            return MAP_ROWS[r][c]
        return None

    def set_position(self, current_row: int) -> None:
        self._current_row = current_row
        self._cursor_row = min(current_row + 1, len(MAP_ROWS) - 1)
        self._cursor_col = 0
        self.render()

    @property
    def current_row(self) -> int:
        return self._current_row

