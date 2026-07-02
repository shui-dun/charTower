"""Transparent borderless compact window"""

import customtkinter as ctk
from ..config import WINDOW_WIDTH, WINDOW_HEIGHT, TRANSPARENT_COLOR


class GameWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(".")
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+200+200")
        self.resizable(False, False)
        self.overrideredirect(True)
        self.configure(bg=TRANSPARENT_COLOR, fg_color=TRANSPARENT_COLOR)
        self.wm_attributes("-transparentcolor", TRANSPARENT_COLOR)
        self.wm_attributes("-topmost", True)

        self._drag_x = 0
        self._drag_y = 0
        self._bind_drag()

        self.bind("<FocusOut>", lambda e: self.after(100, self.focus_force))
        self.after(200, self.focus_force)

        # Main frame - also uses transparent color so its bg is invisible
        self.main_frame = ctk.CTkFrame(
            self, fg_color=TRANSPARENT_COLOR, corner_radius=0
        )
        self.main_frame.pack(fill="both", expand=True, padx=2, pady=2)

    def _bind_drag(self):
        def start_drag(event):
            self._drag_x = event.x
            self._drag_y = event.y

        def do_drag(event):
            dx = event.x - self._drag_x
            dy = event.y - self._drag_y
            x = self.winfo_x() + dx
            y = self.winfo_y() + dy
            self.geometry(f"+{x}+{y}")

        self.bind("<Button-1>", start_drag)
        self.bind("<B1-Motion>", do_drag)
