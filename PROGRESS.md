# Learn2Slither — progress

**Status: mandatory DONE & verified.** Q-learning agent; 1000-session model reaches
length ~29 and survives the step cap (objective is length ≥10).

## Modules (kept modular, as the subject asks)
- `environment.py` — 10×10 board, snake (len 3), 2 green + 1 red apples, grow/shrink/
  death rules. **State = snake vision only** (the cross through the head), distilled
  to per-direction (danger, green-in-line, red-in-line) — nothing beyond vision.
- `agent.py` — Q-table, epsilon-greedy, Q-update `Q += α(r + γ max Q' − Q)`,
  JSON save/load, `-dontlearn` freeze.
- `gui.py` — tkinter board window (blue snake / green / red), used for `-visual on`.
- `snake.py` — CLI: `-sessions -save -load -visual on/off -dontlearn -step-by-step
  -speed -seed`. Prints vision + action in the terminal, board in the window,
  and `Game over, max length = …, max duration = …`.

## Models (required deliverables, committed in models/)
Trained on 1, 10, 100, 1000 sessions. Greedy (`-dontlearn`) evaluation:

| model | max length | max duration |
|------|-----------|--------------|
| 1sess    | 4  | 36 |
| 10sess   | 5  | 11 |
| 100sess  | 7  | 27 |
| 1000sess | 29 | 1000 (cap) |

## Rewards / design notes
- green +20, red −15, death −50, plus ±1 shaping toward the nearest green apple.
- Each training session is a fresh random board; base `-seed` keeps a run reproducible.
- Per-session step cap = 1000 (a snake that never dies would otherwise loop forever).

**Run:** `python3 test_snake.py` (mechanics + learning). Play a model:
`python3 snake.py -visual on -load models/1000sess.json -sessions 5 -dontlearn`

## Next (bonus, only if mandatory perfect)
- Higher lengths; fancier display/lobby/stats; board size as an argument.
