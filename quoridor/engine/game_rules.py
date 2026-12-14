from quoridor.model.models import Board, GameState, MoveAction , PlaceWallAction , Wall, Orientation, Position, Action
from quoridor.algorithms.pathfinding import bfs, dfs

import time

class GameRules:

    @staticmethod
    def get_legal_moves(state: GameState) -> list[MoveAction]:
        legal_moves = []
        current_pawn = state.pawns[state.current_player]
        other_pawn = state.pawns[1 - state.current_player]

        for neighbor in state.board.get_neighbors(current_pawn.position):
            if neighbor != other_pawn.position:
                legal_moves.append(MoveAction(neighbor))

            else:
                d_row = other_pawn.position.row - current_pawn.position.row
                d_col = other_pawn.position.col - current_pawn.position.col
                jump = Position(other_pawn.position.row + d_row, other_pawn.position.col + d_col)
                other_neighbors = state.board.get_neighbors(other_pawn.position)
                
                if jump in other_neighbors:
                    legal_moves.append(MoveAction(jump))
                else:
                    for diag in other_neighbors:
                        if diag != current_pawn.position:
                            legal_moves.append(MoveAction(diag))

        return legal_moves

    @staticmethod
    def get_legal_wall_placements(state: GameState, deadline: float = float("inf")) -> list[PlaceWallAction]:
        legal_walls = []
        if state.pawns[state.current_player].remaining_walls <= 0:
            return legal_walls

        for row in range(state.board.size - 1):
            for col in range(state.board.size - 1):
                for orientation in Orientation:
                    if time.perf_counter() >= deadline:
                        raise TimeoutError("Wall placement exceeded the time limit.")
                    
                    wall = Wall(Position(row, col), orientation)
                    if GameRules.is_valid_wall(state, wall):
                        legal_walls.append(PlaceWallAction(wall))

        return legal_walls

    @staticmethod
    def get_legal_actions(state: GameState, deadline: float = float("inf")) -> list[Action]:
        if GameRules.get_winner(state) is not None:
            return []

        return GameRules.get_legal_moves(state) + GameRules.get_legal_wall_placements(state, deadline)

    @staticmethod
    def is_valid_wall(state: GameState, wall: Wall) -> bool:
        current_player = state.pawns[state.current_player]
        if current_player.remaining_walls <= 0:
            return False

        row, col = wall.anchor.row, wall.anchor.col
        board_walls = state.board.walls

        if not (0 <= row < state.board.size - 1 and 0 <= col < state.board.size - 1):
            return False

        if wall in board_walls:
            return False

        if wall.orientation == Orientation.HORIZONTAL:
            if Wall(Position(row, col - 1), Orientation.HORIZONTAL) in board_walls:
                return False
            if Wall(Position(row, col + 1), Orientation.HORIZONTAL) in board_walls:
                return False
            if Wall(Position(row, col), Orientation.VERTICAL) in board_walls:
                return False

        else:
            if Wall(Position(row - 1, col), Orientation.VERTICAL) in board_walls:
                return False
            if Wall(Position(row + 1, col), Orientation.VERTICAL) in board_walls:
                return False
            if Wall(Position(row, col), Orientation.HORIZONTAL) in board_walls:
                return False

        temp_board = Board(size=state.board.size, walls=board_walls | {wall})
        for pawn in state.pawns:
            result = bfs(temp_board, pawn)
            if result == float('inf'):
                return False

        return True
        
        
    @staticmethod
    def is_valid_action(state: GameState, action: Action) -> bool:
        if GameRules.get_winner(state) is not None:
            return False

        if isinstance(action, MoveAction):
            return action in GameRules.get_legal_moves(state)

        if isinstance(action, PlaceWallAction):
            return GameRules.is_valid_wall(state, action.wall)

        return False

    @staticmethod
    def get_winner(state: GameState) -> int | None:
        for player_id, pawn in enumerate(state.pawns):
            if pawn.position.row == pawn.goal_row:
                return player_id

        return None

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