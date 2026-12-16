import time

from quoridor.model.models import Board, GameState, MoveAction, PlaceWallAction, Wall, Orientation, Position, Action
from quoridor.algorithms.pathfinding import a_star, bfs_path


def _can_place_wall(board_walls: set[Wall], size: int, wall: Wall) -> bool:
    row, col = wall.anchor.row, wall.anchor.col
    if not (0 <= row < size - 1 and 0 <= col < size - 1):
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

    return True


def _touches_two_barriers(board_walls: set[Wall], size: int, wall: Wall) -> bool:
    # A wall can only trap a pawn if it touches at least 2 points on existing walls or edges
    if not board_walls and size > 2:
        return False

    row, col = wall.anchor.row, wall.anchor.col

    if wall.orientation == Orientation.HORIZONTAL:
        left = (
            col == 0
            or Wall(Position(row, col - 2), Orientation.HORIZONTAL) in board_walls
            or any(
                Wall(Position(row + dr, col - 1), Orientation.VERTICAL) in board_walls
                for dr in (-1, 0, 1)
            )
        )
        mid = (
            Wall(Position(row - 1, col), Orientation.VERTICAL) in board_walls
            or Wall(Position(row + 1, col), Orientation.VERTICAL) in board_walls
        )
        if not left and not mid:
            return False
        right = (
            col == size - 2
            or Wall(Position(row, col + 2), Orientation.HORIZONTAL) in board_walls
            or any(
                Wall(Position(row + dr, col + 1), Orientation.VERTICAL) in board_walls
                for dr in (-1, 0, 1)
            )
        )
        return (left + mid + right) >= 2

    top = (
        row == 0
        or Wall(Position(row - 2, col), Orientation.VERTICAL) in board_walls
        or any(
            Wall(Position(row - 1, col + dc), Orientation.HORIZONTAL) in board_walls
            for dc in (-1, 0, 1)
        )
    )
    mid = (
        Wall(Position(row, col - 1), Orientation.HORIZONTAL) in board_walls
        or Wall(Position(row, col + 1), Orientation.HORIZONTAL) in board_walls
    )
    if not top and not mid:
        return False
    bottom = (
        row == size - 2
        or Wall(Position(row + 2, col), Orientation.VERTICAL) in board_walls
        or any(
            Wall(Position(row + 1, col + dc), Orientation.HORIZONTAL) in board_walls
            for dc in (-1, 0, 1)
        )
    )
    return (top + mid + bottom) >= 2


def walls_blocking_path(path: list[Position]) -> set[Wall]:
    # Collect only walls that directly cut an edge along this path
    walls: set[Wall] = set()
    for i in range(len(path) - 1):
        p1 = path[i]
        p2 = path[i + 1]
        if p1.row != p2.row:
            r_min = min(p1.row, p2.row)
            walls.add(Wall(Position(r_min, p1.col), Orientation.HORIZONTAL))
            walls.add(Wall(Position(r_min, p1.col - 1), Orientation.HORIZONTAL))
        else:
            c_min = min(p1.col, p2.col)
            walls.add(Wall(Position(p1.row, c_min), Orientation.VERTICAL))
            walls.add(Wall(Position(p1.row - 1, c_min), Orientation.VERTICAL))
    return walls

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

        board_walls = state.board.walls
        size = state.board.size
        path_0 = bfs_path(state.board, state.pawns[0])
        path_1 = bfs_path(state.board, state.pawns[1])
        if path_0 is None or path_1 is None:
            return legal_walls

        path_walls_0 = walls_blocking_path(path_0)
        path_walls_1 = walls_blocking_path(path_1)

        for row in range(size - 1):
            for col in range(size - 1):
                for orientation in Orientation:
                    if time.perf_counter() >= deadline:
                        raise TimeoutError("Wall placement exceeded the time limit.")

                    wall = Wall(Position(row, col), orientation)
                    if not _can_place_wall(board_walls, size, wall):
                        continue

                    need_p0 = wall in path_walls_0
                    need_p1 = wall in path_walls_1
                    if (need_p0 or need_p1) and _touches_two_barriers(board_walls, size, wall):
                        temp_board = Board(size=size, walls=board_walls | {wall})
                        if need_p0 and a_star(temp_board, state.pawns[0]) == float("inf"):
                            continue
                        if need_p1 and a_star(temp_board, state.pawns[1]) == float("inf"):
                            continue

                    legal_walls.append(PlaceWallAction(wall))

        return legal_walls

    @staticmethod
    def get_legal_actions(state: GameState, deadline: float = float("inf")) -> list[Action]:
        if GameRules.get_winner(state) is not None:
            return []

        return GameRules.get_legal_moves(state) + GameRules.get_legal_wall_placements(state, deadline)

    @staticmethod
    def is_valid_wall(state: GameState, wall: Wall) -> bool:
        if state.pawns[state.current_player].remaining_walls <= 0:
            return False

        board_walls = state.board.walls
        size = state.board.size
        if not _can_place_wall(board_walls, size, wall):
            return False

        if not _touches_two_barriers(board_walls, size, wall):
            return True

        temp_board = Board(size=size, walls=board_walls | {wall})
        for pawn in state.pawns:
            if a_star(temp_board, pawn) == float("inf"):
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