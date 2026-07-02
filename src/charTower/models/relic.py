"""Relic model"""

from dataclasses import dataclass


@dataclass
class RelicDef:
    name: str
    desc: str
    trigger: str
    effect_value: int = 0


class RelicInstance:
    def __init__(self, defn: RelicDef):
        self.defn = defn

    @property
    def name(self) -> str:
        return self.defn.name

    @property
    def desc(self) -> str:
        return self.defn.desc

    @property
    def trigger(self) -> str:
        return self.defn.trigger

    @property
    def effect_value(self) -> int:
        return self.defn.effect_value
