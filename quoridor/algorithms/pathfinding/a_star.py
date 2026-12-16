import heapq

from quoridor.model.models import Board, Pawn


def a_star(board: Board, pawn: Pawn) -> int | float:
    size = board.size
    start = pawn.position.row * size + pawn.position.col
    goal_row = pawn.goal_row

    goal_start = goal_row * size
    goal_end = goal_start + size

    if goal_start <= start < goal_end:
        return 0

    adjacency = board.get_adjacency()
    total_cells = size * size
    # Any valid shortest path on the board is shorter than total_cells
    distances = [total_cells] * total_cells
    distances[start] = 0
    visited = [False] * total_cells

    start_h = abs(pawn.position.row - goal_row)
    # Store (f_score, h_score, node) so ties prefer nodes closer to goal_row
    open_heap = [(start_h, start_h, start)]

    while open_heap:
        _, _, current = heapq.heappop(open_heap)

        if visited[current]:
            continue

        if goal_start <= current < goal_end:
            return distances[current]

        visited[current] = True
        next_g = distances[current] + 1

        for neighbor in adjacency[current]:
            if visited[neighbor]:
                continue

            if next_g < distances[neighbor]:
                distances[neighbor] = next_g
                h = abs(neighbor // size - goal_row)
                heapq.heappush(open_heap, (next_g + h, h, neighbor))

    return float("inf")
