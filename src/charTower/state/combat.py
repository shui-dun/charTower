"""战斗核心 — 单行显示，逻辑不变"""

import random

from charTower.models.card import CardInstance, Deck, CardType, CardKeyword
from charTower.models.enemy import EnemyInstance, IntentType
from charTower.models.player import PlayerStats
from charTower.models.status import StatusDefinition, StatusType
from charTower.models.relic import RelicInstance
from charTower.data.cards import STARTER_DECK
from charTower.state.base import GameState


class CombatState(GameState):
    def enter(self) -> None:
        et = self.game._pending_enemy
        self._enemy = EnemyInstance(et)

        if not hasattr(self.game, '_deck') or self.game._deck is None:
            self.game._deck = Deck()
            for cd, count in STARTER_DECK:
                for _ in range(count):
                    self.game._deck.add_to_draw(CardInstance(cd))
            self.game._deck.shuffle()

        self._deck = self.game._deck
        self._deck.resolve_innate()
        self._deck.draw(5)
        self._enemy.determine_intent()

        # 遗物：战斗开始
        for relic in self.game.relics:
            if relic.definition.effect_type == "start_of_combat_strength":
                sd = StatusDefinition("力", StatusType.PERMANENT, "每层+1攻击伤害")
                self.game.player.add_status(sd, relic.definition.effect_value)

        self._player_turn = True
        self._played_this_turn = 0
        self._message = "你的回合"
        self._show_help = False
        self._refresh()

    def _refresh(self):
        """构建单行显示字符串"""
        p = self.game.player
        e = self._enemy

        # 敌人部分
        parts = [f"{e.template.name} HP:{e.hp}/{e.max_hp}"]
        if e.block > 0:
            parts.append(f"挡{e.block}")
        for inst in e._statuses.values():
            if inst.stacks > 0:
                parts.append(f"[{inst.definition.name}{inst.stacks}]")
        intent = e.current_intent.display() if e.current_intent else "?"
        parts.append(f">>{intent}")

        # 玩家部分
        parts.append("|")
        parts.append(f"HP:{p.hp}/{p.max_hp}")
        if p.get_block() > 0:
            parts.append(f"挡{p.get_block()}")
        parts.append(f"能:{p.energy}/{p.max_energy} 金:{p.gold}")
        for inst in p.get_all_statuses():
            if inst.stacks > 0:
                parts.append(f"[{inst.definition.name}{inst.stacks}]")

        # 手牌
        parts.append("|")
        if self._deck.hand:
            card_strs = []
            for i, c in enumerate(self._deck.hand):
                key = str(i + 1) if i < 9 else "0"
                card_strs.append(f"{key}.{c.data.name}({c.effective_cost()})")
            parts.append(" ".join(card_strs))
        else:
            parts.append("-")

        # 堆信息
        parts.append(f"| 抽{len(self._deck.draw_pile)} 弃{len(self._deck.discard_pile)}")

        # 消息 + 帮助
        parts.append(f"| <{self._message}>")
        self._message = ""

        if self._show_help:
            parts.append("| [1-0]牌 [E]结束 [C]详情 [H]帮助 [Esc]退")
        else:
            parts.append("| [E]结束 [H]帮助")

        self.game.window.set_text("  ".join(parts))

    def handle_key(self, key: str) -> None:
        k = key.lower()

        if k == "escape":
            self.game.window._on_close()
            return

        if k == "h":
            self._show_help = not self._show_help
            self._refresh()
            return

        if not self._player_turn:
            return

        if k == "e":
            self._end_player_turn()
            return

        if k.isdigit():
            idx = 9 if k == "0" else int(k) - 1
            self._play_card_at(idx)

    def _play_card_at(self, idx: int):
        if idx < 0 or idx >= len(self._deck.hand):
            return

        card = self._deck.hand[idx]
        cost = card.effective_cost()

        if not self.game.player.spend_energy(cost):
            self._message = "能量不足"
            self._refresh()
            return

        self._deck.play_card(card)
        effects = card.get_effects()
        player = self.game.player
        enemy = self._enemy

        should_double = (
            self._played_this_turn == 0
            and player.has_status("回")
            and card.data.card_type != CardType.POWER
        )

        for _ in range(2 if should_double else 1):
            for eff in effects:
                self._apply(eff, player, enemy)

        self._played_this_turn += 1

        if not enemy.is_alive():
            self._on_victory()
            return

        self._refresh()

    def _apply(self, eff: dict, player: PlayerStats, enemy: EnemyInstance):
        t = eff["type"]
        v = eff["value"]

        if t == "damage":
            dmg = v + player.get_strength()
            if player.has_status("弱"):
                dmg = int(dmg * 0.75)
            if enemy.has_status("易"):
                dmg = int(dmg * 1.5)
            enemy.take_damage(dmg)
            self._message = f"{dmg}伤害"

        elif t == "block":
            bd = StatusDefinition("挡", StatusType.TRANSIENT, "抵消伤害")
            player.add_status(bd, v + player.get_dexterity())

        elif t == "heal":
            healed = player.heal(v)
            self._message = f"回复{healed}"

        elif t == "strength":
            player.add_status(StatusDefinition("力", StatusType.PERMANENT, "+攻"), v)

        elif t == "dexterity":
            player.add_status(StatusDefinition("敏", StatusType.PERMANENT, "+挡"), v)

        elif t == "vulnerable":
            enemy.add_status(StatusDefinition("易", StatusType.DEBUFF, "受伤+50%"), v)

        elif t == "weak":
            enemy.add_status(StatusDefinition("弱", StatusType.DEBUFF, "伤害-25%"), v)

        elif t == "draw":
            self._deck.draw(v)

        elif t == "lose_hp":
            player.take_damage(v)

        elif t == "conditional_damage":
            if eff.get("condition") == "half_hp" and enemy.hp <= enemy.max_hp // 2:
                dmg = v + player.get_strength()
                if player.has_status("弱"):
                    dmg = int(dmg * 0.75)
                if enemy.has_status("易"):
                    dmg = int(dmg * 1.5)
                enemy.take_damage(dmg)
                self._message = f"残血{dmg}"

        elif t == "strength_per_turn":
            player.add_status(StatusDefinition("暴", StatusType.PERMANENT, "每回合+力"), v)

        elif t == "draw_per_turn":
            player.add_status(StatusDefinition("势", StatusType.PERMANENT, "每回合+抽"), v)

        elif t == "double_first":
            player.add_status(StatusDefinition("回", StatusType.PERMANENT, "首牌打两次"), v)

    def _end_player_turn(self):
        self._deck.resolve_ethereal()
        self._deck.discard_hand()
        self._player_turn = False
        self._played_this_turn = 0

        self._enemy.execute_intent(self.game.player)
        self._enemy.determine_intent()

        self._refresh()

        if not self.game.player.is_alive():
            self._on_defeat()
            return

        if not self._enemy.is_alive():
            self._on_victory()
            return

        # 状态衰减
        self.game.player.tick_statuses()
        self.game.player.remove_expired_statuses()
        self._enemy.tick_statuses()

        self._start_turn()

    def _start_turn(self):
        self._player_turn = True
        player = self.game.player

        player.clear_blocks()
        player.refill_energy()

        # 暴：每回合+力量
        if player.has_status("暴"):
            player.add_status(
                StatusDefinition("力", StatusType.PERMANENT, "+攻"),
                player.get_status_stacks("暴"))

        # 抽牌 + 势加成
        draw_n = 5
        if player.has_status("势"):
            draw_n += player.get_status_stacks("势")
        self._deck.draw(draw_n)

        # 遗物：乐花
        for relic in self.game.relics:
            if relic.definition.effect_type == "every_n_turns":
                relic.decrement_counter()
                if relic.is_ready():
                    player.energy = min(player.max_energy, player.energy + relic.definition.effect_value)
                    relic.reset_counter()

        self._message = "你的回合"
        self._refresh()

    def _on_victory(self):
        self._message = "胜利!"
        for relic in self.game.relics:
            if relic.definition.effect_type == "end_of_combat_heal":
                self.game.player.heal(relic.definition.effect_value)

        gold = random.randint(30, 50) if self._enemy.template.is_boss else random.randint(10, 25)
        self.game.player.add_gold(gold)

        from charTower.data.relics import ALL_RELICS
        if random.random() < 0.4:
            rd = random.choice(ALL_RELICS)
            if not any(r.definition.relic_id == rd.relic_id for r in self.game.relics):
                self.game.relics.append(RelicInstance(rd))

        self._refresh()
        if self._enemy.template.is_boss:
            self.game.transition_to("game_over")
        else:
            self.game.transition_to("reward")

    def _on_defeat(self):
        self._message = "败北"
        self._refresh()
        self.game.transition_to("game_over")
