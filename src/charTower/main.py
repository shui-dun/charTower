"""Game 类：窗口、状态机、键盘分发、入口函数"""

from charTower.config import STARTING_HP
from charTower.models.player import PlayerStats
from charTower.models.relic import RelicInstance
from charTower.ui.window import GameWindow


class Game:
    """游戏主控制器"""

    def __init__(self):
        self.window = GameWindow()
        self.player = PlayerStats(max_hp=STARTING_HP)
        self.relics: list[RelicInstance] = []
        self._states: dict[str, object] = {}
        self._current_state: object | None = None
        self._state_name: str = ""

        # 游戏状态数据
        self._deck = None
        self._map_layers = None
        self._current_layer = 0
        self._player_pos = "start"
        self._pending_enemy = None

        self._register_states()
        self._bind_keys()

    def _register_states(self) -> None:
        """注册所有游戏状态（懒加载）"""
        self._state_classes = {
            "menu": "charTower.state.menu.MenuState",
            "map": "charTower.state.map.MapState",
            "combat": "charTower.state.combat.CombatState",
            "campfire": "charTower.state.campfire.CampfireState",
            "reward": "charTower.state.reward.RewardState",
            "game_over": "charTower.state.game_over.GameOverState",
        }

    def _get_state(self, name: str):
        """懒加载获取状态实例"""
        if name not in self._states:
            class_path = self._state_classes[name]
            module_path, class_name = class_path.rsplit(".", 1)
            import importlib
            mod = importlib.import_module(module_path)
            cls = getattr(mod, class_name)
            self._states[name] = cls(self)
        return self._states[name]

    def _bind_keys(self) -> None:
        """绑定键盘事件"""
        self.window.bind("<KeyPress>", self._on_key)

    def _on_key(self, event) -> None:
        """键盘事件分发"""
        if self._current_state:
            self._current_state.handle_key(event.keysym)

    def transition_to(self, state_name: str) -> None:
        """切换状态"""
        if self._current_state:
            self._current_state.exit()

        if state_name not in self._state_classes:
            return

        self._state_name = state_name
        self._current_state = self._get_state(state_name)
        self._current_state.enter()

    def start_new_game(self) -> None:
        """开始新游戏"""
        self.player = PlayerStats(max_hp=STARTING_HP)
        self.relics = []
        self._deck = None
        self._map_layers = None
        self._current_layer = 0
        self._player_pos = "start"
        self._pending_enemy = None

    def run(self) -> None:
        """启动游戏"""
        self.transition_to("menu")
        self.window.mainloop()

    def quit(self) -> None:
        """退出游戏（保存窗口位置）"""
        self.window._on_close()
