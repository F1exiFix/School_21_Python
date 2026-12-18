from dataclasses import dataclass


@dataclass
class GameBoardModel:
    size: int
    cells: list[int]
