from .ai_strategy import AIStrategy
from model.models import GameState, Action


class Medium(AIStrategy):

    def compute_action(self, state: GameState) -> Action:
        raise NotImplementedError("Easy strategy not implemented")