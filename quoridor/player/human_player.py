from quoridor.player.move_strategy import MoveStrategy
from quoridor.model.models import GameState, Action


class HumanStrategy(MoveStrategy):

    def __init__(self):
        self.pending_action: Action | None = None

    def start_turn(self, state: GameState) -> None:
        self.pending_action = None

    def set_action(self, action: Action) -> None:
        self.pending_action = action

    def is_action_ready(self) -> bool:
        return self.pending_action is not None

    def choose_action(self) -> Action:
        if self.pending_action is None:
            raise RuntimeError("Action is not ready")

        action = self.pending_action
        self.pending_action = None

        return action