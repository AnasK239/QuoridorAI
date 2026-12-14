from quoridor.model.models import GameState, Action
from quoridor.engine.game_rules import GameRules
from quoridor.ai.evaluation.evaluator import evaluate

import time

def order_actions(state: GameState, actions: list[Action], player_id: int, deadline: float = float("inf")) -> list[Action]:

    scores = []
    for action in actions:
        if time.perf_counter() >= deadline:
            raise TimeoutError("Move ordering exceeded the time limit.")
        
        temp = state.clone()
        GameRules.apply_action(temp, action)
        winner = GameRules.get_winner(temp)

        if winner is not None:
            score = float("inf") if winner == player_id else float("-inf")
        else:
            score = evaluate(temp, player_id)
        
        scores.append((action, score))

    if state.current_player == player_id:
        scores.sort(key=lambda x: x[1], reverse=True)
    else:
        scores.sort(key=lambda x: x[1])

    return [action for action, _ in scores]