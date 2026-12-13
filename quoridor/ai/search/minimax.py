from quoridor.model.models import GameState, Action
from quoridor.engine.game_rules import GameRules
from quoridor.ai.evaluation.evaluator import evaluate

def minimax(state: GameState, depth: int, player_id: int) -> tuple[Action | None, float]:
    winner = GameRules.get_winner(state)
    if winner is not None:
        return None, float("inf") if winner == player_id else float("-inf")

    if depth == 0:
        return None, evaluate(state, player_id)

    actions = GameRules.get_legal_actions(state)
    best_action: Action | None = None
    best_value = float("-inf") if state.current_player == player_id else float("inf")

    for action in actions:
        temp = state.clone()
        GameRules.apply_action(temp, action)
        _, value = minimax(temp, depth - 1, player_id)

        if state.current_player == player_id:
            if value > best_value or best_action is None:
                best_value = value
                best_action = action
        else:
            if value < best_value or best_action is None:
                best_value = value
                best_action = action


    return best_action, best_value