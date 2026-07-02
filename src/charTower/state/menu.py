"""标题画面"""

from charTower.state.base import GameState


class MenuState(GameState):
    def enter(self) -> None:
        self.game.window.set_text(
            "charTower 字符之塔  |  按 [空格] 开始游戏  |  [H] 帮助  |  [Esc] 退出"
        )

    def handle_key(self, key: str) -> None:
        k = key.lower()
        if k == "space":
            self.game.start_new_game()
            self.game.transition_to("map")
        elif k == "escape":
            self.game.window._on_close()
