from model.models import GameState, MoveAction , PlaceWallAction , Action

class GameRules:

    @staticmethod
    def get_legal_moves(state: GameState) -> list[MoveAction]:
        ...

    @staticmethod
    def get_legal_wall_placements(
        state: GameState
    ) -> list[PlaceWallAction]:
        ...

    @staticmethod
    def get_legal_actions(state: GameState) -> list[Action]:
        ...

    @staticmethod
    def is_valid_action(state: GameState, action: Action) -> bool:
        ...

    @staticmethod
    def get_winner(state: GameState) -> int | None:
        ...

    @staticmethod
    def apply_action(state: GameState, action: Action) -> None:

        pawn = state.pawns[state.current_player]

        if isinstance(action, MoveAction):
            pawn.position = action.destination

        elif isinstance(action, PlaceWallAction):
            state.board.walls.add(action.wall)
            pawn.remaining_walls -= 1

        if GameRules.get_winner(state) is None:
            state.current_player = 1 - state.current_player