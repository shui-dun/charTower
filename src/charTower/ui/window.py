"""透明无边框窗口 — label 填满窗口，文字永不裁切"""

import customtkinter as ctk

from charTower.config import (
    FONT_FAMILY, FONT_SIZE, TRANSPARENT_COLOR, COLOR_TEXT,
    load_window_config, save_window_config,
)


class GameWindow(ctk.CTk):
    def __init__(self):
        super().__init__()

        cfg = load_window_config()
        self.title("Terminal")
        self.geometry(f"{cfg['width']}x{cfg['height']}+{cfg['x']}+{cfg['y']}")

        self.overrideredirect(True)
        self.configure(fg_color=TRANSPARENT_COLOR)
        self.wm_attributes("-transparentcolor", TRANSPARENT_COLOR)
        self.attributes("-topmost", True)
        self.bind("<FocusOut>", lambda _: self.focus_force())

        # 拖动
        self._dx = 0
        self._dy = 0
        self.bind("<Button-1>", self._drag_start)
        self.bind("<B1-Motion>", self._drag_move)

        # 单行 label — pack 填满窗口，文字不会裁切
        self.label = ctk.CTkLabel(
            self, text="",
            font=(FONT_FAMILY, FONT_SIZE),
            text_color=COLOR_TEXT,
            fg_color=TRANSPARENT_COLOR,
            anchor="w", justify="left",
            wraplength=cfg["width"] - 8,
        )
        self.label.pack(fill="both", expand=True, padx=4, pady=3)

        # 窗口宽度调整
        self.bind("<Control-Left>", lambda e: self._resize(-60))
        self.bind("<Control-Right>", lambda e: self._resize(60))

        # 关闭时保存
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _drag_start(self, event):
        self._dx = event.x
        self._dy = event.y

    def _drag_move(self, event):
        x = self.winfo_x() + event.x - self._dx
        y = self.winfo_y() + event.y - self._dy
        self.geometry(f"+{x}+{y}")

    def _resize(self, delta: int):
        w = max(200, self.winfo_width() + delta)
        h = self.winfo_height()
        x = self.winfo_x()
        y = self.winfo_y()
        self.geometry(f"{w}x{h}+{x}+{y}")
        self.label.configure(wraplength=w - 8)

    def set_text(self, text: str):
        self.label.configure(text=text)

    def _on_close(self):
        save_window_config(
            self.winfo_x(), self.winfo_y(),
            self.winfo_width(), self.winfo_height(),
        )
        self.destroy()
