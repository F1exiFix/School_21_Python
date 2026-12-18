from uuid import UUID

from datasource.model.current_game import CurrentGameModel
from datasource.model.game_board import GameBoardModel
from domain.model.current_game import CurrentGame
from domain.model.game_board import GameBoard


class GameMapper:
    @staticmethod
    def to_datasource_board(board: GameBoard) -> GameBoardModel:
        cells = [cell for row in board.matrix for cell in row]
        return GameBoardModel(size=board.size, cells=cells)

    @staticmethod
    def to_domain_board(board: GameBoardModel) -> GameBoard:
        matrix = [
            board.cells[row * board.size : (row + 1) * board.size]
            for row in range(board.size)
        ]
        return GameBoard([row[:] for row in matrix])

    @staticmethod
    def to_datasource_game(game: CurrentGame) -> CurrentGameModel:
        return CurrentGameModel(
            id=str(game.game_id),
            board=GameMapper.to_datasource_board(game.board),
        )

    @staticmethod
    def to_domain_game(game: CurrentGameModel) -> CurrentGame:
        return CurrentGame(
            game_id=UUID(game.id),
            board=GameMapper.to_domain_board(game.board),
        )
