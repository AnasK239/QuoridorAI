from collections import deque

from quoridor.model.models import Board, Pawn, Position


def _bfs_nodes(board: Board, pawn: Pawn) -> list[int] | None:
    size = board.size
    start = pawn.position.row * size + pawn.position.col

    goal_start = pawn.goal_row * size
    goal_end = goal_start + size

    if goal_start <= start < goal_end:
        return [start]

    adjacency = board.get_adjacency()
    parent = [-1] * (size * size)
    parent[start] = start
    queue = deque([start])

    while queue:
        current = queue.popleft()
        for neighbor in adjacency[current]:
            if parent[neighbor] != -1:
                continue
            parent[neighbor] = current
            if goal_start <= neighbor < goal_end:
                path = [neighbor]
                node = current
                while node != start:
                    path.append(node)
                    node = parent[node]
                path.append(start)
                path.reverse()
                return path
            queue.append(neighbor)

    return None


def bfs(board: Board, pawn: Pawn) -> int | float:
    path = _bfs_nodes(board, pawn)
    if path is None:
        return float("inf")
    return len(path) - 1


def bfs_path(board: Board, pawn: Pawn) -> list[Position] | None:
    path = _bfs_nodes(board, pawn)
    if path is None:
        return None

    size = board.size
    return [Position(node // size, node % size) for node in path]