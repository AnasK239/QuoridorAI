from collections import deque

from quoridor.model.models import Board, Pawn, Position

def bfs(board: Board, pawn: Pawn) -> int | float:
    start = pawn.position
    goal = pawn.goal_row

    seen = {start}
    queue = deque()
    queue.append((start, 0))

    while queue:
        current, distance = queue.popleft()

        if current.row == goal:
            return distance

        # explore neighbors
        for neighbor in board.get_neighbors(current):
            if neighbor not in seen:
                seen.add(neighbor)
                queue.append((neighbor, distance + 1))

    return float('inf')
