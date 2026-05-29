import heapq
from collections import deque
from typing import Callable, TypedDict


class Step(TypedDict):
    visited: list[list[int]]
    frontier: list[list[int]]
    current: list[int] | None
    path: list[list[int]]


class SolveResult(TypedDict):
    steps: list[Step]
    path: list[list[int]]
    found: bool
    nodes_explored: int


def _manhattan(a: list[int], b: list[int]) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def _neighbors(x: int, y: int, grid: list[list[int]]) -> list[list[int]]:
    h, w = len(grid), len(grid[0])
    result = []
    for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        nx, ny = x + dx, y + dy
        if 0 <= nx < w and 0 <= ny < h and grid[ny][nx] == 0:
            result.append([nx, ny])
    return result


def _reconstruct_path(came_from: dict[tuple[int, int], tuple[int, int] | None], end: list[int]) -> list[list[int]]:
    path: list[list[int]] = []
    current: tuple[int, int] | None = (end[0], end[1])
    while current is not None:
        path.append([current[0], current[1]])
        current = came_from.get(current)
    path.reverse()
    return path


def _run_search(
    grid: list[list[int]],
    start: list[int],
    end: list[int],
    pop_fn: Callable,
    push_fn: Callable,
    key_fn: Callable[[list[int], int], float],
    record_every: int = 1,
) -> SolveResult:
    sx, sy = start
    ex, ey = end
    start_key = (sx, sy)
    end_key = (ex, ey)

    g_score: dict[tuple[int, int], int] = {start_key: 0}
    came_from: dict[tuple[int, int], tuple[int, int] | None] = {start_key: None}
    visited_set: set[tuple[int, int]] = set()
    frontier_set: set[tuple[int, int]] = {start_key}

    heap: list[tuple[float, int, int, int]] = []
    counter = 0
    push_fn(heap, key_fn(start, 0), counter, sx, sy)
    counter += 1

    steps: list[Step] = []
    nodes_explored = 0
    found = False
    step_count = 0

    while heap:
        _, _, cx, cy = pop_fn(heap)
        current = (cx, cy)

        if current in visited_set:
            continue

        visited_set.add(current)
        frontier_set.discard(current)
        nodes_explored += 1

        if current == end_key:
            found = True
            final_path = _reconstruct_path(came_from, end)
            steps.append({
                "visited": [[x, y] for x, y in visited_set],
                "frontier": [],
                "current": [cx, cy],
                "path": final_path,
            })
            break

        for nb in _neighbors(cx, cy, grid):
            nx, ny = nb
            nb_key = (nx, ny)
            if nb_key in visited_set:
                continue
            tentative_g = g_score[current] + 1
            if nb_key not in g_score or tentative_g < g_score[nb_key]:
                g_score[nb_key] = tentative_g
                came_from[nb_key] = current
                if nb_key not in frontier_set:
                    frontier_set.add(nb_key)
                    push_fn(heap, key_fn(nb, tentative_g), counter, nx, ny)
                    counter += 1

        step_count += 1
        if step_count % record_every == 0:
            steps.append({
                "visited": [[x, y] for x, y in visited_set],
                "frontier": [[x, y] for x, y in frontier_set],
                "current": [cx, cy],
                "path": [],
            })

    path = _reconstruct_path(came_from, end) if found else []
    return {
        "steps": steps,
        "path": path,
        "found": found,
        "nodes_explored": nodes_explored,
    }


def _heap_pop(heap: list) -> tuple:
    return heapq.heappop(heap)


def _heap_push(heap: list, priority: float, counter: int, x: int, y: int) -> None:
    heapq.heappush(heap, (priority, counter, x, y))


