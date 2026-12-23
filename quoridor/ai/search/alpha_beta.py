import threading
import time

from quoridor.ai.evaluation.evaluator import evaluate
from quoridor.ai.search.move_ordering import get_candidate_actions, order_actions
from quoridor.ai.search.search_statistics import SearchStatistics
from quoridor.ai.search.transposition_table import TTFlag, TranspositionTable, make_state_key
from quoridor.engine.game_rules import GameRules
from quoridor.model.models import Action, GameState

WIN_SCORE = 1_000_000.0


def alpha_beta(
    state: GameState,
    depth: int,
    player_id: int,
    alpha: float = float("-inf"),
    beta: float = float("inf"),
    deadline: float = float("inf"),
    cancel_event: threading.Event | None = None,
    stats: SearchStatistics | None = None,
    tt: TranspositionTable | None = None,
) -> tuple[Action | None, float]:
    if (cancel_event is not None and cancel_event.is_set()) or time.perf_counter() >= deadline:
        raise TimeoutError("Search exceeded the time limit.")

    if stats is not None:
        stats.nodes_visited += 1

    winner = GameRules.get_winner(state)
    if winner is not None:
        return None, (WIN_SCORE + depth) if winner == player_id else -(WIN_SCORE + depth)

    if tt is None:
        tt = TranspositionTable()

    orig_alpha = alpha
    orig_beta = beta
    key = make_state_key(state, player_id)
    entry = tt.get(key)
    tt_move: Action | None = None

    if entry is not None:
        tt_move = entry.best_move
        if entry.depth >= depth:
            if entry.flag == TTFlag.EXACT:
                if stats is not None:
                    stats.tt_hits += 1
                return entry.best_move, entry.value
            if entry.flag == TTFlag.LOWERBOUND:
                alpha = max(alpha, entry.value)
            elif entry.flag == TTFlag.UPPERBOUND:
                beta = min(beta, entry.value)

            if alpha >= beta:
                if stats is not None:
                    stats.tt_hits += 1
                    stats.cutoffs += 1
                return entry.best_move, entry.value

    if depth == 0:
        if stats is not None:
            stats.leaf_evaluations += 1

        value = evaluate(state, player_id)
        tt.store(key, 0, value, TTFlag.EXACT, None)
        return None, value

    actions = get_candidate_actions(state, deadline, cancel_event)
    actions = order_actions(state, actions, player_id, deadline, priority_action=tt_move)

    best_action: Action | None = None
    best_value = float("-inf") if state.current_player == player_id else float("inf")

    for action in actions:
        temp = state.clone()
        GameRules.apply_action(temp, action)
        _, value = alpha_beta(
            temp,
            depth - 1,
            player_id,
            alpha,
            beta,
            deadline,
            cancel_event,
            stats=stats,
            tt=tt,
        )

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

    if best_value <= orig_alpha:
        flag = TTFlag.UPPERBOUND
    elif best_value >= orig_beta:
        flag = TTFlag.LOWERBOUND
    else:
        flag = TTFlag.EXACT

    tt.store(key, depth, best_value, flag, best_action)
    return best_action, best_value