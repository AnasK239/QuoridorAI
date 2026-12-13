from __future__ import annotations

import threading
from abc import abstractmethod
from concurrent.futures import Future, ThreadPoolExecutor
from typing import TYPE_CHECKING

from quoridor.model.models import Action, GameState
from quoridor.player.move_strategy import MoveStrategy

if TYPE_CHECKING:
    from quoridor.ai.search.search_result import SearchResult


class AIStrategy(MoveStrategy):

    def __init__(self):
        # Create executor lazily in start_turn so instances don't leak threads
        self.executor: ThreadPoolExecutor | None = None
        self.future: Future[Action] | None = None
        self._cancel_event = threading.Event()
        self.last_search_result: SearchResult | None = None

    def start_turn(self, state: GameState) -> None:
        if self.future is not None:
            raise RuntimeError("Previous action not consumed")

        self._cancel_event.clear()
        self.last_search_result = None

        if self.executor is None:
            self.executor = ThreadPoolExecutor(max_workers=1)

        snapshot = state.clone()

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
        self._cancel_event.set()
        self.future = None
        if self.executor is not None:
            self.executor.shutdown(
                wait=False,
                cancel_futures=True
            )
            self.executor = None