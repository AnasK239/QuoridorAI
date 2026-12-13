from quoridor.player.move_strategy import MoveStrategy
from quoridor.model.models import GameState, Pawn, Action


class Player:

    def __init__(self, player_id: int, strategy: MoveStrategy):
        self.player_id = player_id
        self.strategy = strategy

    def set_strategy(self, strategy: MoveStrategy) -> None:
        self.strategy = strategy

    def get_pawn(self, state: GameState) -> Pawn:
        return state.pawns[self.player_id]

    def start_turn(self, state: GameState) -> None:
        self.strategy.start_turn(state)

    def is_action_ready(self) -> bool:
        return self.strategy.is_action_ready()
    
    def choose_action(self) -> Action:
        return self.strategy.choose_action()