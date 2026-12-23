from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto

from quoridor.model.models import Action, GameState, Position, Wall

StateKey = tuple[int, int, Position, int, Position, int, frozenset[Wall]]


class TTFlag(Enum):
    EXACT = auto()
    LOWERBOUND = auto()
    UPPERBOUND = auto()


@dataclass(slots=True)
class TTEntry:
    depth: int
    value: float
    flag: TTFlag
    best_move: Action | None


def make_state_key(state: GameState, player_id: int) -> StateKey:
    p0, p1 = state.pawns
    return (
        player_id,
        state.current_player,
        p0.position,
        p0.remaining_walls,
        p1.position,
        p1.remaining_walls,
        frozenset(state.board.walls),
    )


class TranspositionTable:
    def __init__(self, max_size: int = 200_000) -> None:
        self.max_size = max_size
        self._table: dict[StateKey, TTEntry] = {}

    def get(self, key: StateKey) -> TTEntry | None:
        return self._table.get(key)

    def store(
        self,
        key: StateKey,
        depth: int,
        value: float,
        flag: TTFlag,
        best_move: Action | None,
    ) -> None:
        existing = self._table.get(key)
        if existing is not None and existing.depth > depth:
            return

        if existing is None and len(self._table) >= self.max_size:
            self._table.clear()

        self._table[key] = TTEntry(
            depth=depth,
            value=value,
            flag=flag,
            best_move=best_move,
        )

    def clear(self) -> None:
        self._table.clear()

    def __len__(self) -> int:
        return len(self._table)
