from quoridor.engine.game import Game
from quoridor.engine.game_rules import GameRules
from quoridor.factory.game_factory import GameFactory
from quoridor.model.models import Action, GameState, MoveAction
from quoridor.player import HumanStrategy, Player
from quoridor.player.ai.ai_strategy import AIStrategy


class GameController:

    def __init__(self):
        self.game: Game | None = None
        self._closed = False

    def start_game(
        self,
        game_type: GameFactory.GameType,
        *strategies: AIStrategy
    ) -> None:

        required_strategies = {
            GameFactory.GameType.HUMAN_VS_HUMAN: 0,
            GameFactory.GameType.HUMAN_VS_AI: 1,
            GameFactory.GameType.AI_VS_HUMAN: 1,
            GameFactory.GameType.AI_VS_AI: 2
        }

        if game_type not in required_strategies:
            raise ValueError("Unsupported game type")

        if len(strategies) != required_strategies[game_type]:
            raise ValueError("Incorrect number of AI strategies")

        if len({id(strategy) for strategy in strategies}) != len(strategies):
            raise ValueError("Each AI must have its own strategy instance")

        game = GameFactory.create_game(game_type, *strategies)

        self.restart(game)

    def has_game(self) -> bool:
        return self.game is not None and not self._closed

    def update(self) -> None:
        if self.has_game():
            self.game.update()

    def submit_action(self, action: Action) -> bool:
        if not self.is_human_turn():
            return False

        player = self.get_current_player()
        strategy = player.strategy

        if not isinstance(strategy, HumanStrategy):
            return False

        if not self.game.turn_started:
            self.game.update()

        if strategy.is_action_ready() or not self.is_valid_action(action):
            return False

        strategy.set_action(action)
        return True

    def get_state(self) -> GameState | None:
        if not self.has_game():
            return None

        return self.game.state.clone()

    def get_current_player(self) -> Player | None:
        if not self.has_game():
            return None

        return self.game.get_current_player()

    def get_legal_moves(self) -> list[MoveAction]:
        if not self.has_game() or self.is_over():
            return []

        return GameRules.get_legal_moves(self.game.state)

    def get_legal_actions(self) -> list[Action]:
        if not self.has_game() or self.is_over():
            return []

        return GameRules.get_legal_actions(self.game.state)

    def is_valid_action(self, action: Action) -> bool:
        if not self.has_game():
            return False

        return GameRules.is_valid_action(
            self.game.state, action
        )

    def get_winner(self) -> int | None:
        if not self.has_game():
            return None

        return self.game.get_winner()

    def is_over(self) -> bool:
        if not self.has_game():
            return False

        return self.game.is_over()

    def is_human_turn(self) -> bool:
        if not self.has_game() or self.is_over():
            return False

        return isinstance(
            self.get_current_player().strategy,
            HumanStrategy
        )

    def is_ai_thinking(self) -> bool:
        if not self.has_game() or self.is_over():
            return False

        if not self.game.turn_started:
            return False

        player = self.get_current_player()

        return (
            isinstance(player.strategy, AIStrategy)
            and not player.is_action_ready()
        )

    def restart(self, game: Game) -> None:
        if self.game is not None:
            if game is self.game or any(
                new.strategy is old.strategy
                for new in game.players
                for old in self.game.players
            ):
                raise ValueError(
                    "Restart requires a fresh game and strategies"
                )

            self.shutdown()

        self.game = game
        self._closed = False

    def shutdown(self) -> None:
        if self._closed:
            return

        self._closed = True

        if self.game is None:
            return

        for player in self.game.players:
            if isinstance(player.strategy, AIStrategy):
                player.strategy.shutdown()