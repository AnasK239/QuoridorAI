from quoridor.model.models import GameState, Action
from quoridor.engine.game_rules import GameRules
from quoridor.ai.evaluation.evaluator import evaluate

from quoridor.ai.search.move_ordering import order_actions

import time

def alpha_beta(state: GameState, depth: int, player_id: int,
                alpha: float = float("-inf"), beta: float = float("inf"), deadline: float = float("inf")
                ) -> tuple[Action | None, float]:
    if time.perf_counter() >= deadline:
        raise TimeoutError("Search exceeded the time limit.")

    winner = GameRules.get_winner(state)
    if winner is not None:
        return None, float("inf") if winner == player_id else float("-inf")
    
    if depth == 0:
        return None, evaluate(state, player_id)


    actions = GameRules.get_legal_actions(state, deadline)
    actions = order_actions(state, actions, player_id, deadline)
    
    best_action: Action | None = None
    best_value = float("-inf") if state.current_player == player_id else float("inf")

    for action in actions:
        temp = state.clone()
        GameRules.apply_action(temp, action)
        _, value = alpha_beta(temp, depth - 1, player_id, alpha, beta, deadline)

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
            break
    
    return best_action, best_value