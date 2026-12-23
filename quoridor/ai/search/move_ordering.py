import threading
import time

from quoridor.algorithms.pathfinding import bfs_path
from quoridor.engine.game_rules import GameRules, walls_blocking_path
from quoridor.model.models import Action, GameState, MoveAction, Orientation, PlaceWallAction, Position, Wall


def get_candidate_actions(
    state: GameState,
    deadline: float = float("inf"),
    cancel_event: threading.Event | None = None,
) -> list[Action]:
    if GameRules.get_winner(state) is not None:
        return []

    actions: list[Action] = list(GameRules.get_legal_moves(state))
    cur_pawn = state.pawns[state.current_player]
    if cur_pawn.remaining_walls <= 0:
        return actions

    opp_pawn = state.pawns[1 - state.current_player]
    size = state.board.size
    candidate_walls: set[Wall] = set()

    # Only check walls that cut the opponent's shortest path or sit next to the opponent
    opp_path = bfs_path(state.board, opp_pawn)
    if opp_path is not None:
        candidate_walls.update(walls_blocking_path(opp_path))

    opp_row, opp_col = opp_pawn.position.row, opp_pawn.position.col
    for row in range(max(0, opp_row - 1), min(size - 1, opp_row + 2)):
        for col in range(max(0, opp_col - 1), min(size - 1, opp_col + 2)):
            candidate_walls.add(Wall(Position(row, col), Orientation.HORIZONTAL))
            candidate_walls.add(Wall(Position(row, col), Orientation.VERTICAL))

    ordered_candidates = sorted(
        candidate_walls,
        key=lambda w: (w.anchor.row, w.anchor.col, w.orientation.value),
    )
    for wall in ordered_candidates:
        if (cancel_event is not None and cancel_event.is_set()) or time.perf_counter() >= deadline:
            raise TimeoutError("Action generation exceeded the time limit.")
        if GameRules.is_valid_wall(state, wall):
            actions.append(PlaceWallAction(wall))

    return actions


def order_actions(
    state: GameState,
    actions: list[Action],
    player_id: int,
    deadline: float = float("inf"),
    priority_action: Action | None = None,
) -> list[Action]:
    if time.perf_counter() >= deadline:
        raise TimeoutError("Move ordering exceeded the time limit.")

    cur_pawn = state.pawns[state.current_player]
    opp_pawn = state.pawns[1 - state.current_player]
    opp_row, opp_col = opp_pawn.position.row, opp_pawn.position.col

    def score_key(action: Action) -> tuple[int, int]:
        if priority_action is not None and action == priority_action:
            return (-1, 0)

        if isinstance(action, MoveAction):
            dist = abs(action.destination.row - cur_pawn.goal_row)
            return (0 if dist == 0 else 1, dist)

        wall = action.wall
        wall_dist = abs(wall.anchor.row - opp_row) + abs(wall.anchor.col - opp_col)
        return (2, wall_dist)

    return sorted(actions, key=score_key)