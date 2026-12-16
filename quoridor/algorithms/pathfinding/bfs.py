from collections import deque

from quoridor.model.models import Board, Pawn


def bfs(board: Board, pawn: Pawn) -> int | float:

    size = board.size
    start = pawn.position.row * size + pawn.position.col

    goal_start = pawn.goal_row * size
    goal_end = goal_start + size

    if goal_start <= start < goal_end:
        return 0

    adjacency = board.get_adjacency()

    distances = [-1] * (size * size)
    distances[start] = 0

    queue = deque([start])
    while queue:

        current = queue.popleft()
        next_distance = distances[current] + 1
        for neighbor in adjacency[current]:
            if distances[neighbor] != -1:
                continue
            if goal_start <= neighbor < goal_end:
                return next_distance
            distances[neighbor] = next_distance
            queue.append(neighbor)
            
    return float("inf")