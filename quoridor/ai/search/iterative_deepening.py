from quoridor.ai.search.alpha_beta import alpha_beta
from quoridor.model.models import GameState, Action
from quoridor.engine.game_rules import GameRules

import time

def iterative_deepening(state: GameState, time_limit: float = 2.0) -> Action:
    deadline = time.perf_counter() + time_limit
    player_id = state.current_player
    depth = 1

    best_action = GameRules.get_legal_moves(state)[0]
    while time.perf_counter() < deadline:
        try:
            action, value = alpha_beta(state, depth, player_id, deadline=deadline)
            if action is not None:
                best_action = action
            if value == float("inf") or value == float("-inf"):
                break  # Found a winning or losing move
        except TimeoutError:
            break
        depth += 1

    return best_action