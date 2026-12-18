"""Модель пещеры и клеточный автомат."""

import random


class Cave:
    """Пещера размера rows x cols."""

    def __init__(self, rows: int, cols: int) -> None:
        """Создаёт пустую пещеру."""
        if not (1 <= rows <= 50 and 1 <= cols <= 50):
            raise ValueError("Размер пещеры должен быть в диапазоне 1..50")
        self.rows = rows
        self.cols = cols
        self.grid = [[0] * cols for _ in range(rows)]

    @classmethod
    def from_file(cls, path: str) -> "Cave":
        """Загружает пещеру из файла."""
        with open(path, "r", encoding="utf-8") as f:
            tokens = f.read().split()
        rows, cols = int(tokens[0]), int(tokens[1])
        cave = cls(rows, cols)
        idx = 2
        for r in range(rows):
            for c in range(cols):
                cave.grid[r][c] = int(tokens[idx]); idx += 1
        return cave

    @staticmethod
    def generate(rows: int, cols: int, init_chance: float, seed: int | None = None) -> "Cave":
        """Генерирует случайную пещеру с заданной вероятностью живых клеток."""
        rnd = random.Random(seed)
        cave = Cave(rows, cols)
        for r in range(rows):
            for c in range(cols):
                if rnd.random() < init_chance:
                    cave.grid[r][c] = 1
        return cave

    def alive_neighbors(self, r: int, c: int) -> int:
        """Считает «живых» соседей (8 направлений). 
        Клетки за пределами пещеры считаются ЖИВЫМИ.
        """
        count = 0
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = r + dr, c + dc
                # Если сосед за пределами — он живой (1)
                if not (0 <= nr < self.rows and 0 <= nc < self.cols):
                    count += 1
                else:
                    count += self.grid[nr][nc]
        return count

    def step(self, birth: int, death: int) -> bool:
        """Один шаг клеточного автомата."""
        new_grid = [[0] * self.cols for _ in range(self.rows)]
        changed = False
        for r in range(self.rows):
            for c in range(self.cols):
                n = self.alive_neighbors(r, c)
                if self.grid[r][c] == 1:
                    new_grid[r][c] = 1 if n >= death else 0
                else:
                    new_grid[r][c] = 1 if n > birth else 0
                if new_grid[r][c] != self.grid[r][c]:
                    changed = True
        self.grid = new_grid
        return changed