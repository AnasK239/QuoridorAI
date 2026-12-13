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

    def get_neighbors(self, position: Position) -> list[Position]:
        neighbors = []
        for d_row, d_col in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            row = position.row + d_row
            col = position.col + d_col

            # Bounrdary check
            if not (0 <= row < self.size and 0 <= col < self.size):
                continue

            # Wall check
            if d_row != 0:
                row_min = min(position.row, row)
                if (Wall(Position(row_min, col), Orientation.HORIZONTAL) in self.walls or
                     Wall(Position(row_min, col-1), Orientation.HORIZONTAL) in self.walls):
                    continue

            elif d_col != 0:
                col_min = min(position.col, col)
                if (Wall(Position(row, col_min), Orientation.VERTICAL) in self.walls or
                     Wall(Position(row-1, col_min), Orientation.VERTICAL) in self.walls):
                    continue
            

            neighbors.append(Position(row, col))

        return neighbors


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