from dataclasses import dataclass

@dataclass
class Field:
    cells: list[list[int]]  # 3x3 целочисленная матрица

    def copy(self) -> "Field":
        return Field([row[:] for row in self.cells])