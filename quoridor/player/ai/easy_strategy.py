import random

from .ai_strategy import AIStrategy
from quoridor.algorithms.pathfinding import bfs
from quoridor.engine.game_rules import GameRules
from quoridor.model.models import Action, GameState, Pawn


class Easy(AIStrategy):

    def __init__(self, mode: str = "random", seed: int | None = None):
        super().__init__()
        if mode not in ("random", "greedy"):
            raise ValueError(f"Invalid mode: {mode!r}. Expected 'random' or 'greedy'.")
        self.mode = mode
        self._rng = random.Random(seed)

    def compute_action(self, state: GameState) -> Action:
        self.last_search_result = None
        if self.mode == "random":
            return self._choose_random(state)
        return self._choose_greedy(state)

    def _choose_random(self, state: GameState) -> Action:
        actions = GameRules.get_legal_actions(state)
        return self._rng.choice(actions)

    def _choose_greedy(self, state: GameState) -> Action:
        legal_moves = GameRules.get_legal_moves(state)
        my_pawn = state.pawns[state.current_player]

        best_dist = float("inf")
        best_moves: list[Action] = []

        for move in legal_moves:
            # Check shortest path from destination so jumps over opponent are scored fairly
            target_pawn = Pawn(move.destination, my_pawn.remaining_walls, my_pawn.goal_row)
            dist = bfs(state.board, target_pawn)

            if dist < best_dist:
                best_dist = dist
                best_moves = [move]
            elif dist == best_dist:
                best_moves.append(move)

        return self._rng.choice(best_moves)