import random
from typing import TypedDict


class MazeData(TypedDict):
    width: int
    height: int
    grid: list[list[int]]
    start: list[int]
    end: list[int]


def generate_maze(width: int, height: int, seed: int | None = None) -> MazeData:
    """Generate a perfect maze using recursive backtracker."""
    if seed is not None:
        random.seed(seed)

    # Internal grid: 1 = wall, 0 = passage. Odd dimensions for cell centers.
    w = width if width % 2 == 1 else width + 1
    h = height if height % 2 == 1 else height + 1
    w = max(w, 11)
    h = max(h, 11)

    grid = [[1] * w for _ in range(h)]

    def neighbors(cx: int, cy: int) -> list[tuple[int, int]]:
        result = []
        for dx, dy in ((0, -2), (2, 0), (0, 2), (-2, 0)):
            nx, ny = cx + dx, cy + dy
            if 1 <= nx < w - 1 and 1 <= ny < h - 1 and grid[ny][nx] == 1:
                result.append((nx, ny))
        return result

    stack: list[tuple[int, int]] = [(1, 1)]
    grid[1][1] = 0

    while stack:
        cx, cy = stack[-1]
        nbs = neighbors(cx, cy)
        if not nbs:
            stack.pop()
            continue
        nx, ny = random.choice(nbs)
        grid[cy + (ny - cy) // 2][cx + (nx - cx) // 2] = 0
        grid[ny][nx] = 0
        stack.append((nx, ny))

    start = [1, 1]
    end = [w - 2, h - 2]
    grid[start[1]][start[0]] = 0
    grid[end[1]][end[0]] = 0

    return {
        "width": w,
        "height": h,
        "grid": grid,
        "start": start,
        "end": end,
    }
