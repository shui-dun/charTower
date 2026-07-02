"""Game orchestrator and entry point"""

from .data.cards import CARD_BY_NAME
from .config import INITIAL_DECK
from .models.card import CardInstance
from .models.player import Player
from .state.base import GameState
from .ui.window import GameWindow


class Game:
    def __init__(self):
        self.window = GameWindow()
        self.state: GameState | None = None
        self.player = Player()
        self.deck_cards: list[CardInstance] = []
        self.relics: list = []
        self.map_row = 0
        self.pending_gold = 0

        self.window.bind_all("<KeyPress>", self._on_key)

        from .state.menu import MenuState
        self.transition_to(MenuState(self))

    @property
    def main_frame(self):
        return self.window.main_frame

    def quit_game(self) -> None:
        self.window.destroy()

    def new_run(self) -> None:
        self.player = Player()
        self.deck_cards = [CardInstance(CARD_BY_NAME[name]) for name in INITIAL_DECK]
        self.player.relics = []
        self.player.powers = []
        self.map_row = 0
        self.pending_gold = 0

    def _on_key(self, event) -> None:
        if self.state:
            key = event.keysym
            char = event.char
            if char and char.strip():
                self.state.handle_key(char)
            else:
                self.state.handle_key(key)

    def transition_to(self, new_state: GameState) -> None:
        if self.state:
            self.state.on_exit()
        self.state = new_state
        self.state.on_enter()
        self.state.render()

    def run(self) -> None:
        self.window.mainloop()


def main():
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