def solve_bfs(grid: list[list[int]], start: list[int], end: list[int]) -> SolveResult:
    sx, sy = start
    ex, ey = end
    start_key = (sx, sy)
    end_key = (ex, ey)

    queue: deque[tuple[int, int]] = deque([start_key])
    visited: set[tuple[int, int]] = {start_key}
    came_from: dict[tuple[int, int], tuple[int, int] | None] = {start_key: None}
    steps: list[Step] = []
    nodes_explored = 0
    found = False
    step_count = 0

    while queue:
        cx, cy = queue.popleft()
        nodes_explored += 1

        if (cx, cy) == end_key:
            found = True
            final_path = _reconstruct_path(came_from, end)
            steps.append({
                "visited": [[x, y] for x, y in visited],
                "frontier": [[x, y] for x, y in queue],
                "current": [cx, cy],
                "path": final_path,
            })
            break

        for nb in _neighbors(cx, cy, grid):
            nx, ny = nb
            nb_key = (nx, ny)
            if nb_key not in visited:
                visited.add(nb_key)
                came_from[nb_key] = (cx, cy)
                queue.append(nb_key)

        step_count += 1
        if step_count % 2 == 0:
            steps.append({
                "visited": [[x, y] for x, y in visited],
                "frontier": [[x, y] for x, y in queue],
                "current": [cx, cy],
                "path": [],
            })

    path = _reconstruct_path(came_from, end) if found else []
    return {"steps": steps, "path": path, "found": found, "nodes_explored": nodes_explored}


def solve_dfs(grid: list[list[int]], start: list[int], end: list[int]) -> SolveResult:
    sx, sy = start
    ex, ey = end
    start_key = (sx, sy)
    end_key = (ex, ey)

    stack: list[tuple[int, int]] = [start_key]
    visited: set[tuple[int, int]] = set()
    came_from: dict[tuple[int, int], tuple[int, int] | None] = {start_key: None}
    steps: list[Step] = []
    nodes_explored = 0
    found = False
    step_count = 0

    while stack:
        cx, cy = stack.pop()
        if (cx, cy) in visited:
            continue
        visited.add((cx, cy))
        nodes_explored += 1

        if (cx, cy) == end_key:
            found = True
            final_path = _reconstruct_path(came_from, end)
            steps.append({
                "visited": [[x, y] for x, y in visited],
                "frontier": [[x, y] for x, y in stack],
                "current": [cx, cy],
                "path": final_path,
            })
            break

        for nb in _neighbors(cx, cy, grid):
            nx, ny = nb
            nb_key = (nx, ny)
            if nb_key not in visited:
                came_from[nb_key] = (cx, cy)
                stack.append(nb_key)

        step_count += 1
        if step_count % 2 == 0:
            steps.append({
                "visited": [[x, y] for x, y in visited],
                "frontier": [[x, y] for x, y in stack],
                "current": [cx, cy],
                "path": [],
            })

    path = _reconstruct_path(came_from, end) if found else []
    return {"steps": steps, "path": path, "found": found, "nodes_explored": nodes_explored}


def solve_dijkstra(grid: list[list[int]], start: list[int], end: list[int]) -> SolveResult:
    return _run_search(
        grid, start, end,
        pop_fn=_heap_pop,
        push_fn=_heap_push,
        key_fn=lambda pos, g: float(g),
        record_every=2,
    )


def solve_astar(grid: list[list[int]], start: list[int], end: list[int]) -> SolveResult:
    return _run_search(
        grid, start, end,
        pop_fn=_heap_pop,
        push_fn=_heap_push,
        key_fn=lambda pos, g: g + _manhattan(pos, end),
        record_every=2,
    )


def solve_greedy(grid: list[list[int]], start: list[int], end: list[int]) -> SolveResult:
    return _run_search(
        grid, start, end,
        pop_fn=_heap_pop,
        push_fn=_heap_push,
        key_fn=lambda pos, g: float(_manhattan(pos, end)),
        record_every=2,
    )


ALGORITHMS = {
    "bfs": ("Breadth-First Search", solve_bfs),
    "dfs": ("Depth-First Search", solve_dfs),
    "dijkstra": ("Dijkstra's Algorithm", solve_dijkstra),
    "astar": ("A* Search", solve_astar),
    "greedy": ("Greedy Best-First", solve_greedy),
}
