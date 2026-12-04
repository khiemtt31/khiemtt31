(() => {
  const GRID = 20;
  const BASE_STEP_MS = 115;
  const MIN_STEP_MS = 65;
  const STORAGE_KEY = "khiemtt31_snake_best";

  const canvas = document.getElementById("board");
  const ctx = canvas.getContext("2d");
  const scoreEl = document.getElementById("score");
  const bestEl = document.getElementById("best");
  const overlayEl = document.getElementById("overlay");
  const titleEl = document.getElementById("overlay-title");
  const subEl = document.getElementById("overlay-sub");
  const startBtn = document.getElementById("start-btn");

  const DIRS = {
    up: { x: 0, y: -1 },
    down: { x: 0, y: 1 },
    left: { x: -1, y: 0 },
    right: { x: 1, y: 0 },
  };

  let snake = [];
  let dir = DIRS.right;
  let queue = [];
  let food = { x: 14, y: 10 };
  let score = 0;
  let best = Number(localStorage.getItem(STORAGE_KEY) || "0");
  let running = false;
  let paused = false;
  let lastTick = 0;
  let touchStart = null;

  bestEl.textContent = String(best);

  function cssVar(name) {
    return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  }

  function resizeCanvas() {
    const dpr = window.devicePixelRatio || 1;
    const rect = canvas.getBoundingClientRect();
    const size = Math.max(240, Math.round(rect.width * dpr));
    if (canvas.width !== size || canvas.height !== size) {
      canvas.width = size;
      canvas.height = size;
    }
  }

  function spawnFood() {
    const occupied = new Set(snake.map((s) => `${s.x},${s.y}`));
    const free = [];
    for (let y = 0; y < GRID; y += 1) {
      for (let x = 0; x < GRID; x += 1) {
        if (!occupied.has(`${x},${y}`)) free.push({ x, y });
      }
    }
    if (free.length === 0) return null;
    return free[Math.floor(Math.random() * free.length)];
  }

  function resetState() {
    snake = [
      { x: 6, y: 10 },
      { x: 5, y: 10 },
      { x: 4, y: 10 },
    ];
    dir = DIRS.right;
    queue = [];
    score = 0;
    scoreEl.textContent = "0";
    food = spawnFood() || { x: 14, y: 10 };
  }

  function showOverlay(title, sub, buttonText) {
    titleEl.textContent = title;
    subEl.textContent = sub;
    startBtn.textContent = buttonText;
    overlayEl.hidden = false;
  }

  function startGame() {
    resetState();
    running = true;
    paused = false;
    lastTick = performance.now();
    overlayEl.hidden = true;
    draw();
  }

  function endGame(won = false) {
    running = false;
    const msg = won
      ? `Board cleared with ${score} points.`
      : `Final score: ${score}. Press Enter, Space, or Play again.`;
    showOverlay(won ? "You win" : "Game over", msg, "Play again");
  }

  function togglePause() {
    if (!running) return;
    paused = !paused;
    if (paused) {
      showOverlay("Paused", "Press Space or Resume to continue.", "Resume");
    } else {
      lastTick = performance.now();
      overlayEl.hidden = true;
    }
  }

  function queueDirection(nextDir) {
    const ref = queue.length > 0 ? queue[queue.length - 1] : dir;
    if (nextDir.x + ref.x === 0 && nextDir.y + ref.y === 0) return;
    if (nextDir.x === ref.x && nextDir.y === ref.y) return;
    if (queue.length < 2) queue.push(nextDir);
  }

  function step() {
    if (queue.length > 0) dir = queue.shift();
    const head = { x: snake[0].x + dir.x, y: snake[0].y + dir.y };

    if (head.x < 0 || head.x >= GRID || head.y < 0 || head.y >= GRID) {
      endGame(false);
      return;
    }

    const willEat = food && head.x === food.x && head.y === food.y;
    const bodyLimit = willEat ? snake.length : snake.length - 1;
    for (let i = 0; i < bodyLimit; i += 1) {
      if (snake[i].x === head.x && snake[i].y === head.y) {
        endGame(false);
        return;
      }
    }

    snake.unshift(head);
    if (willEat) {
      score += 1;
      scoreEl.textContent = String(score);
      if (score > best) {
        best = score;
        bestEl.textContent = String(best);
        localStorage.setItem(STORAGE_KEY, String(best));
      }
      food = spawnFood();
      if (!food) {
        endGame(true);
        return;
      }
    } else {
      snake.pop();
    }
  }

  function draw() {
    resizeCanvas();
    const size = canvas.width;
    const cell = size / GRID;
    ctx.clearRect(0, 0, size, size);

    // Subtle grid lines
    ctx.strokeStyle = cssVar("--grid-line");
    ctx.lineWidth = 1;
    ctx.beginPath();
    for (let i = 1; i < GRID; i += 1) {
      const p = Math.round(i * cell) + 0.5;
      ctx.moveTo(p, 0);
      ctx.lineTo(p, size);
      ctx.moveTo(0, p);
      ctx.lineTo(size, p);
    }
    ctx.stroke();

    // Food
    if (food) {
      ctx.fillStyle = cssVar("--food");
      ctx.beginPath();
      ctx.arc((food.x + 0.5) * cell, (food.y + 0.5) * cell, cell * 0.34, 0, Math.PI * 2);
      ctx.fill();
    }

    // Snake segments
    const headCol = cssVar("--snake-head");
    const bodyCol = cssVar("--snake-body");
    for (let i = snake.length - 1; i >= 0; i -= 1) {
      const seg = snake[i];
      const pad = cell * 0.1;
      const w = cell - pad * 2;
      const r = Math.max(3, cell * 0.22);
      ctx.fillStyle = i === 0 ? headCol : bodyCol;
      ctx.beginPath();
      ctx.roundRect(seg.x * cell + pad, seg.y * cell + pad, w, w, r);
      ctx.fill();
    }
  }

  function loop(now) {
    if (running && !paused) {
      const interval = Math.max(MIN_STEP_MS, BASE_STEP_MS - score * 1.5);
      if (now - lastTick >= interval) {
        lastTick = now;
        step();
      }
      draw();
    }
    requestAnimationFrame(loop);
  }

  window.addEventListener("keydown", (e) => {
    const key = e.key.toLowerCase();
    const map = {
      arrowup: DIRS.up, w: DIRS.up,
      arrowdown: DIRS.down, s: DIRS.down,
      arrowleft: DIRS.left, a: DIRS.left,
      arrowright: DIRS.right, d: DIRS.right,
    };
    if (map[key]) {
      e.preventDefault();
      if (!running) startGame();
      queueDirection(map[key]);
      return;
    }
    if (key === " " || key === "enter") {
      e.preventDefault();
      if (!running) startGame();
      else if (key === " ") togglePause();
    }
  });

  document.querySelectorAll("[data-dir]").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (!running) startGame();
      else if (paused) togglePause();
      queueDirection(DIRS[btn.dataset.dir]);
    });
  });

  canvas.addEventListener("pointerdown", (e) => {
    touchStart = { x: e.clientX, y: e.clientY };
  });

  canvas.addEventListener("pointerup", (e) => {
    if (!touchStart) return;
    const dx = e.clientX - touchStart.x;
    const dy = e.clientY - touchStart.y;
    touchStart = null;
    if (Math.hypot(dx, dy) < 18) return;
    if (!running) startGame();
    if (Math.abs(dx) > Math.abs(dy)) {
      queueDirection(dx > 0 ? DIRS.right : DIRS.left);
    } else {
      queueDirection(dy > 0 ? DIRS.down : DIRS.up);
    }
  });

  startBtn.addEventListener("click", () => {
    if (paused) togglePause();
    else startGame();
  });

  window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", draw);
  window.addEventListener("resize", draw);

  resetState();
  draw();
  requestAnimationFrame(loop);
})();
