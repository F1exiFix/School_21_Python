"""Модель лабиринта с «тонкими стенами».

Лабиринт хранится как две матрицы: вертикальные стены (справа от ячейки)
и горизонтальные стены (снизу от ячейки). Лабиринт окружён внешними стенами.
"""
from __future__ import annotations
import random
from collections import deque


class Maze:
    """Лабиринт размера rows x cols."""

    def __init__(self, rows: int, cols: int) -> None:
        """Инициализирует лабиринт без внутренних стен."""
        if not (1 <= rows <= 50 and 1 <= cols <= 50):
            raise ValueError("Размер лабиринта должен быть в диапазоне 1..50")
        self.rows = rows
        self.cols = cols
        self.v_walls = [[0] * cols for _ in range(rows)]
        self.h_walls = [[0] * cols for _ in range(rows)]

    @classmethod
    def from_file(cls, path: str) -> "Maze":
        """Загружает лабиринт из файла."""
        with open(path, "r", encoding="utf-8") as f:
            tokens = f.read().split()
            
        # 1. Проверка, что есть хотя бы размеры
        if len(tokens) < 2:
            raise ValueError("Файл слишком короткий (нет размеров)")
            
        try:
            rows, cols = int(tokens[0]), int(tokens[1])
        except ValueError:
            raise ValueError("Первые два числа должны быть размерами лабиринта")

        # 2. Проверка, что хватает данных для всех стен
        expected_tokens = 2 + (rows * cols * 2)
        if len(tokens) < expected_tokens:
            raise ValueError(f"Недостаточно данных. Ожидалось {expected_tokens} чисел, получено {len(tokens)}")

        maze = cls(rows, cols)
        idx = 2
        
        # 3. Проверка, что в матрицах только 0 и 1
        for r in range(rows):
            for c in range(cols):
                val = int(tokens[idx])
                if val not in (0, 1):
                    raise ValueError(f"Ошибка: найдено число {val}. Разрешены только 0 и 1.")
                maze.v_walls[r][c] = val
                idx += 1
                
        for r in range(rows):
            for c in range(cols):
                val = int(tokens[idx])
                if val not in (0, 1):
                    raise ValueError(f"Ошибка: найдено число {val}. Разрешены только 0 и 1.")
                maze.h_walls[r][c] = val
                idx += 1
                
        return maze

    def to_file(self, path: str) -> None:
        """Сохраняет лабиринт в файл."""
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"{self.rows} {self.cols}\n")
            for r in range(self.rows):
                f.write(" ".join(str(self.v_walls[r][c])
                                 for c in range(self.cols)) + "\n")
            f.write("\n")
            for r in range(self.rows):
                f.write(" ".join(str(self.h_walls[r][c])
                                 for c in range(self.cols)) + "\n")

    def neighbors(self, r: int, c: int) -> list[tuple[int, int]]:
        """Возвращает соседние проходимые ячейки."""
        result = []
        if r > 0 and not self.h_walls[r - 1][c]:
            result.append((r - 1, c))
        if r < self.rows - 1 and not self.h_walls[r][c]:
            result.append((r + 1, c))
        if c > 0 and not self.v_walls[r][c - 1]:
            result.append((r, c - 1))
        if c < self.cols - 1 and not self.v_walls[r][c]:
            result.append((r, c + 1))
        return result

    def solve(self, start: tuple[int, int],
              finish: tuple[int, int]) -> list[tuple[int, int]] | None:
        """Находит кратчайший путь BFS от start до finish."""
        if start == finish:
            return [start]
        prev = {start: None}
        queue = deque([start])
        while queue:
            cur = queue.popleft()
            for nxt in self.neighbors(*cur):
                if nxt not in prev:
                    prev[nxt] = cur
                    if nxt == finish:
                        path = [nxt]
                        while path[-1] != start:
                            path.append(prev[path[-1]])
                        return path[::-1]
                    queue.append(nxt)
        return None

    @staticmethod
    def generate(rows: int, cols: int, seed: int | None = None) -> "Maze":
        """Генерирует идеальный лабиринт (алгоритм Эллера)."""
        rnd = random.Random(seed)
        maze = Maze(rows, cols)
        
        # 1. Изначально все стены на месте
        for r in range(rows):
            for c in range(cols):
                if c < cols - 1:
                    maze.v_walls[r][c] = 1
                if r < rows - 1:
                    maze.h_walls[r][c] = 1

        # Матрица множеств
        sets = [[0] * cols for _ in range(rows)]
        set_counter = 1

        for r in range(rows):
            # Инициализируем множества для текущей строки (сбрасываем номера)
            for c in range(cols):
                if sets[r][c] == 0:
                    sets[r][c] = set_counter
                    set_counter += 1

            # 2. Объединяем ячейки в строке (убираем вертикальные стены)
            for c in range(cols - 1):
                if sets[r][c] != sets[r][c + 1]:
                    # 50% шанс объединить
                    if rnd.choice([True, False]) or c == cols - 2 and sets[r][c] not in sets[r][:c]:
                        maze.v_walls[r][c] = 0
                        old_set = sets[r][c + 1]
                        new_set = sets[r][c]
                        for i in range(cols):
                            if sets[r][i] == old_set:
                                sets[r][i] = new_set

            # 3. Создаем проходы вниз (для всех строк, кроме последней)
            if r < rows - 1:
                # Группируем ячейки по множествам
                set_elements = {}
                for c in range(cols):
                    set_elements.setdefault(sets[r][c], []).append(c)

                for set_id, cells in set_elements.items():
                    # В каждом множестве должен быть хотя бы один проход вниз
                    guaranteed = rnd.choice(cells)
                    for c in cells:
                        if c == guaranteed or rnd.choice([True, False]):
                            maze.h_walls[r][c] = 0
                            sets[r + 1][c] = set_id # Переносим номер множества вниз
            
            # 4. Для последней строки просто объединяем все оставшиеся ячейки
            else:
                for c in range(cols - 1):
                    if sets[r][c] != sets[r][c + 1]:
                        maze.v_walls[r][c] = 0
                        old_set = sets[r][c + 1]
                        new_set = sets[r][c]
                        for i in range(cols):
                            if sets[r][i] == old_set:
                                sets[r][i] = new_set

        return maze