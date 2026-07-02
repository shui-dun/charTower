"""结算画面"""

from charTower.state.base import GameState


class GameOverState(GameState):
    def enter(self) -> None:
        p = self.game.player
        title = "通关!" if p.is_alive() else "败北"
        self.game.window.set_text(
            f"{title}  HP:{p.hp}/{p.max_hp}  金:{p.gold}"
            f"  遗物:{len(self.game.relics)}  |  [空格] 重新开始  |  [Esc] 退出"
        )

    def handle_key(self, key: str) -> None:
        k = key.lower()
        if k == "escape":
            self.game.window._on_close()
        elif k == "space":
            self.game.start_new_game()
            self.game.transition_to("menu")
