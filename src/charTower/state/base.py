"""Base game state"""

from abc import ABC, abstractmethod


class GameState(ABC):
    def __init__(self, game):
        self.game = game

    @abstractmethod
    def on_enter(self) -> None:
        ...

    @abstractmethod
    def on_exit(self) -> None:
        ...

    @abstractmethod
    def handle_key(self, key: str) -> None:
        ...

    @abstractmethod
    def render(self) -> None:
        ...
