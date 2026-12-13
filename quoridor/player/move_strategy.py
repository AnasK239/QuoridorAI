from abc import ABC, abstractmethod
from quoridor.model.models import GameState, Action


class MoveStrategy(ABC):

    @abstractmethod
    def start_turn(self, state: GameState) -> None:
        pass

    @abstractmethod
    def is_action_ready(self) -> bool:
        pass

    @abstractmethod
    def choose_action(self) -> Action:
        pass