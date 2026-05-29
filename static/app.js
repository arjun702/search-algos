const COLORS = {
  wall: "#1e293b",
  passage: "#0f172a",
  visited: "rgba(99, 102, 241, 0.55)",
  frontier: "rgba(52, 211, 153, 0.4)",
  current: "#fbbf24",
  path: "#f472b6",
  start: "#34d399",
  end: "#f87171",
};

const ABBR = {
  bfs: "BFS",
  dfs: "DFS",
  dijkstra: "DJ",
  astar: "A*",
  greedy: "GB",
};

const state = {
  maze: null,
  algorithm: "astar",
  steps: [],
  stepIndex: 0,
  animating: false,
  paused: false,
  animFrame: null,
  lastTick: 0,
};

const canvas = document.getElementById("maze-canvas");
const ctx = canvas.getContext("2d");

const els = {
  width: document.getElementById("width"),
  height: document.getElementById("height"),
  widthVal: document.getElementById("width-val"),
  heightVal: document.getElementById("height-val"),
  speed: document.getElementById("speed"),
  speedVal: document.getElementById("speed-val"),
  algoGrid: document.getElementById("algo-grid"),
  btnGenerate: document.getElementById("btn-generate"),
  btnSolve: document.getElementById("btn-solve"),
  btnPause: document.getElementById("btn-pause"),
  btnReset: document.getElementById("btn-reset"),
  progressBar: document.getElementById("progress-bar"),
  statAlgo: document.getElementById("stat-algo"),
  statExplored: document.getElementById("stat-explored"),
  statPath: document.getElementById("stat-path"),
  statStatus: document.getElementById("stat-status"),
  overlay: document.getElementById("overlay"),
  overlayMsg: document.getElementById("overlay-msg"),
};

function setStatus(text, cls) {
  els.statStatus.textContent = text;
  els.statStatus.className = "stat-value " + cls;
}

function showOverlay(msg) {
  els.overlayMsg.textContent = msg;
  els.overlay.hidden = false;
}

function hideOverlay() {
  els.overlay.hidden = true;
}

function bindSliders() {
  const sync = (input, label) => {
    label.textContent = input.value;
    input.addEventListener("input", () => (label.textContent = input.value));
  };
  sync(els.width, els.widthVal);
  sync(els.height, els.heightVal);
  sync(els.speed, els.speedVal);
}

async function loadAlgorithms() {
  const res = await fetch("/api/algorithms");
  const data = await res.json();
  els.algoGrid.innerHTML = "";

  for (const algo of data.algorithms) {
    const btn = document.createElement("button");
    btn.className = "algo-btn" + (algo.id === state.algorithm ? " active" : "");
    btn.dataset.id = algo.id;
    btn.innerHTML = `
      <span class="abbr">${ABBR[algo.id] || algo.id.slice(0, 2).toUpperCase()}</span>
      <span>${algo.name}</span>
    `;
    btn.addEventListener("click", () => selectAlgorithm(algo.id));
    els.algoGrid.appendChild(btn);
  }
}

function selectAlgorithm(id) {
  state.algorithm = id;
  document.querySelectorAll(".algo-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.id === id);
  });
}

function resizeCanvas() {
  if (!state.maze) return;
  const wrap = canvas.parentElement;
  const maxW = wrap.clientWidth - 48;
  const maxH = wrap.clientHeight - 48;
  const { width, height } = state.maze;
  const cellSize = Math.max(2, Math.floor(Math.min(maxW / width, maxH / height)));
  canvas.width = width * cellSize;
  canvas.height = height * cellSize;
  canvas.dataset.cellSize = cellSize;
}

function drawMaze(overlay = {}) {
  if (!state.maze) return;

  const { grid, start, end, width, height } = state.maze;
  const cellSize = Number(canvas.dataset.cellSize) || 8;
  const visited = new Set((overlay.visited || []).map(([x, y]) => `${x},${y}`));
  const frontier = new Set((overlay.frontier || []).map(([x, y]) => `${x},${y}`));
  const pathSet = new Set((overlay.path || []).map(([x, y]) => `${x},${y}`));
  const current = overlay.current;

  ctx.clearRect(0, 0, canvas.width, canvas.height);

  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const key = `${x},${y}`;
      let color;

      if (grid[y][x] === 1) {
        color = COLORS.wall;
      } else if (pathSet.has(key)) {
        color = COLORS.path;
      } else if (current && current[0] === x && current[1] === y) {
        color = COLORS.current;
      } else if (frontier.has(key)) {
        color = COLORS.frontier;
      } else if (visited.has(key)) {
        color = COLORS.visited;
      } else {
        color = COLORS.passage;
      }

      ctx.fillStyle = color;
      ctx.fillRect(x * cellSize, y * cellSize, cellSize, cellSize);
    }
  }

  const drawMarker = (pos, color, inset = 0.15) => {
    const px = pos[0] * cellSize + cellSize * inset;
    const py = pos[1] * cellSize + cellSize * inset;
    const size = cellSize * (1 - inset * 2);
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.roundRect(px, py, size, size, cellSize * 0.2);
    ctx.fill();
  };

  drawMarker(start, COLORS.start, 0.1);
  drawMarker(end, COLORS.end, 0.1);
}

