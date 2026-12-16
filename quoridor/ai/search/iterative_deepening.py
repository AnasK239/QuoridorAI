import threading
import time

from quoridor.ai.search.alpha_beta import alpha_beta
from quoridor.engine.game_rules import GameRules
from quoridor.model.models import Action, GameState


def iterative_deepening(
    state: GameState,
    time_limit: float = 2.0,
    cancel_event: threading.Event | None = None,
) -> Action:
    deadline = time.perf_counter() + time_limit
    player_id = state.current_player
    goal_row = state.pawns[player_id].goal_row
    depth = 1

    # Fallback moves toward goal_row for either player if depth 1 ever times out
    legal_moves = GameRules.get_legal_moves(state)
    best_action = min(legal_moves, key=lambda move: abs(move.destination.row - goal_row))

    while time.perf_counter() < deadline:
        if cancel_event is not None and cancel_event.is_set():
            break
        try:
            action, value = alpha_beta(state, depth, player_id, deadline=deadline, cancel_event=cancel_event)
            if action is not None:
                best_action = action
            if value == float("inf") or value == float("-inf"):
                break  # Found a winning or losing move
        except TimeoutError:
            break
        depth += 1

    return best_action