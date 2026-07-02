"""Card data model and deck management"""

import random
from dataclasses import dataclass, field
from enum import Enum, auto


class CardType(Enum):
    ATTACK = auto()
    SKILL = auto()
    POWER = auto()


class Rarity(Enum):
    COMMON = auto()
    UNCOMMON = auto()
    RARE = auto()


class PileType(Enum):
    DRAW = auto()
    HAND = auto()
    DISCARD = auto()
    EXHAUST = auto()


class CardKeyword(Enum):
    ETHEREAL = auto()
    INNATE = auto()
    EXHAUST = auto()


@dataclass
class CardData:
    name: str
    card_type: CardType
    cost: int
    rarity: Rarity
    effects: list
    desc: str = ""
    keywords: set = field(default_factory=set)
    upgraded_cost: int | None = None
    upgraded_effects: list | None = None
    upgraded_desc: str = ""


class CardInstance:
    def __init__(self, data: CardData):
        self.data = data
        self.upgraded = False
        self.pile = PileType.DRAW

    @property
    def name(self) -> str:
        return self.data.name

    @property
    def cost(self) -> int:
        if self.upgraded and self.data.upgraded_cost is not None:
            return self.data.upgraded_cost
        return self.data.cost

    @property
    def effects(self) -> list:
        if self.upgraded and self.data.upgraded_effects is not None:
            return self.data.upgraded_effects
        return self.data.effects

    @property
    def desc(self) -> str:
        if self.upgraded and self.data.upgraded_desc:
            return self.data.upgraded_desc
        return self.data.desc

    @property
    def card_type(self) -> CardType:
        return self.data.card_type

    @property
    def rarity(self) -> Rarity:
        return self.data.rarity

    @property
    def keywords(self) -> set:
        return self.data.keywords

    def has_keyword(self, kw: CardKeyword) -> bool:
        return kw in self.data.keywords


class Deck:
    def __init__(self, cards: list[CardInstance]):
        self.draw_pile: list[CardInstance] = list(cards)
        self.hand: list[CardInstance] = []
        self.discard_pile: list[CardInstance] = []
        self.exhaust_pile: list[CardInstance] = []
        for c in self.draw_pile:
            c.pile = PileType.DRAW

    def shuffle_draw(self) -> None:
        random.shuffle(self.draw_pile)

    def _refill_from_discard(self) -> None:
        if not self.draw_pile and self.discard_pile:
            self.draw_pile = self.discard_pile[:]
            self.discard_pile.clear()
            for c in self.draw_pile:
                c.pile = PileType.DRAW
            self.shuffle_draw()

    def draw(self, amount: int) -> int:
        drawn = 0
        for _ in range(amount):
            if len(self.hand) >= 10:
                break
            self._refill_from_discard()
            if not self.draw_pile:
                break
            card = self.draw_pile.pop()
            card.pile = PileType.HAND
            self.hand.append(card)
            drawn += 1
        return drawn

    def setup_combat(self) -> None:
        for c in self.draw_pile + self.hand + self.discard_pile:
            c.pile = PileType.DRAW
        self.draw_pile.extend(self.hand + self.discard_pile)
        self.hand.clear()
        self.discard_pile.clear()
        self.exhaust_pile.clear()
        self.shuffle_draw()
        innate = [c for c in self.draw_pile if c.has_keyword(CardKeyword.INNATE)]
        for c in innate:
            self.draw_pile.remove(c)
            c.pile = PileType.HAND
            self.hand.append(c)

    def play_card(self, hand_index: int) -> CardInstance | None:
        if hand_index < 0 or hand_index >= len(self.hand):
            return None
        card = self.hand.pop(hand_index)
        is_exhaust = (
            card.card_type == CardType.POWER
            or card.has_keyword(CardKeyword.EXHAUST)
        )
        if is_exhaust:
            card.pile = PileType.EXHAUST
            self.exhaust_pile.append(card)
        else:
            card.pile = PileType.DISCARD
            self.discard_pile.append(card)
        return card

    def discard_hand(self) -> None:
        for c in self.hand[:]:
            self.hand.remove(c)
            if c.has_keyword(CardKeyword.ETHEREAL):
                c.pile = PileType.EXHAUST
                self.exhaust_pile.append(c)
            else:
                c.pile = PileType.DISCARD
                self.discard_pile.append(c)

    def add_to_hand(self, card: CardInstance) -> None:
        if len(self.hand) < 10:
            card.pile = PileType.HAND
            self.hand.append(card)
