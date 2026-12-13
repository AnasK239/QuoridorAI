from quoridor.model.models import GameState
from quoridor.algorithms.pathfinding import a_star


def distance_adv(state: GameState, player_id: int) -> int:
    self = state.pawns[player_id]
    other = state.pawns[1 - player_id]

    return a_star(state.board, other) - a_star(state.board, self)

def wall_adv(state: GameState, player_id: int) -> int:
    self = state.pawns[player_id]
    other = state.pawns[1 - player_id]

    return self.remaining_walls - other.remaining_walls