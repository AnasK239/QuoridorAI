from quoridor.model.models import Board, Pawn


def dfs(board: Board, pawn: Pawn) -> bool:
    size = board.size
    start = pawn.position.row * size + pawn.position.col

    goal_start = pawn.goal_row * size
    goal_end = goal_start + size

    if goal_start <= start < goal_end:
        return True

    adjacency = board.get_adjacency()
    visited = [False] * (size * size)
    visited[start] = True
    stack = [start]

    while stack:
        current = stack.pop()

        for neighbor in adjacency[current]:
            if visited[neighbor]:
                continue
            if goal_start <= neighbor < goal_end:
                return True
            visited[neighbor] = True
            stack.append(neighbor)

    return False