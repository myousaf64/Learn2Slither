"""Minimal tkinter board window for -visual on. Imported lazily (needs a display)."""
import tkinter as tk

CELL = 40
COLORS = {'H': '#1e90ff', 'S': '#4aa3ff', 'G': '#2ecc40', 'R': '#ff4136', '0': '#111111'}


class BoardWindow:
    def __init__(self, size):
        self.size = size
        self.root = tk.Tk()
        self.root.title('Learn2Slither')
        self.canvas = tk.Canvas(self.root, width=size * CELL, height=size * CELL,
                                bg='black', highlightthickness=0)
        self.canvas.pack()

    def draw(self, game):
        self.canvas.delete('all')
        grid = [['0'] * self.size for _ in range(self.size)]
        for r, c in game.green:
            grid[r][c] = 'G'
        for r, c in game.red:
            grid[r][c] = 'R'
        for r, c in game.snake[1:]:
            grid[r][c] = 'S'
        hr, hc = game.snake[0]
        grid[hr][hc] = 'H'
        for r in range(self.size):
            for c in range(self.size):
                self.canvas.create_rectangle(
                    c * CELL, r * CELL, (c + 1) * CELL, (r + 1) * CELL,
                    fill=COLORS[grid[r][c]], outline='#222222')
        self.root.update()

    def close(self):
        self.root.destroy()
