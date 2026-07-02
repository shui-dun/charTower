"""Map definition: 5-row DAG"""

from dataclasses import dataclass


@dataclass
class MapNode:
    node_id: str
    node_type: str
    label: str = ""
    enemy_key: str | None = None


MAP_ROWS: list[list[MapNode]] = [
    [MapNode("start", "start", "始")],
    [
        MapNode("b1", "battle", "战", "史莱姆"),
        MapNode("b2", "battle", "战", "骷髅"),
    ],
    [
        MapNode("c1", "campfire", "营"),
        MapNode("b3", "battle", "战", "盗贼"),
    ],
    [
        MapNode("b4", "battle", "战", "石像"),
    ],
    [
        MapNode("boss", "boss", "王", "炎魔"),
    ],
]

CONNECTIONS: dict[str, list[str]] = {
    "start": ["b1", "b2"],
    "b1": ["c1", "b3"],
    "b2": ["c1", "b3"],
    "c1": ["b4"],
    "b3": ["b4"],
    "b4": ["boss"],
}
