from quoridor.player import Player
from quoridor.model.models import Action , Pawn , Board , Position, GameState
from quoridor.engine.game_rules import GameRules

class Game:

    def __init__(self, player1: Player, player2: Player):
        self.players = (player1, player2)
        self.state = self.initialize_state()
        self.turn_started = False

    def get_current_player(self) -> Player:
        return self.players[self.state.current_player]

    def update(self) -> None:
        if self.is_over():
            return

        player = self.get_current_player()

        if not self.turn_started:
            player.start_turn(self.state)
            self.turn_started = True

        if not player.is_action_ready():
            return

        action = player.choose_action()

        self.submit_action(action)

        self.turn_started = False


    def submit_action(self, action: Action) -> bool:
        if self.is_over():
            return False

        if not GameRules.is_valid_action(self.state, action):
            return False

        GameRules.apply_action(self.state, action)

        return True

    def get_winner(self) -> int | None:
        return GameRules.get_winner(self.state)

    def is_over(self) -> bool:
        return self.get_winner() is not None
    
    def initialize_state(self) -> GameState:
        return GameState(
            board=Board(),
            pawns=(
                Pawn(Position(8, 4), 10, 0),
                Pawn(Position(0, 4), 10, 8)
            ),
            current_player=0
        )