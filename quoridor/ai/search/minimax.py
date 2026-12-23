import threading

from quoridor.ai.evaluation.evaluator import evaluate
from quoridor.ai.search.alpha_beta import WIN_SCORE
from quoridor.ai.search.move_ordering import get_candidate_actions
from quoridor.engine.game_rules import GameRules
from quoridor.model.models import Action, GameState
from quoridor.ai.search.search_statistics import SearchStatistics


def minimax(
    state: GameState,
    depth: int,
    player_id: int,
    cancel_event: threading.Event | None = None,
    stats: SearchStatistics | None = None
) -> tuple[Action | None, float]:
    
    if cancel_event is not None and cancel_event.is_set():
        raise TimeoutError("Search cancelled.")

    if stats is not None:
        stats.nodes_visited += 1

    winner = GameRules.get_winner(state)
    if winner is not None:
        return None, (WIN_SCORE + depth) if winner == player_id else -(WIN_SCORE + depth)

    if depth == 0:
        if stats is not None:
            stats.leaf_evaluations += 1

        return None, evaluate(state, player_id)

    actions = get_candidate_actions(state, cancel_event=cancel_event)
    best_action: Action | None = None
    best_value = float("-inf") if state.current_player == player_id else float("inf")

    for action in actions:
        temp = state.clone()
        GameRules.apply_action(temp, action)
        _, value = minimax(temp, depth - 1, player_id, cancel_event, stats=stats)

        if state.current_player == player_id:
            if value > best_value or best_action is None:
                best_value = value
                best_action = action
        else:
            if value < best_value or best_action is None:
                best_value = value
                best_action = action

    return best_action, best_value