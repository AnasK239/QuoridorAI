import heapq

from quoridor.model.models import Board, Pawn, Position

# can be ediited if this is so simple
def heuristic(position: Position, goal_row: int) -> int:
    return abs(position.row - goal_row)


def a_star(board: Board, pawn: Pawn) -> int | float:
    """
    Returns the shortest distance from the pawn's current position to its goal row,
    or infinity if no path exists.
    """
    start = pawn.position
    goal = pawn.goal_row

    # (f_score, h_score, order, position) 
    start_h = heuristic(start, goal)
    open_heap = [(start_h, start_h, 0, start)]
    g_score = {start: 0}
    closed = set()
    counter = 1

    while open_heap:
        _, _, _, current = heapq.heappop(open_heap)

        if current in closed:
            continue

        if current.row == goal:
            return g_score[current]

        closed.add(current)

        for neighbor in board.get_neighbors(current):
            if neighbor in closed:
                continue

            tentative_g = g_score[current] + 1
            if tentative_g < g_score.get(neighbor, float('inf')):
                g_score[neighbor] = tentative_g
                h = heuristic(neighbor, goal)
                heapq.heappush(open_heap, (tentative_g + h, h, counter, neighbor))
                counter += 1

    return float('inf')
