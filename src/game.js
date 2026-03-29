const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');

const scoreEl = document.getElementById('score');
const highScoreEl = document.getElementById('highScore');
const overlayEl = document.getElementById('gameOverOverlay');
const finalScoreEl = document.getElementById('finalScore');
const restartBtn = document.getElementById('restartBtn');

const GRID_SIZE = 20;
const CELL_SIZE = canvas.width / GRID_SIZE;
const TICK_MS = 120;
const HIGH_SCORE_KEY = 'snake_high_score';

let snake = [];
let direction = { x: 1, y: 0 };
let nextDirection = { x: 1, y: 0 };
let food = { x: 0, y: 0 };
let score = 0;
let highScore = Number(localStorage.getItem(HIGH_SCORE_KEY)) || 0;
let isGameOver = false;
let gameTimer = null;

function initGame() {
  snake = [
    { x: 10, y: 10 },
    { x: 9, y: 10 },
    { x: 8, y: 10 },
  ];
  direction = { x: 1, y: 0 };
  nextDirection = { x: 1, y: 0 };
  score = 0;
  isGameOver = false;
  overlayEl.classList.add('hidden');

  spawnFood();
  updateScoreDisplay();

  if (gameTimer) {
    clearInterval(gameTimer);
  }
  gameTimer = setInterval(tick, TICK_MS);
  render();
}

function spawnFood() {
  let candidate;
  do {
    candidate = {
      x: Math.floor(Math.random() * GRID_SIZE),
      y: Math.floor(Math.random() * GRID_SIZE),
    };
  } while (snake.some((segment) => segment.x === candidate.x && segment.y === candidate.y));

  food = candidate;
}

function tick() {
  if (isGameOver) return;
  update();
  render();
}

function update() {
  direction = nextDirection;

  const newHead = {
    x: snake[0].x + direction.x,
    y: snake[0].y + direction.y,
  };

  const hitWall =
    newHead.x < 0 ||
    newHead.x >= GRID_SIZE ||
    newHead.y < 0 ||
    newHead.y >= GRID_SIZE;

  const hitSelf = snake.some((segment) => segment.x === newHead.x && segment.y === newHead.y);

  if (hitWall || hitSelf) {
    endGame();
    return;
  }

  snake.unshift(newHead);

  const ateFood = newHead.x === food.x && newHead.y === food.y;
  if (ateFood) {
    score += 10;
    if (score > highScore) {
      highScore = score;
      localStorage.setItem(HIGH_SCORE_KEY, String(highScore));
    }
    spawnFood();
  } else {
    snake.pop();
  }

  updateScoreDisplay();
}

function render() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  ctx.fillStyle = '#111827';
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  ctx.fillStyle = '#ef4444';
  drawCell(food.x, food.y);

  snake.forEach((segment, index) => {
    ctx.fillStyle = index === 0 ? '#22c55e' : '#16a34a';
    drawCell(segment.x, segment.y);
  });
}

function drawCell(x, y) {
  const padding = 1;
  ctx.fillRect(
    x * CELL_SIZE + padding,
    y * CELL_SIZE + padding,
    CELL_SIZE - padding * 2,
    CELL_SIZE - padding * 2
  );
}

function updateScoreDisplay() {
  scoreEl.textContent = String(score);
  highScoreEl.textContent = String(highScore);
}

function endGame() {
  isGameOver = true;
  clearInterval(gameTimer);
  finalScoreEl.textContent = String(score);
  overlayEl.classList.remove('hidden');
}

function handleInput(event) {
  const key = event.key.toLowerCase();

  const keyMap = {
    arrowup: { x: 0, y: -1 },
    w: { x: 0, y: -1 },
    arrowdown: { x: 0, y: 1 },
    s: { x: 0, y: 1 },
    arrowleft: { x: -1, y: 0 },
    a: { x: -1, y: 0 },
    arrowright: { x: 1, y: 0 },
    d: { x: 1, y: 0 },
  };

  const requested = keyMap[key];
  if (!requested) return;

  const isOpposite = requested.x === -direction.x && requested.y === -direction.y;
  if (!isOpposite) {
    nextDirection = requested;
  }
}

window.addEventListener('keydown', handleInput);
restartBtn.addEventListener('click', initGame);

updateScoreDisplay();
initGame();
