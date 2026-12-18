"""Точка входа программы Maze."""

import tkinter as tk

from gui import MazeApp


def main() -> None:
    """Запускает приложение."""
    root = tk.Tk()
    app = MazeApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()