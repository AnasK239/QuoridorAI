from .ai_strategy import AIStrategy
from quoridor.ai.search.minimax import minimax
from quoridor.engine.game_rules import GameRules
from quoridor.model.models import Action, GameState


class Medium(AIStrategy):

    def __init__(self, depth: int = 3):
        super().__init__()
        if depth < 3:
            raise ValueError(f"Medium strategy depth must be at least 3, got {depth}")
        self.depth = depth

    def compute_action(self, state: GameState) -> Action:
        self.last_search_result = None

        try:
            action, _ = minimax(state, self.depth, state.current_player, cancel_event=self._cancel_event)
        except TimeoutError:
            legal_moves = GameRules.get_legal_moves(state)
            if not legal_moves:
                raise RuntimeError("No legal actions available")
            return legal_moves[0]

        if action is None:
            raise RuntimeError("No legal actions available")
        return action