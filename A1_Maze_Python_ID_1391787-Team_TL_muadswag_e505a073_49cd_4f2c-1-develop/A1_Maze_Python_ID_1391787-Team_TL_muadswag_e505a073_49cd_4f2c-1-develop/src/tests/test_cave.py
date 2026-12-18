"""Тесты для модуля cave."""

import unittest
from cave import Cave


class TestCave(unittest.TestCase):
    """Проверяет клеточный автомат."""

    def test_alive_neighbors_border(self) -> None:
        """Проверяет, что клетки за пределами считаются живыми."""
        c = Cave(3, 3)
        # Угловая клетка (0,0) имеет 5 соседей за пределами (сверху, слева, диагонали)
        # и 3 соседа внутри (если они 0).
        self.assertEqual(c.alive_neighbors(0, 0), 5)

    def test_step_birth_and_death(self) -> None:
        """Мёртвая клетка рождается, живая умирает."""
        c = Cave(3, 3)
        c.grid = [[1, 1, 1],
                  [1, 0, 1],
                  [1, 1, 1]]
        # Центр мертв. У него 8 живых соседей. Рождается при birth < 8.
        c.step(birth=4, death=3)
        self.assertEqual(c.grid[1][1], 1)

    def test_generate_cave(self) -> None:
        """Проверяет, что генератор создает правильный размер."""
        c = Cave.generate(10, 10, 0.5, seed=42)
        self.assertEqual(c.rows, 10)
        self.assertEqual(c.cols, 10)
        self.assertEqual(len(c.grid), 10)

    """Проверяет клеточный автомат."""

    def test_alive_neighbors_border(self) -> None:
        """Проверяет, что клетки за пределами считаются живыми."""
        c = Cave(3, 3)
        # Угловая клетка (0,0) имеет 5 соседей за пределами (сверху, слева, диагонали)
        # и 3 соседа внутри (если они 0).
        self.assertEqual(c.alive_neighbors(0, 0), 5)

    def test_step_birth_and_death(self) -> None:
        """Мёртвая клетка рождается, живая умирает."""
        c = Cave(3, 3)
        c.grid = [[1, 1, 1],
                  [1, 0, 1],
                  [1, 1, 1]]
        # Центр мертв. У него 8 живых соседей. Рождается при birth < 8.
        c.step(birth=4, death=3)
        self.assertEqual(c.grid[1][1], 1)

    def test_generate_cave(self) -> None:
        """Проверяет, что генератор создает правильный размер."""
        c = Cave.generate(10, 10, 0.5, seed=42)
        self.assertEqual(c.rows, 10)
        self.assertEqual(c.cols, 10)
        self.assertEqual(len(c.grid), 10)

if __name__ == "__main__":
    unittest.main()