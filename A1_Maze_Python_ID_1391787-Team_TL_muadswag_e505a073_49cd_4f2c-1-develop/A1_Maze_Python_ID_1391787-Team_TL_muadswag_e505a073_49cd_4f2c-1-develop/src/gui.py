"""Графический интерфейс программы Maze (Tkinter)."""
from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import random

from maze import Maze
from cave import Cave

FIELD = 500
WALL = 2


class MazeApp:
    """Главное окно приложения."""

    def __init__(self, root: tk.Tk) -> None:
        """Создаёт интерфейс."""
        self.root = root
        self.root.title("Maze & Cave Generator")

        # Данные
        self.current_maze: Maze | None = None
        self.current_cave: Cave | None = None
        self.path = None
        self.start_point = None
        self.finish_point = None
        self.is_auto_cave_running = False # Флаг для автозапуска пещеры

        # --- ВКЛАДКИ ---
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # --- ВКЛАДКА 1: ЛАБИРИНТ ---
        self.frame_maze = tk.Frame(self.notebook)
        self.notebook.add(self.frame_maze, text="Лабиринт")
        
        self.canvas_maze = tk.Canvas(self.frame_maze, width=FIELD, height=FIELD, bg="white")
        self.canvas_maze.pack(padx=10, pady=10)
        
        panel_maze = tk.Frame(self.frame_maze)
        panel_maze.pack(fill="x", padx=10, pady=5)

        # (Здесь ваш старый код для лабиринта - кнопки, поля координат и размеров)
        tk.Label(panel_maze, text="Старт:").pack(side="left")
        self.entry_start = tk.Entry(panel_maze, width=5); self.entry_start.insert(0, "0 0"); self.entry_start.pack(side="left")
        tk.Label(panel_maze, text="Финиш:").pack(side="left")
        self.entry_finish = tk.Entry(panel_maze, width=5); self.entry_finish.insert(0, "19 19"); self.entry_finish.pack(side="left")
        tk.Label(panel_maze, text="Строки:").pack(side="left")
        self.entry_rows = tk.Entry(panel_maze, width=4); self.entry_rows.insert(0, "20"); self.entry_rows.pack(side="left")
        tk.Label(panel_maze, text="Столбцы:").pack(side="left")
        self.entry_cols = tk.Entry(panel_maze, width=4); self.entry_cols.insert(0, "20"); self.entry_cols.pack(side="left")

        tk.Button(panel_maze, text="Загрузить лабиринт", command=self.load_maze).pack(side="left", padx=2)
        tk.Button(panel_maze, text="Сгенерировать", command=self.generate_maze).pack(side="left", padx=2)
        tk.Button(panel_maze, text="Сохранить", command=self.save_maze).pack(side="left", padx=2)
        tk.Button(panel_maze, text="Найти путь", command=self.solve_maze).pack(side="left", padx=2)

        # --- ВКЛАДКА 2: ПЕЩЕРА ---
        self.frame_cave = tk.Frame(self.notebook)
        self.notebook.add(self.frame_cave, text="Пещера")

        self.canvas_cave = tk.Canvas(self.frame_cave, width=FIELD, height=FIELD, bg="white")
        self.canvas_cave.pack(padx=10, pady=10)

        panel_cave = tk.Frame(self.frame_cave)
        panel_cave.pack(fill="x", padx=10, pady=5)

        # Поля для пещеры
        tk.Label(panel_cave, text="Строки:").pack(side="left")
        self.cave_rows = tk.Entry(panel_cave, width=4); self.cave_rows.insert(0, "20"); self.cave_rows.pack(side="left")
        tk.Label(panel_cave, text="Столбцы:").pack(side="left")
        self.cave_cols = tk.Entry(panel_cave, width=4); self.cave_cols.insert(0, "20"); self.cave_cols.pack(side="left")
        
        tk.Label(panel_cave, text="Шанс (0-1):").pack(side="left")
        self.cave_chance = tk.Entry(panel_cave, width=4); self.cave_chance.insert(0, "0.45"); self.cave_chance.pack(side="left")

        tk.Label(panel_cave, text="Рождение:").pack(side="left")
        self.cave_birth = tk.Entry(panel_cave, width=3); self.cave_birth.insert(0, "3"); self.cave_birth.pack(side="left")
        tk.Label(panel_cave, text="Смерть:").pack(side="left")
        self.cave_death = tk.Entry(panel_cave, width=3); self.cave_death.insert(0, "4"); self.cave_death.pack(side="left")
        
        tk.Label(panel_cave, text="Задержка (мс):").pack(side="left")
        self.cave_delay = tk.Entry(panel_cave, width=5); self.cave_delay.insert(0, "200"); self.cave_delay.pack(side="left")

        # Кнопки пещеры
        tk.Button(panel_cave, text="Загрузить", command=self.load_cave).pack(side="left", padx=2)
        tk.Button(panel_cave, text="Сгенерировать", command=self.generate_cave).pack(side="left", padx=2)
        tk.Button(panel_cave, text="Шаг", command=self.step_cave).pack(side="left", padx=2)
        self.btn_auto = tk.Button(panel_cave, text="Авто", command=self.toggle_auto_cave)
        self.btn_auto.pack(side="left", padx=2)

    # ================= ЛАБИРИНТ (логика без изменений) =================
    def load_maze(self):
        path = filedialog.askopenfilename(title="Файл лабиринта", filetypes=[("Txt", "*.txt")])
        if path:
            try:
                self.current_maze = Maze.from_file(path)
                self.current_cave = None
                self.path = None
                self.draw_maze()
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

    def generate_maze(self):
        try:
            r, c = int(self.entry_rows.get()), int(self.entry_cols.get())
            self.current_maze = Maze.generate(r, c)
            self.path = None
            self.draw_maze()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def save_maze(self):
        if not self.current_maze: return
        path = filedialog.asksaveasfilename(defaultextension=".txt")
        if path: self.current_maze.to_file(path)

    def solve_maze(self):
        if not self.current_maze: return
        try:
            s = tuple(map(int, self.entry_start.get().split()))
            f = tuple(map(int, self.entry_finish.get().split()))
            self.path = self.current_maze.solve(s, f)
            self.start_point, self.finish_point = s, f
            self.draw_maze()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def draw_maze(self):
        self.canvas_maze.delete("all")
        if not self.current_maze: return
        m = self.current_maze
        cell = min(FIELD / m.cols, FIELD / m.rows)
        offset = WALL / 2
        # Фон
        for r in range(m.rows):
            for c in range(m.cols):
                self.canvas_maze.create_rectangle(c*cell+offset, r*cell+offset, (c+1)*cell+offset, (r+1)*cell+offset, fill="white", outline="")
        # Стены (внешняя рамка)
        self.canvas_maze.create_rectangle(offset, offset, m.cols*cell+offset, m.rows*cell+offset, width=WALL, outline="black")
        for r in range(m.rows):
            for c in range(m.cols):
                if m.v_walls[r][c] and c < m.cols - 1:
                    x = (c+1)*cell+offset
                    self.canvas_maze.create_line(x, r*cell+offset, x, (r+1)*cell+offset, width=WALL, fill="black")
                if m.h_walls[r][c] and r < m.rows - 1:
                    y = (r+1)*cell+offset
                    self.canvas_maze.create_line(c*cell+offset, y, (c+1)*cell+offset, y, width=WALL, fill="black")
        # Путь
        if self.path:
            pts = [(c*cell + cell/2 + offset, r*cell + cell/2 + offset) for r, c in self.path]
            flat = [coord for p in pts for coord in p]
            self.canvas_maze.create_line(*flat, fill="red", width=2)
        # Маркеры
        if self.start_point:
            r, c = self.start_point
            cx, cy = c*cell + cell/2 + offset, r*cell + cell/2 + offset
            rad = cell / 6
            self.canvas_maze.create_oval(cx-rad, cy-rad, cx+rad, cy+rad, fill="red", outline="")
        if self.finish_point:
            r, c = self.finish_point
            cx, cy = c*cell + cell/2 + offset, r*cell + cell/2 + offset
            rad = cell / 6
            self.canvas_maze.create_oval(cx-rad, cy-rad, cx+rad, cy+rad, fill="blue", outline="")

    # ================= ПЕЩЕРА (Новая логика) =================
    def load_cave(self):
        path = filedialog.askopenfilename(title="Файл пещеры", filetypes=[("Txt", "*.txt")])
        if path:
            try:
                self.current_cave = Cave.from_file(path)
                self.draw_cave()
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

    def generate_cave(self):
        try:
            r, c = int(self.cave_rows.get()), int(self.cave_cols.get())
            chance = float(self.cave_chance.get())
            self.current_cave = Cave.generate(r, c, chance)
            self.draw_cave()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def step_cave(self):
        if not self.current_cave: return
        try:
            b = int(self.cave_birth.get())
            d = int(self.cave_death.get())
            if not (0 <= b <= 7 and 0 <= d <= 7):
                raise ValueError("Пределы должны быть от 0 до 7")
            self.current_cave.step(b, d)
            self.draw_cave()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def toggle_auto_cave(self):
        """Включает/выключает автоматическую работу автомата."""
        if self.is_auto_cave_running:
            self.is_auto_cave_running = False
            self.btn_auto.config(text="Авто")
        else:
            self.is_auto_cave_running = True
            self.btn_auto.config(text="Стоп")
            self.auto_cave_loop()

    def auto_cave_loop(self):
        """Рекурсивный цикл для автоматических шагов (через root.after)."""
        if not self.is_auto_cave_running or not self.current_cave:
            return
        try:
            self.step_cave() # Делаем один шаг
            delay = int(self.cave_delay.get()) # Получаем задержку
            self.root.after(delay, self.auto_cave_loop) # Планируем следующий
        except Exception:
            self.is_auto_cave_running = False
            self.btn_auto.config(text="Авто")

    def draw_cave(self):
        self.canvas_cave.delete("all")
        if not self.current_cave: return
        cv = self.current_cave
        # Вычисляем ширину и высоту ячейки отдельно, чтобы занять ВСЁ поле
        cell_w = FIELD / cv.cols
        cell_h = FIELD / cv.rows
        
        for r in range(cv.rows):
            for c in range(cv.cols):
                x0 = c * cell_w
                y0 = r * cell_h
                x1 = (c + 1) * cell_w
                y1 = (r + 1) * cell_h
                color = "black" if cv.grid[r][c] else "white"
                self.canvas_cave.create_rectangle(x0, y0, x1, y1, fill=color, outline="gray")