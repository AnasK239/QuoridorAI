from dataclasses import dataclass, field
from enum import Enum, auto
from functools import lru_cache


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


@lru_cache(maxsize=16)
def _positions(size: int) -> tuple[Position, ...]:
    return tuple(
        Position(row, col)
        for row in range(size)
        for col in range(size)
    )


@lru_cache(maxsize=16)
def _empty_adjacency(size: int) -> tuple[tuple[int, ...], ...]:
    graph = []

    for row in range(size):
        for col in range(size):

            node = row * size + col
            neighbors = []

            if row > 0:
                neighbors.append(node - size)

            if row + 1 < size:
                neighbors.append(node + size)

            if col > 0:
                neighbors.append(node - 1)

            if col + 1 < size:
                neighbors.append(node + 1)

            graph.append(tuple(neighbors))

    return tuple(graph)


@lru_cache(maxsize=4096)
def _board_adjacency(
    size: int,
    walls: frozenset[Wall]
) -> tuple[tuple[int, ...], ...]:

    graph = list(_empty_adjacency(size))

    def disconnect(a: int, b: int) -> None:
        graph[a] = tuple(n for n in graph[a] if n != b)
        graph[b] = tuple(n for n in graph[b] if n != a)

    for wall in walls:

        row = wall.anchor.row
        col = wall.anchor.col

        node = row * size + col

        if wall.orientation == Orientation.HORIZONTAL:

            disconnect(node, node + size)
            disconnect(node + 1, node + 1 + size)

        else:

            disconnect(node, node + 1)
            disconnect(node + size, node + size + 1)

    return tuple(graph)


@dataclass
class Board:
    size: int = 9
    walls: set[Wall] = field(default_factory=set)

    def get_adjacency(self) -> tuple[tuple[int, ...], ...]:
        return _board_adjacency(
            self.size,
            frozenset(self.walls)
        )

    def get_neighbors(self, position: Position) -> list[Position]:

        node = position.row * self.size + position.col

        positions = _positions(self.size)
        adjacency = self.get_adjacency()

        return [
            positions[neighbor]
            for neighbor in adjacency[node]
        ]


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

    def clone(self) -> "GameState":

        return GameState(
            board=Board(
                size=self.board.size,
                walls=set(self.board.walls),
            ),
            pawns=(
                Pawn(
                    self.pawns[0].position,
                    self.pawns[0].remaining_walls,
                    self.pawns[0].goal_row
                ),
                Pawn(
                    self.pawns[1].position,
                    self.pawns[1].remaining_walls,
                    self.pawns[1].goal_row
                ),
            ),
            current_player=self.current_player,
        )


@dataclass(frozen=True)
class MoveAction:
    destination: Position


@dataclass(frozen=True)
class PlaceWallAction:
    wall: Wall


Action = MoveAction | PlaceWallAction