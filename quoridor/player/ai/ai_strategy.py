from abc import abstractmethod
from concurrent.futures import ThreadPoolExecutor, Future
from copy import deepcopy

from quoridor.player.move_strategy import MoveStrategy
from quoridor.model.models import GameState, Action


class AIStrategy(MoveStrategy):

    def __init__(self):
        self.executor = ThreadPoolExecutor(max_workers=1)
        self.future: Future[Action] | None = None

    def start_turn(self, state: GameState) -> None:
        if self.future is not None:
            raise RuntimeError("Previous action not consumed")

        snapshot = deepcopy(state)

        self.future = self.executor.submit(
            self.compute_action, snapshot
        )

    def is_action_ready(self) -> bool:
        return (
            self.future is not None
            and self.future.done()
        )

    def choose_action(self) -> Action:
        if not self.is_action_ready():
            raise RuntimeError("Action is not ready")

        try:
            return self.future.result()
        finally:
            self.future = None

    @abstractmethod
    def compute_action(self, state: GameState) -> Action:
        pass

    def shutdown(self) -> None:
        self.executor.shutdown(
            wait=False,
            cancel_futures=True
        )