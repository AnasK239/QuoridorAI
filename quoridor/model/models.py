from dataclasses import dataclass, field
from enum import Enum, auto


class Orientation(Enum):
    HORIZONTAL = auto()
    VERTICAL = auto()


@dataclass(frozen=True)
class Position:
    row: int
    col: int


@dataclass(frozen=True)
class Wall:
    anchor: Position
    orientation: Orientation


@dataclass
class Board:
    size: int = 9
    walls: set[Wall] = field(default_factory=set)


@dataclass
class Pawn:
    position: Position
    remaining_walls: int
    goal_row: int


@dataclass
class GameState:
    board: Board
    pawns: tuple[Pawn, Pawn]
    current_player: int = 0


@dataclass(frozen=True)
class MoveAction:
    destination: Position


@dataclass(frozen=True)
class PlaceWallAction:
    wall: Wall


Action = MoveAction | PlaceWallAction