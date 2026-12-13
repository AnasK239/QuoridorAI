from collections import deque

from quoridor.model.models import Board, Pawn

def dfs(board: Board, pawn: Pawn) -> bool:
    start = pawn.position
    goal = pawn.goal_row

    seen = {start}
    stack = deque()
    stack.append(start)

    while stack:
        current = stack.pop()

        if current.row == goal:
            return True

        # explore neighbors
        for neighbor in board.get_neighbors(current):
            if neighbor not in seen:
                seen.add(neighbor)
                stack.append(neighbor)

    return False