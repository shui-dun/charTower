"""5 层有向无环地图布局"""

from dataclasses import dataclass, field
from enum import Enum, auto


class NodeType(Enum):
    BATTLE = auto()
    CAMPFIRE = auto()
    BOSS = auto()
    START = auto()


@dataclass
class MapNode:
    node_id: str
    node_type: NodeType
    x: int
    y: int
    connections: list[str] = field(default_factory=list)


@dataclass
class MapLayer:
    layer_index: int
    nodes: list[MapNode]


def generate_map() -> list[MapLayer]:
    """
    生成5层地图：
    起点 → 2场战斗 → 火堆/战斗 → 战斗 → Boss
    """
    layers = [
        MapLayer(0, [
            MapNode("start", NodeType.START, 1, 0, connections=["b1_1", "b1_2"]),
        ]),
        MapLayer(1, [
            MapNode("b1_1", NodeType.BATTLE, 0, 1, connections=["b2_1", "b2_2"]),
            MapNode("b1_2", NodeType.BATTLE, 2, 1, connections=["b2_2", "b2_3"]),
        ]),
        MapLayer(2, [
            MapNode("b2_1", NodeType.BATTLE, 0, 2, connections=["b3_1"]),
            MapNode("b2_2", NodeType.CAMPFIRE, 1, 2, connections=["b3_1", "b3_2"]),
            MapNode("b2_3", NodeType.BATTLE, 2, 2, connections=["b3_2"]),
        ]),
        MapLayer(3, [
            MapNode("b3_1", NodeType.BATTLE, 0, 3, connections=["boss"]),
            MapNode("b3_2", NodeType.CAMPFIRE, 2, 3, connections=["boss"]),
        ]),
        MapLayer(4, [
            MapNode("boss", NodeType.BOSS, 1, 4, connections=[]),
        ]),
    ]
    return layers
