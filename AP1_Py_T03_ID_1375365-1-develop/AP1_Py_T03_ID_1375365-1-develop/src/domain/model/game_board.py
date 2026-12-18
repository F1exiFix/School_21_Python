from dataclasses import dataclass, field

BOARD_SIZE = 3

EMPTY = 0
CROSS = 1
NOUGHT = 2

PLAYERS = (CROSS, NOUGHT)


@dataclass
class GameBoard:
    matrix: list[list[int]] = field(
        default_factory=lambda: [[EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE)]
    )

    @property
    def size(self) -> int:
        return len(self.matrix)

    def cell(self, row: int, col: int) -> int:
        return self.matrix[row][col]

    def is_empty_cell(self, row: int, col: int) -> bool:
        return self.matrix[row][col] == EMPTY

    def set_cell(self, row: int, col: int, value: int) -> None:
        self.matrix[row][col] = value

    def copy(self) -> "GameBoard":
        return GameBoard([row[:] for row in self.matrix])

    def is_filled(self) -> bool:
        return all(cell != EMPTY for row in self.matrix for cell in row)

    def count(self, value: int) -> int:
        return sum(cell == value for row in self.matrix for cell in row)

    def is_blank(self) -> bool:
        return all(cell == EMPTY for row in self.matrix for cell in row)

    def lines(self) -> list[list[int]]:
        size = self.size
        diagonal = [[self.matrix[i][i] for i in range(size)]]
        anti_diagonal = [[self.matrix[i][size - 1 - i] for i in range(size)]]
        columns = [
            [self.matrix[row][col] for row in range(size)] for col in range(size)
        ]
        return self.matrix + columns + diagonal + anti_diagonal

    def winner(self) -> int | None:
        for line in self.lines():
            first = line[0]
            if first != EMPTY and all(cell == first for cell in line):
                return first
        return None
