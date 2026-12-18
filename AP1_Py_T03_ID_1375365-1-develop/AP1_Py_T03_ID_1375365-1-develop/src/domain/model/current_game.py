from dataclasses import dataclass
from uuid import UUID, uuid4

from domain.model.game_board import GameBoard


@dataclass
class CurrentGame:
    game_id: UUID
    board: GameBoard

    @classmethod
    def new(cls, board: GameBoard | None = None) -> "CurrentGame":
        return cls(game_id=uuid4(), board=board if board is not None else GameBoard())
