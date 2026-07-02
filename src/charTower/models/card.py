"""卡牌系统：卡牌模板、卡牌实例、牌堆管理"""

import random
from dataclasses import dataclass, field
from enum import Enum, auto


class CardType(Enum):
    ATTACK = auto()
    SKILL = auto()
    POWER = auto()


class CardRarity(Enum):
    COMMON = auto()
    UNCOMMON = auto()
    RARE = auto()


class CardKeyword(Enum):
    ETHEREAL = auto()  # 虚无：回合结束时若仍在手牌则消耗
    INNATE = auto()    # 固有：开局直接放入手牌
    EXHAUST = auto()   # 消耗：使用后进入消耗堆（默认都消耗，此标签仅做标注）


class CardLocation(Enum):
    DRAW = auto()
    HAND = auto()
    DISCARD = auto()
    EXHAUST = auto()


@dataclass
class CardData:
    """卡牌模板定义"""
    name: str
    card_type: CardType
    cost: int
    rarity: CardRarity
    effects: list[dict]
    keywords: list[CardKeyword] = field(default_factory=list)
    upgraded_cost: int | None = None
    upgraded_effects: list[dict] | None = None


class CardInstance:
    """卡牌实例，追踪升级状态和位置"""

    def __init__(
        self,
        data: CardData,
        upgraded: bool = False,
        location: CardLocation = CardLocation.DRAW,
    ):
        self.data = data
        self.upgraded = upgraded
        self.location = location

    def effective_cost(self) -> int:
        if self.upgraded and self.data.upgraded_cost is not None:
            return self.data.upgraded_cost
        return self.data.cost

    def get_effects(self) -> list[dict]:
        if self.upgraded and self.data.upgraded_effects is not None:
            return self.data.upgraded_effects
        return self.data.effects

    def upgrade(self) -> None:
        self.upgraded = True


class Deck:
    """管理四个牌堆：抽牌堆、手牌、弃牌堆、消耗堆"""

    HAND_LIMIT = 10

    def __init__(self):
        self.draw_pile: list[CardInstance] = []
        self.hand: list[CardInstance] = []
        self.discard_pile: list[CardInstance] = []
        self.exhaust_pile: list[CardInstance] = []

    def add_to_draw(self, card: CardInstance) -> None:
        card.location = CardLocation.DRAW
        self.draw_pile.append(card)

    def add_to_discard(self, card: CardInstance) -> None:
        card.location = CardLocation.DISCARD
        self.discard_pile.append(card)

    def draw(self, count: int) -> list[CardInstance]:
        """抽指定数量的牌到手牌中"""
        drawn: list[CardInstance] = []
        for _ in range(count):
            if len(self.hand) >= self.HAND_LIMIT:
                break
            card = self._pop_from_draw()
            if card is None:
                break
            card.location = CardLocation.HAND
            self.hand.append(card)
            drawn.append(card)
        return drawn

    def _pop_from_draw(self) -> CardInstance | None:
        """从抽牌堆取一张，若空则从弃牌堆洗入"""
        if not self.draw_pile:
            self._shuffle_discard_into_draw()
        if not self.draw_pile:
            return None
        return self.draw_pile.pop()

    def _shuffle_discard_into_draw(self) -> None:
        """将弃牌堆洗入抽牌堆"""
        if not self.discard_pile:
            return
        cards = self.discard_pile[:]
        self.discard_pile.clear()
        random.shuffle(cards)
        for card in cards:
            card.location = CardLocation.DRAW
        self.draw_pile.extend(cards)

    def play_card(self, card: CardInstance) -> None:
        """打出卡牌，移入手牌进入消耗堆"""
        if card in self.hand:
            self.hand.remove(card)
        card.location = CardLocation.EXHAUST
        self.exhaust_pile.append(card)

    def discard_hand(self) -> None:
        """弃掉所有手牌"""
        for card in self.hand[:]:
            card.location = CardLocation.DISCARD
            self.discard_pile.append(card)
        self.hand.clear()

    def exhaust_card(self, card: CardInstance) -> None:
        """消耗指定卡牌"""
        if card in self.hand:
            self.hand.remove(card)
        elif card in self.draw_pile:
            self.draw_pile.remove(card)
        elif card in self.discard_pile:
            self.discard_pile.remove(card)
        card.location = CardLocation.EXHAUST
        self.exhaust_pile.append(card)

    def resolve_ethereal(self) -> None:
        """回合结束时：虚无牌从手牌中消耗"""
        ethereal_cards = [
            c for c in self.hand
            if CardKeyword.ETHEREAL in c.data.keywords
        ]
        for card in ethereal_cards:
            self.exhaust_card(card)

    def resolve_innate(self) -> None:
        """开局时：固有牌移入手牌"""
        innate_cards = [
            c for c in self.draw_pile
            if CardKeyword.INNATE in c.data.keywords
        ]
        for card in innate_cards:
            if len(self.hand) < self.HAND_LIMIT:
                self.draw_pile.remove(card)
                card.location = CardLocation.HAND
                self.hand.append(card)

    def shuffle(self) -> None:
        """洗牌：所有牌回抽牌堆"""
        all_cards = self.draw_pile + self.hand + self.discard_pile
        self.draw_pile.clear()
        self.hand.clear()
        self.discard_pile.clear()
        random.shuffle(all_cards)
        for card in all_cards:
            card.location = CardLocation.DRAW
        self.draw_pile = all_cards
