from .ai_strategy import AIStrategy
from quoridor.model.models import GameState, Action

from quoridor.ai.search.minimax import minimax


class Medium(AIStrategy):

    def __init__(self, depth: int = 3):
        super().__init__()
        if depth < 3:
            raise ValueError(f"Medium strategy depth must be at least 3, got {depth}")
        self.depth = depth

    def compute_action(self, state: GameState) -> Action:
        self.last_search_result = None

        action, _ = minimax(state, self.depth, state.current_player)
        if action is None:
            raise RuntimeError("No legal actions available")
        return action