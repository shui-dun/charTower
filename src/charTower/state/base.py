"""GameState 抽象基类"""

from abc import ABC, abstractmethod


class GameState(ABC):
    """游戏状态基类"""

    def __init__(self, game):
        self.game = game

    @abstractmethod
    def enter(self) -> None:
        """进入此状态时调用"""

    @abstractmethod
    def handle_key(self, key: str) -> None:
        """处理键盘输入"""

    def update(self) -> None:
        """每帧更新（可选）"""
        pass

    def exit(self) -> None:
        """离开此状态时调用"""
        pass
