from uuid import UUID

from domain.model.current_game import CurrentGame
from domain.model.game_board import GameBoard
from web.model.current_game import CurrentGameModel
from web.model.error_response import ErrorResponse
from web.model.game_board import GameBoardModel


class GameMapper:
    @staticmethod
    def to_domain_board(board: GameBoardModel) -> GameBoard:
        return GameBoard([row[:] for row in board.cells])

    @staticmethod
    def to_web_board(board: GameBoard) -> GameBoardModel:
        return GameBoardModel(cells=[row[:] for row in board.matrix])

    @staticmethod
    def to_domain_game(game: CurrentGameModel, game_id: UUID) -> CurrentGame:
        return CurrentGame(
            game_id=game_id,
            board=GameMapper.to_domain_board(game.board),
        )

    @staticmethod
    def to_web_game(game: CurrentGame) -> CurrentGameModel:
        return CurrentGameModel(
            uuid=str(game.game_id),
            board=GameMapper.to_web_board(game.board),
        )

    @staticmethod
    def to_error(message: str) -> ErrorResponse:
        return ErrorResponse(error=message)
