from enum import Enum, auto

from quoridor.engine.game import Game
from quoridor.player import Player, HumanStrategy
from quoridor.player.ai import AIStrategy


class GameFactory:

    class GameType(Enum):
        HUMAN_VS_HUMAN = auto()
        HUMAN_VS_AI = auto()
        AI_VS_HUMAN = auto()
        AI_VS_AI = auto()

    @staticmethod
    def create_game(
        game_type: GameType,
        *strategies: AIStrategy
    ) -> Game:

        match game_type:

            case GameFactory.GameType.HUMAN_VS_HUMAN:
                return GameFactory.create_multiplayer()

            case GameFactory.GameType.HUMAN_VS_AI:
                return GameFactory.create_single_player(strategies[0])

            case GameFactory.GameType.AI_VS_HUMAN:
                return GameFactory.create_ai_vs_human(strategies[0])

            case GameFactory.GameType.AI_VS_AI:
                return GameFactory.create_ai_vs_ai(
                    strategies[0], strategies[1]
                )

            case _:
                raise ValueError("Unsupported game type")
    
    @staticmethod
    def create_multiplayer() -> Game:
        return Game(
            Player(0, HumanStrategy()),
            Player(1, HumanStrategy())
        )

    @staticmethod
    def create_single_player(strategy: AIStrategy) -> Game:
        return Game(
            Player(0, HumanStrategy()),
            Player(1, strategy)
        )

    @staticmethod
    def create_ai_vs_human(strategy: AIStrategy) -> Game:
        return Game(
            Player(0, strategy),
            Player(1, HumanStrategy())
        )

    @staticmethod
    def create_ai_vs_ai(
        strategy1: AIStrategy,
        strategy2: AIStrategy
    ) -> Game:
        return Game(
            Player(0, strategy1),
            Player(1, strategy2)
        )