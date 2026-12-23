import threading
import time

from quoridor.ai.search.alpha_beta import WIN_SCORE, alpha_beta
from quoridor.ai.search.search_statistics import SearchStatistics
from quoridor.ai.search.transposition_table import TranspositionTable
from quoridor.engine.game_rules import GameRules
from quoridor.model.models import Action, GameState


def iterative_deepening(
    state: GameState,
    time_limit: float = 2.0,
    cancel_event: threading.Event | None = None,
    stats: SearchStatistics | None = None
) -> Action:
    
    start = time.perf_counter()
    deadline = start + time_limit
    player_id = state.current_player
    goal_row = state.pawns[player_id].goal_row
    depth = 1
    completed_depth = 0
    stopped_reason = "timeout"
    tt = TranspositionTable()

    # Fallback moves toward goal_row for either player if depth 1 ever times out
    legal_moves = GameRules.get_legal_moves(state)
    best_action = min(legal_moves, key=lambda move: abs(move.destination.row - goal_row))

    while time.perf_counter() < deadline:
        if cancel_event is not None and cancel_event.is_set():
            stopped_reason = "cancelled"
            break

        try:
            action, value = alpha_beta(
                state,
                depth,
                player_id,
                deadline=deadline,
                cancel_event=cancel_event,
                stats=stats,
                tt=tt,
            )
            completed_depth = depth

            if action is not None:
                best_action = action
            if abs(value) >= WIN_SCORE:
                stopped_reason = "terminal_score"
                break  # Found a winning or losing move

        except TimeoutError:
            stopped_reason = (
                "cancelled" if (cancel_event is not None and cancel_event.is_set()) else "timeout"
            )
            break

        depth += 1

    if stats is not None:
        stats.max_depth_completed = completed_depth
        stats.elapsed_sec = time.perf_counter() - start
        stats.stopped_reason = stopped_reason

    return best_action