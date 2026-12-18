from dataclasses import dataclass


@dataclass
class GameBoardModel:
    cells: list[list[int]]

    @classmethod
    def from_dict(cls, data: dict) -> "GameBoardModel":
        if not isinstance(data, dict):
            raise TypeError("game board must be an object with a 'cells' field")
        cells = data.get("cells")
        if not isinstance(cells, list):
            raise TypeError("game board 'cells' must be a matrix of integers")
        matrix: list[list[int]] = []
        for row in cells:
            if not isinstance(row, list):
                raise TypeError("game board 'cells' must be a matrix of integers")
            values: list[int] = []
            for cell in row:
                if isinstance(cell, bool) or not isinstance(cell, int):
                    raise TypeError("game board cells must be integers: 0, 1 or 2")
                values.append(cell)
            matrix.append(values)
        return cls(cells=matrix)

    def to_dict(self) -> dict:
        return {"cells": [row[:] for row in self.cells]}
