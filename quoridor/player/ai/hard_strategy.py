from .ai_strategy import AIStrategy
from quoridor.model.models import GameState, Action
from quoridor.ai.search.iterative_deepening import iterative_deepening
from quoridor.ai.search.search_statistics import SearchStatistics
from quoridor.ai.search.search_result import SearchResult

class Hard(AIStrategy):

    def __init__(self, time_limit: float = 2.0):
        super().__init__()
        self.time_limit = time_limit

    def compute_action(self, state: GameState) -> Action:
        stats = SearchStatistics()
        action = iterative_deepening(state, time_limit=self.time_limit, cancel_event=self._cancel_event, stats=stats)
        self.last_search_result = SearchResult(action=action, value=0.0, stats=stats)
        return action