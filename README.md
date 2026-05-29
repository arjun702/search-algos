# Search Algorithms Visualizer

Interactive maze pathfinding visualizer built with FastAPI. Watch BFS, DFS, Dijkstra's, A*, and Greedy Best-First search algorithms explore randomized mazes step by step.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser.

## Features

- Randomized maze generation (recursive backtracker)
- Five search algorithms with animated visualization
- Adjustable maze size and playback speed
- Live stats: nodes explored, path length
