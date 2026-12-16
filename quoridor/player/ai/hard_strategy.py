from .ai_strategy import AIStrategy
from quoridor.model.models import GameState, Action
from quoridor.ai.search.iterative_deepening import iterative_deepening


class Hard(AIStrategy):

    def compute_action(self, state: GameState) -> Action:
        self.last_search_result = None
        return iterative_deepening(state, time_limit=2.0, cancel_event=self._cancel_event)