"""配置"""

import json
from pathlib import Path

# 字号 — 全文统一
FONT_FAMILY = "Microsoft YaHei"
FONT_SIZE = 13

# 颜色 — 黑字透明底
TRANSPARENT_COLOR = "#010101"
COLOR_TEXT = "#1a1a1a"
COLOR_DIM = "#777777"
COLOR_HP = "#b33a3a"
COLOR_BLOCK = "#5a8ab5"
COLOR_ENERGY = "#8a7a3a"
COLOR_ATTACK = "#8a4a3a"
COLOR_SKILL = "#3a6a4a"
COLOR_POWER = "#5a3a6a"
COLOR_RARE = "#8a7a3a"
COLOR_UNCOMMON = "#4a6a8a"
COLOR_COMMON = "#666666"

# 键盘
KEY_END_TURN = "e"
KEY_TOGGLE_DETAIL = "c"
KEY_HELP = "h"
KEY_QUIT = "Escape"
KEY_UP = "Up"
KEY_DOWN = "Down"
KEY_LEFT = "Left"
KEY_RIGHT = "Right"
KEY_CONFIRM = "Return"
KEY_REST = "r"
KEY_UPGRADE = "u"
KEY_START = "space"

HAND_SIZE_MAX = 10
STARTING_ENERGY = 3
STARTING_HP = 70
MAP_LAYERS = 5

# 窗口位置记忆
CONFIG_DIR = Path.home() / ".chartower"
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULT_CONFIG = {"x": 200, "y": 200, "width": 560, "height": 36}


def load_window_config() -> dict:
    try:
        if CONFIG_FILE.exists():
            data = json.loads(CONFIG_FILE.read_text())
            return data
    except Exception:
        pass
    return dict(DEFAULT_CONFIG)


def save_window_config(x: int, y: int, width: int, height: int) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(
        json.dumps({"x": x, "y": y, "width": width, "height": height})
    )
