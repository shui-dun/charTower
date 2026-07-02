"""Combat state"""

import random
from ..models.card import CardInstance, Deck, CardType
from ..models.effect import EffectResolver
from ..models.enemy import EnemyInstance, EnemyTemplate
from .base import GameState
from ..ui.combat_view import CombatView
from ..config import PLAY_KEYS, KEY_END_TURN, KEY_DETAIL, KEY_QUIT, PLAYER_START_ENERGY


class CombatState(GameState):
    def __init__(self, game, enemy_template: EnemyTemplate):
        super().__init__(game)
        self.enemy_template = enemy_template
        self.enemy: EnemyInstance | None = None
        self.deck: Deck | None = None
        self.energy = 0
        self.view: CombatView | None = None
        self._log = ""
        self._echo_charges = 0
        self._str_per_turn = 0
        self._draw_bonus = 0

    def on_enter(self) -> None:
        for w in self.game.main_frame.winfo_children():
            w.destroy()

        self.view = CombatView(self.game.main_frame)
        self.enemy = EnemyInstance(self.enemy_template)

        cards = []
        for c in self.game.deck_cards:
            nc = CardInstance(c.data)
            nc.upgraded = c.upgraded
            cards.append(nc)
        self.deck = Deck(cards)
        self.deck.setup_combat()

        extra_energy = 0
        for r in self.game.player.relics:
            if r.trigger == "on_combat_start":
                extra_energy += r.effect_value

        self._echo_charges = self.game.player.get_power_value("回")
        self._str_per_turn = self.game.player.get_power_value("暴")
        self._draw_bonus = self.game.player.get_power_value("势")

        self._start_player_turn(extra_energy)

    def on_exit(self) -> None:
        pass

    def _start_player_turn(self, extra_energy: int = 0) -> None:
        self.game.player.start_turn()
        self.energy = PLAYER_START_ENERGY + extra_energy

        if self._str_per_turn > 0:
            self.game.player.statuses.apply("力", self._str_per_turn)
            self._log = f"+{self._str_per_turn}力"

        draw_amount = 5 + self._draw_bonus
        self.deck.draw(draw_amount)

        if self.game.player.has_power("回"):
            c = self.game.player.get_power_value("回")
            self._echo_charges = c if c > 0 else 1

        if self.enemy and self.enemy.current_intent is None:
            self.enemy.choose_intent()

        self.render()

    def _play_card(self, hand_index: int) -> None:
        if not self.deck or hand_index >= len(self.deck.hand):
            return
        card = self.deck.hand[hand_index]
        if card.cost > self.energy:
            return

        self.energy -= card.cost

        times = 1
        if self._echo_charges > 0 and card.card_type != CardType.POWER:
            times = 2
            self._echo_charges -= 1

        resolver = EffectResolver(self)
        logs = []
        for _ in range(times):
            log = resolver.resolve(card.effects, source_is_player=True)
            if log:
                logs.append(log)

        if card.card_type == CardType.POWER:
            self._apply_power_card(card)

        self.deck.play_card(hand_index)
        self._log = " ".join(logs) if logs else card.name

        if self.enemy and not self.enemy.alive:
            self._on_victory()
            return

        self.render()

    def _apply_power_card(self, card: CardInstance) -> None:
        if card.name == "暴":
            val = 2 if card.upgraded else 1
            self.game.player.powers.append({
                "name": "暴", "trigger": "on_turn_start",
                "effect": lambda p: p.statuses.apply("力", val),
            })
            self._str_per_turn += val
        elif card.name == "势":
            val = 2 if card.upgraded else 1
            self.game.player.powers.append({
                "name": "势", "trigger": "on_turn_start",
                "effect": lambda p: None,
            })
            self._draw_bonus += val
        elif card.name == "回":
            val = 2 if card.upgraded else 1
            self.game.player.powers.append({
                "name": "回", "trigger": "on_turn_start",
                "effect": lambda p: None,
            })
            self._echo_charges += val

    def _end_player_turn(self) -> None:
        if not self.deck:
            return
        self.deck.discard_hand()
        self.game.player.end_turn()
        self._log = ""
        self.render()
        self.game.main_frame.after(500, self._enemy_turn)

    def _enemy_turn(self) -> None:
        if not self.enemy:
            return
        self.enemy.start_turn()

        resolver = EffectResolver(self)
        logs = []
        if self.enemy.current_intent:
            log = resolver.resolve(self.enemy.current_intent.effects, source_is_player=False)
            if log:
                logs.append(log)

        self._log = f"{self.enemy.name}: " + " ".join(logs)

        if not self.game.player.alive:
            from .game_over import GameOverState
            self.game.transition_to(GameOverState(self.game, victory=False))
            return

        self.enemy.choose_intent()
        self.enemy.end_turn()
        self.render()
        self.game.main_frame.after(400, self._start_player_turn)

    def current_enemy(self) -> EnemyInstance | None:
        return self.enemy

    def _on_victory(self) -> None:
        for r in self.game.player.relics:
            if r.trigger == "on_combat_end":
                self.game.player.heal(r.effect_value)

        gold_reward = random.randint(10, 20)
        if self.enemy_template.name == "炎魔":
            gold_reward = 50
        self.game.player.gold += gold_reward
        self.game.pending_gold = gold_reward

        from .reward import RewardState
        is_boss = self.enemy_template.name == "炎魔"
        self.game.transition_to(RewardState(self.game, is_boss=is_boss))

    def handle_key(self, key: str) -> None:
        key_lower = key.lower()

        if key in PLAY_KEYS:
            idx = PLAY_KEYS.index(key)
            self._play_card(idx)
        elif key_lower == KEY_END_TURN:
            self._end_player_turn()
        elif key_lower == KEY_DETAIL:
            if self.view:
                self.view.toggle_detail()
                self.render()
        elif key == KEY_QUIT:
            self.game.quit_game()

    def render(self) -> None:
        if not self.view or not self.enemy or not self.deck:
            return
        self.view.update(
            self.enemy, self.game.player, self.energy,
            self.deck, self._log,
        )
