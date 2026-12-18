from uuid import UUID

from datasource.repository.game_repository import GameRepository
from domain.model.current_game import CurrentGame
from domain.model.game_board import NOUGHT, GameBoard
from domain.service.board_validator import BoardValidator
from domain.service.game_service import GameService
from domain.service.minimax import MinimaxAlgorithm


class GameServiceImpl(GameService):
    def __init__(self, repository: GameRepository):
        self.__repository = repository
        self.__validator = BoardValidator()
        self.__minimax = MinimaxAlgorithm()

    def next_move(self, game: CurrentGame) -> CurrentGame:
        self.validate(game)

        board = game.board.copy()
        stored = self.__repository.get(game.game_id)

        if stored is None and board.is_blank():
            return self.__store(game.game_id, board)

        if not self.__minimax.is_finished(board):
            move = self.__minimax.best_move(board, NOUGHT)
            if move is not None:
                board.set_cell(move[0], move[1], NOUGHT)

        return self.__store(game.game_id, board)

    def validate(self, game: CurrentGame) -> None:
        stored = self.__repository.get(game.game_id)
        previous = stored.board if stored is not None else None
        self.__validator.validate_move(previous, game.board)

    def is_finished(self, game: CurrentGame) -> bool:
        stored = self.__repository.get(game.game_id)
        board = stored.board if stored is not None else game.board
        return self.__minimax.is_finished(board)

    def __store(self, game_id: UUID, board: GameBoard) -> CurrentGame:
        current = CurrentGame(game_id=game_id, board=board)
        self.__repository.save(current)
        return current