async function generateMaze() {
  stopAnimation();
  hideOverlay();
  setStatus("Generating…", "status-running");

  const res = await fetch("/api/maze/generate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      width: Number(els.width.value),
      height: Number(els.height.value),
    }),
  });

  state.maze = await res.json();
  state.steps = [];
  state.stepIndex = 0;
  els.progressBar.style.width = "0%";
  els.statExplored.textContent = "—";
  els.statPath.textContent = "—";
  els.statAlgo.textContent = "—";
  els.btnReset.disabled = true;
  els.btnPause.disabled = true;

  resizeCanvas();
  drawMaze();
  setStatus("Ready", "status-idle");
}

async function solveMaze() {
  if (!state.maze || state.animating) return;

  stopAnimation();
  hideOverlay();
  setStatus("Solving…", "status-running");
  els.btnSolve.disabled = true;

  let result;
  try {
    const res = await fetch("/api/maze/solve", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        grid: state.maze.grid,
        start: state.maze.start,
        end: state.maze.end,
        algorithm: state.algorithm,
      }),
    });

    result = await res.json();

    if (!res.ok) {
      const detail = result.detail;
      const msg = typeof detail === "string"
        ? detail
        : Array.isArray(detail)
          ? detail.map((d) => d.msg).join(", ")
          : "Request failed";
      throw new Error(msg);
    }
  } catch (err) {
    showOverlay(err.message || "Something went wrong");
    setStatus("Error", "status-error");
    els.btnSolve.disabled = false;
    return;
  }

  state.steps = result.steps || [];
  state.stepIndex = 0;
  state.paused = false;

  els.statAlgo.textContent = result.algorithm_name || "—";
  els.statExplored.textContent = result.nodes_explored ?? "—";
  els.statPath.textContent = result.found ? result.path.length : "—";
  els.btnPause.disabled = false;
  els.btnReset.disabled = false;

  if (!result.found) {
    drawMaze(state.steps[state.steps.length - 1] || {});
    showOverlay("No path found!");
    setStatus("No path", "status-error");
    els.btnSolve.disabled = false;
    return;
  }

  state.animating = true;
  setStatus("Running", "status-running");
  els.btnPause.textContent = "";
  els.btnPause.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="6" y="4" width="4" height="16"/><rect x="14" y="4" width="4" height="16"/></svg> Pause`;
  animateSteps(result);
}

function animateSteps(result) {
  const tick = (timestamp) => {
    if (!state.animating || state.paused) return;

    const speed = Number(els.speed.value);
    const interval = Math.max(5, 105 - speed);

    if (timestamp - state.lastTick >= interval) {
      state.lastTick = timestamp;

      if (state.stepIndex < state.steps.length) {
        drawMaze(state.steps[state.stepIndex]);
        state.stepIndex++;
        const pct = (state.stepIndex / state.steps.length) * 100;
        els.progressBar.style.width = pct + "%";
      } else {
        finishAnimation(result);
        return;
      }
    }

    state.animFrame = requestAnimationFrame(tick);
  };

  state.lastTick = 0;
  state.animFrame = requestAnimationFrame(tick);
}

function finishAnimation(result) {
  state.animating = false;
  const finalStep = state.steps[state.steps.length - 1];
  drawMaze(finalStep);
  els.progressBar.style.width = "100%";
  setStatus("Complete", "status-done");
  els.btnSolve.disabled = false;
  els.btnPause.disabled = true;
}

function stopAnimation() {
  state.animating = false;
  state.paused = false;
  if (state.animFrame) {
    cancelAnimationFrame(state.animFrame);
    state.animFrame = null;
  }
}

function togglePause() {
  if (!state.animating) return;
  state.paused = !state.paused;

  if (state.paused) {
    setStatus("Paused", "status-idle");
    els.btnPause.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="5 3 19 12 5 21 5 3"/></svg> Resume`;
  } else {
    setStatus("Running", "status-running");
    els.btnPause.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="6" y="4" width="4" height="16"/><rect x="14" y="4" width="4" height="16"/></svg> Pause`;
    state.lastTick = 0;
    state.animFrame = requestAnimationFrame(() =>
      animateSteps({ path: state.steps[state.steps.length - 1]?.path })
    );
  }
}

function resetView() {
  stopAnimation();
  state.steps = [];
  state.stepIndex = 0;
  els.progressBar.style.width = "0%";
  hideOverlay();
  els.btnPause.disabled = true;
  els.btnReset.disabled = true;
  els.btnSolve.disabled = false;
  els.statExplored.textContent = "—";
  els.statPath.textContent = "—";
  els.statAlgo.textContent = "—";
  setStatus("Ready", "status-idle");
  drawMaze();
}

els.btnGenerate.addEventListener("click", generateMaze);
els.btnSolve.addEventListener("click", solveMaze);
els.btnPause.addEventListener("click", togglePause);
els.btnReset.addEventListener("click", resetView);
window.addEventListener("resize", () => {
  resizeCanvas();
  if (state.steps.length && state.stepIndex > 0) {
    drawMaze(state.steps[Math.min(state.stepIndex - 1, state.steps.length - 1)]);
  } else {
    drawMaze();
  }
});

bindSliders();
loadAlgorithms().then(generateMaze);
