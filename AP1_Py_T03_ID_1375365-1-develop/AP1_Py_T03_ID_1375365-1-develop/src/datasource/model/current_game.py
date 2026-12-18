from dataclasses import dataclass

from datasource.model.game_board import GameBoardModel


@dataclass
class CurrentGameModel:
    id: str
    board: GameBoardModel
