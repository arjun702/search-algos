from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from maze import generate_maze
from pathfinding import ALGORITHMS

app = FastAPI(title="Maze Pathfinding Visualizer")

STATIC_DIR = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class GenerateRequest(BaseModel):
    width: int = Field(default=31, ge=11, le=101)
    height: int = Field(default=31, ge=11, le=101)
    seed: int | None = None


class SolveRequest(BaseModel):
    grid: list[list[int]]
    start: list[int]
    end: list[int]
    algorithm: str = "astar"


@app.get("/")
async def index():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/algorithms")
async def list_algorithms():
    return {
        "algorithms": [
            {"id": key, "name": name}
            for key, (name, _) in ALGORITHMS.items()
        ]
    }


@app.post("/api/maze/generate")
async def create_maze(req: GenerateRequest):
    maze = generate_maze(req.width, req.height, req.seed)
    return maze


@app.post("/api/maze/solve")
async def solve_maze(req: SolveRequest):
    if req.algorithm not in ALGORITHMS:
        raise HTTPException(status_code=400, detail=f"Unknown algorithm: {req.algorithm}")

    _, solver = ALGORITHMS[req.algorithm]
    result = solver(req.grid, req.start, req.end)
    name, _ = ALGORITHMS[req.algorithm]

    return {
        "algorithm": req.algorithm,
        "algorithm_name": name,
        **result,
    }
