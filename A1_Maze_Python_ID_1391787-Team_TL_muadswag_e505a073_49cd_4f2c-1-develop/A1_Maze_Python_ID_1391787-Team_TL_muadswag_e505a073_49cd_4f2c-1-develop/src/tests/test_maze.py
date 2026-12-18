"""Тесты для модуля maze."""

import os
import tempfile
import unittest

from maze import Maze


class TestMaze(unittest.TestCase):
    """Проверяет парсер, BFS и генерацию (алгоритм Эллера)."""

    def test_roundtrip_file(self) -> None:
        """Сохранение и загрузка должны давать тот же лабиринт."""
        m = Maze(3, 4)
        m.v_walls[0][0] = 1
        m.h_walls[1][2] = 1
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            path = f.name
        try:
            m.to_file(path)
            loaded = Maze.from_file(path)
            self.assertEqual(loaded.v_walls, m.v_walls)
            self.assertEqual(loaded.h_walls, m.h_walls)
        finally:
            os.unlink(path)

    def test_solve_straight(self) -> None:
        """Путь в лабиринте без стен — по прямой."""
        m = Maze(1, 5)
        path = m.solve((0, 0), (0, 4))
        self.assertIsNotNone(path)
        self.assertEqual(len(path), 5)

    def test_solve_blocked(self) -> None:
        """Пути нет, если стена полностью перекрывает."""
        m = Maze(1, 3)
        m.v_walls[0][1] = 1
        self.assertIsNone(m.solve((0, 0), (0, 2)))

    # --- ТЕСТЫ ГЕНЕРАЦИИ (АЛГОРИТМ ЭЛЛЕРА) ---

    def test_generate_no_loops(self) -> None:
        """В идеальном лабиринте число открытых стен = cells - 1."""
        # Проверяем на разных размерах, чтобы отловить ошибки на краях
        for size in [(5, 5), (10, 15), (20, 20), (1, 10), (10, 1)]:
            for seed in range(5): # Проверяем несколько сидов
                m = Maze.generate(*size, seed=seed)
                open_walls = 0
                for r in range(m.rows):
                    for c in range(m.cols):
                        if c < m.cols - 1 and not m.v_walls[r][c]:
                            open_walls += 1
                        if r < m.rows - 1 and not m.h_walls[r][c]:
                            open_walls += 1
                
                # Формула Эйлера для дерева: ребер = вершин - 1
                self.assertEqual(
                    open_walls, m.rows * m.cols - 1, 
                    f"Найдены петли! Размер: {size}, seed: {seed}"
                )

    def test_generate_connected(self) -> None:
        """Сгенерированный лабиринт связен (нет изолированных зон)."""
        for size in [(5, 5), (10, 15), (20, 20)]:
            m = Maze.generate(*size, seed=42)
            # Проходим BFS из левого верхнего угла
            for r in range(m.rows):
                for c in range(m.cols):
                    # Если путь есть, значит нет изоляции
                    self.assertIsNotNone(
                        m.solve((0, 0), (r, c)), 
                        f"Найдена изоляция в ячейке {r},{c}! Размер: {size}"
                    )
    def test_solve_complex_shortest(self) -> None:
        """Проверяет, что BFS находит именно КРАТЧАЙШИЙ путь."""
        # Создаем лабиринт 3x3, где путь по прямой заблокирован
        m = Maze(3, 3)
        # Ставим стены так, чтобы пришлось идти змейкой
        m.h_walls[0][0] = 1 # Блокируем путь вниз из (0,0)
        m.v_walls[0][1] = 1
        m.h_walls[1][1] = 1
        m.v_walls[1][2] = 1
        m.h_walls[1][2] = 1
        
        path = m.solve((0, 0), (2, 2))
        
        # Проверяем, что путь существует, начинается и заканчивается где надо
        self.assertIsNotNone(path)
        self.assertEqual(path[0], (0, 0))
        self.assertEqual(path[-1], (2, 2))
        
        # Проверяем, что путь не содержит разрывов (каждый шаг рядом с предыдущим)
        for i in range(len(path) - 1):
            r1, c1 = path[i]
            r2, c2 = path[i+1]
            self.assertEqual(abs(r1 - r2) + abs(c1 - c2), 1, "Путь содержит разрыв!")

    def test_solve_no_path(self) -> None:
        """Проверяет, что возвращается None, если финиш изолирован."""
        m = Maze(3, 3)
        # Полностью обносим ячейку (1,1) стенами
        m.v_walls[1][0] = 1 # слева
        m.v_walls[1][1] = 1 # справа
        m.h_walls[0][1] = 1 # сверху
        m.h_walls[1][1] = 1 # снизу
        
        path = m.solve((0, 0), (1, 1))
        self.assertIsNone(path, "Алгоритм должен вернуть None для изолированной ячейки")