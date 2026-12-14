import cProfile
import pstats
import time

from quoridor.factory.game_factory import GameFactory
from quoridor.ai.search.iterative_deepening import iterative_deepening


game = GameFactory.create_game(
    GameFactory.GameType.HUMAN_VS_HUMAN
)

state = game.state.clone()

profiler = cProfile.Profile()

start = time.perf_counter()

profiler.enable()

action = iterative_deepening(state, time_limit=10.0)

profiler.disable()

elapsed = time.perf_counter() - start

print("Chosen action:", action)
print("Elapsed:", elapsed)

pstats.Stats(profiler).strip_dirs().sort_stats(
    "cumulative"
).print_stats(30)