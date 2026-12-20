import threading
import time

from quoridor.ai.evaluation.evaluator import evaluate
from quoridor.ai.search.move_ordering import get_candidate_actions, order_actions
from quoridor.engine.game_rules import GameRules
from quoridor.model.models import Action, GameState
from quoridor.ai.search.search_statistics import SearchStatistics

def alpha_beta(
    state: GameState,
    depth: int,
    player_id: int,
    alpha: float = float("-inf"),
    beta: float = float("inf"),
    deadline: float = float("inf"),
    cancel_event: threading.Event | None = None,
    stats: SearchStatistics | None = None

) -> tuple[Action | None, float]:
    if (cancel_event is not None and cancel_event.is_set()) or time.perf_counter() >= deadline:
        raise TimeoutError("Search exceeded the time limit.")

    if stats is not None:
        stats.nodes_visited += 1

    winner = GameRules.get_winner(state)
    if winner is not None:
        return None, float("inf") if winner == player_id else float("-inf")

    if depth == 0:
        if stats is not None:
            stats.leaf_evaluations += 1

        return None, evaluate(state, player_id)

    actions = get_candidate_actions(state, deadline, cancel_event)
    actions = order_actions(state, actions, player_id, deadline)

    best_action: Action | None = None
    best_value = float("-inf") if state.current_player == player_id else float("inf")

    for action in actions:
        temp = state.clone()
        GameRules.apply_action(temp, action)
        _, value = alpha_beta(temp, depth - 1, player_id, alpha, beta, deadline, cancel_event, stats=stats)

        if state.current_player == player_id:
            if value > best_value or best_action is None:
                best_value = value
                best_action = action
            alpha = max(alpha, best_value)
        else:
            if value < best_value or best_action is None:
                best_value = value
                best_action = action
            beta = min(beta, best_value)

        if beta <= alpha:
            if stats is not None:
                stats.cutoffs += 1
            break

    return best_action, best_value