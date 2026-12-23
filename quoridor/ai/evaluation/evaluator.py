from quoridor.model.models import GameState

from .features import distance_adv, tempo_adv, wall_adv
from .weights import DISTANCE_W, TEMPO_W, WALL_W


def evaluate(state: GameState, player_id: int) -> float:
    return (
        DISTANCE_W * distance_adv(state, player_id)
        + WALL_W * wall_adv(state, player_id)
        + TEMPO_W * tempo_adv(state, player_id)
    )