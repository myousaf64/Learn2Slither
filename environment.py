"""Snake environment for Learn2Slither.

10x10 board, 2 green apples, 1 red apple, snake starts length 3. The agent only
ever receives the snake's *vision* (the row and column through its head), per the
subject — giving it anything more is explicitly penalised.
"""
import random

SIZE = 10
DIRECTIONS = ['UP', 'DOWN', 'LEFT', 'RIGHT']
DELTA = {'UP': (-1, 0), 'DOWN': (1, 0), 'LEFT': (0, -1), 'RIGHT': (0, 1)}

# rewards
R_GREEN = 20.0
R_RED = -15.0
R_DEATH = -50.0
R_CLOSER = 1.0
R_FARTHER = -1.0


class SnakeGame:
    def __init__(self, size=SIZE, seed=None):
        self.size = size
        self.rng = random.Random(seed)
        self.reset()

    # --- setup ---
    def reset(self):
        while True:
            head = (self.rng.randrange(self.size), self.rng.randrange(self.size))
            bd = self.rng.choice(list(DELTA.values()))
            body = [head,
                    (head[0] + bd[0], head[1] + bd[1]),
                    (head[0] + 2 * bd[0], head[1] + 2 * bd[1])]
            if all(0 <= r < self.size and 0 <= c < self.size for r, c in body) and len(set(body)) == 3:
                self.snake = body
                break
        self.green = []
        self.red = []
        for _ in range(2):
            self._spawn('green')
        self._spawn('red')
        self.done = False
        return self.state()

    def _empty_cells(self):
        occupied = set(self.snake) | set(self.green) | set(self.red)
        return [(r, c) for r in range(self.size) for c in range(self.size)
                if (r, c) not in occupied]

    def _spawn(self, kind):
        cells = self._empty_cells()
        if not cells:
            return
        cell = self.rng.choice(cells)
        (self.green if kind == 'green' else self.red).append(cell)

    # --- vision (the cross through the head) ---
    def _cell_char(self, cell):
        if cell in self.green:
            return 'G'
        if cell in self.red:
            return 'R'
        if cell == self.snake[0]:
            return 'H'
        if cell in self.snake:
            return 'S'
        return '0'

    def vision_lines(self):
        """Return {direction: [chars from head outward to the wall]}."""
        hr, hc = self.snake[0]
        lines = {}
        for d, (dr, dc) in DELTA.items():
            seq = []
            r, c = hr + dr, hc + dc
            while 0 <= r < self.size and 0 <= c < self.size:
                seq.append(self._cell_char((r, c)))
                r += dr
                c += dc
            seq.append('W')
            lines[d] = seq
        return lines

    def state(self):
        """Distil vision into a discrete key: per direction (danger, green?, red?)."""
        lines = self.vision_lines()
        key = []
        for d in DIRECTIONS:
            seq = lines[d]
            danger = seq[0] in ('W', 'S')          # adjacent cell kills
            green = 'G' in seq
            red = 'R' in seq
            key.append((danger, green, red))
        return tuple(key)

    def _nearest_green_dist(self):
        hr, hc = self.snake[0]
        return min((abs(hr - r) + abs(hc - c) for r, c in self.green), default=self.size * 2)

    # --- step ---
    def step(self, action):
        if self.done:
            raise RuntimeError('step called on finished game')
        dr, dc = DELTA[action]
        hr, hc = self.snake[0]
        new_head = (hr + dr, hc + dc)
        prev_dist = self._nearest_green_dist()

        # wall or self collision (tail moves unless we grow, so exclude last segment)
        if not (0 <= new_head[0] < self.size and 0 <= new_head[1] < self.size) \
                or new_head in self.snake[:-1]:
            self.done = True
            return self.state(), R_DEATH, True

        if new_head in self.green:
            self.green.remove(new_head)
            self.snake.insert(0, new_head)          # grow
            self._spawn('green')
            return self.state(), R_GREEN, False
        if new_head in self.red:
            self.red.remove(new_head)
            self.snake.insert(0, new_head)
            self.snake.pop()
            self.snake.pop()                        # shrink by 1 net
            self._spawn('red')
            if len(self.snake) == 0:
                self.done = True
                return self.state(), R_DEATH, True
            return self.state(), R_RED, False

        # ordinary move
        self.snake.insert(0, new_head)
        self.snake.pop()
        shaping = R_CLOSER if self._nearest_green_dist() < prev_dist else R_FARTHER
        return self.state(), shaping, False

    def length(self):
        return len(self.snake)

    # --- terminal render of the board ---
    def render_board(self):
        grid = [['0'] * self.size for _ in range(self.size)]
        for r, c in self.green:
            grid[r][c] = 'G'
        for r, c in self.red:
            grid[r][c] = 'R'
        for r, c in self.snake[1:]:
            grid[r][c] = 'S'
        hr, hc = self.snake[0]
        grid[hr][hc] = 'H'
        wall = 'W' * (self.size + 2)
        return '\n'.join([wall] + ['W' + ''.join(row) + 'W' for row in grid] + [wall])
